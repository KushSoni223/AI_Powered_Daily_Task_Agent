
from datetime import date

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository


class TaskAgentTools:

    @staticmethod
    def get_tasks(
        db: Session,
        user_id: int,
        status: str | None = None,
        limit: int = 20
    ) -> list[dict]:

        allowed_statuses = {
            "pending",
            "in_progress",
            "completed",
            "blocked"
        }

        if status is not None and status not in allowed_statuses:
            raise ValueError("Invalid task status.")

        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50.")

        tasks = TaskRepository.get_all(
            db=db,
            user_id=user_id
        )

        if status:
            tasks = [
                task for task in tasks
                if task.status == status
            ]

        tasks = tasks[:limit]

        return [
            {
                "task_id": task.id,
                "title": task.title,
                "status": task.status,
                "priority": task.priority,
                "due_date": (
                    task.due_date.isoformat()
                    if task.due_date else None
                ),
                "estimated_hours": task.estimated_hours,
                "actual_hours": task.actual_hours
            }
            for task in tasks
        ]

    @staticmethod
    def get_overdue_tasks(
        db: Session,
        user_id: int
    ) -> list[dict]:

        today = date.today()

        tasks = TaskRepository.get_all(
            db=db,
            user_id=user_id
        )

        overdue_tasks = [
            task for task in tasks
            if (
                task.due_date is not None
                and task.due_date < today
                and task.status not in ("completed", "blocked")
            )
        ]

        return [
            {
                "task_id": task.id,
                "title": task.title,
                "status": task.status,
                "priority": task.priority,
                "due_date": task.due_date.isoformat(),
                "days_overdue": (today - task.due_date).days
            }
            for task in overdue_tasks
        ]

    @staticmethod
    def get_task_details(
        db: Session,
        task_id: int,
        user_id: int
    ) -> dict:

        task = TaskRepository.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if task is None:
            raise ValueError(
                f"Task with ID {task_id} was not found."
            )

        return {
            "task_id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": (
                task.due_date.isoformat()
                if task.due_date else None
            ),
            "estimated_hours": task.estimated_hours,
            "actual_hours": task.actual_hours,
            "completed_at": (
                task.completed_at.isoformat()
                if task.completed_at else None
            )
        }
