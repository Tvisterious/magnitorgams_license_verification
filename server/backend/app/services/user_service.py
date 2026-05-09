from app.daos.user_dao import UserDAO
from app.daos.device_dao import DeviceDAO
from app.daos.log_dao import LogDAO
from app.models import UserRole, UserStatus, User
from app.utils import hash_password, verify_password
from sqlalchemy.orm import Session
from typing import Optional

class UserService:
    def __init__(self, db: Session):
        self.user_dao = UserDAO(db)
        self.device_dao = DeviceDAO(db)
        self.log_dao = LogDAO(db)

    def register_analyst(self, username: str, password: str, ip_address: str) -> Optional[User]:
        existing = self.user_dao.get_by_username(username)
        if existing:
            return None
        hashed = hash_password(password)
        # Создаём аналитика со статусом PENDING, без устройства
        user = self.user_dao.create(username, hashed, UserRole.ANALYST, UserStatus.PENDING)
        self.log_dao.create(user.id, "REGISTER", {"username": username}, ip_address)
        return user

    def authenticate(self, username: str, password: str) -> Optional[User]:
        user = self.user_dao.get_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def get_user(self, user_id: int) -> Optional[User]:
        return self.user_dao.get_by_id(user_id)

    def list_analysts(self, skip: int = 0, limit: int = 100):
        return self.user_dao.list_analysts(skip, limit)

    def update_status(self, user_id: int, status: UserStatus, ip_address: str) -> Optional[User]:
        user = self.user_dao.update_status(user_id, status)
        if user:
            self.log_dao.create(user_id, "USER_STATUS_CHANGE", {"new_status": status.value}, ip_address)
        return user