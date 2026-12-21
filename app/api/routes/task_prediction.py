
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.task_prediction import (
    TaskPredictionRequest,
    TaskPredictionResponse,
)
from app.services.task_prediction_service import TaskPredictionService


router = APIRouter(
    prefix="/ai/tasks",
    tags=["AI Task Prediction"]
)


@router.post(
    "/predict",
    response_model=TaskPredictionResponse,
    status_code=status.HTTP_200_OK
)
def predict_task_completion(
    request: TaskPredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return TaskPredictionService.predict_completion(
            db=db,
            request=request,
            user_id=current_user.id
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to predict task completion."
        ) from exc
