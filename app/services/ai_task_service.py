
import json
from datetime import date

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository
from app.schemas.ai_task import AITaskPrioritizationResponse
from app.services.ai_service import AIService


class AITaskService:

    @staticmethod
    def prioritize_tasks(
        db: Session,
        user_id: int = 1
    ) -> AITaskPrioritizationResponse:

        # 1. Fetch all tasks
        tasks = TaskRepository.get_all(db=db, user_id=user_id)

        # 2. Exclude completed tasks
        eligible_tasks = [
            task for task in tasks
            if task.status != "completed"
        ]

        if not eligible_tasks:
            return AITaskPrioritizationResponse(
                total_tasks=0,
                summary="There are no incomplete tasks to prioritize.",
                recommendations=[]
            )

        # 3. Prepare task information
        task_data = []

        for task in eligible_tasks:

            task_data.append({
                "task_id": task.id,
                "title": task.title,
                "description": task.description,
                "current_priority": task.priority,
                "status": task.status,
                "estimated_hours": task.estimated_hours,
                "actual_hours": task.actual_hours,
                "due_date": (
                    task.due_date.isoformat()
                    if task.due_date
                    else None
                )
            })

        # 4. Create the AI prompt
        prompt = f"""
You are an expert AI task prioritization assistant.

Today's date is {date.today().isoformat()}.

Analyze the following tasks and recommend the best
order in which the user should work on them.

Consider:
1. Deadlines and overdue tasks.
2. Current priority.
3. Task status.
4. Estimated workload.
5. Actual hours already spent.
6. Task importance based on its description.

Rules:
- Recommend every supplied task exactly once.
- Do not create or invent task IDs.
- Do not change task titles.
- Assign urgency_score between 0 and 100.
- suggested_order must start at 1 and increase sequentially.
- Use only urgent, high, medium, or low as recommended_priority.
- Explain each recommendation briefly.
- Return ONLY valid JSON.
- Do not include Markdown code fences.

Use this exact JSON structure:

{{
    "total_tasks": {len(eligible_tasks)},
    "summary": "Brief overall analysis.",
    "recommendations": [
        {{
            "task_id": 1,
            "title": "Example task",
            "recommended_priority": "high",
            "urgency_score": 90,
            "suggested_order": 1,
            "reasoning": "Reason for the recommendation."
        }}
    ]
}}

Tasks:

{json.dumps(task_data, indent=2)}
"""

        # 5. Generate AI response
        try:
            ai_response = AIService.generate_response(prompt)
        except ValueError:
            priority_rank = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
            ordered = sorted(
                eligible_tasks,
                key=lambda task: (
                    priority_rank.get(str(getattr(task.priority, "value", task.priority)).lower(), 3),
                    task.due_date or date.max,
                ),
            )
            recommendations = []
            for index, task in enumerate(ordered, start=1):
                current_priority = str(getattr(task.priority, "value", task.priority)).lower()
                recommendations.append({
                    "task_id": task.id,
                    "title": task.title,
                    "recommended_priority": current_priority if current_priority in priority_rank else "medium",
                    "urgency_score": max(10, 100 - ((index - 1) * 15)),
                    "suggested_order": index,
                    "reasoning": "Prioritized by current priority and approaching due date.",
                })
            return AITaskPrioritizationResponse(
                total_tasks=len(eligible_tasks),
                summary="Local prioritization fallback ordered tasks by priority and due date.",
                recommendations=recommendations,
            )

        # 6. Parse the JSON response
        try:
            cleaned_response = ai_response.strip()

            # Handle optional Markdown code fences
            if cleaned_response.startswith("```"):
                lines = cleaned_response.splitlines()

                if lines[-1].strip() == "```":
                    lines = lines[:-1]

                lines = lines[1:]
                cleaned_response = "\n".join(lines).strip()

            result = json.loads(cleaned_response)

        except (json.JSONDecodeError, AttributeError) as exc:
            raise ValueError(
                "Gemini returned an invalid JSON response."
            ) from exc

        # 7. Validate response structure using Pydantic
        validated_result = (
            AITaskPrioritizationResponse.model_validate(result)
        )

        recommendations = validated_result.recommendations

        # 8. Validate total task count
        if validated_result.total_tasks != len(eligible_tasks):
            raise ValueError(
                "AI returned an incorrect total task count."
            )

        # 9. Validate task IDs
        expected_ids = {
            task.id for task in eligible_tasks
        }

        returned_ids = [
            recommendation.task_id
            for recommendation in recommendations
        ]

        if len(returned_ids) != len(set(returned_ids)):
            raise ValueError(
                "AI returned duplicate task IDs."
            )

        if set(returned_ids) != expected_ids:
            raise ValueError(
                "AI recommendations contain missing or invalid task IDs."
            )

        # 10. Validate suggested order and restore original titles
        task_lookup = {
            task.id: task for task in eligible_tasks
        }

        recommendations.sort(
            key=lambda item: item.suggested_order
        )

        for index, recommendation in enumerate(
            recommendations,
            start=1
        ):

            if recommendation.suggested_order != index:
                raise ValueError(
                    "AI returned an invalid task order."
                )

            # Always use the original database title
            recommendation.title = (
                task_lookup[recommendation.task_id].title
            )

        return validated_result
