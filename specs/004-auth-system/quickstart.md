# Quick Start Guide: Authentication System

**Feature**: 004-auth-system
**Date**: 2026-01-04

## Overview

This guide will help you set up and test the Authentication System, which provides:
- User registration with email validation
- JWT-based login with access and refresh tokens
- Token refresh without re-authentication
- Secure logout that invalidates sessions
- Password reset via email
- Account security with rate limiting

## Prerequisites

Before starting, ensure you have:

- Python 3.12 installed
- `uv` package manager installed
- PostgreSQL 17 running (from 002-database-foundation)
- Backend Core (003-backend-core) already running
- `.env` file configured at repository root

### Check Prerequisites

```bash
# Check Python version
python --version  # Should be 3.12.x

# Check uv
uv --version

# Check PostgreSQL
docker ps | grep postgres  # Should show running container

# Check backend is running
curl http://localhost:8000/api/v1/health
# Should return: {"status":"ok","database":"connected"}
```

## Installation

### 1. Navigate to Backend Directory

```bash
cd src/backend
```

### 2. Install Authentication Dependencies

Add to `requirements.txt`:
```txt
# Authentication
PyJWT>=2.9.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
```

Install:
```bash
uv pip install -r requirements.txt
```

### 3. Run Database Migrations

```bash
# Create migrations for auth models
uv run python manage.py makemigrations auth

# Apply migrations
uv run python manage.py migrate
```

**Expected output**:
```
Operations to perform:
  Apply all migrations: auth, contenttypes, sessions, users
Running migrations:
  Applying auth.0001_initial... OK
```

## Running the Backend

### Start the Server

```bash
# From src/backend directory
uv run python main.py
```

**Expected output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

The backend is now running with:
- **FastAPI Docs**: http://localhost:8000/api/docs
- **API Health**: http://localhost:8000/api/v1/health

## Testing the Implementation

### 1. Register a New User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "name": "New User",
    "password": "SecurePass123!"
  }'
```

**Expected response** (201 Created):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "newuser",
    "email": "newuser@example.com",
    "name": "New User",
    "role": "user",
    "is_active": true,
    "created_at": "2026-01-04T10:00:00Z"
  }
}
```

### 2. Login with Credentials

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "password": "SecurePass123!"
  }'
```

**Expected response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "newuser",
    "email": "newuser@example.com",
    "name": "New User",
    "role": "user",
    "is_active": true,
    "created_at": "2026-01-04T10:00:00Z"
  }
}
```

A `refresh_token` cookie is also set (httpOnly).

### 3. Access Protected Endpoint

```bash
# Replace {access_token} with the token from login
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer {access_token}"
```

**Expected response**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "newuser",
  "email": "newuser@example.com",
  "name": "New User",
  "role": "user",
  "is_active": true,
  "created_at": "2026-01-04T10:00:00Z"
}
```

### 4. Refresh Access Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  --cookie "refresh_token={refresh_token_from_cookie}"
```

**Expected response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900
}
```

### 5. Logout

```bash
curl -X POST http://localhost:8000/api/v1/auth/logout \
  -H "Authorization: Bearer {access_token}"
```

**Expected response** (200 OK):
```json
{
  "detail": "Successfully logged out"
}
```

### 6. Request Password Reset

```bash
curl -X POST http://localhost:8000/api/v1/auth/password/reset/request \
  -H "Content-Type: application/json" \
  -d '{"email": "newuser@example.com"}'
```

**Expected response** (200 OK):
```json
{
  "detail": "If an account exists, a password reset email has been sent."
}
```

**Note**: In development, check Mailpit at http://localhost:8025 for the reset email.

### 7. Confirm Password Reset

```bash
# Replace {reset_token} with the token from email
curl -X POST http://localhost:8000/api/v1/auth/password/reset/confirm \
  -H "Content-Type: application/json" \
  -d '{
    "token": "{reset_token}",
    "new_password": "NewSecurePass456!"
  }'
```

**Expected response** (200 OK):
```json
{
  "detail": "Password has been reset successfully."
}
```

### 8. Change Password (Authenticated)

```bash
curl -X POST http://localhost:8000/api/v1/auth/password/change \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "SecurePass123!",
    "new_password": "NewSecurePass456!"
  }'
```

**Expected response** (200 OK):
```json
{
  "detail": "Password changed successfully. All sessions have been invalidated."
}
```

### 9. Test Error Cases

#### Invalid Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "newuser", "password": "wrongpassword"}'
```

**Expected response** (401 Unauthorized):
```json
{
  "detail": "Invalid username or password",
  "error_code": "AUTH_INVALID_CREDENTIALS"
}
```

#### Expired Token

```bash
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer {expired_token}"
```

**Expected response** (401 Unauthorized):
```json
{
  "detail": "Token has expired",
  "error_code": "AUTH_TOKEN_EXPIRED"
}
```

#### Weak Password

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "name": "Test",
    "password": "123"
  }'
```

**Expected response** (400 Bad Request):
```json
{
  "detail": "Validation error",
  "error_code": "VALIDATION_ERROR",
  "field_errors": {
    "password": ["Password must be at least 8 characters."]
  }
}
```

## Testing Rate Limiting

### Failed Login Attempts

```bash
# Attempt 5 failed logins
for i in {1..5}; do
  curl -s -X POST http://localhost:8000/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"username": "testuser", "password": "wrongpassword"}' \
    | jq -r '.error_code'
done
```

After 5 failed attempts, subsequent attempts should return:
```json
{
  "detail": "Too many failed attempts. Please try again in 15 minutes.",
  "error_code": "AUTH_RATE_LIMITED"
}
```

## Interactive API Documentation

### Swagger UI

Navigate to http://localhost:8000/api/docs and expand the "authentication" and "password" sections.

### ReDoc

Navigate to http://localhost:8000/api/redoc for alternative documentation view.

## Troubleshooting

### Missing Dependencies

```bash
# Reinstall dependencies
uv pip install --force-reinstall -r requirements.txt
```

### Migration Issues

```bash
# Reset migrations (DANGER: deletes auth data)
uv run python manage.py migrate auth zero
uv run python manage.py migrate
```

### Token Validation Errors

Ensure JWT_SECRET_KEY is set in `.env`:
```bash
cat .env | grep JWT_SECRET_KEY
```

### Database Connection

```bash
# Verify database is running
docker ps | grep postgres

# Test connection
uv run python manage.py dbshell
```

## Useful Commands

```bash
# Backend management
uv run python main.py                          # Start server
uv run python manage.py makemigrations auth    # Create auth migrations
uv run python manage.py migrate                # Run migrations
uv run python manage.py shell                  # Django shell

# Testing
uv run pytest                                  # Run all tests
uv run pytest tests/test_auth.py               # Run auth tests
uv run pytest --cov=auth                       # Run with coverage

# Database
uv run python manage.py dbshell                # PostgreSQL shell
uv run python manage.py showmigrations auth    # List auth migrations
```

## Environment Variables

Add to `.env`:
```bash
# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Password Reset
PASSWORD_RESET_EXPIRE_HOURS=1
```

## Next Steps

After verifying authentication is working:

1. **Frontend Integration**: Implement `useAuth` composable in `src/frontend/composables/api/`
2. **Protected Routes**: Add auth guards to frontend pages
3. **Session Persistence**: Implement auto-refresh on page load
4. **Testing**: Write comprehensive tests for auth flows

## Support

For issues or questions:
- Check the [research.md](research.md) for technical decisions
- Review the [data-model.md](data-model.md) for schema information
- Refer to the [API contract](contracts/api.yaml) for endpoint specifications
