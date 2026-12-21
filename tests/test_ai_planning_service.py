
from app.database.database import SessionLocal

from app.schemas.ai_planning import DailyPlanRequest
from app.services.ai_planning_service import AIPlanningService


def test_generate_daily_plan():

    db = SessionLocal()

    try:

        request = DailyPlanRequest(
            available_hours=6,
            work_start_time="09:00:00"
        )

        result = AIPlanningService.generate_daily_plan(
            db,
            request
        )

        print("\nAI DAILY PLAN")
        print("=" * 50)

        print("Planning Date:", result.planning_date)
        print("Available Hours:", result.available_hours)
        print("Planned Hours:", result.planned_hours)

        print("\nSummary:")
        print(result.summary)

        print("\nScheduled Tasks:")

        for task in result.tasks:

            print(f"\nTask: {task.title}")
            print(f"Task ID: {task.task_id}")
            print(f"Start: {task.start_time}")
            print(f"End: {task.end_time}")
            print(f"Allocated Hours: {task.allocated_hours}")
            print(f"Reason: {task.reason}")

        assert result.planned_hours <= request.available_hours

    finally:
        db.close()


if __name__ == "__main__":
    test_generate_daily_plan()
