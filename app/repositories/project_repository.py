
from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project import ProjectCreate


class ProjectRepository:

    @staticmethod
    def create(
        db: Session,
        project_data: ProjectCreate,
        user_id: int
    ) -> Project:

        project = Project(
            user_id=user_id,
            title=project_data.title,
            description=project_data.description,
            status=project_data.status,
            start_date=project_data.start_date,
            due_date=project_data.due_date
        )

        db.add(project)
        db.commit()
        db.refresh(project)

        return project

    @staticmethod
    def get_by_id(
        db: Session,
        project_id: int,
        user_id: int
    ) -> Project | None:

        return (
            db.query(Project)
            .filter(
                Project.id == project_id,
                Project.user_id == user_id
            )
            .first()
        )

    @staticmethod
    def get_all(
        db: Session,
        user_id: int
    ) -> list[Project]:

        return (
            db.query(Project)
            .filter(Project.user_id == user_id)
            .order_by(Project.id.asc())
            .all()
        )

    @staticmethod
    def get_by_user_id(
        db: Session,
        user_id: int
    ) -> list[Project]:

        return ProjectRepository.get_all(
            db=db,
            user_id=user_id
        )

    @staticmethod
    def update(
        db: Session,
        project_id: int,
        user_id: int,
        update_data: dict
    ) -> Project | None:

        project = ProjectRepository.get_by_id(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        if project is None:
            return None

        for field, value in update_data.items():
            setattr(project, field, value)

        db.commit()
        db.refresh(project)

        return project

    @staticmethod
    def delete(
        db: Session,
        project_id: int,
        user_id: int
    ) -> bool:

        project = ProjectRepository.get_by_id(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        if project is None:
            return False

        db.delete(project)
        db.commit()

        return True
