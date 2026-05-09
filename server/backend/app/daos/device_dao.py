from sqlalchemy.orm import Session
from app.models import Device
from typing import Optional, List

class DeviceDAO:
    def __init__(self, db: Session):
        self.db = db

    def get_by_mac_and_user(self, user_id: int, mac_address: str) -> Optional[Device]:
        return self.db.query(Device).filter(
            Device.user_id == user_id,
            Device.mac_address == mac_address
        ).first()

    def get_by_id(self, device_id: int) -> Optional[Device]:
        return self.db.query(Device).filter(Device.id == device_id).first()

    def get_devices_by_user(self, user_id: int) -> List[Device]:
        return self.db.query(Device).filter(Device.user_id == user_id).all()

    def create(self, user_id: int, mac_address: str, is_allowed: bool = False) -> Device:
        """Создать новое устройство"""
        device = Device(
            user_id=user_id,
            mac_address=mac_address,
            is_allowed=is_allowed
        )
        self.db.add(device)
        self.db.commit()
        self.db.refresh(device)
        return device

    def update_allowed(self, device_id: int, is_allowed: bool) -> Optional[Device]:
        device = self.get_by_id(device_id)
        if device:
            device.is_allowed = is_allowed
            self.db.commit()
            self.db.refresh(device)
        return device