"""User schemas."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserResponse(BaseModel):
    """User response schema."""

    id: str
    email: str
    full_name: str | None = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    roles: list[str] = []

    class Config:
        orm_mode = True


class UserCreate(BaseModel):
    """User create schema (admin invitation)."""

    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    role: str = "lawyer"


class UserUpdate(BaseModel):
    """User update schema."""

    full_name: str | None = Field(None, min_length=1, max_length=255)
    is_active: bool | None = None
    is_verified: bool | None = None
