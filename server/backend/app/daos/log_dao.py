from sqlalchemy.orm import Session
from app.models import ActionLog
from typing import Optional, List, Any
from datetime import datetime

class LogDAO:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id: Optional[int], action_type: str, details: Any = None, ip_address: Optional[str] = None) -> ActionLog:
        log = ActionLog(
            user_id=user_id,
            action_type=action_type,
            details=details,
            ip_address=ip_address
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def list_logs(self, skip: int = 0, limit: int = 100, user_id: Optional[int] = None) -> List[ActionLog]:
        query = self.db.query(ActionLog)
        if user_id:
            query = query.filter(ActionLog.user_id == user_id)
        return query.order_by(ActionLog.created_at.desc()).offset(skip).limit(limit).all()