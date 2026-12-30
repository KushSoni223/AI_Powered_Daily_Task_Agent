
from pathlib import Path
import sqlite3
import time
from datetime import datetime, timezone

import mlflow
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from mlops.monitoring.prediction_logger import (
    DATABASE_PATH,
    initialize_monitoring_database,
    log_prediction,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRACKING_DB = PROJECT_ROOT / "mlops" / "mlflow.db"
TRACKING_URI = f"sqlite:///{TRACKING_DB}"
MODEL_URI = "models:/TaskDelayPrediction@champion"

app = FastAPI(
    title="MLflow Task Delay Prediction API",
    description="Predict task delays and monitor actual outcomes.",
    version="1.1.0",
)

model = None


@app.on_event("startup")
def load_model():
    global model

    initialize_monitoring_database()
    mlflow.set_tracking_uri(TRACKING_URI)

    try:
        model = mlflow.sklearn.load_model(MODEL_URI)
        print("Champion model loaded successfully!")
    except Exception as error:
        print(f"Model loading failed: {error}")
        raise RuntimeError(
            "Unable to load registered MLflow model."
        ) from error


class TaskPredictionRequest(BaseModel):
    estimated_hours: float = Field(gt=0)
    hours_remaining: float = Field(ge=0)
    days_until_deadline: int
    priority_level: int = Field(ge=1, le=3)
    active_tasks: int = Field(ge=0)
    complexity_score: int = Field(ge=1, le=10)


class ActualOutcomeRequest(BaseModel):
    actual_is_delayed: int = Field(
        ge=0,
        le=1,
        description="0 = On Time, 1 = Delayed",
    )


@app.get("/health")
def health_check():
    return {
        "status": "healthy" if model is not None else "unavailable",
        "model_loaded": model is not None,
        "model_uri": MODEL_URI,
    }


@app.post("/predict")
def predict_task_delay(request: TaskPredictionRequest):

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Prediction model is not available.",
        )

    try:
        start_time = time.perf_counter()

        task_data = pd.DataFrame([request.model_dump()])

        prediction = int(model.predict(task_data)[0])
        probabilities = model.predict_proba(task_data)[0]

        delay_probability = float(probabilities[1])
        result = "Delayed" if prediction == 1 else "On Time"

        response_time_ms = (
            time.perf_counter() - start_time
        ) * 1000

        prediction_id = log_prediction(
            prediction=result,
            is_delayed=prediction,
            delay_probability=delay_probability,
            response_time_ms=response_time_ms,
            model_uri=MODEL_URI,
            input_features=request.model_dump(),
        )

        return {
            "prediction_id": prediction_id,
            "prediction": result,
            "is_delayed": prediction,
            "delay_probability": round(delay_probability, 4),
            "response_time_ms": round(response_time_ms, 2),
            "model": MODEL_URI,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}",
        )


@app.post("/outcomes/{prediction_id}")
def record_actual_outcome(
    prediction_id: int,
    request: ActualOutcomeRequest,
):

    with sqlite3.connect(DATABASE_PATH) as connection:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT actual_is_delayed
            FROM prediction_logs
            WHERE id = ? AND status = 'success'
            """,
            (prediction_id,),
        )

        record = cursor.fetchone()

        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Prediction record not found.",
            )

        if record[0] is not None:
            raise HTTPException(
                status_code=409,
                detail="Actual outcome has already been recorded.",
            )

        recorded_at = datetime.now(timezone.utc).isoformat()

        cursor.execute(
            """
            UPDATE prediction_logs
            SET actual_is_delayed = ?,
                outcome_recorded_at = ?
            WHERE id = ?
            """,
            (
                request.actual_is_delayed,
                recorded_at,
                prediction_id,
            ),
        )

        connection.commit()

    actual_result = (
        "Delayed"
        if request.actual_is_delayed == 1
        else "On Time"
    )

    return {
        "message": "Actual outcome recorded successfully.",
        "prediction_id": prediction_id,
        "actual_is_delayed": request.actual_is_delayed,
        "actual_result": actual_result,
        "outcome_recorded_at": recorded_at,
    }
