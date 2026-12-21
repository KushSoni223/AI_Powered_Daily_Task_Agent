
from app.schemas.task_estimation import TaskEstimationRequest
from app.services.task_estimation_service import TaskEstimationService


def test_task_estimation():

    request = TaskEstimationRequest(
        title="Implement JWT Authentication",
        description=(
            "Implement user registration, login, "
            "password hashing, JWT access tokens, "
            "token validation and authentication middleware "
            "using FastAPI."
        ),
        experience_level="intermediate"
    )

    result = TaskEstimationService.estimate_task(request)

    print("\n--- AI TASK ESTIMATION ---")

    print("Estimated Hours:", result.estimated_hours)
    print("Complexity:", result.complexity)
    print("Difficulty:", result.difficulty_score)
    print("Confidence:", result.estimation_confidence)

    print("\nReasoning:")
    print(result.reasoning)

    print("\nAssumptions:")

    for assumption in result.assumptions:
        print("-", assumption)

    print("\nSuggested Activities:")

    for activity in result.suggested_activities:
        print("-", activity)

    assert result.estimated_hours > 0
    assert 1 <= result.difficulty_score <= 10


if __name__ == "__main__":
    test_task_estimation()
