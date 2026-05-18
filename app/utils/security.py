"""
Модуль безопасности: хеширование паролей и JWT-токены.
✅ Использует Argon2 — современный, безопасный, без проблем совместимости.
"""
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# 🔐 Argon2: современный алгоритм, победитель Password Hashing Competition
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Хеширует пароль с использованием Argon2.
    
    Argon2 не имеет лимита длины пароля, но для консистентности
    оставляем разумное ограничение.
    """
    # Разумное ограничение (не техническое, а политическое)
    password = password[:128]
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет пароль против хеша."""
    plain_password = plain_password[:128]  # Консистентность
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str | Any, expires_delta: timedelta | None = None) -> str:
    """Создаёт JWT access token."""
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "iat": datetime.now(timezone.utc)
    }
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict:
    """Декодирует JWT. Выбрасывает JWTError при проблемах."""
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])