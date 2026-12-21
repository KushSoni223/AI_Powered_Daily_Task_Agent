
from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.services.auth_service import AuthService
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.auth import (
    UserRegisterRequest,
    UserRegisterResponse,
    UserLoginRequest,
    TokenResponse,
    AuthUserResponse
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserRegisterResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    try:
        return AuthService.register_user(
            db=db,
            request=request
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to register user."
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login_user(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    try:
        return AuthService.login_user(
            db=db,
            request=request
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to log in."
        )


@router.get("/me", response_model=AuthUserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return AuthUserResponse(
        id=current_user.id,
        name=current_user.full_name,
        email=current_user.email
    )
