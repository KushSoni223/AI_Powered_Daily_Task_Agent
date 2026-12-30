import mlflow
import mlflow
import mlflow.sklearn

import pandas as pd

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)


# -----------------------------------------
# 1. Project paths
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "mlops" / "data" / "task_delay_dataset.csv"

TRACKING_DB = PROJECT_ROOT / "mlops" / "mlflow.db"

TRACKING_URI = f"sqlite:///{TRACKING_DB}"


# -----------------------------------------
# 2. Load dataset
# -----------------------------------------

print("\n========== MLFLOW EXPERIMENT ==========")

df = pd.read_csv(DATA_PATH)

X = df.drop(columns=["is_delayed"])
y = df["is_delayed"]


# -----------------------------------------
# 3. Split dataset
# -----------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)


# -----------------------------------------
# 4. Configure MLflow
# -----------------------------------------

mlflow.set_tracking_uri(TRACKING_URI)

mlflow.set_experiment("Task Delay Prediction")


# -----------------------------------------
# 5. Define model parameters
# -----------------------------------------

params = {
    "n_estimators": 300,
    "max_depth": 12,
    "random_state": 42,
    "class_weight": "balanced",
}


# -----------------------------------------
# 6. Start experiment run
# -----------------------------------------

with mlflow.start_run(run_name="random_forest_v2"):

    model = RandomForestClassifier(**params)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)


    # -------------------------------------
    # 7. Calculate evaluation metrics
    # -------------------------------------

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        zero_division=0,
    )

    recall = recall_score(
        y_test,
        predictions,
        zero_division=0,
    )

    f1 = f1_score(
        y_test,
        predictions,
        zero_division=0,
    )


    # -------------------------------------
    # 8. Log parameters
    # -------------------------------------

    mlflow.log_params(params)

    mlflow.log_param("test_size", 0.2)

    mlflow.log_param("training_rows", len(X_train))

    mlflow.log_param("testing_rows", len(X_test))


    # -------------------------------------
    # 9. Log metrics
    # -------------------------------------

    mlflow.log_metrics({
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
    })


    # -------------------------------------
    # 10. Log trained model
    # -------------------------------------

    mlflow.sklearn.log_model(
        sk_model=model,
        name="task_delay_random_forest",
        skops_trusted_types=[
            "sklearn.tree._tree.Tree"
        ],
    )


    # -------------------------------------
    # 11. Display results
    # -------------------------------------

    print("\nModel Parameters:")
    print(params)

    print("\nEvaluation Metrics:")
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["On Time", "Delayed"],
        )
    )

    print("\nMLflow Run ID:")
    print(mlflow.active_run().info.run_id)

    print("\nMLflow experiment tracking completed!")
