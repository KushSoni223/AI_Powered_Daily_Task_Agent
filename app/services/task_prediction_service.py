
import math
from datetime import timedelta

from sqlalchemy.orm import Session

from app.repositories.task_repository import TaskRepository
from app.schemas.task_prediction import (
    TaskPredictionRequest,
    TaskPredictionResponse,
)


class TaskPredictionService:

    @staticmethod
    def predict_completion(
        db: Session,
        request: TaskPredictionRequest,
        user_id: int
    ) -> TaskPredictionResponse:

        # 1. Retrieve the task
        task = TaskRepository.get_by_id(
            db=db,
            task_id=request.task_id,
            user_id=user_id
        )

        if task is None:
            raise ValueError(
                f"Task with ID {request.task_id} was not found."
            )

        # 2. Handle completed tasks
        if task.status == "completed":

            return TaskPredictionResponse(
                task_id=task.id,
                task_title=task.title,
                predicted_completion_date=(
                    task.completed_at.date()
                    if task.completed_at
                    else request.prediction_date
                ),
                deadline=task.due_date,
                remaining_estimated_hours=0,
                required_hours_per_day=0,
                completion_probability=100,
                prediction_status="completed",
                reasoning="This task has already been completed.",
                recommendations=[
                    "Review the completed task and record any lessons learned."
                ]
            )

        # 3. Validate task estimation
        if task.estimated_hours is None:
            raise ValueError(
                "Task must have estimated_hours before prediction."
            )

        # 4. Calculate remaining hours
        remaining_hours = max(
            task.estimated_hours - task.actual_hours,
            0
        )

        # 5. Calculate predicted completion date
        if remaining_hours == 0:
            predicted_date = request.prediction_date
        else:
            required_days = math.ceil(
                remaining_hours / request.available_hours_per_day
            )

            predicted_date = (
                request.prediction_date
                + timedelta(days=required_days)
            )

        # 6. Calculate required daily effort
        required_hours_per_day = None

        if task.due_date is not None:

            available_days = max(
                (task.due_date - request.prediction_date).days,
                1
            )

            required_hours_per_day = round(
                remaining_hours / available_days,
                2
            )

        # 7. Determine prediction status
        if (
            task.due_date is not None
            and task.due_date < request.prediction_date
        ):
            prediction_status = "overdue"

        elif task.status == "blocked":
            prediction_status = "likely_delayed"

        elif (
            task.due_date is not None
            and predicted_date > task.due_date
        ):
            prediction_status = "likely_delayed"

        elif (
            task.due_date is not None
            and (task.due_date - predicted_date).days <= 1
        ):
            prediction_status = "at_risk"

        else:
            prediction_status = "on_track"

        # 8. Calculate heuristic completion probability
        if prediction_status == "completed":
            probability = 100

        elif prediction_status == "overdue":
            probability = 10

        elif prediction_status == "likely_delayed":
            probability = 30

        elif prediction_status == "at_risk":
            probability = 70

        else:
            probability = 90

        # 9. Generate reasoning and recommendations
        reasoning = (
            f"The task has {remaining_hours:.2f} estimated hours remaining. "
            f"At {request.available_hours_per_day:.2f} available hours "
            f"per day, the predicted completion date is "
            f"{predicted_date.isoformat()}."
        )

        recommendations = []

        if prediction_status == "overdue":
            recommendations.append(
                "Review the overdue deadline and agree on a revised date."
            )

        elif prediction_status == "likely_delayed":
            recommendations.append(
                "Increase available working hours or revise the deadline."
            )

        elif prediction_status == "at_risk":
            recommendations.append(
                "Prioritize this task to maintain the deadline."
            )

        else:
            recommendations.append(
                "Continue with the current work schedule."
            )

        if task.status == "blocked":
            recommendations.append(
                "Resolve the blocking issue before continuing."
            )

        return TaskPredictionResponse(
            task_id=task.id,
            task_title=task.title,
            predicted_completion_date=predicted_date,
            deadline=task.due_date,
            remaining_estimated_hours=round(remaining_hours, 2),
            required_hours_per_day=required_hours_per_day,
            completion_probability=probability,
            prediction_status=prediction_status,
            reasoning=reasoning,
            recommendations=recommendations
        )
