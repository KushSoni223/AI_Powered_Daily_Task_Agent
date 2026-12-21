
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.ai_task import (
    AITaskPrioritizationResponse,
    AITaskBreakdownResponse,
    AISubtaskSaveRequest,
    AISavedSubtasksResponse,
)
from app.schemas.task import TaskResponse

from app.services.ai_task_service import AITaskService
from app.services.ai_breakdown_service import AIBreakdownService


router = APIRouter(
    prefix="/ai/tasks",
    tags=["AI Task Management"]
)


# AI-powered task prioritization
@router.get(
    "/prioritize",
    response_model=AITaskPrioritizationResponse
)
def prioritize_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return AITaskService.prioritize_tasks(
            db=db,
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
            detail="Unable to prioritize tasks using AI."
        ) from exc


# Generate AI task breakdown
@router.post(
    "/{task_id}/breakdown",
    response_model=AITaskBreakdownResponse
)
def breakdown_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return AIBreakdownService.breakdown_task(
            db=db,
            task_id=task_id,
            user_id=current_user.id
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate task breakdown."
        ) from exc


# Save user-approved AI subtasks
@router.post(
    "/{task_id}/subtasks",
    response_model=AISavedSubtasksResponse,
    status_code=status.HTTP_201_CREATED
)
def save_ai_subtasks(
    task_id: int,
    request: AISubtaskSaveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return AIBreakdownService.save_approved_subtasks(
            db=db,
            task_id=task_id,
            subtasks=request.subtasks,
            user_id=current_user.id
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc


# Get subtasks belonging to a parent task
@router.get(
    "/{task_id}/subtasks",
    response_model=list[TaskResponse]
)
def get_ai_subtasks(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return AIBreakdownService.get_subtasks(
            db=db,
            task_id=task_id,
            user_id=current_user.id
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc
