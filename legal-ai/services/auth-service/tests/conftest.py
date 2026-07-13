"""Test configuration and fixtures."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base
from app.main import app


@pytest.fixture
def anyio_backend():
    """AnyIO backend for async tests."""
    return "asyncio"


@pytest.fixture
async def async_session() -> AsyncSession:
    """Create a test database session."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest.fixture
async def client(async_session) -> AsyncClient:
    """Create a test client."""
    # Override the database dependency
    from app.database import get_db

    async def get_test_db():
        yield async_session

    app.dependency_overrides[get_db] = get_test_db

    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c
