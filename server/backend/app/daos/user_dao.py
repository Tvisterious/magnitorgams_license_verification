from sqlalchemy.orm import Session
from app.models import User, UserRole, UserStatus
from typing import Optional

class UserDAO:
    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str) -> Optional[User]:
        return self.db.query(User).filter(User.username == username).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def create(self, username: str, hashed_password: str, role: UserRole, status: UserStatus = UserStatus.PENDING) -> User:
        user = User(
            username=username,
            hashed_password=hashed_password,
            role=role,
            status=status
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_status(self, user_id: int, status: UserStatus) -> Optional[User]:
        user = self.get_by_id(user_id)
        if user:
            user.status = status
            self.db.commit()
            self.db.refresh(user)
        return user

    def list_analysts(self, skip: int = 0, limit: int = 100):
        return self.db.query(User).filter(User.role == UserRole.ANALYST).offset(skip).limit(limit).all()