
import json

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository
from app.schemas.ai_task import AITaskBreakdownResponse
from app.services.ai_service import AIService


class AIBreakdownService:

    @staticmethod
    def breakdown_task(
        db: Session,
        task_id: int,
        user_id: int
    ) -> AITaskBreakdownResponse:

        # 1. Find a task belonging to the authenticated user
        task = TaskRepository.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if not task:
            raise ValueError(
                f"Task with ID {task_id} was not found."
            )

        # 2. Prevent breakdown of completed tasks
        if task.status == "completed":
            raise ValueError(
                "Completed tasks cannot be broken down."
            )

        # 3. Prepare task information
        task_data = {
            "task_id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "status": task.status,
            "estimated_hours": task.estimated_hours,
            "due_date": (
                task.due_date.isoformat()
                if task.due_date
                else None
            )
        }

        # 4. Create the AI prompt
        prompt = f"""
You are an expert software project planning assistant.

Your job is to break a large task into smaller,
clear and actionable subtasks.

Analyze the following task:

{json.dumps(task_data, indent=2)}

Instructions:

1. Generate between 3 and 8 actionable subtasks.
2. Arrange them in a logical execution sequence.
3. Each subtask must have a clear title.
4. Provide a practical description for each subtask.
5. Assign a priority: urgent, high, medium or low.
6. Estimate the working hours for each subtask.
7. Do not create unrelated subtasks.
8. Do not invent project requirements.
9. Estimates must be positive numbers.
10. The total estimated hours must equal the sum
    of all subtask estimates.

Return ONLY valid JSON in this exact structure:

{{
    "parent_task_id": {task.id},
    "parent_task_title": "{task.title}",
    "summary": "Brief explanation of the breakdown.",
    "total_estimated_hours": 8.0,
    "subtasks": [
        {{
            "title": "Create database model",
            "description": "Define the required database fields and relationships.",
            "priority": "high",
            "estimated_hours": 2.0
        }}
    ]
}}

Do not include Markdown code fences.
"""

        # 5. Generate the AI response
        ai_response = AIService.generate_response(prompt)

        # 6. Parse JSON
        try:
            cleaned_response = ai_response.strip()

            if cleaned_response.startswith("```"):
                lines = cleaned_response.splitlines()

                if lines[-1].strip() == "```":
                    lines = lines[:-1]

                cleaned_response = "\n".join(lines[1:]).strip()

            result = json.loads(cleaned_response)

        except (json.JSONDecodeError, AttributeError) as exc:
            raise ValueError(
                "Gemini returned an invalid JSON response."
            ) from exc

        # 7. Validate using Pydantic
        validated_result = (
            AITaskBreakdownResponse.model_validate(result)
        )

        # 8. Validate parent task identity
        if validated_result.parent_task_id != task.id:
            raise ValueError(
                "AI returned an incorrect parent task ID."
            )

        if validated_result.parent_task_title != task.title:
            raise ValueError(
                "AI returned an incorrect parent task title."
            )

        # 9. Validate subtask count
        if not 3 <= len(validated_result.subtasks) <= 8:
            raise ValueError(
                "AI must generate between 3 and 8 subtasks."
            )

        # 10. Validate estimated hours
        calculated_hours = sum(
            subtask.estimated_hours
            for subtask in validated_result.subtasks
        )

        if abs(
            calculated_hours -
            validated_result.total_estimated_hours
        ) > 0.01:
            raise ValueError(
                "AI returned an incorrect total estimated time."
            )

        return validated_result

    @staticmethod
    def save_approved_subtasks(
        db: Session,
        task_id: int,
        subtasks: list,
        user_id: int
    ):

        # Find the parent task belonging to this user
        parent_task = TaskRepository.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if not parent_task:
            raise ValueError(
                f"Task with ID {task_id} was not found."
            )

        if parent_task.status == "completed":
            raise ValueError(
                "Cannot add subtasks to a completed task."
            )

        # Save the approved subtasks
        created_subtasks = TaskRepository.create_subtasks(
            db,
            parent_task,
            subtasks
        )

        return {
            "parent_task_id": parent_task.id,
            "parent_task_title": parent_task.title,
            "total_subtasks": len(created_subtasks),
            "subtasks": created_subtasks
        }

    @staticmethod
    def get_subtasks(
        db: Session,
        task_id: int,
        user_id: int
    ):

        # Verify ownership of the parent task
        parent_task = TaskRepository.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if not parent_task:
            raise ValueError(
                f"Task with ID {task_id} was not found."
            )

        return TaskRepository.get_subtasks(
            db=db,
            parent_task_id=task_id,
            user_id=user_id
        )
