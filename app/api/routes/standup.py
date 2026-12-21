
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.standup import (
    StandupRequest,
    StandupResponse,
)
from app.services.standup_service import StandupService


router = APIRouter(
    prefix="/ai/standup",
    tags=["AI Daily Standup"]
)


@router.post(
    "/generate",
    response_model=StandupResponse
)
def generate_standup(
    request: StandupRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return StandupService.generate_standup(
            db=db,
            request=request,
            user_id=current_user.id
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate daily standup report."
        ) from exc
