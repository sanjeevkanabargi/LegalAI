"""User management router."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User

router = APIRouter(prefix="/api/v1/users", tags=["users"])


async def get_current_user(
    request: Any,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current user from JWT token."""
    from app.routers.auth import get_current_user as _get_current_user

    return await _get_current_user(request, db)


@router.get("/", response_model=list[dict[str, Any]])
async def list_users(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
) -> list[User]:
    """List all users (admin only)."""
    roles = [role.name for role in current_user.roles]
    if "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required"
        )

    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


@router.get("/{user_id}", response_model=dict[str, Any])
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get a specific user by ID."""
    # Users can view their own profile, admins can view any
    roles = [role.name for role in current_user.roles]
    if current_user.id != user_id and "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized"
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@router.get("/me", response_model=dict[str, Any])
async def get_me(
    current_user: User = Depends(get_current_user),
) -> User:
    """Get current user profile."""
    return current_user


def update_roles(
    current_user: User, user_id: str, new_roles: list[str], db: AsyncSession
) -> None:
    """Update user roles (admin only)."""
    roles = [role.name for role in current_user.roles]
    if "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required"
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a user (admin only)."""
    roles = [role.name for role in current_user.roles]
    if "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required"
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Soft delete - deactivate user
    user.is_active = False
    await db.commit()
