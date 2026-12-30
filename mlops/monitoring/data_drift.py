
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd


# ------------------------------------------
# 1. Project paths
# ------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REFERENCE_DATA_PATH = (
    PROJECT_ROOT / "mlops" / "data" / "task_delay_dataset.csv"
)

DATABASE_PATH = (
    PROJECT_ROOT / "mlops" / "monitoring" / "predictions.db"
)

FEATURE_COLUMNS = [
    "estimated_hours",
    "hours_remaining",
    "days_until_deadline",
    "priority_level",
    "active_tasks",
    "complexity_score",
]

MINIMUM_PRODUCTION_SAMPLES = 30


# ------------------------------------------
# 2. Load reference training data
# ------------------------------------------

def load_reference_data():

    print("\nLoading reference training data...")

    df = pd.read_csv(REFERENCE_DATA_PATH)

    print(f"Reference samples: {len(df)}")

    return df[FEATURE_COLUMNS]


# ------------------------------------------
# 3. Load production prediction inputs
# ------------------------------------------

def load_production_data():

    print("\nLoading production prediction data...")

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        rows = connection.execute(
            """
            SELECT input_features
            FROM prediction_logs
            WHERE input_features IS NOT NULL
              AND status = 'success'
            """
        ).fetchall()

    finally:
        connection.close()

    production_records = []

    for row in rows:

        try:
            features = json.loads(row[0])

            if all(
                feature in features
                and features[feature] is not None
                for feature in FEATURE_COLUMNS
            ):
                production_records.append(features)

        except (json.JSONDecodeError, TypeError):
            continue

    production_df = pd.DataFrame(production_records)

    if production_df.empty:
        return production_df

    production_df = production_df[FEATURE_COLUMNS]

    for column in FEATURE_COLUMNS:
        production_df[column] = pd.to_numeric(
            production_df[column],
            errors="coerce"
        )

    production_df = production_df.dropna()

    print(f"Production samples: {len(production_df)}")

    return production_df


# ------------------------------------------
# 4. Calculate Population Stability Index
# ------------------------------------------

def calculate_psi(reference, production, bins=10):

    reference = np.asarray(reference, dtype=float)
    production = np.asarray(production, dtype=float)

    # Create bins using reference data only.
    edges = np.unique(
        np.quantile(
            reference,
            np.linspace(0, 1, bins + 1)
        )
    )

    # Handle features with constant reference values.
    if len(edges) < 2:
        edges = np.array([
            -np.inf,
            np.inf
        ])
    else:
        edges[0] = -np.inf
        edges[-1] = np.inf

    reference_counts = np.histogram(
        reference,
        bins=edges
    )[0]

    production_counts = np.histogram(
        production,
        bins=edges
    )[0]

    # Convert counts into proportions.
    reference_pct = reference_counts / len(reference)
    production_pct = production_counts / len(production)

    # Avoid division by zero and logarithm errors.
    epsilon = 0.0001

    reference_pct = np.clip(
        reference_pct,
        epsilon,
        None
    )

    production_pct = np.clip(
        production_pct,
        epsilon,
        None
    )

    # Normalize after applying epsilon.
    reference_pct = reference_pct / reference_pct.sum()
    production_pct = production_pct / production_pct.sum()

    psi = np.sum(
        (production_pct - reference_pct)
        * np.log(production_pct / reference_pct)
    )

    return float(psi)


# ------------------------------------------
# 5. Interpret drift score
# ------------------------------------------

def interpret_drift(psi):

    if psi < 0.10:
        return "No significant drift"

    elif psi < 0.20:
        return "Moderate drift"

    else:
        return "Significant drift"



def run_drift_detection():

    print("\n========================================")
    print("         DATA DRIFT DETECTION")
    print("========================================")

    reference_df = load_reference_data()
    production_df = load_production_data()

    if production_df.empty:

        print("\nNo valid production feature records found.")

        return {
            "status": "insufficient_data",
            "production_samples": 0,
            "features": [],
        }

    results = []

    for feature in FEATURE_COLUMNS:

        psi = calculate_psi(
            reference_df[feature],
            production_df[feature]
        )

        status = interpret_drift(psi)

        results.append({
            "feature": feature,
            "psi": round(psi, 4),
            "status": status,
        })

    drifted_features = [
        result for result in results
        if result["psi"] >= 0.20
    ]

    moderate_features = [
        result for result in results
        if 0.10 <= result["psi"] < 0.20
    ]

    if len(production_df) < MINIMUM_PRODUCTION_SAMPLES:

        overall_status = "insufficient_data"

    elif drifted_features:

        overall_status = "drift_detected"

    elif moderate_features:

        overall_status = "moderate_drift"

    else:

        overall_status = "healthy"

    report = {
        "status": overall_status,
        "reference_samples": len(reference_df),
        "production_samples": len(production_df),
        "total_features": len(results),
        "significant_drift_count": len(drifted_features),
        "moderate_drift_count": len(moderate_features),
        "features": results,
    }

    print("\n----------------------------------------")
    print("FEATURE DRIFT RESULTS")
    print("----------------------------------------")

    print(
        pd.DataFrame(results).to_string(index=False)
    )

    print("\n----------------------------------------")
    print("DRIFT SUMMARY")
    print("----------------------------------------")

    print(f"Overall status: {overall_status}")
    print(f"Production samples: {len(production_df)}")
    print(f"Significant drift: {len(drifted_features)}")
    print(f"Moderate drift: {len(moderate_features)}")

    print("\n========================================")
    print("       DRIFT DETECTION COMPLETED")
    print("========================================")

    return report


if __name__ == "__main__":

    run_drift_detection()
