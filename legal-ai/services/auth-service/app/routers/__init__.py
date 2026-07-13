"""Auth service routers package."""

from app.routers.auth import router as auth_router
from app.routers.google_oauth import router as google_oauth_router
from app.routers.users import router as users_router

__all__ = ["auth_router", "users_router", "google_oauth_router"]
