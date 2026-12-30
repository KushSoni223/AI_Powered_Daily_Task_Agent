
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "mlops"
    / "monitoring"
    / "predictions.db"
)


def initialize_monitoring_database():

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS prediction_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prediction TEXT NOT NULL,
                is_delayed INTEGER NOT NULL,
                delay_probability REAL NOT NULL,
                response_time_ms REAL NOT NULL,
                model_uri TEXT NOT NULL,
                status TEXT NOT NULL,
                actual_is_delayed INTEGER,
                outcome_recorded_at TEXT,
                input_features TEXT
            )
        """)

        existing_columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(prediction_logs)"
            ).fetchall()
        }

        migrations = {
            "actual_is_delayed": "INTEGER",
            "outcome_recorded_at": "TEXT",
            "input_features": "TEXT",
        }

        for column, column_type in migrations.items():

            if column not in existing_columns:
                connection.execute(
                    f"ALTER TABLE prediction_logs "
                    f"ADD COLUMN {column} {column_type}"
                )

        connection.commit()

    print("Monitoring database initialized!")


def log_prediction(
    prediction: str,
    is_delayed: int,
    delay_probability: float,
    response_time_ms: float,
    model_uri: str,
    input_features: dict | None = None,
    status: str = "success",
):

    timestamp = datetime.now(timezone.utc).isoformat()

    features_json = json.dumps(input_features or {})

    with sqlite3.connect(DATABASE_PATH) as connection:

        cursor = connection.execute(
            """
            INSERT INTO prediction_logs (
                timestamp,
                prediction,
                is_delayed,
                delay_probability,
                response_time_ms,
                model_uri,
                status,
                input_features
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                prediction,
                is_delayed,
                delay_probability,
                response_time_ms,
                model_uri,
                status,
                features_json,
            ),
        )

        connection.commit()

        prediction_id = cursor.lastrowid

    print("Prediction logged successfully!")

    return prediction_id
