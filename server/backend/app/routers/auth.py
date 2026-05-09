from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.user_service import UserService
from app.services.device_service import DeviceService
from app.services.software_service import SoftwareService
from app.services.session_service import SessionService
from app.services.log_service import LogService
from app.schemas import LoginRequest, Token, RegisterDeviceRequest, CheckLicenseRequest, LicenseCheckResponse, UserCreate
from app.dependencies import get_current_user
from app.models import User, UserRole

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=dict)
def register(user_data: UserCreate, request: Request, db: Session = Depends(get_db)):
    """Регистрация аналитика (без устройства)"""
    user_service = UserService(db)
    ip = request.client.host
    user = user_service.register_analyst(
        username=user_data.username,
        password=user_data.password,
        ip_address=ip
    )
    if not user:
        raise HTTPException(status_code=400, detail="Username already exists")
    return {"message": "Registration successful, waiting for admin approval"}

@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """Логин аналитика (без MAC)"""
    user_service = UserService(db)
    session_service = SessionService(db)

    user = user_service.authenticate(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if user.status.value != "active":
        raise HTTPException(status_code=403, detail="Account not active or blocked")

    ip = request.client.host
    access_token = session_service.create_session(user.id, ip)
    return {"access_token": access_token}

@router.post("/register-device", response_model=dict)
def register_device(
    device_data: RegisterDeviceRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Аналитик отправляет MAC-адрес на согласование"""
    device_service = DeviceService(db)
    log_service = LogService(db)
    
    # проверяем, что пользователь не администратор
    if current_user.role != UserRole.ANALYST:
        raise HTTPException(status_code=403, detail="Only analysts can register devices")
    
    # проверяем, что устройство не зарегистрировано ранее
    existing = device_service.get_device_by_mac_and_user(current_user.id, device_data.mac_address)
    if existing:
        raise HTTPException(status_code=400, detail="Device already registered")
    
    # создаём устройство со статусом blocked (is_allowed=False)
    device = device_service.create_device(current_user.id, device_data.mac_address, is_allowed=False)
    
    # логируем
    log_service.log_action(current_user.id, "DEVICE_REGISTERED", {"mac": device_data.mac_address}, request.client.host)
    
    return {"message": "Device registered, waiting for admin approval"}

@router.post("/check-license", response_model=LicenseCheckResponse)
def check_license(
    license_data: CheckLicenseRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Проверка лицензии (токен + MAC + версия)"""
    device_service = DeviceService(db)
    software_service = SoftwareService(db)
    log_service = LogService(db)

    # 1. Пользователь должен быть активен
    if current_user.status.value != "active":
        return LicenseCheckResponse(allowed=False, message="Account not active or blocked")

    # 2. Устройство должно существовать и быть разрешено
    device = device_service.get_device_by_mac_and_user(current_user.id, license_data.mac_address)
    if not device:
        return LicenseCheckResponse(allowed=False, message="Device not registered")
    if not device.is_allowed:
        return LicenseCheckResponse(allowed=False, message="Device not allowed by admin")

    # 3. Версия ПО должна быть не ниже текущей
    if not software_service.check_client_version(license_data.client_version):
        return LicenseCheckResponse(allowed=False, message="Client version is too old")

    # 4. Всё хорошо
    log_service.log_action(current_user.id, "LICENSE_CHECK", {"mac": license_data.mac_address, "version": license_data.client_version}, request.client.host)
    return LicenseCheckResponse(allowed=True, message="Access granted")

@router.post("/logout")
def logout(request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Выход (завершение сессии)"""
    session_service = SessionService(db)
    token = request.headers.get("Authorization").replace("Bearer ", "")
    success = session_service.logout(token, request.client.host)
    if not success:
        raise HTTPException(status_code=400, detail="Logout failed")
    return {"message": "Logged out"}

@router.post("/admin/login", response_model=Token)
def admin_login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """Логин для администратора (без проверок устройства и версии)"""
    user_service = UserService(db)
    session_service = SessionService(db)
    
    # Аутентификация
    user = user_service.authenticate(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Проверка роли и статуса
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admin can use this endpoint")
    
    if user.status.value != "active":
        raise HTTPException(status_code=403, detail="Account not active")
    
    ip = request.client.host
    
    # Создаем или получаем устройство администратора
    device_service = DeviceService(db)
    devices = device_service.get_devices_by_user(user.id)
    if devices:
        device = devices[0]
        if not device.is_allowed:
            device = device_service.update_allowed(device.id, True, user.id, ip)
    else:
        # Создаем устройство с фиктивным MAC
        device = device_service.create_device(user.id, "admin_device", True)
    
    # Создание сессии
    access_token = session_service.create_session(user.id, device.id, ip)
    return {"access_token": access_token}