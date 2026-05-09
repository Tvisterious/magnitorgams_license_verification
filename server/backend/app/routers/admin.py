from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import require_admin, get_current_user
from app.services.user_service import UserService
from app.services.device_service import DeviceService
from app.services.software_service import SoftwareService
from app.services.log_service import LogService
from app.schemas import (
    UserResponse, UserStatusUpdate, DeviceResponse, DeviceStatusUpdate,
    SoftwareVersionResponse, SoftwareVersionCreate, SetCurrentVersion, ActionLogResponse
)
from app.models import User, UserStatus

router = APIRouter(prefix="/admin", tags=["admin"])

# Все роуты требуют аутентификации и роли admin
@router.get("/users", response_model=List[UserResponse], dependencies=[Depends(require_admin())])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = UserService(db)
    users = service.list_analysts(skip, limit)
    return users

@router.get("/users/{user_id}/devices", response_model=List[DeviceResponse], dependencies=[Depends(require_admin())])
def get_user_devices(user_id: int, db: Session = Depends(get_db)):
    service = DeviceService(db)
    devices = service.get_devices_by_user(user_id)
    return devices

@router.put("/users/{user_id}/status", response_model=UserResponse, dependencies=[Depends(require_admin())])
def update_user_status(user_id: int, update: UserStatusUpdate, request: Request, db: Session = Depends(get_db), current_admin: User = Depends(get_current_user)):
    service = UserService(db)
    user = service.update_status(user_id, update.status, request.client.host)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/devices/{device_id}/status", response_model=DeviceResponse, dependencies=[Depends(require_admin())])
def update_device_status(device_id: int, update: DeviceStatusUpdate, request: Request, db: Session = Depends(get_db), current_admin: User = Depends(get_current_user)):
    service = DeviceService(db)
    device = service.update_allowed(device_id, update.is_allowed, current_admin.id, request.client.host)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device

@router.get("/software/versions", response_model=List[SoftwareVersionResponse], dependencies=[Depends(require_admin())])
def list_versions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = SoftwareService(db)
    versions = service.get_all_versions(skip, limit)
    return versions

@router.get("/software/current", response_model=SoftwareVersionResponse, dependencies=[Depends(require_admin())])
def get_current_version(db: Session = Depends(get_db)):
    service = SoftwareService(db)
    version = service.get_current_version()
    if not version:
        raise HTTPException(status_code=404, detail="No current version set")
    return version

@router.post("/software/versions", response_model=SoftwareVersionResponse, dependencies=[Depends(require_admin())])
def create_version(version_data: SoftwareVersionCreate, request: Request, db: Session = Depends(get_db), current_admin: User = Depends(get_current_user)):
    service = SoftwareService(db)
    sw = service.create_version(version_data.version, current_admin.id, request.client.host)
    if not sw:
        raise HTTPException(status_code=400, detail="Version already exists")
    return sw

@router.put("/software/current", response_model=SoftwareVersionResponse, dependencies=[Depends(require_admin())])
def set_current_version(version_data: SetCurrentVersion, request: Request, db: Session = Depends(get_db), current_admin: User = Depends(get_current_user)):
    service = SoftwareService(db)
    sw = service.set_current_version(version_data.version, current_admin.id, request.client.host)
    if not sw:
        raise HTTPException(status_code=404, detail="Version not found")
    return sw

@router.get("/logs", response_model=List[ActionLogResponse], dependencies=[Depends(require_admin())])
def get_logs(skip: int = 0, limit: int = 100, user_id: int = Query(None), db: Session = Depends(get_db)):
    service = LogService(db)
    logs = service.get_logs(skip, limit, user_id)
    return logs