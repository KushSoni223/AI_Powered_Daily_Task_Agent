
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TaskStatus = Literal[
    "pending",
    "in_progress",
    "completed",
    "blocked"
]

TaskPriority = Literal[
    "low",
    "medium",
    "high",
    "urgent"
]


# --------------------------------------------------
# CREATE TASK REQUEST
# --------------------------------------------------

class TaskCreate(BaseModel):

    project_id: int

    title: str = Field(
        min_length=3,
        max_length=200
    )

    description: str | None = None

    status: TaskStatus = "pending"

    priority: TaskPriority = "medium"

    estimated_hours: float | None = Field(
        default=None,
        gt=0
    )

    due_date: date | None = None


# --------------------------------------------------
# UPDATE TASK REQUEST
# --------------------------------------------------

class TaskUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200
    )

    description: str | None = None

    status: TaskStatus | None = None

    priority: TaskPriority | None = None

    estimated_hours: float | None = Field(
        default=None,
        gt=0
    )

    due_date: date | None = None


# --------------------------------------------------
# TASK RESPONSE
# --------------------------------------------------

class TaskResponse(BaseModel):

    id: int

    project_id: int

    title: str

    description: str | None

    status: str

    priority: str

    estimated_hours: float | None

    actual_hours: float

    due_date: date | None

    completed_at: datetime | None

    created_at: datetime

    parent_task_id: int | None

    model_config = ConfigDict(
        from_attributes=True
    )


# --------------------------------------------------
# TASK TIME LOG REQUEST
# --------------------------------------------------

class TaskTimeLog(BaseModel):

    hours: float = Field(
        gt=0,
        le=24,
        description="Hours spent working on the task"
    )

    description: str | None = Field(
        default=None,
        max_length=1000
    )

    work_date: date | None = None


# --------------------------------------------------
# TASK TIME ANALYSIS
# --------------------------------------------------

class TaskTimeAnalysis(BaseModel):

    task_id: int

    title: str

    estimated_hours: float | None

    actual_hours: float

    remaining_hours: float | None

    overrun_hours: float | None

    time_usage_percentage: float | None

    is_over_estimate: bool


# --------------------------------------------------
# TASK TIME ENTRY RESPONSE
# --------------------------------------------------

class TaskTimeEntryResponse(BaseModel):

    id: int

    task_id: int

    hours: float

    description: str | None

    work_date: date

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# --------------------------------------------------
# TASK ANALYTICS SUMMARY
# --------------------------------------------------

class TaskAnalyticsSummary(BaseModel):

    total_tasks: int

    completed_tasks: int

    pending_tasks: int

    in_progress_tasks: int

    blocked_tasks: int

    overdue_tasks: int

    completion_rate: float

    total_estimated_hours: float

    total_actual_hours: float
