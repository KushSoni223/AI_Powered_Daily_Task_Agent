from pathlib import Path

import joblib
import pandas as pd

def main():
    project_root = Path(__file__).resolve().parents[2]

    model_path = (
        project_root / "mlops" / "models" / "task_delay_model.joblib"
    )

    model = joblib.load(model_path)

    task = pd.DataFrame([{
                "estimated_hours": 30,
                "hours_remaining": 8,
                "days_until_deadline": 2,
                "priority_level": 2,
                "active_tasks": 7,
                "complexity_score": 9,
            }])

    prediction = model.predict(task)[0]

    probabilities = model.predict_proba(task)[0]

    delay_probability = probabilities[1]

    print("========== TASK PREDICTION ==========")
    print("Task details:")
    print(task.to_string(index=False))

    print("\nPrediction:")
    print("Delayed" if prediction == 1 else "On Time")

    print(f"\nDelay probability: {delay_probability:.2%}")


if __name__ == "__main__":
    main()