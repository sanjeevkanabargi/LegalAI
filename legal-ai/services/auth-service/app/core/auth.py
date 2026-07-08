"""Core authentication functions for JWT and password handling."""

import secrets
from datetime import datetime, timedelta
from typing import Any

from jose import jwt
from passlib.context import CryptContext

from app.config import settings
from app.models import User

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def generate_token() -> str:
    """Generate a secure random token."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Create a hash of a token for storage."""
    return pwd_context.hash(token)


def create_access_token(user: User, roles: list[str]) -> str:
    """Create a JWT access token for a user."""
    expires_delta = timedelta(minutes=settings.jwt.access_token_expire_minutes)
    expire = datetime.utcnow() + expires_delta

    to_encode = {
        "sub": user.id,
        "email": user.email,
        "roles": roles,
        "aud": settings.jwt.audience,
        "iss": settings.jwt.issuer,
        "exp": expire,
        "iat": datetime.utcnow(),
    }

    return jwt.encode(
        to_encode, settings.jwt.secret_key, algorithm=settings.jwt.algorithm
    )


def create_refresh_token(user: User) -> str:
    """Create a JWT refresh token for a user."""
    expires_delta = timedelta(days=settings.jwt.refresh_token_expire_days)
    expire = datetime.utcnow() + expires_delta

    to_encode = {
        "sub": user.id,
        "email": user.email,
        "type": "refresh",
        "aud": settings.jwt.audience,
        "iss": settings.jwt.issuer,
        "exp": expire,
        "iat": datetime.utcnow(),
    }

    return jwt.encode(
        to_encode, settings.jwt.secret_key, algorithm=settings.jwt.algorithm
    )


async def authenticate_user(
    email: str, password: str, db_session
) -> User | None:
    """Authenticate a user with email and password."""
    from sqlalchemy import select

    result = await db_session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not user.hashed_password:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user