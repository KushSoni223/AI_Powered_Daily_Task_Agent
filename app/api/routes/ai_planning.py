
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.ai_planning import (
    DailyPlanRequest,
    DailyPlanResponse,
)
from app.services.ai_planning_service import AIPlanningService


router = APIRouter(
    prefix="/ai/planning",
    tags=["AI Daily Planning"]
)


@router.post(
    "/daily",
    response_model=DailyPlanResponse,
    status_code=status.HTTP_200_OK
)
def generate_daily_plan(
    request: DailyPlanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return AIPlanningService.generate_daily_plan(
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
            detail="Unable to generate the daily plan."
        ) from exc
