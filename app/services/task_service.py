
from datetime import datetime, timezone, date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.analytics import TaskAnalyticsResponse
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskTimeLog,
    TaskTimeAnalysis
)

from app.repositories.task_repository import TaskRepository
from app.repositories.project_repository import ProjectRepository

from app.models.task_time_entry import TaskTimeEntry


class TaskService:

    # --------------------------------------------------
    # CREATE TASK
    # --------------------------------------------------

    @staticmethod
    def create_task(
        db: Session,
        task_data: TaskCreate,
        user_id: int
    ):

        project = ProjectRepository.get_by_id(
            db=db,
            project_id=task_data.project_id,
            user_id=user_id
        )

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        return TaskRepository.create(
            db=db,
            task_data=task_data
        )

    # --------------------------------------------------
    # GET TASK BY ID
    # --------------------------------------------------

    @staticmethod
    def get_task(
        db: Session,
        task_id: int,
        user_id: int
    ):

        task = TaskRepository.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        return task

    # --------------------------------------------------
    # GET ALL TASKS
    # --------------------------------------------------

    @staticmethod
    def get_all_tasks(
        db: Session,
        user_id: int
    ):

        return TaskRepository.get_all(
            db=db,
            user_id=user_id
        )

    # --------------------------------------------------
    # GET PROJECT TASKS
    # --------------------------------------------------

    @staticmethod
    def get_project_tasks(
        db: Session,
        project_id: int,
        user_id: int
    ):

        project = ProjectRepository.get_by_id(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        return TaskRepository.get_by_project_id(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

    # --------------------------------------------------
    # UPDATE TASK
    # --------------------------------------------------

    
    @staticmethod
    def update_task(
        db: Session,
        task_id: int,
        update_data: TaskUpdate,
        user_id: int
    ):

        task = TaskService.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        changes = update_data.model_dump(
            exclude_unset=True
        )

        for field in ("title", "status", "priority"):
            if field in changes and changes[field] is None:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"{field} cannot be null"
                )

        if not changes:
            return task

        # Update completion timestamp.
        if changes.get("status") == "completed":
            if task.status != "completed":
                changes["completed_at"] = datetime.now(timezone.utc)

        elif "status" in changes:
            changes["completed_at"] = None

        return TaskRepository.update(
            db=db,
            task=task,
            update_data=changes
        )


    # --------------------------------------------------
    # DELETE TASK
    # --------------------------------------------------

    @staticmethod
    def delete_task(
        db: Session,
        task_id: int,
        user_id: int
    ):

        task = TaskService.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        TaskRepository.delete(
            db=db,
            task=task
        )

    # --------------------------------------------------
    # OVERDUE TASKS
    # --------------------------------------------------

    @staticmethod
    def get_overdue_tasks(
        db: Session,
        user_id: int
    ):

        return TaskRepository.get_overdue_tasks(
            db=db,
            today=date.today(),
            user_id=user_id
        )

    # --------------------------------------------------
    # DUE TODAY TASKS
    # --------------------------------------------------

    @staticmethod
    def get_due_today_tasks(
        db: Session,
        user_id: int
    ):

        return TaskRepository.get_due_today_tasks(
            db=db,
            today=date.today(),
            user_id=user_id
        )

    # --------------------------------------------------
    # UPCOMING TASKS
    # --------------------------------------------------

    @staticmethod
    def get_upcoming_tasks(
        db: Session,
        user_id: int
    ):

        return TaskRepository.get_upcoming_tasks(
            db=db,
            today=date.today(),
            user_id=user_id
        )

    # --------------------------------------------------
    # SMART ORDERED TASKS
    # --------------------------------------------------

    @staticmethod
    def get_smart_ordered_tasks(
        db: Session,
        user_id: int
    ):

        return TaskRepository.get_smart_ordered_tasks(
            db=db,
            user_id=user_id
        )

    # --------------------------------------------------
    # TASK TIME LOGGING
    # --------------------------------------------------

    @staticmethod
    def log_task_time(
        db: Session,
        task_id: int,
        time_data: TaskTimeLog,
        user_id: int
    ):

        task = TaskService.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        return TaskRepository.create_time_entry(
            db=db,
            task=task,
            time_data=time_data
        )

    # --------------------------------------------------
    # GET TASK TIME ENTRIES
    # --------------------------------------------------

    @staticmethod
    def get_task_time_entries(
        db: Session,
        task_id: int,
        user_id: int
    ):

        TaskService.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        return TaskRepository.get_task_time_entries(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

    # --------------------------------------------------
    # ANALYZE TASK TIME
    # --------------------------------------------------

    @staticmethod
    def analyze_task_time(
        db: Session,
        task_id: int,
        user_id: int
    ) -> TaskTimeAnalysis:

        task = TaskService.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        estimated = task.estimated_hours
        actual = task.actual_hours

        remaining = None
        overrun = None
        percentage = None
        is_over_estimate = False

        if estimated is not None:
            remaining = max(estimated - actual, 0)
            overrun = max(actual - estimated, 0)

            if estimated > 0:
                percentage = round(
                    (actual / estimated) * 100,
                    2
                )

            is_over_estimate = actual > estimated

        return TaskTimeAnalysis(
            task_id=task.id,
            title=task.title,
            estimated_hours=estimated,
            actual_hours=actual,
            remaining_hours=remaining,
            overrun_hours=overrun,
            time_usage_percentage=percentage,
            is_over_estimate=is_over_estimate
        )

    # --------------------------------------------------
    # DELETE TIME ENTRY
    # --------------------------------------------------

    @staticmethod
    def delete_time_entry(
        db: Session,
        task_id: int,
        entry_id: int,
        user_id: int
    ):

        TaskService.get_task(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        time_entry = (
            db.query(TaskTimeEntry)
            .filter(
                TaskTimeEntry.id == entry_id,
                TaskTimeEntry.task_id == task_id
            )
            .first()
        )

        if not time_entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Time entry not found"
            )

        deleted = TaskRepository.delete_time_entry(
            db=db,
            time_entry=time_entry,
            user_id=user_id
        )

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Time entry not found"
            )

    # --------------------------------------------------
    # TASK ANALYTICS
    # --------------------------------------------------

    @staticmethod
    def get_task_analytics(
        db: Session,
        user_id: int
    ) -> TaskAnalyticsResponse:

        analytics = TaskRepository.get_task_analytics(
            db=db,
            user_id=user_id
        )

        total_tasks = analytics["total_tasks"]
        completed_tasks = analytics["completed_tasks"]

        completion_rate = (
            (completed_tasks / total_tasks) * 100
            if total_tasks > 0
            else 0.0
        )

        return TaskAnalyticsResponse(
            **analytics,
            completion_rate=round(completion_rate, 2)
        )
