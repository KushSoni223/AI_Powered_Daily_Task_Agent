
import mlflow
from mlflow import MlflowClient
from pathlib import Path


# -----------------------------------------
# 1. MLflow configuration
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

TRACKING_DB = PROJECT_ROOT / "mlops" / "mlflow.db"

TRACKING_URI = f"sqlite:///{TRACKING_DB}"


# -----------------------------------------
# 2. Winning experiment details
# -----------------------------------------

RUN_ID = "80a897ed285741b092e785761ca250ac"

MODEL_NAME = "TaskDelayPrediction"

MODEL_ARTIFACT_PATH = "task_delay_random_forest"


# -----------------------------------------
# 3. Configure MLflow
# -----------------------------------------

mlflow.set_tracking_uri(TRACKING_URI)

client = MlflowClient()


# -----------------------------------------
# 4. Register the winning model
# -----------------------------------------

model_uri = (
    f"runs:/{RUN_ID}/{MODEL_ARTIFACT_PATH}"
)

print("\n========== MODEL REGISTRATION ==========")

registered_model = mlflow.register_model(
    model_uri=model_uri,
    name=MODEL_NAME,
)

print("\nModel registered successfully!")

print("Model name:", registered_model.name)
print("Model version:", registered_model.version)


# -----------------------------------------
# 5. Assign champion alias
# -----------------------------------------

client.set_registered_model_alias(
    name=MODEL_NAME,
    alias="champion",
    version=registered_model.version,
)

print("\nChampion alias assigned successfully!")

print("Registered model:", MODEL_NAME)
print("Alias: champion")
print("Version:", registered_model.version)
