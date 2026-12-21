
from pydantic import ValidationError

from app.schemas import (
    UserCreate,
    ProjectCreate,
    TaskCreate
)


def test_user_schema():

    user = UserCreate(
        full_name="John Developer",
        email="john@example.com"
    )

    print("\nUser schema:")
    print(user.model_dump())


def test_project_schema():

    project = ProjectCreate(
        user_id=1,
        title="AI Task Agent",
        description="AI-powered developer task management"
    )

    print("\nProject schema:")
    print(project.model_dump())


def test_task_schema():

    task = TaskCreate(
        project_id=1,
        title="Implement authentication",
        description="Implement JWT authentication",
        priority="high",
        estimated_hours=5
    )

    print("\nTask schema:")
    print(task.model_dump())


def test_invalid_task():

    try:
        TaskCreate(
            project_id=1,
            title="API",
            priority="super_high"
        )

    except ValidationError as error:
        print("\nExpected validation error:")
        print(error)


if __name__ == "__main__":

    test_user_schema()
    test_project_schema()
    test_task_schema()
    test_invalid_task()

    print("\nAll schema tests executed!")
