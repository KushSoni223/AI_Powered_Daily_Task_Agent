
import sqlite3
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "mlops"
    / "monitoring"
    / "predictions.db"
)


def generate_monitoring_report():

    if not DATABASE_PATH.exists():
        print("Monitoring database not found.")
        return

    with sqlite3.connect(DATABASE_PATH) as connection:

        cursor = connection.cursor()

        # Operational monitoring
        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN is_delayed = 1 THEN 1 ELSE 0 END),
                SUM(CASE WHEN is_delayed = 0 THEN 1 ELSE 0 END),
                AVG(delay_probability),
                AVG(response_time_ms)
            FROM prediction_logs
            WHERE status = 'success'
        """)

        total, delayed, on_time, avg_probability, avg_response = (
            cursor.fetchone()
        )

        print("\n========== MLOPS MONITORING REPORT ==========\n")

        total = total or 0

        if total == 0:
            print("No successful predictions recorded yet.")
            return

        delayed = delayed or 0
        on_time = on_time or 0

        delay_percentage = (delayed / total) * 100

        print("OPERATIONAL METRICS")
        print("-------------------")
        print(f"Total Predictions        : {total}")
        print(f"Delayed Predictions      : {delayed}")
        print(f"On-Time Predictions      : {on_time}")
        print(f"Delay Rate               : {delay_percentage:.2f}%")
        print(
            f"Average Delay Probability: "
            f"{avg_probability * 100:.2f}%"
        )
        print(
            f"Average Response Time    : "
            f"{avg_response:.2f} ms"
        )

        # Actual model performance
        cursor.execute("""
            SELECT is_delayed, actual_is_delayed
            FROM prediction_logs
            WHERE status = 'success'
              AND actual_is_delayed IS NOT NULL
        """)

        records = cursor.fetchall()

        print("\nACTUAL MODEL PERFORMANCE")
        print("------------------------")

        if records:

            y_pred = [row[0] for row in records]
            y_actual = [row[1] for row in records]

            print(f"Evaluated Predictions : {len(records)}")
            print(
                f"Accuracy              : "
                f"{accuracy_score(y_actual, y_pred):.2%}"
            )
            print(
                f"Precision             : "
                f"{precision_score(y_actual, y_pred, zero_division=0):.2%}"
            )
            print(
                f"Recall                : "
                f"{recall_score(y_actual, y_pred, zero_division=0):.2%}"
            )
            print(
                f"F1 Score              : "
                f"{f1_score(y_actual, y_pred, zero_division=0):.2%}"
            )

        else:
            print("No actual outcomes available yet.")

        # Prediction status
        cursor.execute("""
            SELECT status, COUNT(*)
            FROM prediction_logs
            GROUP BY status
        """)

        print("\nPREDICTION STATUS")

        for status, count in cursor.fetchall():
            print(f"  {status}: {count}")

        # Recent predictions
        cursor.execute("""
            SELECT
                id,
                timestamp,
                prediction,
                actual_is_delayed,
                ROUND(delay_probability * 100, 2),
                ROUND(response_time_ms, 2)
            FROM prediction_logs
            ORDER BY id DESC
            LIMIT 5
        """)

        print("\nRECENT PREDICTIONS")
        print("(ID, Timestamp, Prediction, Actual, Probability %, Response ms)")

        for row in cursor.fetchall():
            print(row)

        print("\n=============================================")


if __name__ == "__main__":
    generate_monitoring_report()
