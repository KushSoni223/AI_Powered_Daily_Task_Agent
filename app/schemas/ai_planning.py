
from datetime import date, time

from pydantic import BaseModel, Field


class DailyPlanRequest(BaseModel):

    planning_date: date = Field(
        default_factory=date.today
    )

    available_hours: float = Field(
        gt=0,
        le=24,
        description="Number of hours available for work"
    )

    work_start_time: time = time(9, 0)


class DailyPlanTask(BaseModel):

    task_id: int

    title: str

    start_time: time

    end_time: time

    allocated_hours: float = Field(gt=0)

    reason: str


class DailyPlanResponse(BaseModel):

    planning_date: date

    available_hours: float

    planned_hours: float

    summary: str

    tasks: list[DailyPlanTask]
