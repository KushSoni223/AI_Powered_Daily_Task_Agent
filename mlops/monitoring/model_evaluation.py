
import sqlite3
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "mlops"
    / "monitoring"
    / "predictions.db"
)


def evaluate_model():

    with sqlite3.connect(DATABASE_PATH) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT is_delayed, actual_is_delayed
            FROM prediction_logs
            WHERE status = 'success'
              AND actual_is_delayed IS NOT NULL
        """)

        records = cursor.fetchall()

    if not records:
        print("No actual outcomes available for evaluation.")
        return

    y_pred = [row[0] for row in records]
    y_actual = [row[1] for row in records]

    accuracy = accuracy_score(y_actual, y_pred)

    precision = precision_score(
        y_actual, y_pred, zero_division=0
    )

    recall = recall_score(
        y_actual, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_actual, y_pred, zero_division=0
    )

    matrix = confusion_matrix(
        y_actual,
        y_pred,
        labels=[0, 1],
    )

    print("\n========== MODEL PERFORMANCE EVALUATION ==========\n")

    print(f"Evaluated Predictions : {len(records)}")
    print(f"Accuracy              : {accuracy:.2%}")
    print(f"Precision             : {precision:.2%}")
    print(f"Recall                : {recall:.2%}")
    print(f"F1 Score              : {f1:.2%}")

    print("\nConfusion Matrix:")
    print("Rows = Actual, Columns = Predicted")
    print(matrix)

    print("\nClassification Report:")
    print(
        classification_report(
            y_actual,
            y_pred,
            labels=[0, 1],
            target_names=["On Time", "Delayed"],
            zero_division=0,
        )
    )

    print("===================================================")


if __name__ == "__main__":
    evaluate_model()
