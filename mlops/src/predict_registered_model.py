
import mlflow
import pandas as pd

from pathlib import Path


# -----------------------------------------
# 1. MLflow configuration
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

TRACKING_DB = PROJECT_ROOT / "mlops" / "mlflow.db"

TRACKING_URI = f"sqlite:///{TRACKING_DB}"


# -----------------------------------------
# 2. Registered model configuration
# -----------------------------------------

MODEL_URI = "models:/TaskDelayPrediction@champion"


# -----------------------------------------
# 3. Configure MLflow
# -----------------------------------------

mlflow.set_tracking_uri(TRACKING_URI)


# -----------------------------------------
# 4. Load registered model
# -----------------------------------------

print("\n========== REGISTERED MODEL PREDICTION ==========")

print("\nLoading champion model...")

model = mlflow.sklearn.load_model(MODEL_URI)

print("Champion model loaded successfully!")


# -----------------------------------------
# 5. Prepare task information
# -----------------------------------------

task = pd.DataFrame([
    {
        "estimated_hours": 30,
        "hours_remaining": 8,
        "days_until_deadline": 2,
        "priority_level": 2,
        "active_tasks": 7,
        "complexity_score": 9,
    }
])


# -----------------------------------------
# 6. Make prediction
# -----------------------------------------

prediction = model.predict(task)[0]

probabilities = model.predict_proba(task)[0]

delay_probability = probabilities[1]


# -----------------------------------------
# 7. Display prediction
# -----------------------------------------

result = "Delayed" if prediction == 1 else "On Time"

print("\nTask Details:")
print(task.to_string(index=False))

print("\nPrediction:")
print(result)

print(f"\nDelay Probability: {delay_probability:.2%}")

print("\nRegistered Model:")
print(MODEL_URI)

print("\nPrediction completed successfully!")
