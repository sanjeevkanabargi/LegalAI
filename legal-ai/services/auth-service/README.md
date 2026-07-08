# LegalAI Auth Service

Authentication and authorization service with JWT, RBAC, and OAuth support.

## Features

- **JWT Authentication** - Access and refresh token-based authentication
- **Refresh Token** - Secure token refresh with revocation support
- **RBAC (Role-Based Access Control)** - Admin, Lawyer, Paralegal, Client roles
- **Google OAuth** - Future-ready OAuth integration (disabled by default)
- **Password Reset** - Secure password reset flow with expiring tokens
- **User Registration** - Email-based user registration with email verification
- **Invite Users** - Admin-only user invitation system
- **Audit Logs** - Track all authentication-related actions
- **PostgreSQL** - SQLAlchemy async ORM with Alembic migrations

## API Endpoints

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/register` | POST | Register a new user |
| `/api/v1/auth/login` | POST | Login with email/password |
| `/api/v1/auth/refresh` | POST | Refresh access token |
| `/api/v1/auth/logout` | POST | Logout and revoke tokens |
| `/api/v1/auth/password-reset/request` | POST | Request password reset |
| `/api/v1/auth/password-reset/confirm` | POST | Confirm password reset |
| `/api/v1/auth/invite` | POST | Invite a new user (admin only) |
| `/api/v1/auth/me` | GET | Get current user profile |
| `/api/v1/auth/audit-logs` | GET | Get user audit logs |

### User Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/users/` | GET | List all users (admin only) |
| `/api/v1/users/{user_id}` | GET | Get user by ID |
| `/api/v1/users/me` | GET | Get current user |
| `/api/v1/users/{user_id}` | DELETE | Delete user (admin only) |

### Google OAuth

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/google/login` | GET | Initiate Google OAuth flow |
| `/api/v1/auth/google/callback` | GET | Handle OAuth callback |

## Roles

- **admin** - Full access to all features including user management and invitations
- **lawyer** - Default role for registered users, full access to legal features
- **paralegal** - Limited access to legal features
- **client** - Read-only access to assigned cases

## Environment Variables

```bash
# JWT Configuration
JWT_SECRET_KEY=your-secret-key-here

# Google OAuth (optional)
GOOGLE_OAUTH_CLIENT_ID=your-client-id
GOOGLE_OAUTH_CLIENT_SECRET=your-client-secret

# Database
DATABASE_URL=postgresql://legalai:legalai@localhost:5432/legalai

# Redis
REDIS_URL=redis://localhost:6379
```

## Development

```bash
# Install dependencies
pip install -e ".[dev]"

# Run migrations
alembic upgrade head

# Create migration
alembic revision --autogenerate -m "description"

# Run tests
pytest --cov=app --cov-report=html
```

## Docker

```bash
# Build
docker build -f ../../docker/services.Dockerfile -t auth-service .

# Run
docker run -p 8001:8001 auth-service