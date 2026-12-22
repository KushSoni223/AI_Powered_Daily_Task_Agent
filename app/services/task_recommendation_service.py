
import json
import logging
from datetime import date

from google.genai.errors import APIError

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository
from app.schemas.task_recommendations import (
    TaskRecommendationRequest,
    TaskRecommendationResponse,
)
from app.services.ai_service import AIService


logger = logging.getLogger(__name__)


class TaskRecommendationService:
    @staticmethod
    def _build_local_recommendations(
        eligible_tasks: list[dict],
        request: TaskRecommendationRequest,
    ) -> TaskRecommendationResponse:
        priority_scores = {
            "urgent": 40,
            "high": 30,
            "medium": 20,
            "low": 10,
        }

        def rank_task(task: dict) -> tuple[int, date, int]:
            due_date = (
                date.fromisoformat(task["due_date"])
                if task["due_date"]
                else date.max
            )
            days_until_due = (due_date - request.planning_date).days
            deadline_score = (
                60 if days_until_due < 0 else
                50 if days_until_due == 0 else
                35 if days_until_due <= 3 else
                20 if days_until_due <= 7 else 0
            )
            status_score = 5 if task["status"] == "in_progress" else 0
            priority = str(task["priority"]).lower()
            score = priority_scores.get(priority, priority_scores["medium"])
            return (-(score + deadline_score + status_score), due_date, task["task_id"])

        sorted_tasks = sorted(eligible_tasks, key=rank_task)
        remaining_budget = request.available_hours
        recommendations = []

        for task in sorted_tasks:
            if remaining_budget <= 0:
                break

            remaining_estimate = task["remaining_estimated_hours"]
            recommended_hours = min(
                remaining_estimate if remaining_estimate is not None else 1.0,
                remaining_budget,
            )
            if recommended_hours <= 0:
                continue

            priority = str(task["priority"]).lower()
            if priority not in priority_scores:
                priority = "medium"

            due_date = (
                date.fromisoformat(task["due_date"])
                if task["due_date"]
                else None
            )
            days_until_due = (
                (due_date - request.planning_date).days
                if due_date
                else None
            )
            deadline_score = (
                60 if days_until_due is not None and days_until_due < 0 else
                50 if days_until_due == 0 else
                35 if days_until_due is not None and days_until_due <= 3 else
                20 if days_until_due is not None and days_until_due <= 7 else 0
            )
            urgency_score = min(
                100,
                priority_scores[priority]
                + deadline_score
                + (5 if task["status"] == "in_progress" else 0),
            )
            recommendations.append({
                "task_id": task["task_id"],
                "title": task["title"],
                "recommended_priority": priority,
                "urgency_score": urgency_score,
                "recommended_hours": recommended_hours,
                "recommendation_rank": len(recommendations) + 1,
                "reasoning": (
                    "Ranked locally using task priority, deadline, and status "
                    "because Gemini is unavailable."
                ),
                "suggested_action": (
                    "Continue the remaining work on this task."
                    if task["status"] == "in_progress"
                    else "Start this task and review its remaining estimate."
                ),
            })
            remaining_budget -= recommended_hours

        return TaskRecommendationResponse(
            planning_date=request.planning_date,
            available_hours=request.available_hours,
            total_recommendations=len(recommendations),
            summary=(
                "Gemini was unavailable; these recommendations were ranked "
                "locally by priority, deadline, and task status."
            ),
            recommendations=recommendations,
        )

    @staticmethod
    def generate_recommendations(
        db: Session,
        request: TaskRecommendationRequest,
        user_id: int
    ) -> TaskRecommendationResponse:

        # 1. Fetch all tasks
        all_tasks = TaskRepository.get_all(db=db, user_id=user_id)

        # 2. Filter eligible tasks
        eligible_tasks = []

        for task in all_tasks:

            if task.status == "completed":
                continue

            if task.status == "blocked":
                continue

            if (
                task.status == "in_progress"
                and not request.include_in_progress
            ):
                continue

            # Exclude tasks with no remaining estimated work
            if task.estimated_hours is not None:

                remaining_hours = (
                    task.estimated_hours - task.actual_hours
                )

                if remaining_hours <= 0:
                    continue
            else:
                remaining_hours = None

            eligible_tasks.append({
                "task_id": task.id,
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "status": task.status,
                "due_date": (
                    task.due_date.isoformat()
                    if task.due_date
                    else None
                ),
                "estimated_hours": task.estimated_hours,
                "actual_hours": task.actual_hours,
                "remaining_estimated_hours": remaining_hours
            })

        # 3. Handle empty task list
        if not eligible_tasks:

            return TaskRecommendationResponse(
                planning_date=request.planning_date,
                available_hours=request.available_hours,
                total_recommendations=0,
                summary="There are no eligible tasks to recommend.",
                recommendations=[]
            )

        # 4. Prepare AI prompt
        prompt = f"""
You are an intelligent AI task recommendation assistant.

Recommend the most valuable tasks the user should work on.

Planning date:
{request.planning_date.isoformat()}

Available working hours:
{request.available_hours}

Available tasks:

{json.dumps(eligible_tasks, indent=2)}

Recommendation rules:

1. Prioritize urgent and high-priority tasks.
2. Consider overdue tasks first.
3. Consider approaching deadlines.
4. Consider tasks already in progress.
5. Consider remaining estimated work.
6. Recommend only tasks from the supplied task list.
7. Do not recommend completed or blocked tasks.
8. Never recommend the same task twice.
9. Keep the sum of recommended_hours within available hours.
10. Never exceed remaining estimated hours when available.
11. If remaining estimated hours are unavailable,
    recommend a reasonable amount based on task information.
12. Return fewer tasks if available hours are insufficient.
13. Rank recommendations starting from 1.
14. Provide practical reasoning and a suggested action.
15. Do not invent task IDs or titles.

Return ONLY valid JSON using this structure:

{{
    "planning_date": "{request.planning_date.isoformat()}",
    "available_hours": {request.available_hours},
    "total_recommendations": 2,
    "summary": "Recommended tasks based on priority and deadlines.",
    "recommendations": [
        {{
            "task_id": 1,
            "title": "Complete authentication API",
            "recommended_priority": "high",
            "urgency_score": 90,
            "recommended_hours": 2.0,
            "recommendation_rank": 1,
            "reasoning": "This task has high priority and an approaching deadline.",
            "suggested_action": "Complete the remaining authentication endpoints."
        }}
    ]
}}

Do not include Markdown code fences.
"""

        # 5. Generate Gemini response
        try:
            ai_response = AIService.generate_response(prompt)
        except (ValueError, APIError) as exc:
            logger.warning(
                "Gemini task recommendations unavailable; using local ranking (%s)",
                type(exc).__name__,
            )
            return TaskRecommendationService._build_local_recommendations(
                eligible_tasks,
                request,
            )

        # 6. Parse JSON
        try:
            cleaned_response = ai_response.strip()

            if cleaned_response.startswith("```"):
                lines = cleaned_response.splitlines()

                if lines[-1].strip() == "```":
                    lines = lines[:-1]

                cleaned_response = "\n".join(
                    lines[1:]
                ).strip()

            ai_result = json.loads(cleaned_response)

        except (json.JSONDecodeError, AttributeError) as exc:
            raise ValueError(
                "Gemini returned invalid task recommendation JSON."
            ) from exc

        # 7. Validate with Pydantic
        result = TaskRecommendationResponse.model_validate(
            ai_result
        )

        # 8. Validate planning information
        if result.planning_date != request.planning_date:
            raise ValueError(
                "AI returned an incorrect planning date."
            )

        if abs(
            result.available_hours - request.available_hours
        ) > 0.01:
            raise ValueError(
                "AI returned incorrect available hours."
            )

        if (
            result.total_recommendations
            != len(result.recommendations)
        ):
            raise ValueError(
                "AI returned an incorrect recommendation count."
            )

        # 9. Validate task IDs and titles
        task_lookup = {
            task["task_id"]: task
            for task in eligible_tasks
        }

        recommended_ids = [
            item.task_id
            for item in result.recommendations
        ]

        if len(recommended_ids) != len(set(recommended_ids)):
            raise ValueError(
                "AI returned duplicate task recommendations."
            )

        if not set(recommended_ids).issubset(task_lookup):
            raise ValueError(
                "AI recommended an invalid task."
            )

        # 10. Validate recommendations and allocated hours
        total_recommended_hours = 0.0

        for index, recommendation in enumerate(
            result.recommendations,
            start=1
        ):

            original_task = task_lookup[
                recommendation.task_id
            ]

            if recommendation.title != original_task["title"]:
                raise ValueError(
                    "AI returned an incorrect task title."
                )

            if recommendation.recommendation_rank != index:
                raise ValueError(
                    "Recommendation ranks must be sequential."
                )

            remaining_hours = (
                original_task["remaining_estimated_hours"]
            )

            if (
                remaining_hours is not None
                and recommendation.recommended_hours
                > remaining_hours + 0.01
            ):
                raise ValueError(
                    "Recommended hours exceed remaining estimated work."
                )

            total_recommended_hours += (
                recommendation.recommended_hours
            )

        # 11. Validate total available hours
        if (
            total_recommended_hours
            > request.available_hours + 0.01
        ):
            raise ValueError(
                "Recommended tasks exceed available working hours."
            )

        return result
