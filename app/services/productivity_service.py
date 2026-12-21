
import json

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository
from app.schemas.productivity import (
    ProductivityInsightsRequest,
    ProductivityInsightsResponse,
)
from app.services.ai_service import AIService


class ProductivityService:

    @staticmethod
    def generate_insights(
        db: Session,
        request: ProductivityInsightsRequest,
        user_id: int = 1
    ) -> ProductivityInsightsResponse:

        # 1. Fetch all tasks
        all_tasks = TaskRepository.get_all(db=db, user_id=user_id)

        # 2. Select tasks created within the requested period
        period_tasks = [
            task for task in all_tasks
            if (
                task.created_at is not None
                and request.start_date
                <= task.created_at.date()
                <= request.end_date
            )
        ]

        # 3. Calculate task statistics
        total_tasks = len(period_tasks)

        completed_tasks = [
            task for task in period_tasks
            if task.status == "completed"
        ]

        pending_tasks = [
            task for task in period_tasks
            if task.status != "completed"
        ]

        completed_count = len(completed_tasks)
        pending_count = len(pending_tasks)

        if total_tasks > 0:
            completion_rate = (
                completed_count / total_tasks
            ) * 100
        else:
            completion_rate = 0.0

        # 4. Calculate hours from actual time entries
        total_hours_logged = 0.0

        for task in all_tasks:

            time_entries = (
                TaskRepository.get_task_time_entries(
                    db=db,
                    task_id=task.id,
                    user_id=user_id
                )
            )

            for entry in time_entries:

                if (
                    request.start_date
                    <= entry.work_date
                    <= request.end_date
                ):
                    total_hours_logged += entry.hours

        # 5. Calculate average hours per completed task
        average_hours = (
            total_hours_logged / completed_count
            if completed_count > 0
            else 0.0
        )

        # 6. Prepare data for Gemini
        analysis_data = {
            "start_date": request.start_date.isoformat(),
            "end_date": request.end_date.isoformat(),
            "total_tasks": total_tasks,
            "completed_tasks": completed_count,
            "pending_tasks": pending_count,
            "completion_rate": round(completion_rate, 2),
            "total_hours_logged": round(
                total_hours_logged, 2
            ),
            "average_hours_per_completed_task": round(
                average_hours, 2
            ),
            "tasks": [
                {
                    "id": task.id,
                    "title": task.title,
                    "priority": task.priority,
                    "status": task.status,
                    "estimated_hours": task.estimated_hours,
                    "actual_hours": task.actual_hours
                }
                for task in period_tasks
            ]
        }

        # 7. Create the AI analysis prompt
        prompt = f"""
You are an expert productivity analyst.

Analyze the following task management and time tracking data.

DATA:

{json.dumps(analysis_data, indent=2)}

Your responsibilities:

1. Summarize the user's productivity during this period.
2. Identify meaningful productivity patterns.
3. Identify possible areas for improvement.
4. Provide practical recommendations.
5. Consider task priorities and completion rates.
6. Do not invent statistics or change calculated values.
7. Recommendations must be actionable and realistic.
8. Do not claim trends that cannot be established from this data.

Return ONLY valid JSON in this format:

{{
    "summary": "A concise productivity analysis.",
    "metrics": [
        {{
            "metric_name": "Completion Rate",
            "metric_value": 75,
            "description": "75 percent of tasks created during this period were completed."
        }}
    ],
    "recommendations": [
        {{
            "title": "Improve task estimation",
            "description": "Some tasks may need more accurate time estimates.",
            "expected_benefit": "Better daily planning and workload management.",
            "action": "Review estimated and actual hours for completed tasks."
        }}
    ]
}}

Do not include Markdown code fences.
"""

        # 8. Generate AI analysis
        try:
            ai_response = AIService.generate_response(prompt)
        except ValueError:
            return ProductivityInsightsResponse(
                start_date=request.start_date,
                end_date=request.end_date,
                total_tasks=total_tasks,
                completed_tasks=completed_count,
                pending_tasks=pending_count,
                total_hours_logged=round(total_hours_logged, 2),
                average_hours_per_task=round(average_hours, 2),
                completion_rate=round(completion_rate, 2),
                summary=(
                    f"{completed_count} of {total_tasks} tasks were completed, "
                    f"with {round(total_hours_logged, 2)} hours logged."
                ),
                metrics=[
                    {
                        "metric_name": "Completion Rate",
                        "metric_value": round(completion_rate, 2),
                        "description": f"{round(completion_rate, 2)} percent of tasks were completed.",
                    },
                    {
                        "metric_name": "Hours Logged",
                        "metric_value": round(total_hours_logged, 2),
                        "description": f"{round(total_hours_logged, 2)} working hours were recorded.",
                    },
                ],
                recommendations=[
                    {
                        "title": "Improve planning",
                        "description": "Use realistic estimates and review unfinished tasks regularly.",
                        "expected_benefit": "Better workload visibility and fewer deadline surprises.",
                        "action": "Update estimates and review pending tasks in daily planning.",
                    }
                ],
            )

        # 9. Parse AI response
        try:
            cleaned_response = ai_response.strip()

            if cleaned_response.startswith("```"):
                lines = cleaned_response.splitlines()

                if lines[-1].strip() == "```":
                    lines = lines[:-1]

                cleaned_response = "\n".join(
                    lines[1:]
                ).strip()

            ai_result = json.loads(cleaned_response)

        except (json.JSONDecodeError, AttributeError) as exc:
            raise ValueError(
                "Gemini returned invalid productivity analysis JSON."
            ) from exc

        # 10. Construct the final response
        return ProductivityInsightsResponse(
            start_date=request.start_date,
            end_date=request.end_date,
            total_tasks=total_tasks,
            completed_tasks=completed_count,
            pending_tasks=pending_count,
            total_hours_logged=round(
                total_hours_logged, 2
            ),
            average_hours_per_task=round(
                average_hours, 2
            ),
            completion_rate=round(
                completion_rate, 2
            ),
            summary=ai_result["summary"],
            metrics=ai_result["metrics"],
            recommendations=ai_result["recommendations"]
        )
