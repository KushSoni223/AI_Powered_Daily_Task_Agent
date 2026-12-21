
from typing import Literal

from pydantic import BaseModel, Field


class TaskEstimationRequest(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=200
    )

    description: str = Field(
        min_length=5,
        max_length=3000
    )

    experience_level: Literal[
        "beginner",
        "intermediate",
        "advanced"
    ] = "intermediate"


class TaskEstimationResponse(BaseModel):
    estimated_hours: float = Field(
        gt=0,
        le=1000
    )

    complexity: Literal[
        "low",
        "medium",
        "high",
        "very_high"
    ]

    difficulty_score: int = Field(
        ge=1,
        le=10
    )

    reasoning: str

    assumptions: list[str]

    suggested_activities: list[str]

    estimation_confidence: Literal[
        "low",
        "medium",
        "high"
    ]
