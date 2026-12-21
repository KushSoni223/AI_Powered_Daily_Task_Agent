
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class TaskPredictionRequest(BaseModel):
    task_id: int = Field(gt=0)

    available_hours_per_day: float = Field(
        gt=0,
        le=24
    )

    prediction_date: date = Field(
        default_factory=date.today
    )


class TaskPredictionResponse(BaseModel):
    task_id: int

    task_title: str

    predicted_completion_date: date | None

    deadline: date | None

    remaining_estimated_hours: float

    required_hours_per_day: float | None

    completion_probability: float = Field(
        ge=0,
        le=100
    )

    prediction_status: Literal[
        "on_track",
        "at_risk",
        "likely_delayed",
        "overdue",
        "completed"
    ]

    reasoning: str

    recommendations: list[str]
