import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

security_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str, salt: str | None = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256."""
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}$${dk.hex()}"


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored salted hash."""
    try:
        salt, _ = stored_hash.split("$", 1)
    except ValueError:
        return False
    candidate_hash = hash_password(plain_password, salt)
    return hmac.compare_digest(candidate_hash, stored_hash)


# No built-in or publicly documented administrator password is accepted.
ADMIN_PASSWORD_HASH = hash_password(settings.ADMIN_PASSWORD) if settings.ADMIN_PASSWORD else None


def authenticate_admin(username: str, password: str) -> bool:
    """Validate explicitly configured admin credentials; fail closed if absent."""
    if not settings.ADMIN_USERNAME or ADMIN_PASSWORD_HASH is None:
        return False
    user_match = hmac.compare_digest(username, settings.ADMIN_USERNAME)
    pass_match = verify_password(password, ADMIN_PASSWORD_HASH)
    return user_match and pass_match


def create_access_token(subject: str) -> str:
    """Generate a signed JWT token with expiration."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "role": "admin",
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
) -> Dict[str, str]:
    """FastAPI dependency that protects admin routes via Bearer JWT."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )
        if payload.get("role") != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return {"username": payload["sub"], "role": payload["role"]}
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again.",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
        )
