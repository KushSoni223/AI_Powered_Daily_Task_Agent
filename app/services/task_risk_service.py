
from datetime import date

from app.repositories.task_repository import TaskRepository
from app.schemas.task_risk import (
    TaskRiskItem,
    TaskRiskRequest,
    TaskRiskResponse,
)


class TaskRiskService:

    @staticmethod
    def analyze_task_risk(
        db,
        request: TaskRiskRequest,
        user_id: int = 1
    ) -> TaskRiskResponse:

        tasks = TaskRepository.get_all(db=db, user_id=user_id)

        analyzed_tasks = []

        for task in tasks:

            status = getattr(task.status, "value", task.status)

            if status == "completed" and not request.include_completed:
                continue

            risk_score = 0
            risk_factors = []
            recommended_actions = []

            # 1. Deadline risk
            if task.due_date:

                days_remaining = (
                    task.due_date - request.analysis_date
                ).days

                if days_remaining < 0:
                    risk_score += 40
                    risk_factors.append("Task deadline has passed.")
                    recommended_actions.append(
                        "Review the overdue task and set a revised deadline."
                    )

                elif days_remaining == 0:
                    risk_score += 30
                    risk_factors.append("Task is due today.")
                    recommended_actions.append(
                        "Prioritize this task and complete its remaining work."
                    )

                elif days_remaining <= 3:
                    risk_score += 20
                    risk_factors.append(
                        "Task deadline is within the next 3 days."
                    )
                    recommended_actions.append(
                        "Focus on this task before its deadline."
                    )

                elif days_remaining <= 7:
                    risk_score += 10
                    risk_factors.append(
                        "Task deadline is within the next 7 days."
                    )
                    recommended_actions.append(
                        "Schedule time to make progress on this task."
                    )

            # 2. Blocked task risk
            if status == "blocked":
                risk_score += 30
                risk_factors.append("Task is currently blocked.")
                recommended_actions.append(
                    "Identify and resolve the blocker as soon as possible."
                )

            # 3. Estimated versus actual hours
            estimated_hours = float(task.estimated_hours or 0)
            actual_hours = float(task.actual_hours or 0)

            if (
                estimated_hours > 0
                and actual_hours > estimated_hours
                and status != "completed"
            ):
                risk_score += 20
                risk_factors.append(
                    "Actual working hours have exceeded the estimate."
                )
                recommended_actions.append(
                    "Re-estimate the remaining effort and adjust the plan."
                )

            # Keep score within 0–100
            risk_score = min(risk_score, 100)

            # 4. Determine risk level
            if risk_score >= 70:
                risk_level = "critical"

            elif risk_score >= 40:
                risk_level = "high"

            elif risk_score >= 20:
                risk_level = "medium"

            else:
                risk_level = "low"

            # Completed tasks have no active completion risk
            if status == "completed":
                risk_score = 0
                risk_level = "low"
                risk_factors = []
                recommended_actions = [
                    "Task is completed. No further action is required."
                ]

            reasoning = (
                " ".join(risk_factors)
                if risk_factors
                else "No significant risk factors were identified."
            )

            analyzed_tasks.append(
                TaskRiskItem(
                    task_id=task.id,
                    task_title=task.title,
                    risk_level=risk_level,
                    risk_score=risk_score,
                    risk_factors=risk_factors,
                    reasoning=reasoning,
                    recommended_actions=recommended_actions,
                )
            )

        # Count tasks at each risk level
        low_count = sum(
            item.risk_level == "low"
            for item in analyzed_tasks
        )

        medium_count = sum(
            item.risk_level == "medium"
            for item in analyzed_tasks
        )

        high_count = sum(
            item.risk_level == "high"
            for item in analyzed_tasks
        )

        critical_count = sum(
            item.risk_level == "critical"
            for item in analyzed_tasks
        )

        # Return only tasks that have medium or higher risk
        risky_tasks = [
            item
            for item in analyzed_tasks
            if item.risk_level in ("medium", "high", "critical")
        ]

        if critical_count:
            summary = (
                f"{critical_count} critical-risk task(s) detected. "
                "Immediate attention is recommended."
            )

        elif high_count:
            summary = (
                f"{high_count} high-risk task(s) detected. "
                "Review these tasks and take corrective action."
            )

        elif medium_count:
            summary = (
                f"{medium_count} medium-risk task(s) detected. "
                "Monitor their progress and deadlines."
            )

        else:
            summary = (
                "No significant task risks were detected."
            )

        return TaskRiskResponse(
            analysis_date=request.analysis_date,
            total_tasks_analyzed=len(analyzed_tasks),
            low_risk_count=low_count,
            medium_risk_count=medium_count,
            high_risk_count=high_count,
            critical_risk_count=critical_count,
            overall_risk_summary=summary,
            risky_tasks=risky_tasks,
        )
