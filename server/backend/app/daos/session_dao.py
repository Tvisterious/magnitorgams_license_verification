from sqlalchemy.orm import Session
from app.models import Session as SessionModel
from typing import Optional
from datetime import datetime, timezone 

class SessionDAO:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id: int, token: str, expires_at: datetime, device_id: Optional[int] = None) -> SessionModel:
        session = SessionModel(
            user_id=user_id,
            device_id=device_id,
            token=token,
            expires_at=expires_at,
            is_active=True
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def update_device(self, session_id: int, device_id: int) -> Optional[SessionModel]:
        session = self.get_by_id(session_id)
        if session:
            session.device_id = device_id
            self.db.commit()
            self.db.refresh(session)
        return session

    def get_by_token(self, token: str) -> Optional[SessionModel]:
        return self.db.query(SessionModel).filter(SessionModel.token == token).first()

    def deactivate(self, session_id: int) -> Optional[SessionModel]:
        session = self.db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if session:
            session.is_active = False
            self.db.commit()
            self.db.refresh(session)
        return session

    def deactivate_by_user(self, user_id: int):
        self.db.query(SessionModel).filter(SessionModel.user_id == user_id).update({SessionModel.is_active: False})
        self.db.commit()