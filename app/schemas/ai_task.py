
from typing import Literal

from pydantic import BaseModel, Field
from app.schemas.task import TaskResponse


class AITaskRecommendation(BaseModel):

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

    suggested_order: int = Field(
        ge=1
    )

    reasoning: str


class AITaskPrioritizationResponse(BaseModel):

    total_tasks: int

    summary: str

    recommendations: list[AITaskRecommendation]


class AISubtaskRecommendation(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=200
    )

    description: str

    priority: Literal[
        "urgent",
        "high",
        "medium",
        "low"
    ]

    estimated_hours: float = Field(
        gt=0,
        le=100
    )


class AITaskBreakdownResponse(BaseModel):

    parent_task_id: int

    parent_task_title: str

    summary: str

    total_estimated_hours: float

    subtasks: list[AISubtaskRecommendation]


class AISubtaskSaveRequest(BaseModel):

    subtasks: list[AISubtaskRecommendation] = Field(
        min_length=1,
        max_length=8
    )


class AISavedSubtasksResponse(BaseModel):

    parent_task_id: int

    parent_task_title: str

    total_subtasks: int

    subtasks: list["TaskResponse"]
