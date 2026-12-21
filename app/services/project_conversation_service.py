from sqlalchemy.orm import Session

from app.repositories.project_repository import ProjectRepository

from app.repositories.project_conversation_repository import (
    ProjectConversationRepository
)

from app.schemas.project_conversation import (
    ProjectConversationCreate,
    ProjectConversationHistoryResponse,
    ProjectConversationMessageResponse
)


class ProjectConversationService:

    @staticmethod
    def verify_project_ownership(
        db: Session,
        project_id: int,
        user_id: int
    ):

        project = ProjectRepository.get_by_id(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        if project is None:
            raise ValueError("Project not found.")

        return project

    @staticmethod
    def create_conversation(
        db: Session,
        request: ProjectConversationCreate,
        user_id: int
    ):

        ProjectConversationService.verify_project_ownership(
            db=db,
            project_id=request.project_id,
            user_id=user_id
        )

        conversation = ProjectConversationRepository.create_conversation(
            db=db,
            project_id=request.project_id,
            title=request.title
        )

        return conversation

    @staticmethod
    def get_project_conversations(
        db: Session,
        project_id: int,
        user_id: int
    ):

        ProjectConversationService.verify_project_ownership(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        return ProjectConversationRepository.get_project_conversations(
            db=db,
            project_id=project_id
        )

    @staticmethod
    def get_conversation_history(
        db: Session,
        project_id: int,
        conversation_id: int,
        user_id: int
    ):

        ProjectConversationService.verify_project_ownership(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        conversation = ProjectConversationRepository.get_conversation(
            db=db,
            conversation_id=conversation_id,
            project_id=project_id
        )

        if conversation is None:
            raise ValueError("Conversation not found.")

        messages = ProjectConversationRepository.get_messages(
            db=db,
            conversation_id=conversation_id
        )

        return ProjectConversationHistoryResponse(
            conversation_id=conversation.id,
            project_id=conversation.project_id,
            total_messages=len(messages),
            messages=[
                ProjectConversationMessageResponse.model_validate(message)
                for message in messages
            ]
        )

    @staticmethod
    def delete_conversation(
        db: Session,
        project_id: int,
        conversation_id: int,
        user_id: int
    ):

        ProjectConversationService.verify_project_ownership(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        conversation = ProjectConversationRepository.get_conversation(
            db=db,
            conversation_id=conversation_id,
            project_id=project_id
        )

        if conversation is None:
            raise ValueError("Conversation not found.")

        ProjectConversationRepository.delete_conversation(
            db=db,
            conversation=conversation
        )

        return {
            "message": "Conversation deleted successfully."
        }
