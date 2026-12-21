
from datetime import date

from app.database.database import SessionLocal
from app.schemas.standup import StandupRequest
from app.services.standup_service import StandupService


def test_generate_standup():

    db = SessionLocal()

    try:
        request = StandupRequest(
            standup_date=date.today(),
            include_overdue=True
        )

        result = StandupService.generate_standup(
            db,
            request
        )

        print("\nDAILY STANDUP REPORT")
        print("--------------------")

        print("Date:", result.standup_date)

        print("\nYesterday's accomplishments:")
        for task in result.completed_yesterday:
            print("-", task.title)

        print("\nToday's focus:")
        for task in result.todays_focus:
            print("-", task.title)

        print("\nBlocked tasks:")
        for task in result.blocked_tasks:
            print("-", task.title)

        print("\nOverdue tasks:")
        for task in result.overdue_tasks:
            print("-", task.title)

        print("\nAI Summary:")
        print(result.standup_summary)

        print("\nRecommendations:")
        for recommendation in result.recommendations:
            print("-", recommendation)

        assert result.total_completed == len(
            result.completed_yesterday
        )

        assert result.total_focus_tasks == len(
            result.todays_focus
        )

        assert result.total_blocked == len(
            result.blocked_tasks
        )

        assert result.total_overdue == len(
            result.overdue_tasks
        )

    finally:
        db.close()


if __name__ == "__main__":
    test_generate_standup()
