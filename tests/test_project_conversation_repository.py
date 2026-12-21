
from app.database.database import SessionLocal
from app.models.project import Project
from app.repositories.project_conversation_repository import (
    ProjectConversationRepository
)


def test_project_conversation_repository():

    db = SessionLocal()

    try:
        # Find an existing project
        project = db.query(Project).first()

        if project is None:
            print("No project found. Create a project first.")
            return

        # Create conversation
        conversation = (
            ProjectConversationRepository.create_conversation(
                db=db,
                project_id=project.id,
                title="FastAPI Project Discussion"
            )
        )

        print("\nCONVERSATION CREATED")
        print("ID:", conversation.id)
        print("Project ID:", conversation.project_id)
        print("Title:", conversation.title)

        # Add user message
        ProjectConversationRepository.add_message(
            db=db,
            conversation_id=conversation.id,
            role="user",
            content="Which backend technology is used?"
        )

        # Add assistant message
        ProjectConversationRepository.add_message(
            db=db,
            conversation_id=conversation.id,
            role="assistant",
            content="The project uses FastAPI."
        )

        # Retrieve conversation messages
        messages = ProjectConversationRepository.get_messages(
            db=db,
            conversation_id=conversation.id
        )

        print("\nCONVERSATION HISTORY")

        for message in messages:
            print(f"{message.role}: {message.content}")

    finally:
        db.close()


if __name__ == "__main__":
    test_project_conversation_repository()
