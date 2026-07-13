"""Tests for authentication endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "auth-service"


@pytest.mark.anyio
async def test_register_user(client: AsyncClient):
    """Test user registration."""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "lawyer@example.com",
            "password": "securepassword123",
            "full_name": "Test Lawyer",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data
    assert data["message"] == "User registered successfully"


@pytest.mark.anyio
async def test_register_duplicate_email(client: AsyncClient):
    """Test duplicate email registration."""
    # Register first user
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "duplicate@example.com",
            "password": "securepassword123",
            "full_name": "First User",
        },
    )

    # Try to register with same email
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "duplicate@example.com",
            "password": "anotherpassword123",
            "full_name": "Second User",
        },
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


@pytest.mark.anyio
async def test_login_user(client: AsyncClient):
    """Test user login."""
    # Register user first
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "login@example.com",
            "password": "securepassword123",
            "full_name": "Login Test",
        },
    )

    # Login
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "securepassword123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "user" in data
    assert "tokens" in data
    assert "access_token" in data["tokens"]
    assert "refresh_token" in data["tokens"]
    assert data["user"]["email"] == "login@example.com"


@pytest.mark.anyio
async def test_login_invalid_password(client: AsyncClient):
    """Test login with invalid password."""
    # Register user first
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "wrongpass@example.com",
            "password": "correctpassword",
            "full_name": "Wrong Pass Test",
        },
    )

    # Try login with wrong password
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "wrongpass@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


@pytest.mark.anyio
async def test_password_reset_request(client: AsyncClient):
    """Test password reset request."""
    # Register user
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reset@example.com",
            "password": "securepassword123",
            "full_name": "Reset Test",
        },
    )

    # Request password reset
    response = await client.post(
        "/api/v1/auth/password-reset/request",
        json={"email": "reset@example.com"},
    )
    assert response.status_code == 200
    assert "If email exists" in response.json()["message"]


@pytest.mark.anyio
async def test_google_oauth_disabled(client: AsyncClient):
    """Test Google OAuth when disabled."""
    response = await client.get("/api/v1/auth/google/login")
    assert response.status_code == 400
    assert "not enabled" in response.json()["detail"]
