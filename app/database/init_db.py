
from app.database.database import engine, Base

from app.models.user import User
from app.models.project import Project
from app.models.task import Task
from app.models.task_time_entry import TaskTimeEntry
from app.models.project_conversation import ProjectConversation
from app.models.project_conversation_message import ProjectConversationMessage


def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created successfully!")
