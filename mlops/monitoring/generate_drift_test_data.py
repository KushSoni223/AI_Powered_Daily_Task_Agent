
import time
from pathlib import Path

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd

from mlops.monitoring.prediction_logger import (
    initialize_monitoring_database,
    log_prediction,
)


# ------------------------------------------
# 1. Configuration
# ------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REFERENCE_DATA_PATH = (
    PROJECT_ROOT / "mlops" / "data" / "task_delay_dataset.csv"
)

TRACKING_DB = PROJECT_ROOT / "mlops" / "mlflow.db"

TRACKING_URI = f"sqlite:///{TRACKING_DB}"

MODEL_URI = "models:/TaskDelayPrediction@champion"

SAMPLE_COUNT = 100

FEATURE_COLUMNS = [
    "estimated_hours",
    "hours_remaining",
    "days_until_deadline",
    "priority_level",
    "active_tasks",
    "complexity_score",
]


# ------------------------------------------
# 2. Load champion model
# ------------------------------------------

def load_model():

    print("\nLoading registered champion model...")

    mlflow.set_tracking_uri(TRACKING_URI)

    model = mlflow.sklearn.load_model(MODEL_URI)

    print("Champion model loaded successfully.")

    return model


# ------------------------------------------
# 3. Generate drifted feature inputs
# ------------------------------------------

def generate_drifted_data():

    print("\nGenerating controlled drifted inputs...")

    reference_df = pd.read_csv(REFERENCE_DATA_PATH)

    rng = np.random.default_rng(42)

    # Sample existing training records.
    test_df = reference_df[
        FEATURE_COLUMNS
    ].sample(
        n=SAMPLE_COUNT,
        replace=True,
        random_state=42
    ).reset_index(drop=True)

    # Deliberately shift selected feature distributions.
    test_df["estimated_hours"] *= 1.5

    test_df["hours_remaining"] *= 0.6

    test_df["days_until_deadline"] *= 0.5

    test_df["active_tasks"] += 2

    test_df["complexity_score"] += 1.5

    # Keep generated values within the reference
    # dataset's observed minimum and maximum.
    for feature in FEATURE_COLUMNS:

        test_df[feature] = test_df[feature].clip(
            lower=reference_df[feature].min(),
            upper=reference_df[feature].max()
        )

    print(f"Generated samples: {len(test_df)}")

    return test_df


# ------------------------------------------
# 4. Predict and log generated inputs
# ------------------------------------------

def log_drifted_predictions(model, test_df):

    print("\nGenerating model predictions...")

    initialize_monitoring_database()

    prediction_ids = []

    for _, row in test_df.iterrows():

        input_features = {
            feature: float(row[feature])
            for feature in FEATURE_COLUMNS
        }

        input_df = pd.DataFrame(
            [input_features],
            columns=FEATURE_COLUMNS
        )

        start_time = time.perf_counter()

        prediction = int(model.predict(input_df)[0])

        probabilities = model.predict_proba(input_df)[0]

        delay_probability = float(probabilities[1])

        response_time_ms = (
            time.perf_counter() - start_time
        ) * 1000

        result = (
            "Delayed" if prediction == 1 else "On Time"
        )

        prediction_id = log_prediction(
            prediction=result,
            is_delayed=prediction,
            delay_probability=delay_probability,
            response_time_ms=response_time_ms,
            model_uri=MODEL_URI,
            input_features=input_features,
        )

        prediction_ids.append(prediction_id)

    print(f"\nSuccessfully logged {len(prediction_ids)} predictions.")

    print(f"First prediction ID: {prediction_ids[0]}")

    print(f"Last prediction ID: {prediction_ids[-1]}")


# ------------------------------------------
# 5. Main execution
# ------------------------------------------

if __name__ == "__main__":

    print("\n========================================")
    print("     CONTROLLED DATA DRIFT EXPERIMENT")
    print("========================================")

    model = load_model()

    test_df = generate_drifted_data()

    log_drifted_predictions(model, test_df)

    print("\n========================================")
    print("       EXPERIMENT COMPLETED")
    print("========================================")
