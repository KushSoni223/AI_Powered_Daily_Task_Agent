
from sqlalchemy.orm import Session

from app.models.project_conversation import ProjectConversation
from app.models.project_conversation_message import ProjectConversationMessage


class ProjectConversationRepository:

    @staticmethod
    def create_conversation(
        db: Session,
        project_id: int,
        title: str = "New Conversation"
    ):
        conversation = ProjectConversation(
            project_id=project_id,
            title=title
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return conversation

    @staticmethod
    def get_conversation(
        db: Session,
        conversation_id: int,
        project_id: int
    ):
        return (
            db.query(ProjectConversation)
            .filter(
                ProjectConversation.id == conversation_id,
                ProjectConversation.project_id == project_id
            )
            .first()
        )

    @staticmethod
    def get_project_conversations(
        db: Session,
        project_id: int
    ):
        return (
            db.query(ProjectConversation)
            .filter(ProjectConversation.project_id == project_id)
            .order_by(ProjectConversation.created_at.desc())
            .all()
        )

    @staticmethod
    def add_message(
        db: Session,
        conversation_id: int,
        role: str,
        content: str
    ):
        message = ProjectConversationMessage(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        db.add(message)
        db.commit()
        db.refresh(message)

        return message

    @staticmethod
    def get_messages(
        db: Session,
        conversation_id: int
    ):
        return (
            db.query(ProjectConversationMessage)
            .filter(
                ProjectConversationMessage.conversation_id == conversation_id
            )
            .order_by(ProjectConversationMessage.created_at.asc(),
                      ProjectConversationMessage.id.asc())
            .all()
        )

    @staticmethod
    def delete_conversation(
        db: Session,
        conversation: ProjectConversation
    ):
        db.delete(conversation)
        db.commit()

    @staticmethod
    def update_title(
        db: Session,
        conversation: ProjectConversation,
        title: str
    ):
        conversation.title = title

        db.commit()
        db.refresh(conversation)

        return conversation

    @staticmethod
    def add_message(
        db: Session,
        conversation_id: int,
        role: str,
        content: str
    ):
        message = ProjectConversationMessage(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        db.add(message)
        db.commit()
        db.refresh(message)

        return message
