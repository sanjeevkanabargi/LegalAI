"""Authentication router with JWT, registration, and password reset."""

from datetime import datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import JWTError, jwt
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core import (
    authenticate_user,
    create_access_token,
    create_refresh_token,
    generate_token,
    hash_password,
    hash_token,
)
from app.database import get_db
from app.models import AuditLog, InviteToken, PasswordResetToken, RefreshToken, Role, User

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current user from JWT token."""
    from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

    credentials: HTTPAuthorizationCredentials | None = await HTTPBearer().__call__(request)
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt.secret_key,
            algorithms=[settings.jwt.algorithm],
            audience=settings.jwt.audience,
            issuer=settings.jwt.issuer,
        )
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    return user


async def log_audit(
    db: AsyncSession,
    user_id: str,
    action: str,
    resource: str | None = None,
    request: Request | None = None,
) -> None:
    """Log an audit event."""
    audit = AuditLog(
        id=generate_token(),
        user_id=user_id,
        action=action,
        resource=resource,
        ip_address=request.client.host if request and request.client else None,
        user_agent=request.headers.get("user-agent") if request else None,
    )
    db.add(audit)
    await db.commit()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: Request,
    user_in: "RegisterRequest",
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Register a new user."""
    from app.schemas import RegisterRequest

    # Check if user already exists
    result = await db.execute(select(User).where(User.email == user_in.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    # Create user
    user = User(
        id=generate_token(),
        email=user_in.email,
        hashed_password=hash_password(user_in.password),
        full_name=user_in.full_name,
    )
    db.add(user)
    await db.flush()

    # Assign default lawyer role
    result = await db.execute(select(Role).where(Role.name == "lawyer"))
    lawyer_role = result.scalar_one_or_none()
    if lawyer_role:
        user.roles.append(lawyer_role)

    await db.commit()
    await log_audit(db, user.id, "register", request=request)

    return {"message": "User registered successfully", "user_id": user.id}


@router.post("/login", response_model="LoginResponse")
async def login(
    request: Request,
    login_in: "LoginRequest",
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Login with email and password."""
    from app.schemas import LoginRequest, LoginResponse

    user = await authenticate_user(login_in.email, login_in.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Get user roles
    roles = [role.name for role in user.roles]

    # Create tokens
    access_token = create_access_token(user, roles)
    refresh_token = create_refresh_token(user)

    # Store refresh token
    refresh = RefreshToken(
        id=generate_token(),
        user_id=user.id,
        token_hash=hash_token(refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=settings.jwt.refresh_token_expire_days),
    )
    db.add(refresh)
    user.last_login_at = datetime.utcnow()
    await db.commit()

    await log_audit(db, user.id, "login", request=request)

    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "roles": roles,
        },
        "tokens": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.jwt.access_token_expire_minutes * 60,
        },
    }


@router.post("/refresh", response_model="TokenResponse")
async def refresh(
    request: Request,
    refresh_in: "RefreshTokenRequest",
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Refresh access token using refresh token."""
    from app.schemas import TokenResponse

    try:
        payload = jwt.decode(
            refresh_in.refresh_token,
            settings.jwt.secret_key,
            algorithms=[settings.jwt.algorithm],
            audience=settings.jwt.audience,
            issuer=settings.jwt.issuer,
        )
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type"
            )
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    # Verify refresh token exists and is not revoked
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked.is_(False),
        )
    )
    stored_token = result.scalar_one_or_none()
    if not stored_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token not found"
        )

    # Get user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive"
        )

    roles = [role.name for role in user.roles]
    access_token = create_access_token(user, roles)

    await log_audit(db, user_id, "refresh", request=request)

    return {
        "access_token": access_token,
        "refresh_token": refresh_in.refresh_token,
        "token_type": "bearer",
        "expires_in": settings.jwt.access_token_expire_minutes * 60,
    }


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    refresh_in: "RefreshTokenRequest",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Logout user by revoking refresh token."""
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == current_user.id,
            RefreshToken.is_revoked.is_(False),
        )
    )
    tokens = result.scalars().all()
    for token in tokens:
        token.is_revoked = True
    await db.commit()
    await log_audit(db, current_user.id, "logout", request=request)


@router.post("/password-reset/request")
async def password_reset_request(
    request: Request,
    reset_in: "PasswordResetRequest",
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    """Request password reset."""
    from app.schemas import PasswordResetRequest

    result = await db.execute(select(User).where(User.email == reset_in.email))
    user = result.scalar_one_or_none()

    if user:
        # Create reset token
        reset = PasswordResetToken(
            id=generate_token(),
            user_id=user.id,
            token_hash=hash_token(generate_token()),
            expires_at=datetime.utcnow()
            + timedelta(hours=settings.password_reset.token_expire_hours),
        )
        db.add(reset)
        await db.commit()
        # In production, send email with reset link
        logger.info(f"Password reset token created for user {user.email}")

    # Always return success to prevent email enumeration
    return {"message": "If email exists, reset link has been sent"}


@router.post("/password-reset/confirm")
async def password_reset_confirm(
    request: Request,
    reset_in: "PasswordResetConfirm",
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    """Confirm password reset with token."""
    from app.schemas import PasswordResetConfirm

    # This would validate the token hash in production
    # For simplicity, we'll mark all tokens as used
    result = await db.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == hash_token(reset_in.token),
            PasswordResetToken.is_used.is_(False),
            PasswordResetToken.is_revoked.is_(False),
            PasswordResetToken.expires_at > datetime.utcnow(),
        )
    )
    reset_token = result.scalar_one_or_none()

    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token"
        )

    # Update password
    result = await db.execute(select(User).where(User.id == reset_token.user_id))
    user = result.scalar_one_or_none()
    if user:
        user.hashed_password = hash_password(reset_in.new_password)
        reset_token.is_used = True
        await db.commit()
        await log_audit(db, user.id, "password_reset", request=request)

    return {"message": "Password reset successfully"}


@router.post("/invite", response_model="InviteResponse")
async def invite_user(
    request: Request,
    invite_in: "InviteCreate",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> InviteToken:
    """Invite a new user (admin only)."""
    from app.schemas import InviteCreate, InviteResponse

    # Check if user has admin role (RBAC)
    roles = [role.name for role in current_user.roles]
    if "admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required"
        )

    # Check if email already exists
    result = await db.execute(select(User).where(User.email == invite_in.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    invite = InviteToken(
        id=generate_token(),
        email=invite_in.email,
        invited_by_user_id=current_user.id,
        token_hash=hash_token(generate_token()),
        expires_at=datetime.utcnow() + timedelta(days=7),
        invited_role=invite_in.role,
    )
    db.add(invite)
    await db.commit()
    await log_audit(
        db, current_user.id, "invite_user", f"email:{invite_in.email}", request
    )

    return invite


@router.get("/me", response_model="UserResponse")
async def get_me(
    current_user: User = Depends(get_current_user),
) -> User:
    """Get current user profile."""
    from app.schemas import UserResponse

    return current_user


@router.get("/audit-logs", response_model=list["AuditLogResponse"])
async def get_audit_logs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AuditLog]:
    """Get audit logs for current user."""
    result = await db.execute(
        select(AuditLog).where(AuditLog.user_id == current_user.id).limit(100)
    )
    return result.scalars().all()