from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from sklearn.model_selection import train_test_split

def main():
    project_root = Path(__file__).resolve().parents[2]

    dataset_path = (
        project_root / "mlops" / "data" / "task_delay_dataset.csv"
    )

    model_directory = project_root / "mlops" / "models"

    model_directory.mkdir(parents=True, exist_ok=True)

    model_path = model_directory / "task_delay_model.joblib"

    df = pd.read_csv(dataset_path)

    X = df.drop(columns=['is_delayed'])
    y = df['is_delayed']

    X_train, X_test, y_train, y_test = train_test_split(
        X,y,test_size=0.2, random_state=42, stratify=y
    )

    print("========== DATA SPLIT ==========")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\n========== MODEL EVALUATION ==========")
    print(f"Accuracy: {accuracy:.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["On Time", "Delayed"],
            zero_division=0,
        )
    )

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    # display feature importance

    feature_importance = pd.DataFrame(
        {
            "feature": X.columns,
            "importance": model.feature_importances_,
        }
    ).sort_values(
        by="importance",
        ascending=False
    )

    print("\n========== FEATURE IMPORTANCE ==========")
    print(feature_importance.to_string(index=False))

    joblib.dump(model, model_path)

    print("\n========== MODEL SAVED ==========")
    print(model_path)


if __name__ == "__main__":
    main()