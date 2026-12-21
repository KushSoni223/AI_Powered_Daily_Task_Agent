
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class TaskRiskRequest(BaseModel):
    analysis_date: date = Field(
        default_factory=date.today
    )

    include_completed: bool = False


class TaskRiskItem(BaseModel):
    task_id: int

    task_title: str

    risk_level: Literal[
        "low",
        "medium",
        "high",
        "critical"
    ]

    risk_score: int = Field(
        ge=0,
        le=100
    )

    risk_factors: list[str]

    reasoning: str

    recommended_actions: list[str]


class TaskRiskResponse(BaseModel):
    analysis_date: date

    total_tasks_analyzed: int

    low_risk_count: int

    medium_risk_count: int

    high_risk_count: int

    critical_risk_count: int

    overall_risk_summary: str

    risky_tasks: list[TaskRiskItem]
