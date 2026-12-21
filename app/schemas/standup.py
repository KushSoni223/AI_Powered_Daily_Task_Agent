
from datetime import date
from pydantic import BaseModel, Field


class StandupRequest(BaseModel):

    standup_date: date = Field(
        default_factory=date.today
    )

    include_overdue: bool = True


class StandupTask(BaseModel):

    task_id: int

    title: str

    priority: str

    status: str

    due_date: date | None = None


class StandupResponse(BaseModel):

    standup_date: date

    completed_yesterday: list[StandupTask]

    todays_focus: list[StandupTask] = Field(
        alias="todays_focus"
    )

    blocked_tasks: list[StandupTask]

    overdue_tasks: list[StandupTask]

    total_completed: int

    total_focus_tasks: int

    total_blocked: int

    total_overdue: int

    standup_summary: str

    recommendations: list[str]

    model_config = {
        "populate_by_name": True
    }
