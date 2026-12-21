
import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository
from app.schemas.ai_planning import (
    DailyPlanRequest,
    DailyPlanResponse,
)
from app.services.ai_service import AIService


class AIPlanningService:

    @staticmethod
    def generate_daily_plan(
        db: Session,
        request: DailyPlanRequest,
        user_id: int = 1
    ) -> DailyPlanResponse:

        # 1. Fetch tasks from PostgreSQL
        all_tasks = TaskRepository.get_all(db=db, user_id=user_id)

        # 2. Exclude completed tasks
        incomplete_tasks = [
            task for task in all_tasks
            if task.status != "completed"
        ]

        if not incomplete_tasks:
            return DailyPlanResponse(
                planning_date=request.planning_date,
                available_hours=request.available_hours,
                planned_hours=0,
                summary="There are no incomplete tasks to schedule.",
                tasks=[]
            )

        # 3. Prepare task information
        task_data = []

        for task in incomplete_tasks:

            task_data.append({
                "task_id": task.id,
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "status": task.status,
                "estimated_hours": task.estimated_hours,
                "actual_hours": task.actual_hours,
                "due_date": (
                    task.due_date.isoformat()
                    if task.due_date
                    else None
                )
            })

        # 4. Calculate available working time
        available_minutes = int(
            request.available_hours * 60
        )

        # 5. Create the AI prompt
        prompt = f"""
You are an expert AI daily work planning assistant.

Create a realistic work schedule using the provided tasks.

Planning date: {request.planning_date.isoformat()}
Available working hours: {request.available_hours}
Work start time: {request.work_start_time.isoformat()}

Available working minutes: {available_minutes}

Tasks:

{json.dumps(task_data, indent=2)}

Planning rules:

1. Only schedule tasks provided in the input.
2. Never schedule completed tasks.
3. Prioritize urgent and high priority tasks.
4. Consider overdue tasks and approaching deadlines.
5. Consider task status and estimated workload.
6. Remaining estimated work is estimated_hours minus actual_hours.
7. If estimated_hours is missing, use a reasonable allocation
   based on the task information.
8. Never allocate more than the remaining estimated work
   when an estimate is available.
9. Do not exceed the available working hours.
10. A task can appear only once.
11. Schedule tasks sequentially without overlapping.
12. Start the first task at the requested work start time.
13. Each task's duration must match allocated_hours.
14. All scheduled tasks must finish on the planning date.
15. If all tasks cannot fit, schedule the most important
    tasks first and leave the remaining tasks unscheduled.
16. Do not invent task IDs or task titles.
17. Include a short reason for each scheduled task.

Return ONLY valid JSON.

Use this exact structure:

{{
    "planning_date": "{request.planning_date.isoformat()}",
    "available_hours": {request.available_hours},
    "planned_hours": 4.0,
    "summary": "Explanation of the daily schedule.",
    "tasks": [
        {{
            "task_id": 1,
            "title": "Complete API development",
            "start_time": "09:00:00",
            "end_time": "11:00:00",
            "allocated_hours": 2.0,
            "reason": "High priority task with an approaching deadline."
        }}
    ]
}}

Do not include Markdown code fences.
"""

        # 6. Generate the AI response
        try:
            ai_response = AIService.generate_response(prompt)
        except ValueError:
            priority_rank = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
            ordered = sorted(
                incomplete_tasks,
                key=lambda task: (
                    priority_rank.get(str(getattr(task.priority, "value", task.priority)).lower(), 3),
                    task.due_date or datetime.max.date(),
                ),
            )
            planned_tasks = []
            current = datetime.combine(request.planning_date, request.work_start_time)
            remaining_minutes = int(request.available_hours * 60)
            for task in ordered:
                if remaining_minutes <= 0:
                    break
                remaining = max(0, (task.estimated_hours or 2) - task.actual_hours)
                allocated = min(remaining or 2, remaining_minutes / 60)
                allocated_minutes = int(allocated * 60)
                end = current + timedelta(minutes=allocated_minutes)
                planned_tasks.append({
                    "task_id": task.id,
                    "title": task.title,
                    "start_time": current.time(),
                    "end_time": end.time(),
                    "allocated_hours": round(allocated, 2),
                    "reason": "Scheduled by priority and deadline using the local planning fallback.",
                })
                remaining_minutes -= allocated_minutes
                current = end
            planned_hours = sum(item["allocated_hours"] for item in planned_tasks)
            return DailyPlanResponse(
                planning_date=request.planning_date,
                available_hours=request.available_hours,
                planned_hours=round(planned_hours, 2),
                summary=f"Local planning fallback scheduled {len(planned_tasks)} task(s).",
                tasks=planned_tasks,
            )

        # 7. Parse the JSON response
        try:
            cleaned_response = ai_response.strip()

            if cleaned_response.startswith("```"):
                lines = cleaned_response.splitlines()

                if lines[-1].strip() == "```":
                    lines = lines[:-1]

                cleaned_response = "\n".join(
                    lines[1:]
                ).strip()

            result = json.loads(cleaned_response)

        except (json.JSONDecodeError, AttributeError) as exc:
            raise ValueError(
                "Gemini returned an invalid daily plan JSON."
            ) from exc

        # 8. Validate response using Pydantic
        validated_plan = DailyPlanResponse.model_validate(
            result
        )

        # 9. Validate planning date and available hours
        if validated_plan.planning_date != request.planning_date:
            raise ValueError(
                "AI returned an incorrect planning date."
            )

        if abs(
            validated_plan.available_hours -
            request.available_hours
        ) > 0.01:
            raise ValueError(
                "AI returned incorrect available hours."
            )

        # 10. Validate task IDs and titles
        task_lookup = {
            task.id: task
            for task in incomplete_tasks
        }

        returned_ids = [
            planned_task.task_id
            for planned_task in validated_plan.tasks
        ]

        if len(returned_ids) != len(set(returned_ids)):
            raise ValueError(
                "AI returned duplicate task IDs."
            )

        if not set(returned_ids).issubset(task_lookup):
            raise ValueError(
                "AI included an unknown or completed task."
            )

        # 11. Validate schedule timing
        previous_end = datetime.combine(
            request.planning_date,
            request.work_start_time
        )

        calculated_minutes = 0

        for planned_task in validated_plan.tasks:

            task = task_lookup[planned_task.task_id]

            if planned_task.title != task.title:
                raise ValueError(
                    "AI returned an incorrect task title."
                )

            start = datetime.combine(
                request.planning_date,
                planned_task.start_time
            )

            end = datetime.combine(
                request.planning_date,
                planned_task.end_time
            )

            if start < previous_end:
                raise ValueError(
                    "AI returned overlapping or unordered tasks."
                )

            if end <= start:
                raise ValueError(
                    "AI returned an invalid task duration."
                )

            duration_minutes = (
                end - start
            ).total_seconds() / 60

            allocated_minutes = (
                planned_task.allocated_hours * 60
            )

            if abs(
                duration_minutes - allocated_minutes
            ) > 1:
                raise ValueError(
                    "Task duration does not match allocated hours."
                )

            if task.estimated_hours is not None:

                remaining_hours = max(
                    0,
                    task.estimated_hours - task.actual_hours
                )

                if (
                    planned_task.allocated_hours
                    > remaining_hours + 0.01
                ):
                    raise ValueError(
                        "AI allocated more time than the "
                        "task's remaining estimated work."
                    )

            calculated_minutes += duration_minutes
            previous_end = end

        # 12. Validate total planned hours
        calculated_hours = calculated_minutes / 60

        if calculated_hours > request.available_hours + 0.01:
            raise ValueError(
                "AI exceeded the available working hours."
            )

        if abs(
            calculated_hours -
            validated_plan.planned_hours
        ) > 0.01:
            raise ValueError(
                "AI returned an incorrect planned hours total."
            )

        return validated_plan
