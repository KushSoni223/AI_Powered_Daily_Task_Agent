
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.productivity import (
    ProductivityInsightsRequest,
    ProductivityInsightsResponse,
)
from app.services.productivity_service import ProductivityService


router = APIRouter(
    prefix="/productivity",
    tags=["Productivity Insights"]
)


@router.post(
    "/insights",
    response_model=ProductivityInsightsResponse,
    status_code=status.HTTP_200_OK
)
def generate_productivity_insights(
    request: ProductivityInsightsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProductivityService.generate_insights(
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
            detail="Unable to generate productivity insights."
        ) from exc
