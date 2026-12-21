
import json
from datetime import timedelta

from app.repositories.task_repository import TaskRepository
from app.schemas.standup import (
    StandupRequest,
    StandupTask,
    StandupResponse,
)
from app.services.ai_service import AIService


class StandupService:

    @staticmethod
    def _get_value(value):
        """Handle both string and Enum values."""
        return getattr(value, "value", value)

    @staticmethod
    def _format_task(task) -> StandupTask:
        return StandupTask(
            task_id=task.id,
            title=task.title,
            priority=str(
                StandupService._get_value(task.priority)
            ),
            status=str(
                StandupService._get_value(task.status)
            ),
            due_date=task.due_date,
        )

    @staticmethod
    def generate_standup(
        db,
        request: StandupRequest,
        user_id: int = 1
    ) -> StandupResponse:

        tasks = TaskRepository.get_all(db=db, user_id=user_id)

        yesterday = request.standup_date - timedelta(days=1)

        completed_yesterday = []
        todays_focus = []
        blocked_tasks = []
        overdue_tasks = []

        for task in tasks:

            status = StandupService._get_value(task.status)

            # 1. Tasks completed yesterday
            if status == "completed":

                if (
                    task.completed_at
                    and task.completed_at.date() == yesterday
                ):
                    completed_yesterday.append(
                        StandupService._format_task(task)
                    )

                continue

            # 2. Blocked tasks
            if status == "blocked":
                blocked_tasks.append(
                    StandupService._format_task(task)
                )

            # 3. Overdue tasks
            if (
                task.due_date
                and task.due_date < request.standup_date
                and status not in ("completed", "blocked")
            ):
                overdue_tasks.append(
                    StandupService._format_task(task)
                )

            # 4. Today's focus
            if status in ("pending", "in_progress"):

                is_overdue = (
                    task.due_date is not None
                    and task.due_date < request.standup_date
                )

                if request.include_overdue or not is_overdue:
                    todays_focus.append(
                        StandupService._format_task(task)
                    )

        # Prepare structured task information for Gemini
        task_data = {
            "completed_yesterday": [
                task.model_dump(mode="json")
                for task in completed_yesterday
            ],
            "todays_focus": [
                task.model_dump(mode="json")
                for task in todays_focus
            ],
            "blocked_tasks": [
                task.model_dump(mode="json")
                for task in blocked_tasks
            ],
            "overdue_tasks": [
                task.model_dump(mode="json")
                for task in overdue_tasks
            ],
        }

        prompt = f"""
You are an experienced software project manager.

Generate a concise daily standup report using ONLY the
following task information.

Standup date: {request.standup_date}

Task information:
{json.dumps(task_data, indent=2, default=str)}

Return ONLY valid JSON in this exact structure:

{{
    "standup_summary": "A concise standup summary.",
    "recommendations": [
        "First actionable recommendation",
        "Second actionable recommendation"
    ]
}}

Rules:
1. Mention completed work from yesterday.
2. Highlight today's focus.
3. Mention blockers and overdue tasks.
4. Give practical recommendations.
5. Do not invent tasks, progress, or accomplishments.
6. If a section is empty, clearly mention that.
7. Keep the summary concise.
"""

        try:
            ai_response = AIService.generate_response(prompt)
        except ValueError:
            summary = (
                f"{len(completed_yesterday)} task(s) completed yesterday; "
                f"{len(todays_focus)} task(s) are in focus; "
                f"{len(blocked_tasks)} task(s) are blocked; "
                f"{len(overdue_tasks)} task(s) are overdue."
            )
            recommendations = []
            if blocked_tasks:
                recommendations.append("Resolve the current blockers before starting new work.")
            if overdue_tasks:
                recommendations.append("Prioritize overdue tasks and update deadlines when needed.")
            if todays_focus:
                recommendations.append("Start with the highest-priority focus task.")
            if not recommendations:
                recommendations.append("Review the task board and plan the next actionable work.")
            return StandupResponse(
                standup_date=request.standup_date,
                completed_yesterday=completed_yesterday,
                todays_focus=todays_focus,
                blocked_tasks=blocked_tasks,
                overdue_tasks=overdue_tasks,
                total_completed=len(completed_yesterday),
                total_focus_tasks=len(todays_focus),
                total_blocked=len(blocked_tasks),
                total_overdue=len(overdue_tasks),
                standup_summary=summary,
                recommendations=recommendations,
            )

        # Remove optional Markdown code fences
        cleaned_response = ai_response.strip()

        if cleaned_response.startswith("```"):
            cleaned_response = cleaned_response.split(
                "\n", 1
            )[1]

            cleaned_response = cleaned_response.rsplit(
                "```", 1
            )[0].strip()

        try:
            ai_result = json.loads(cleaned_response)

            summary = ai_result["standup_summary"]
            recommendations = ai_result["recommendations"]

            if (
                not isinstance(summary, str)
                or not isinstance(recommendations, list)
                or not all(
                    isinstance(item, str)
                    for item in recommendations
                )
            ):
                raise ValueError("Invalid AI response structure.")

        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            raise ValueError(
                "AI returned an invalid standup response."
            ) from exc

        return StandupResponse(
            standup_date=request.standup_date,
            completed_yesterday=completed_yesterday,
            todays_focus=todays_focus,
            blocked_tasks=blocked_tasks,
            overdue_tasks=overdue_tasks,
            total_completed=len(completed_yesterday),
            total_focus_tasks=len(todays_focus),
            total_blocked=len(blocked_tasks),
            total_overdue=len(overdue_tasks),
            standup_summary=summary,
            recommendations=recommendations,
        )
