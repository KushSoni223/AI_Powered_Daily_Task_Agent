
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.project_conversation import (
    ProjectConversationCreate,
    ProjectConversationResponse,
    ProjectConversationHistoryResponse
)

from app.services.project_conversation_service import (
    ProjectConversationService
)


router = APIRouter(
    prefix="/ai/project-conversations",
    tags=["Project Conversations"]
)


# Create project conversation
@router.post(
    "/",
    response_model=ProjectConversationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_project_conversation(
    request: ProjectConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProjectConversationService.create_conversation(
            db=db,
            request=request,
            user_id=current_user.id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project conversation."
        )


# Get conversations for a project
@router.get(
    "/project/{project_id}",
    response_model=list[ProjectConversationResponse]
)
def get_project_conversations(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProjectConversationService.get_project_conversations(
            db=db,
            project_id=project_id,
            user_id=current_user.id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve project conversations."
        )


# Get conversation history
@router.get(
    "/{conversation_id}/project/{project_id}/history",
    response_model=ProjectConversationHistoryResponse
)
def get_conversation_history(
    conversation_id: int,
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProjectConversationService.get_conversation_history(
            db=db,
            project_id=project_id,
            conversation_id=conversation_id,
            user_id=current_user.id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversation history."
        )


# Delete conversation
@router.delete(
    "/{conversation_id}/project/{project_id}"
)
def delete_project_conversation(
    conversation_id: int,
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProjectConversationService.delete_conversation(
            db=db,
            project_id=project_id,
            conversation_id=conversation_id,
            user_id=current_user.id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete project conversation."
        )
