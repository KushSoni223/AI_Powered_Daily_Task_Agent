
from datetime import date, timedelta

from app.database.database import SessionLocal
from app.repositories.task_repository import TaskRepository
from app.schemas.task_prediction import TaskPredictionRequest
from app.services.task_prediction_service import TaskPredictionService


def test_task_prediction(user_id: str| None = None):

    db = SessionLocal()

    try:
        # Retrieve existing tasks
        tasks = TaskRepository.get_all(db=db, user_id=user_id)

        eligible_tasks = [
            task for task in tasks
            if (
                task.status != "completed"
                and task.estimated_hours is not None
                and task.estimated_hours > task.actual_hours
            )
        ]

        if not eligible_tasks:
            print(
                "No eligible tasks found. "
                "Create a task with estimated_hours greater than actual_hours."
            )
            return

        task = eligible_tasks[0]

        request = TaskPredictionRequest(
            task_id=task.id,
            available_hours_per_day=2,
            prediction_date=date.today()
        )

        result = TaskPredictionService.predict_completion(
            db=db,
            request=request,
            user_id=user_id
        )

        print("\n--- TASK PREDICTION ---")

        print("Task ID:", result.task_id)
        print("Task Title:", result.task_title)
        print("Remaining Hours:", result.remaining_estimated_hours)
        print("Predicted Completion:", result.predicted_completion_date)
        print("Deadline:", result.deadline)
        print("Required Hours Per Day:", result.required_hours_per_day)
        print("Completion Probability:", result.completion_probability)
        print("Prediction Status:", result.prediction_status)

        print("\nReasoning:")
        print(result.reasoning)

        print("\nRecommendations:")

        for recommendation in result.recommendations:
            print("-", recommendation)

        assert result.task_id == task.id
        assert result.remaining_estimated_hours >= 0
        assert 0 <= result.completion_probability <= 100

    finally:
        db.close()


if __name__ == "__main__":
    test_task_prediction()
