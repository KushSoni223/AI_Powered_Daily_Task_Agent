from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate

class UserService:

    @staticmethod
    def create_user(db:Session, user_data: UserCreate):
        existing_user = UserRepository.get_by_email(
            db,
            user_data.email
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email is already exist"
            )

        return UserRepository.create(db, user_data)

    @staticmethod
    def get_user(db: Session, user_id: int):
        user = UserRepository.get_by_id(db, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user

    @staticmethod
    def update_user(db: Session, user_id: int, update_data: UserUpdate):
        user = UserService.get_user(db, user_id)

        changes = update_data.model_dump(exclude_unset=True)

        if "email" in changes and changes["email"] != user.email:
            existing_user = UserRepository.get_by_email(
                db,
                changes['email']
            )

            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email is already registered"
                )

        if not changes:
            return user

        return UserRepository.update(db, user, changes)

    @staticmethod
    def delete_user(db:Session, user_id: int):
        user = UserService.get_user(db, user_id)

        UserRepository.delete(db, user)