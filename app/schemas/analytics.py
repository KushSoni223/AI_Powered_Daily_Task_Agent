from pydantic import BaseModel


class TaskAnalyticsResponse(BaseModel):
    total_tasks: int

    completed_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    blocked_tasks: int

    overdue_tasks: int

    completion_rate: float

    total_estimated_hours: float
    total_actual_hours: float