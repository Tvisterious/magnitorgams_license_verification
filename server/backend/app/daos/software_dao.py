from sqlalchemy.orm import Session
from app.models import SoftwareVersion
from typing import Optional, List

class SoftwareDAO:
    def __init__(self, db: Session):
        self.db = db

    def get_current_version(self) -> Optional[SoftwareVersion]:
        return self.db.query(SoftwareVersion).filter(SoftwareVersion.is_current == True).first()

    def get_by_version(self, version: str) -> Optional[SoftwareVersion]:
        return self.db.query(SoftwareVersion).filter(SoftwareVersion.version == version).first()

    def create(self, version: str) -> SoftwareVersion:
        sw = SoftwareVersion(version=version, is_current=False)
        self.db.add(sw)
        self.db.commit()
        self.db.refresh(sw)
        return sw

    def set_current(self, version_id: int) -> Optional[SoftwareVersion]:
        # снимаем флаг со всех
        self.db.query(SoftwareVersion).update({SoftwareVersion.is_current: False})
        sw = self.get_by_id(version_id)
        if sw:
            sw.is_current = True
            self.db.commit()
            self.db.refresh(sw)
        return sw

    def get_by_id(self, version_id: int) -> Optional[SoftwareVersion]:
        return self.db.query(SoftwareVersion).filter(SoftwareVersion.id == version_id).first()

    def list_all(self, skip: int = 0, limit: int = 100) -> List[SoftwareVersion]:
        return self.db.query(SoftwareVersion).order_by(SoftwareVersion.release_date.desc()).offset(skip).limit(limit).all()