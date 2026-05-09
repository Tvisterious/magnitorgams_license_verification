from app.daos.software_dao import SoftwareDAO
from app.daos.log_dao import LogDAO
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models import SoftwareVersion
from app.utils import is_version_compatible

class SoftwareService:
    def __init__(self, db: Session):
        self.software_dao = SoftwareDAO(db)
        self.log_dao = LogDAO(db)

    def get_current_version(self) -> Optional[SoftwareVersion]:
        return self.software_dao.get_current_version()

    def get_all_versions(self, skip: int = 0, limit: int = 100) -> List[SoftwareVersion]:
        return self.software_dao.list_all(skip, limit)

    def create_version(self, version: str, admin_id: int, ip_address: str) -> Optional[SoftwareVersion]:
        if self.software_dao.get_by_version(version):
            return None
        sw = self.software_dao.create(version)
        self.log_dao.create(admin_id, "SOFTWARE_CREATE", {"version": version}, ip_address)
        return sw

    def set_current_version(self, version: str, admin_id: int, ip_address: str) -> Optional[SoftwareVersion]:
        sw = self.software_dao.get_by_version(version)
        if not sw:
            return None
        sw = self.software_dao.set_current(sw.id)
        if sw:
            self.log_dao.create(admin_id, "SOFTWARE_SET_CURRENT", {"version": version}, ip_address)
        return sw

    def check_client_version(self, client_version: str) -> bool:
        current = self.get_current_version()
        if not current:
            return False
        return is_version_compatible(client_version, current.version)