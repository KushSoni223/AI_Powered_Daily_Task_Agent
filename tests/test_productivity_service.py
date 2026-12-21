
from app.database.database import SessionLocal

from app.schemas.productivity import ProductivityInsightsRequest
from app.services.productivity_service import ProductivityService


def test_generate_productivity_insights():

    db = SessionLocal()

    try:

        request = ProductivityInsightsRequest(
            start_date="2026-12-01",
            end_date="2026-12-10"
        )

        result = ProductivityService.generate_insights(
            db,
            request
        )

        print("\nPRODUCTIVITY INSIGHTS")
        print("=" * 50)

        print("Period:", result.start_date, "to", result.end_date)
        print("Total Tasks:", result.total_tasks)
        print("Completed Tasks:", result.completed_tasks)
        print("Pending Tasks:", result.pending_tasks)
        print("Total Hours Logged:", result.total_hours_logged)
        print("Average Hours per Task:", result.average_hours_per_task)
        print("Completion Rate:", result.completion_rate, "%")

        print("\nSummary:")
        print(result.summary)

        print("\nMetrics:")

        for metric in result.metrics:
            print(f"\n{metric.metric_name}: {metric.metric_value}")
            print(metric.description)

        print("\nRecommendations:")

        for recommendation in result.recommendations:
            print(f"\n{recommendation.title}")
            print(recommendation.description)
            print("Expected benefit:", recommendation.expected_benefit)
            print("Action:", recommendation.action)

    finally:
        db.close()


if __name__ == "__main__":
    test_generate_productivity_insights()
