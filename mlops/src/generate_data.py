
from pathlib import Path

import numpy as np
import pandas as pd


def generate_task_dataset(
    number_of_records: int = 1000,
    random_state: int = 42,
) -> pd.DataFrame:
    """
    Generate synthetic historical developer task records.

    This dataset is intended for learning and experimentation.
    It does not represent real production task data.
    """

    rng = np.random.default_rng(random_state)

    estimated_hours = rng.integers(1, 41, number_of_records)

    hours_remaining = rng.integers(1, 61, number_of_records)

    days_until_deadline = rng.integers(0, 31, number_of_records)

    priority_level = rng.choice(
        [1, 2, 3],
        size=number_of_records,
        p=[0.30, 0.45, 0.25],
    )

    active_tasks = rng.integers(1, 9, number_of_records)

    complexity_score = rng.integers(1, 11, number_of_records)

    # Synthetic risk score used to create practice labels.
    risk_score = (
        (estimated_hours / (hours_remaining + 1)) * 0.35
        + (1 / (days_until_deadline + 1)) * 2.0
        + (active_tasks / 8) * 0.8
        + (complexity_score / 10) * 0.7
        - (priority_level / 3) * 0.2
    )

    # Convert risk score into a probability.
    probability_of_delay = 1 / (1 + np.exp(-3 * (risk_score - 1.5)))

    # Generate binary labels.
    is_delayed = rng.binomial(1, probability_of_delay)

    dataset = pd.DataFrame(
        {
            "estimated_hours": estimated_hours,
            "hours_remaining": hours_remaining,
            "days_until_deadline": days_until_deadline,
            "priority_level": priority_level,
            "active_tasks": active_tasks,
            "complexity_score": complexity_score,
            "is_delayed": is_delayed,
        }
    )

    return dataset


def main():
    project_root = Path(__file__).resolve().parents[2]

    output_directory = project_root / "mlops" / "data"
    output_directory.mkdir(parents=True, exist_ok=True)

    output_file = output_directory / "task_delay_dataset.csv"

    dataset = generate_task_dataset()

    dataset.to_csv(output_file, index=False)

    print("Dataset generated successfully!")
    print(f"Records: {len(dataset)}")
    print(f"Saved to: {output_file}")

    print("\nFirst 5 records:")
    print(dataset.head())

    print("\nTarget distribution:")
    print(dataset["is_delayed"].value_counts())

    print("\nDataset information:")
    print(dataset.info())


if __name__ == "__main__":
    main()
