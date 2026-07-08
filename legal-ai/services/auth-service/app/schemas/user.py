"""User schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserResponse(BaseModel):
    """User response schema."""

    id: str
    email: str
    full_name: Optional[str] = None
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

    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None