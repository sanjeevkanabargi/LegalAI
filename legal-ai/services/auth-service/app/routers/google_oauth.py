"""Google OAuth router (future-ready placeholder)."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import settings

router = APIRouter(prefix="/api/v1/auth/google", tags=["google-oauth"])


@router.get("/login")
async def google_login() -> dict[str, str]:
    """
    Initiate Google OAuth login flow.

    This endpoint redirects to Google OAuth consent screen.
    Currently a placeholder for future implementation.
    """
    if not settings.google_oauth.enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google OAuth is not enabled",
        )

    # TODO: Implement Google OAuth flow
    # This would typically redirect to Google's OAuth consent screen
    # with the appropriate client_id and redirect_uri
    return {
        "message": "Google OAuth not yet implemented",
        "client_id": settings.google_oauth.client_id,
        "redirect_uri": settings.google_oauth.redirect_uri,
    }


@router.get("/callback")
async def google_callback(code: str) -> dict[str, Any]:
    """
    Handle Google OAuth callback.

    This endpoint handles the OAuth callback after user consent.
    Currently a placeholder for future implementation.
    """
    if not settings.google_oauth.enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google OAuth is not enabled",
        )

    # TODO: Exchange code for tokens, get user info, create/login user
    return {
        "message": "Google OAuth callback received",
        "code": code,
    }