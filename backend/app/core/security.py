
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
import jwt

from backend.app.database import settings

# Create password hashing system
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Convert a plain-text password into a secure hash.
    """
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Check whether the entered password matches the stored hash.
    """
    return password_hasher.verify(password, hashed_password)

def create_access_token(user):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user.id,
        "role": user.role,
        "org": user.organization_id,
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )

