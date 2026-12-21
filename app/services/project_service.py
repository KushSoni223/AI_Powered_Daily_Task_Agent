
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:

    @staticmethod
    def create_project(
        db: Session,
        project_data: ProjectCreate,
        user_id: int
    ):
        return ProjectRepository.create(
            db=db,
            project_data=project_data,
            user_id=user_id
        )

    @staticmethod
    def get_project(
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

        return project

    @staticmethod
    def get_all_projects(
        db: Session,
        user_id: int
    ):
        return ProjectRepository.get_all(
            db=db,
            user_id=user_id
        )

    @staticmethod
    def get_user_projects(
        db: Session,
        user_id: int
    ):
        return ProjectRepository.get_by_user_id(
            db=db,
            user_id=user_id
        )

    @staticmethod
    def update_project(
        db: Session,
        project_id: int,
        update_data: ProjectUpdate,
        user_id: int
    ):
        project = ProjectService.get_project(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        changes = update_data.model_dump(exclude_unset=True)

        # Ownership must never be changed through project updates.
        changes.pop("user_id", None)

        for field in ("title", "status"):
            if field in changes and changes[field] is None:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"{field} cannot be null"
                )

        if not changes:
            return project

        return ProjectRepository.update(
            db=db,
            project_id=project_id,
            user_id=user_id,
            update_data=changes
        )

    @staticmethod
    def delete_project(
        db: Session,
        project_id: int,
        user_id: int
    ):
        project = ProjectService.get_project(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        ProjectRepository.delete(
            db=db,
            project_id=project.id,
            user_id=user_id
        )

        return {"message": "Project deleted successfully"}
