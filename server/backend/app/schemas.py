from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, Any
from app.models import UserRole, UserStatus

# Общие схемы
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    session_token: str

# Пользователь
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str
    client_version: str

class UserResponse(UserBase):
    id: int
    role: UserRole
    status: UserStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserStatusUpdate(BaseModel):
    status: UserStatus

# Устройство
class DeviceBase(BaseModel):
    mac_address: str

class DeviceResponse(DeviceBase):
    id: int
    user_id: int
    is_allowed: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DeviceStatusUpdate(BaseModel):
    is_allowed: bool

# Сессия
class LoginRequest(BaseModel):
    username: str
    password: str
    mac_address: str
    client_version: str

# Версия ПО
class SoftwareVersionBase(BaseModel):
    version: str

class SoftwareVersionCreate(SoftwareVersionBase):
    description: Optional[str] = None

class SoftwareVersionResponse(SoftwareVersionBase):
    id: int
    is_current: bool
    release_date: datetime

    model_config = ConfigDict(from_attributes=True)

class SetCurrentVersion(BaseModel):
    version: str

# Логи
class ActionLogResponse(BaseModel):
    id: int
    user_id: Optional[int]
    action_type: str
    details: Optional[Any]
    ip_address: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LoginRequest(BaseModel):
    username: str
    password: str
    client_version: str
    # mac_address убран

class RegisterDeviceRequest(BaseModel):
    mac_address: str

class CheckLicenseRequest(BaseModel):
    mac_address: str
    client_version: str

class LicenseCheckResponse(BaseModel):
    allowed: bool
    message: str