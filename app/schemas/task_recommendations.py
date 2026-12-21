
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class TaskRecommendationRequest(BaseModel):

    available_hours: float = Field(
        gt=0,
        le=24,
        description="Available working hours for the user"
    )

    planning_date: date = Field(
        default_factory=date.today
    )

    include_in_progress: bool = True


class SmartTaskRecommendation(BaseModel):

    task_id: int

    title: str

    recommended_priority: Literal[
        "urgent",
        "high",
        "medium",
        "low"
    ]

    urgency_score: int = Field(
        ge=0,
        le=100
    )

    recommended_hours: float = Field(
        gt=0
    )

    recommendation_rank: int = Field(
        ge=1
    )

    reasoning: str

    suggested_action: str


class TaskRecommendationResponse(BaseModel):

    planning_date: date

    available_hours: float

    total_recommendations: int

    summary: str

    recommendations: list[SmartTaskRecommendation]
