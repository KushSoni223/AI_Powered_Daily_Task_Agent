
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate


class UserRepository:

    @staticmethod
    def create(
        db: Session,
        user_data: UserCreate
    ) -> User:

        user = User(
            full_name=user_data.full_name,
            email=user_data.email
        )

        try:
            db.add(user)
            db.commit()
            db.refresh(user)

            return user

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_by_id(
        db: Session,
        user_id: int
    ) -> User | None:

        return db.query(User).filter(
            User.id == user_id
        ).first()

    @staticmethod
    def get_by_email(
        db: Session,
        user_email: str
    ) -> User | None:

        return db.query(User).filter(
            User.email == user_email
        ).first()

    @staticmethod
    def update(
        db: Session,
        user: User,
        update_data: dict
    ) -> User:

        for field, value in update_data.items():
            setattr(user, field, value)

        try:
            db.commit()
            db.refresh(user)

            return user

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete(
        db: Session,
        user: User
    ) -> None:

        try:
            db.delete(user)
            db.commit()

        except Exception:
            db.rollback()
            raise
