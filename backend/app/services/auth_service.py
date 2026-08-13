from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings
from app.utils.security import hash_password, verify_password


def create_token(user_id: int, username: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "username": username,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """解码校验，失败抛 jwt 异常。"""
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])


def get_user_id_from_token(token: str) -> int:
    return int(decode_token(token)["sub"])


__all__ = ["create_token", "decode_token", "get_user_id_from_token", "hash_password", "verify_password"]
