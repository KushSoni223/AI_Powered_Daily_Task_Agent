
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.schemas.auth import (
    UserRegisterRequest,
    UserRegisterResponse,
    AuthUserResponse,
    UserLoginRequest,
    TokenResponse
)


class AuthService:

    @staticmethod
    def register_user(
        db: Session,
        request: UserRegisterRequest
    ) -> UserRegisterResponse:

        email = request.email.strip().lower()

        existing_user = db.query(User).filter(
            func.lower(User.email) == email
        ).first()

        if existing_user:
            raise ValueError("Email is already registered")

        hashed_password = hash_password(request.password)

        new_user = User(
            full_name=request.name.strip(),
            email=email,
            password_hash=hashed_password
        )

        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)

        except IntegrityError:
            db.rollback()
            raise ValueError("Email is already registered")

        except Exception:
            db.rollback()
            raise

        return UserRegisterResponse(
            message="User Registered Successfully",
            user=AuthUserResponse(
                id=new_user.id,
                name=new_user.full_name,
                email=new_user.email
            )
        )

    @staticmethod
    def login_user(
        db: Session,
        request: UserLoginRequest
    ) -> TokenResponse:

        email = request.email.strip().lower()

        user = db.query(User).filter(
            func.lower(User.email) == email
        ).first()

        if not user or not user.password_hash:
            raise ValueError("Invalid email or password.")

        if not verify_password(
            request.password,
            user.password_hash
        ):
            raise ValueError("Invalid email or password.")

        if not user.is_active:
            raise ValueError("User account is inactive.")

        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email
            }
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer"
        )
