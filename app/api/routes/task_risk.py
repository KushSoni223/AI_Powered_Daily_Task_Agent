
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.task_risk import (
    TaskRiskRequest,
    TaskRiskResponse,
)
from app.services.task_risk_service import TaskRiskService


router = APIRouter(
    prefix="/ai/tasks",
    tags=["AI Task Risk Detection"]
)


@router.post(
    "/risk-analysis",
    response_model=TaskRiskResponse
)
def analyze_task_risk(
    request: TaskRiskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TaskRiskService.analyze_task_risk(
        db=db,
        request=request,
        user_id=current_user.id
    )
