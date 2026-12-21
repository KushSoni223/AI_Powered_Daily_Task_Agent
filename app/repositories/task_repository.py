
from datetime import date

from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.project import Project
from app.models.task_time_entry import TaskTimeEntry

from app.schemas.task import TaskCreate, TaskTimeLog


class TaskRepository:

    # --------------------------------------------------
    # CREATE TASK
    # --------------------------------------------------

    @staticmethod
    def create(
        db: Session,
        task_data: TaskCreate
    ) -> Task:

        task = Task(
            project_id=task_data.project_id,
            title=task_data.title,
            description=task_data.description,
            status=task_data.status,
            priority=task_data.priority,
            estimated_hours=task_data.estimated_hours,
            due_date=task_data.due_date
        )

        db.add(task)
        db.commit()
        db.refresh(task)

        return task

    # --------------------------------------------------
    # GET TASK BY ID - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_by_id(
        db: Session,
        task_id: int,
        user_id: int
    ) -> Task | None:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Task.id == task_id,
                Project.user_id == user_id
            )
            .first()
        )

    # --------------------------------------------------
    # GET ALL TASKS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_all(
        db: Session,
        user_id: int
    ) -> list[Task]:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(Project.user_id == user_id)
            .order_by(Task.id.asc())
            .all()
        )

    # --------------------------------------------------
    # GET PROJECT TASKS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_by_project_id(
        db: Session,
        project_id: int,
        user_id: int
    ) -> list[Task]:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Task.project_id == project_id,
                Project.user_id == user_id
            )
            .order_by(Task.id.asc())
            .all()
        )

    # --------------------------------------------------
    # UPDATE TASK
    # --------------------------------------------------

    @staticmethod
    def update(
        db: Session,
        task: Task,
        update_data: dict
    ) -> Task:

        for field, value in update_data.items():
            setattr(task, field, value)

        db.commit()
        db.refresh(task)

        return task

    # --------------------------------------------------
    # DELETE TASK
    # --------------------------------------------------

    @staticmethod
    def delete(
        db: Session,
        task: Task
    ) -> None:

        db.delete(task)
        db.commit()

    # --------------------------------------------------
    # OVERDUE TASKS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_overdue_tasks(
        db: Session,
        today: date,
        user_id: int
    ) -> list[Task]:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Project.user_id == user_id,
                Task.due_date < today,
                Task.status != "completed"
            )
            .order_by(Task.due_date.asc())
            .all()
        )

    # --------------------------------------------------
    # TASKS DUE TODAY - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_due_today_tasks(
        db: Session,
        today: date,
        user_id: int
    ) -> list[Task]:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Project.user_id == user_id,
                Task.due_date == today,
                Task.status != "completed"
            )
            .order_by(Task.priority.asc())
            .all()
        )

    # --------------------------------------------------
    # UPCOMING TASKS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_upcoming_tasks(
        db: Session,
        today: date,
        user_id: int
    ) -> list[Task]:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Project.user_id == user_id,
                Task.due_date > today,
                Task.status != "completed"
            )
            .order_by(Task.due_date.asc())
            .all()
        )

    # --------------------------------------------------
    # SMART ORDERED TASKS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_smart_ordered_tasks(
        db: Session,
        user_id: int
    ) -> list[Task]:

        priority_order = case(
            (Task.priority == "urgent", 1),
            (Task.priority == "high", 2),
            (Task.priority == "medium", 3),
            (Task.priority == "low", 4),
            else_=5
        )

        status_order = case(
            (Task.status == "completed", 1),
            else_=0
        )

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(Project.user_id == user_id)
            .order_by(
                status_order.asc(),
                priority_order.asc(),
                Task.due_date.asc().nullslast()
            )
            .all()
        )

    # --------------------------------------------------
    # LEGACY TIME UPDATE
    # --------------------------------------------------

    @staticmethod
    def log_time(
        db: Session,
        task: Task,
        hours: float
    ) -> Task:

        task.actual_hours += hours

        db.commit()
        db.refresh(task)

        return task

    # --------------------------------------------------
    # CREATE TIME ENTRY
    # --------------------------------------------------

    @staticmethod
    def create_time_entry(
        db: Session,
        task: Task,
        time_data: TaskTimeLog
    ) -> TaskTimeEntry:

        time_entry = TaskTimeEntry(
            task_id=task.id,
            hours=time_data.hours,
            description=time_data.description,
            work_date=time_data.work_date or date.today()
        )

        task.actual_hours += time_data.hours

        try:
            db.add(time_entry)
            db.commit()
            db.refresh(time_entry)

            return time_entry

        except Exception:
            db.rollback()
            raise

    # --------------------------------------------------
    # GET TIME ENTRIES
    # --------------------------------------------------

    @staticmethod
    def get_task_time_entries(
        db: Session,
        task_id: int,
        user_id: int
    ) -> list[TaskTimeEntry]:

        return (
            db.query(TaskTimeEntry)
            .join(Task, TaskTimeEntry.task_id == Task.id)
            .join(Project, Task.project_id == Project.id)
            .filter(
                TaskTimeEntry.task_id == task_id,
                Project.user_id == user_id
            )
            .order_by(
                TaskTimeEntry.work_date.desc(),
                TaskTimeEntry.created_at.desc()
            )
            .all()
        )

    # --------------------------------------------------
    # DELETE TIME ENTRY
    # --------------------------------------------------

    @staticmethod
    def delete_time_entry(
        db: Session,
        time_entry: TaskTimeEntry,
        user_id: int
    ) -> bool:

        task = (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Task.id == time_entry.task_id,
                Project.user_id == user_id
            )
            .first()
        )

        if task is None:
            return False

        task.actual_hours = max(
            0,
            task.actual_hours - time_entry.hours
        )

        try:
            db.delete(time_entry)
            db.commit()
            return True

        except Exception:
            db.rollback()
            raise

    # --------------------------------------------------
    # TASK ANALYTICS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_task_analytics(
        db: Session,
        user_id: int
    ) -> dict:

        today = date.today()

        result = (
            db.query(
                func.count(Task.id).label("total_tasks"),

                func.sum(
                    case(
                        (Task.status == "completed", 1),
                        else_=0
                    )
                ).label("completed_tasks"),

                func.sum(
                    case(
                        (Task.status == "pending", 1),
                        else_=0
                    )
                ).label("pending_tasks"),

                func.sum(
                    case(
                        (Task.status == "in_progress", 1),
                        else_=0
                    )
                ).label("in_progress_tasks"),

                func.sum(
                    case(
                        (Task.status == "blocked", 1),
                        else_=0
                    )
                ).label("blocked_tasks"),

                func.sum(
                    case(
                        (
                            (Task.due_date < today)
                            & (Task.status != "completed"),
                            1
                        ),
                        else_=0
                    )
                ).label("overdue_tasks"),

                func.coalesce(
                    func.sum(Task.estimated_hours), 0.0
                ).label("total_estimated_hours"),

                func.coalesce(
                    func.sum(Task.actual_hours), 0.0
                ).label("total_actual_hours")
            )
            .join(Project, Task.project_id == Project.id)
            .filter(Project.user_id == user_id)
            .one()
        )

        return {
            "total_tasks": result.total_tasks or 0,
            "completed_tasks": result.completed_tasks or 0,
            "pending_tasks": result.pending_tasks or 0,
            "in_progress_tasks": result.in_progress_tasks or 0,
            "blocked_tasks": result.blocked_tasks or 0,
            "overdue_tasks": result.overdue_tasks or 0,
            "total_estimated_hours": float(
                result.total_estimated_hours or 0
            ),
            "total_actual_hours": float(
                result.total_actual_hours or 0
            )
        }

    # --------------------------------------------------
    # CREATE SUBTASKS
    # --------------------------------------------------

    @staticmethod
    def create_subtasks(
        db: Session,
        parent_task: Task,
        subtasks: list
    ) -> list[Task]:

        created_subtasks = []

        try:
            for subtask_data in subtasks:

                subtask = Task(
                    project_id=parent_task.project_id,
                    parent_task_id=parent_task.id,
                    title=subtask_data.title,
                    description=subtask_data.description,
                    status="pending",
                    priority=subtask_data.priority,
                    estimated_hours=subtask_data.estimated_hours,
                    actual_hours=0.0
                )

                db.add(subtask)
                created_subtasks.append(subtask)

            db.commit()

            for subtask in created_subtasks:
                db.refresh(subtask)

            return created_subtasks

        except Exception:
            db.rollback()
            raise

    # --------------------------------------------------
    # GET SUBTASKS - OWNER ONLY
    # --------------------------------------------------

    @staticmethod
    def get_subtasks(
        db: Session,
        parent_task_id: int,
        user_id: int
    ) -> list[Task]:

        return (
            db.query(Task)
            .join(Project, Task.project_id == Project.id)
            .filter(
                Task.parent_task_id == parent_task_id,
                Project.user_id == user_id
            )
            .order_by(Task.id.asc())
            .all()
        )
