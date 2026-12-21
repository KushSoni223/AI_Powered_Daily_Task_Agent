
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import get_settings


settings = get_settings()

if not settings.DATABASE_URL:
    raise ValueError(
        "DATABASE_URL environment variable is missing."
    )


if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=True,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Importing the models here ensures database-backed service tests and
# standalone API processes share the same initialized schema.
from app.models.user import User  # noqa: E402,F401
from app.models.project import Project  # noqa: E402,F401
from app.models.task import Task  # noqa: E402,F401
from app.models.task_time_entry import TaskTimeEntry  # noqa: E402,F401
from app.models.project_conversation import ProjectConversation  # noqa: E402,F401
from app.models.project_conversation_message import ProjectConversationMessage  # noqa: E402,F401

Base.metadata.create_all(bind=engine)
