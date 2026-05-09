from app.daos.session_dao import SessionDAO
from app.daos.log_dao import LogDAO
from app.models import Session as SessionModel
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta, timezone
from app.config import settings
import uuid
from jose import jwt

class SessionService:
    def __init__(self, db: Session):
        self.session_dao = SessionDAO(db)
        self.log_dao = LogDAO(db)

    def create_session(self, user_id: int, ip_address: str, device_id: Optional[int] = None) -> Optional[str]:
        token = str(uuid.uuid4())
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.ACCESS_TOKEN_EXPIRE_DAYS)
        session = self.session_dao.create(user_id, token, expires_at, device_id)
        self.log_dao.create(user_id, "LOGIN", {"device_id": device_id}, ip_address)
        payload = {
            "sub": token,
            "exp": expires_at
        }
        access_token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return access_token

    def validate_session(self, token: str) -> Optional[SessionModel]:
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            session_token = payload.get("sub")
            if not session_token:
                return None
            session = self.session_dao.get_by_token(session_token)
            if not session or not session.is_active:
                return None
            # Сравниваем с timezone-aware текущим временем
            if session.expires_at < datetime.now(timezone.utc):
                return None
            return session
        except jwt.JWTError:
            return None

    def logout(self, token: str, ip_address: str) -> bool:
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            session_token = payload.get("sub")
            if session_token:
                session = self.session_dao.get_by_token(session_token)
                if session:
                    self.session_dao.deactivate(session.id)
                    self.log_dao.create(session.user_id, "LOGOUT", {}, ip_address)
                    return True
        except jwt.JWTError:
            pass
        return False