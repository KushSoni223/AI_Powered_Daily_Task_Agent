from pathlib import Path

import pandas as pd

def main():
    project_root = Path(__file__).resolve().parents[2]

    dataset_path = (
        project_root / "mlops" / "data" / "task_delay_dataset.csv"
    )

    df = pd.read_csv(dataset_path)

    print("\n========== DATASET OVERVIEW ==========")
    print("Shape:", df.shape)
    print("\nColumns:")
    print(df.columns.tolist())

    print("\n========== DATA TYPES ==========")
    print(df.dtypes)

    print("\n========== STATISTICAL SUMMARY ==========")
    print(df.describe().round(2))

    print("\n========== MISSING VALUES ==========")
    print(df.isnull().sum())

    print("\n========== DUPLICATE RECORDS ==========")
    print(df.duplicated().sum())

    print("\n========== TARGET DISTRIBUTION ==========")
    print(df["is_delayed"].value_counts())

    print("\n========== DELAY RATE ==========")
    print(f"{df['is_delayed'].mean() * 100:.2f}%")

    print("\n========== AVERAGE FEATURES BY TARGET ==========")
    print(
        df.groupby("is_delayed")
        .mean(numeric_only=True)
        .round(2)
    )

if __name__ == "__main__":
    main()