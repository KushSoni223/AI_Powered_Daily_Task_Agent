from datetime import date
from types import SimpleNamespace

import pytest
from google.genai.errors import APIError

from app.repositories.task_repository import TaskRepository
from app.schemas.task_recommendations import TaskRecommendationRequest
from app.services.ai_service import AIService
from app.services.task_recommendation_service import TaskRecommendationService


@pytest.mark.parametrize("failure", ["missing_key", "provider_error"])
def test_recommendations_fall_back_when_gemini_is_unavailable(
    monkeypatch,
    failure: str,
):
    planning_date = date(2026, 12, 21)
    tasks = [
        SimpleNamespace(
            id=1,
            title="High priority task",
            description=None,
            status="pending",
            priority="high",
            due_date=None,
            estimated_hours=4.0,
            actual_hours=0.0,
        ),
        SimpleNamespace(
            id=2,
            title="Urgent task due today",
            description=None,
            status="pending",
            priority="urgent",
            due_date=planning_date,
            estimated_hours=2.0,
            actual_hours=0.0,
        ),
    ]

    def get_tasks(*, db, user_id):
        assert db is not None
        assert user_id == 1
        return tasks

    monkeypatch.setattr(TaskRepository, "get_all", get_tasks)

    def unavailable_provider(_prompt: str) -> str:
        if failure == "missing_key":
            raise ValueError("Gemini API key is missing.")
        raise APIError(503, {"message": "Provider unavailable."})

    monkeypatch.setattr(AIService, "generate_response", unavailable_provider)

    result = TaskRecommendationService.generate_recommendations(
        db=object(),
        request=TaskRecommendationRequest(
            available_hours=3.5,
            planning_date=planning_date,
            include_in_progress=True,
        ),
        user_id=1,
    )

    assert [item.task_id for item in result.recommendations] == [2, 1]
    assert [item.recommendation_rank for item in result.recommendations] == [1, 2]
    assert sum(item.recommended_hours for item in result.recommendations) <= 3.5
    assert result.recommendations[1].recommended_hours == 1.5
    assert "ranked locally" in result.summary
