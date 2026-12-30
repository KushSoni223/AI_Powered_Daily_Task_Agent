
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from mlops.monitoring.data_drift import run_drift_detection


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT / "mlops" / "monitoring" / "predictions.db"
)

REPORT_DIRECTORY = PROJECT_ROOT / "mlops" / "reports"

REPORT_PATH = REPORT_DIRECTORY / "latest_monitoring_report.json"


def get_prediction_metrics():
    """Collect operational metrics from the prediction database."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        result = connection.execute(
            """
            SELECT
                COUNT(*) AS total_predictions,

                SUM(
                    CASE
                        WHEN input_features IS NOT NULL
                        AND input_features != ''
                        THEN 1 ELSE 0
                    END
                ) AS predictions_with_features,

                SUM(
                    CASE
                        WHEN status = 'success'
                        THEN 1 ELSE 0
                    END
                ) AS successful_predictions,

                AVG(response_time_ms) AS average_response_time_ms

            FROM prediction_logs
            """
        ).fetchone()

        return {
            "total_predictions": result["total_predictions"] or 0,
            "predictions_with_features": (
                result["predictions_with_features"] or 0
            ),
            "successful_predictions": (
                result["successful_predictions"] or 0
            ),
            "average_response_time_ms": (
                round(result["average_response_time_ms"], 2)
                if result["average_response_time_ms"] is not None
                else None
            ),
        }

    finally:
        connection.close()


def generate_alerts(drift_result):
    """Generate alerts based on the data drift status."""

    alerts = []

    status = drift_result.get("status")

    if status == "drift_detected":
        alerts.append({
            "severity": "CRITICAL",
            "message": (
                "Significant data drift detected. "
                "Investigate incoming prediction data."
            )
        })

    elif status == "moderate_drift":
        alerts.append({
            "severity": "WARNING",
            "message": (
                "Moderate data drift detected. "
                "Continue monitoring feature distributions."
            )
        })

    elif status == "insufficient_data":
        alerts.append({
            "severity": "WARNING",
            "message": (
                "Insufficient production samples for reliable "
                "drift monitoring."
            )
        })

    elif status == "healthy":
        alerts.append({
            "severity": "INFO",
            "message": "No significant data drift detected."
        })

    return alerts


def run_automated_monitoring():
    """Run the complete automated monitoring workflow."""

    print("\n" + "=" * 50)
    print("       AUTOMATED MODEL MONITORING")
    print("=" * 50)

    print("\nStep 1: Running data drift detection...")

    drift_result = run_drift_detection()

    print("\nStep 2: Collecting prediction metrics...")

    prediction_metrics = get_prediction_metrics()

    print("\nStep 3: Generating monitoring alerts...")

    alerts = generate_alerts(drift_result)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "monitoring_status": drift_result.get(
            "status", "unknown"
        ),
        "prediction_metrics": prediction_metrics,
        "drift_analysis": drift_result,
        "alerts": alerts,
    }

    print("\nStep 4: Saving monitoring report...")

    REPORT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, default=str)

    print(f"Report saved: {REPORT_PATH}")

    print("\n" + "=" * 50)
    print("          MONITORING SUMMARY")
    print("=" * 50)

    print(f"Monitoring status: {report['monitoring_status']}")

    print(
        "Total predictions:",
        prediction_metrics["total_predictions"]
    )

    print(
        "Predictions with features:",
        prediction_metrics["predictions_with_features"]
    )

    print(
        "Average response time:",
        prediction_metrics["average_response_time_ms"],
        "ms"
    )

    print("\nAlerts:")

    if alerts:
        for alert in alerts:
            print(
                f"[{alert['severity']}] "
                f"{alert['message']}"
            )
    else:
        print("No alerts.")

    print("\n" + "=" * 50)
    print("   AUTOMATED MONITORING COMPLETED")
    print("=" * 50)

    return report


if __name__ == "__main__":
    run_automated_monitoring()
