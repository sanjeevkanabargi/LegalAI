# Auth Service Module

## Purpose

Handles user authentication, authorization, and session management. Implements JWT-based authentication with support for email/password and Google OAuth.

## Responsibilities

1. **User Registration**: Sign up with email/password
2. **User Authentication**: Login, token generation
3. **JWT Management**: Token creation, validation, refresh
4. **Google OAuth**: OAuth 2.0 flow with Google
5. **Password Security**: Hashing and validation with bcrypt
6. **Session Management**: Token blacklist for logout

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/signup` | User registration |
| POST | `/login` | Email/password login |
| POST | `/refresh` | Token refresh |
| POST | `/verify` | Token verification |
| POST | `/logout` | Token invalidation |
| GET | `/auth/google` | Google OAuth redirect |
| GET | `/auth/google/callback` | OAuth callback handler |

### Request/Response Models

```python
# Signup
class SignupRequest(BaseModel):
    email: str
    password: str

# Login
class LoginRequest(BaseModel):
    email: str
    password: str

# Token response
{
    "access_token": "string",
    "refresh_token": "string",
    "token_type": "bearer",
    "expires_in": int
}
```

## Internal Services

### Core Modules

| File | Purpose |
|------|---------|
| `database.py` | SQLAlchemy async database setup |
| `routers/auth.py` | Auth routes (login, signup, etc.) |
| `routers/google_oauth.py` | Google OAuth routes |
| `routers/users.py` | User management routes |

### Database

Uses SQLAlchemy with Alembic migrations. See `.ai/database.md` for schema details.

## Dependencies

```mermaid
graph LR
    AUTH --> POSTGRES
    AUTH --> REDIS
```

| Service | Purpose |
|---------|---------|
| PostgreSQL | User and session storage |
| Redis | Token blacklist for logout |

## Configuration

```python
class Settings:
    service: ServiceConfig
    database: DatabaseConfig
    jwt: JWTConfig
    google_oauth: GoogleOAuthConfig
    redis_url: str
```

### Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `DATABASE_URL` | Yes | - |
| `REDIS_URL` | No | `redis://localhost:6379` |
| `JWT_SECRET_KEY` | Yes | - |
| `JWT_ALGORITHM` | No | `HS256` |
| `JWT_ACCESS_EXPIRE_MINUTES` | No | `30` |
| `GOOGLE_CLIENT_ID` | No | - |
| `GOOGLE_CLIENT_SECRET` | No | - |

## Common Workflows

### Login Flow

```mermaid
sequenceDiagram
    participant CLIENT
    participant AUTH
    participant DB

    CLIENT->>AUTH: POST /login {email, password}
    AUTH->>DB: Query user by email
    DB-->>AUTH: User record + password hash
    AUTH->>AUTH: Verify password (bcrypt)
    AUTH->>AUTH: Generate access_token + refresh_token
    AUTH-->>CLIENT: {access_token, refresh_token}
```

### Google OAuth Flow

```mermaid
sequenceDiagram
    participant CLIENT
    participant AUTH
    participant GOOGLE
    participant DB

    CLIENT->>AUTH: GET /auth/google
    AUTH-->>CLIENT: Redirect to Google
    CLIENT->>GOOGLE: OAuth login
    GOOGLE->>AUTH: GET /auth/google/callback {code}
    AUTH->>GOOGLE: Exchange code for user info
    GOOGLE-->>AUTH: User profile
    AUTH->>DB: Upsert user
    AUTH->>AUTH: Generate tokens
    AUTH-->>CLIENT: Redirect with tokens
```

## Known Limitations

1. No user role management implemented yet
2. No multi-factor authentication
3. No account recovery/password reset flow

## Future Improvements

1. Implement RBAC (Role-Based Access Control)
2. Add MFA support
3. Password reset functionality