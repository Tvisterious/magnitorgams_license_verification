from app.daos.log_dao import LogDAO
from sqlalchemy.orm import Session
from typing import List, Optional, Any
from app.schemas import ActionLogResponse

class LogService:
    def __init__(self, db: Session):
        self.log_dao = LogDAO(db)

    def get_logs(self, skip: int = 0, limit: int = 100, user_id: Optional[int] = None) -> List[ActionLogResponse]:
        logs = self.log_dao.list_logs(skip, limit, user_id)
        return [ActionLogResponse.model_validate(log) for log in logs]

    def log_action(self, user_id: int, action_type: str, details: Any = None, ip_address: Optional[str] = None):
        """Создать запись в логе"""
        return self.log_dao.create(user_id, action_type, details, ip_address)