
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.analytics import TaskAnalyticsResponse
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskTimeAnalysis,
    TaskTimeLog,
    TaskTimeEntryResponse,
)

from app.services.task_service import TaskService


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


# --------------------------------------------------
# CREATE AND LIST TASKS
# --------------------------------------------------

# Create a task
@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.create_task(
        db,
        task_data,
        current_user.id
    )


# Get all tasks belonging to current user
@router.get(
    "/",
    response_model=list[TaskResponse]
)
def get_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_all_tasks(
        db,
        current_user.id
    )


# --------------------------------------------------
# STATIC TASK ROUTES
# Keep these BEFORE /{task_id}
# --------------------------------------------------

# Get tasks belonging to a project
@router.get(
    "/project/{project_id}",
    response_model=list[TaskResponse]
)
def get_project_tasks(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_project_tasks(
        db,
        project_id,
        current_user.id
    )


# Get overdue tasks
@router.get(
    "/overdue",
    response_model=list[TaskResponse]
)
def get_overdue_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_overdue_tasks(
        db,
        current_user.id
    )


# Get tasks due today
@router.get(
    "/due-today",
    response_model=list[TaskResponse]
)
def get_due_today_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_due_today_tasks(
        db,
        current_user.id
    )


# Get upcoming tasks
@router.get(
    "/upcoming",
    response_model=list[TaskResponse]
)
def get_upcoming_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_upcoming_tasks(
        db,
        current_user.id
    )


# Get tasks in smart priority order
@router.get(
    "/smart-order",
    response_model=list[TaskResponse]
)
def get_smart_ordered_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_smart_ordered_tasks(
        db,
        current_user.id
    )


# Get current user's task analytics
@router.get(
    "/analytics/summary",
    response_model=TaskAnalyticsResponse
)
def get_task_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_task_analytics(
        db,
        current_user.id
    )


# --------------------------------------------------
# TASK TIME TRACKING ROUTES
# --------------------------------------------------

# Log time against a task
@router.post(
    "/{task_id}/time-logs",
    response_model=TaskTimeEntryResponse,
    status_code=status.HTTP_201_CREATED
)
def log_task_time(
    task_id: int,
    time_data: TaskTimeLog,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.log_task_time(
        db,
        task_id,
        time_data,
        current_user.id
    )


# Get task time entry history
@router.get(
    "/{task_id}/time-logs",
    response_model=list[TaskTimeEntryResponse]
)
def get_task_time_entries(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_task_time_entries(
        db,
        task_id,
        current_user.id
    )


# Analyze task time
@router.get(
    "/{task_id}/time-analysis",
    response_model=TaskTimeAnalysis
)
def analyze_task_time(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.analyze_task_time(
        db,
        task_id,
        current_user.id
    )


# Delete a task time entry
@router.delete(
    "/{task_id}/time-logs/{entry_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task_time_entry(
    task_id: int,
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    TaskService.delete_time_entry(
        db,
        task_id,
        entry_id,
        current_user.id
    )

    return None


# --------------------------------------------------
# DYNAMIC TASK ID ROUTES
# Keep these LAST
# --------------------------------------------------

# Get a task by ID
@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.get_task(
        db,
        task_id,
        current_user.id
    )


# Update a task
@router.put(
    "/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: int,
    update_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskService.update_task(
        db,
        task_id,
        update_data,
        current_user.id
    )


# Delete a task
@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    TaskService.delete_task(
        db,
        task_id,
        current_user.id
    )

    return None
