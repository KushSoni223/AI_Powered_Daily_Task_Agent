
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status
)
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.project_assistant import (
    ProjectDocumentUploadResponse,
    ProjectAssistantRequest,
    ProjectAssistantResponse,
    ProjectDocumentListResponse
)

from app.services.project_document_service import ProjectDocumentService
from app.services.project_assistant_service import ProjectAssistantService


router = APIRouter(
    prefix="/ai/project-assistant",
    tags=["Project Assistant"]
)


# Upload project document
@router.post(
    "/upload",
    response_model=ProjectDocumentUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_project_document(
    project_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filename is required."
            )

        file_content = await file.read()

        result = ProjectDocumentService.process_document(
            filename=file.filename,
            file_content=file_content,
            project_id=project_id,
            db=db,
            user_id=current_user.id
        )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload project document."
        )

    finally:
        await file.close()


# Ask question about project documents
@router.post(
    "/ask",
    response_model=ProjectAssistantResponse
)
def ask_project_assistant(
    request: ProjectAssistantRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProjectAssistantService.answer_question(
            db=db,
            request=request,
            user_id=current_user.id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process project assistant question."
        )


# List project documents
@router.get(
    "/documents",
    response_model=ProjectDocumentListResponse
)
def get_project_documents(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        documents = ProjectDocumentService.list_documents(
            project_id=project_id,
            db=db,
            user_id=current_user.id
        )

        return ProjectDocumentListResponse(
            total_documents=len(documents),
            documents=documents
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
            detail="Failed to retrieve project documents."
        )


# Delete project document
@router.delete("/documents/{document_id}")
def delete_project_document(
    document_id: str,
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return ProjectDocumentService.delete_document(
            document_id=document_id,
            project_id=project_id,
            db=db,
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
            detail="Failed to delete project document."
        )
