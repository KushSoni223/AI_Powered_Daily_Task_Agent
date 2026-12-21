
from app.database.database import SessionLocal
from app.schemas.task_risk import TaskRiskRequest
from app.services.task_risk_service import TaskRiskService


def test_task_risk_analysis():

    db = SessionLocal()

    try:
        request = TaskRiskRequest()

        result = TaskRiskService.analyze_task_risk(
            db,
            request
        )

        print("\nTASK RISK ANALYSIS")
        print("------------------")

        print("Analysis date:", result.analysis_date)
        print("Total analyzed:", result.total_tasks_analyzed)
        print("Low risk:", result.low_risk_count)
        print("Medium risk:", result.medium_risk_count)
        print("High risk:", result.high_risk_count)
        print("Critical risk:", result.critical_risk_count)

        print("\nSummary:")
        print(result.overall_risk_summary)

        print("\nRisky tasks:")

        for task in result.risky_tasks:
            print("\nTask:", task.task_title)
            print("Risk level:", task.risk_level)
            print("Risk score:", task.risk_score)
            print("Reasoning:", task.reasoning)
            print("Actions:", task.recommended_actions)

        assert result.total_tasks_analyzed >= 0

        assert (
            result.low_risk_count
            + result.medium_risk_count
            + result.high_risk_count
            + result.critical_risk_count
            == result.total_tasks_analyzed
        )

    finally:
        db.close()


if __name__ == "__main__":
    test_task_risk_analysis()
