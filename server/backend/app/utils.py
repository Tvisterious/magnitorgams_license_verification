from passlib.context import CryptContext
from packaging import version

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def is_version_compatible(client_ver: str, server_ver: str) -> bool:
    try:
        return version.parse(client_ver) >= version.parse(server_ver)
    except:
        return False