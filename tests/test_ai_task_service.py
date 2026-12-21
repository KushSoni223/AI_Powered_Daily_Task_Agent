
from app.database.database import SessionLocal
from app.services.ai_task_service import AITaskService


def test_ai_task_prioritization():

    db = SessionLocal()

    try:
        result = AITaskService.prioritize_tasks(db)

        print("\nAI TASK PRIORITIZATION")
        print("=" * 50)

        print("\nSummary:")
        print(result.summary)

        print("\nRecommended Tasks:")

        for task in result.recommendations:

            print(f"\nOrder: {task.suggested_order}")
            print(f"Task ID: {task.task_id}")
            print(f"Title: {task.title}")
            print(f"Priority: {task.recommended_priority}")
            print(f"Urgency Score: {task.urgency_score}")
            print(f"Reason: {task.reasoning}")

        assert isinstance(result.total_tasks, int)
        assert isinstance(result.recommendations, list)

    finally:
        db.close()


if __name__ == "__main__":
    test_ai_task_prioritization()
