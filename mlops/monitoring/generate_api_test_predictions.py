
import requests
import random
import time


API_URL = "http://127.0.0.1:8005/predict"

SAMPLE_COUNT = 29


def generate_test_input():

    return {
        "estimated_hours": round(random.uniform(5, 40), 2),
        "hours_remaining": round(random.uniform(2, 45), 2),
        "days_until_deadline": random.randint(1, 30),
        "priority_level": random.randint(1, 3),
        "active_tasks": random.randint(1, 10),
        "complexity_score": random.randint(1, 10),
    }


def generate_predictions():

    print("\nGenerating API test predictions...")

    successful = 0

    for index in range(SAMPLE_COUNT):

        payload = generate_test_input()

        try:

            response = requests.post(
                API_URL,
                json=payload,
                timeout=30
            )

            response.raise_for_status()

            result = response.json()

            successful += 1

            print(
                f"{index + 1}/{SAMPLE_COUNT} | "
                f"Prediction ID: {result['prediction_id']} | "
                f"Result: {result['prediction']}"
            )

        except requests.RequestException as error:

            print(f"Request failed: {error}")

        time.sleep(0.05)

    print("\n================================")
    print("API TEST GENERATION COMPLETED")
    print("================================")

    print(f"Successful predictions: {successful}")


if __name__ == "__main__":

    generate_predictions()
