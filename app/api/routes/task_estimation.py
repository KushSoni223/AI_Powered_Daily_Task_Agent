
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.task_estimation import (
    TaskEstimationRequest,
    TaskEstimationResponse,
)

from app.services.task_estimation_service import TaskEstimationService


router = APIRouter(
    prefix="/ai/tasks",
    tags=["AI Task Estimation"]
)


@router.post(
    "/estimate",
    response_model=TaskEstimationResponse,
    status_code=status.HTTP_200_OK
)
def estimate_task(
    request: TaskEstimationRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        return TaskEstimationService.estimate_task(request)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to estimate task."
        ) from exc
