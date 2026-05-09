from app.daos.device_dao import DeviceDAO
from app.daos.log_dao import LogDAO
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models import Device

class DeviceService:
    def __init__(self, db: Session):
        self.device_dao = DeviceDAO(db)
        self.log_dao = LogDAO(db)

    def get_device(self, device_id: int) -> Optional[Device]:
        return self.device_dao.get_by_id(device_id)

    def get_devices_by_user(self, user_id: int) -> List[Device]:
        return self.device_dao.get_devices_by_user(user_id)

    def get_device_by_mac_and_user(self, user_id: int, mac_address: str) -> Optional[Device]:
        return self.device_dao.get_by_mac_and_user(user_id, mac_address)

    def create_device(self, user_id: int, mac_address: str, is_allowed: bool = False) -> Device:
        """Создать новое устройство"""
        device = self.device_dao.create(user_id, mac_address, is_allowed)
        return device

    def update_allowed(self, device_id: int, is_allowed: bool, admin_id: int, ip_address: str) -> Optional[Device]:
        device = self.device_dao.update_allowed(device_id, is_allowed)
        if device:
            self.log_dao.create(admin_id, "DEVICE_STATUS_CHANGE",
                                {"device_id": device_id, "is_allowed": is_allowed}, ip_address)
        return device