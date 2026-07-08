"""Authentication request/response schemas."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Login request schema."""

    email: EmailStr
    password: str = Field(..., min_length=8)


class RegisterRequest(BaseModel):
    """User registration request schema."""

    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=1, max_length=255)


class TokenResponse(BaseModel):
    """Token response schema."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class LoginResponse(BaseModel):
    """Login response schema."""

    user: dict[str, Any]
    tokens: TokenResponse


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str


class PasswordResetRequest(BaseModel):
    """Password reset request schema."""

    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation schema."""

    token: str
    new_password: str = Field(..., min_length=8)


class InviteCreate(BaseModel):
    """Invite user request schema."""

    email: EmailStr
    role: str = "lawyer"


class InviteResponse(BaseModel):
    """Invite response schema."""

    id: str
    email: str
    role: str
    expires_at: datetime
    is_used: bool

    class Config:
        orm_mode = True


class AuditLogResponse(BaseModel):
    """Audit log response schema."""

    id: str
    action: str
    resource: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    class Config:
        orm_mode = True