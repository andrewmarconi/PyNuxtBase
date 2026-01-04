# Quick Start Guide: Backend Core Infrastructure

**Feature**: 003-backend-core
**Date**: 2026-01-03

## Overview

This guide will help you set up and test the Backend Core Infrastructure, which provides:
- Django + FastAPI hybrid backend
- User model with UUID primary keys
- Role-based access control (admin, staff, user)
- Django admin interface at `/cp`
- REST API at `/api/v1`

## Prerequisites

Before starting, ensure you have:

- ✅ Python 3.12 installed
- ✅ `uv` package manager installed ([installation guide](https://github.com/astral-sh/uv))
- ✅ PostgreSQL 17 running (from 002-database-foundation)
- ✅ `.env` file configured at repository root

### Check Prerequisites

```bash
# Check Python version
python --version  # Should be 3.12.x

# Check uv
uv --version

# Check PostgreSQL
docker ps | grep postgres  # Should show running container
```

## Installation

### 1. Navigate to Backend Directory

```bash
cd src/backend
```

### 2. Install Dependencies

```bash
# Create virtual environment (if not exists)
uv venv

# Activate virtual environment
source .venv/bin/activate  # On macOS/Linux
# OR
.venv\Scripts\activate  # On Windows

# Install all dependencies
uv pip install -r requirements.txt
```

**Expected dependencies**:
- Django 6.0
- FastAPI 0.115+
- uvicorn (with standard extras)
- psycopg (binary)
- pydantic 2.x
- SQLAlchemy 2.x
- pytest and testing tools

### 3. Configure Django Settings

The Django settings should already be configured for UUID support. Verify `src/backend/app/django_app/settings.py` includes:

```python
# User model configuration
AUTH_USER_MODEL = 'users.User'

# Database (from environment)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'pynuxtbase'),
        'USER': os.getenv('DB_USER', 'pynuxtbase'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'password'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
```

### 4. Run Database Migrations

```bash
# Create migrations for the User model
uv run python manage.py makemigrations users

# Apply migrations
uv run python manage.py migrate
```

**Expected output**:
```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions, users
Running migrations:
  Applying users.0001_initial... OK
```

### 5. Create Superuser

Create an admin account to access the Django admin interface:

```bash
uv run python manage.py createsuperuser
```

**Interactive prompts**:
```
Username: admin
Email: admin@pynuxtbase.local
Name: System Administrator
Password: ********
Password (again): ********
Superuser created successfully.
```

## Running the Backend

### Start the Server

```bash
# From src/backend directory
uv run python main.py
```

**Expected output**:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

The backend is now running with:
- **Django Admin**: http://localhost:8000/cp/admin/
- **FastAPI Docs**: http://localhost:8000/api/docs
- **FastAPI ReDoc**: http://localhost:8000/api/redoc
- **API Health**: http://localhost:8000/api/v1/health

### Development Mode

For automatic reloading during development:

```bash
# Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Testing the Implementation

### 1. Access Django Admin

1. Navigate to http://localhost:8000/cp/admin/
2. Log in with superuser credentials
3. Verify you see the "Users" section
4. Click "Users" to view user list
5. Click "Add User" to create a new user

**Test creating a user**:
- Username: `testuser`
- Email: `testuser@example.com`
- Name: `Test User`
- Password: `TestPass123!`
- Is active: ✓ (checked)
- Is staff: ☐ (unchecked)
- Is superuser: ☐ (unchecked)

Click "Save" and verify the user appears in the list.

### 2. Test API Endpoints

#### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

**Expected response**:
```json
{
  "status": "ok",
  "timestamp": "2026-01-03T12:00:00Z",
  "database": "connected"
}
```

#### List Users (requires authentication - will implement in Phase 3)

For now, test the endpoint structure:

```bash
curl -X GET http://localhost:8000/api/v1/users
```

**Expected response** (without auth):
```json
{
  "detail": "Authentication credentials were not provided.",
  "error_code": "NOT_AUTHENTICATED"
}
```

#### Create User via API

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "apiuser",
    "email": "apiuser@example.com",
    "name": "API User",
    "password": "ApiPass123!",
    "is_active": true
  }'
```

**Expected response**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440003",
  "username": "apiuser",
  "email": "apiuser@example.com",
  "name": "API User",
  "avatar": null,
  "is_active": true,
  "role": "user",
  "role_display": "Regular User",
  "created_at": "2026-01-03T12:00:00Z",
  "updated_at": "2026-01-03T12:00:00Z",
  "last_login": null
}
```

#### Get User by ID

```bash
# Replace {user_id} with actual UUID from previous response
curl -X GET http://localhost:8000/api/v1/users/550e8400-e29b-41d4-a716-446655440003
```

#### Update User

```bash
curl -X PUT http://localhost:8000/api/v1/users/550e8400-e29b-41d4-a716-446655440003 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "API User (Updated)",
    "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=apiuser"
  }'
```

#### Delete User

```bash
curl -X DELETE http://localhost:8000/api/v1/users/550e8400-e29b-41d4-a716-446655440003
```

**Expected response**: HTTP 204 No Content

### 3. Verify Data Consistency

Test that changes made through the admin interface are visible via API and vice versa:

1. **Create user via admin** → Verify via API GET request
2. **Create user via API** → Verify in admin interface
3. **Update user via admin** → Verify changes via API
4. **Delete user via API** → Verify removed from admin

### 4. Test RBAC

#### Test Role Computation

```bash
# Create admin user
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "adminuser",
    "email": "adminuser@example.com",
    "name": "Admin User",
    "password": "AdminPass123!",
    "is_staff": true,
    "is_superuser": true
  }'
```

**Expected**: `"role": "admin"`

```bash
# Create staff user
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "staffuser",
    "email": "staffuser@example.com",
    "name": "Staff User",
    "password": "StaffPass123!",
    "is_staff": true,
    "is_superuser": false
  }'
```

**Expected**: `"role": "staff"`

```bash
# Create regular user
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "regularuser",
    "email": "regularuser@example.com",
    "name": "Regular User",
    "password": "RegularPass123!"
  }'
```

**Expected**: `"role": "user"`

### 5. Test Error Handling

#### Duplicate Email

```bash
# Try to create user with existing email
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "duplicate",
    "email": "testuser@example.com",
    "name": "Duplicate User",
    "password": "DuplicatePass123!"
  }'
```

**Expected response**: HTTP 409 Conflict
```json
{
  "detail": "A user with that email already exists.",
  "error_code": "DUPLICATE_EMAIL"
}
```

#### Invalid Email Format

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "invalid",
    "email": "not-an-email",
    "name": "Invalid User",
    "password": "InvalidPass123!"
  }'
```

**Expected response**: HTTP 400 Bad Request
```json
{
  "detail": "Validation error",
  "error_code": "VALIDATION_ERROR",
  "field_errors": {
    "email": ["Enter a valid email address."]
  }
}
```

#### Missing Required Field

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "incomplete",
    "email": "incomplete@example.com"
  }'
```

**Expected response**: HTTP 400 Bad Request
```json
{
  "detail": "Validation error",
  "error_code": "VALIDATION_ERROR",
  "field_errors": {
    "name": ["This field is required."],
    "password": ["This field is required."]
  }
}
```

#### Non-existent User

```bash
curl -X GET http://localhost:8000/api/v1/users/00000000-0000-0000-0000-000000000000
```

**Expected response**: HTTP 404 Not Found
```json
{
  "detail": "User not found.",
  "error_code": "USER_NOT_FOUND"
}
```

## Running Tests

### Run All Tests

```bash
# From src/backend directory
pytest
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/ -k "test_user_model"

# Integration tests
pytest tests/ -k "test_api"

# Admin tests
pytest tests/ -k "test_admin"
```

### Run with Coverage

```bash
pytest --cov=app --cov-report=html --cov-report=term
```

View coverage report at `htmlcov/index.html`.

### Expected Test Results

```
========================= test session starts =========================
collected 25 items

tests/test_user_model.py::test_create_user PASSED                [ 4%]
tests/test_user_model.py::test_unique_email PASSED               [ 8%]
tests/test_user_model.py::test_unique_username PASSED            [12%]
tests/test_user_model.py::test_get_role_admin PASSED             [16%]
tests/test_user_model.py::test_get_role_staff PASSED             [20%]
tests/test_user_model.py::test_get_role_user PASSED              [24%]
tests/test_admin.py::test_admin_user_list PASSED                 [28%]
tests/test_admin.py::test_admin_user_create PASSED               [32%]
tests/test_admin.py::test_admin_user_update PASSED               [36%]
tests/test_admin.py::test_admin_user_delete PASSED               [40%]
tests/test_api_users.py::test_health_check PASSED                [44%]
tests/test_api_users.py::test_list_users PASSED                  [48%]
tests/test_api_users.py::test_create_user PASSED                 [52%]
tests/test_api_users.py::test_get_user PASSED                    [56%]
tests/test_api_users.py::test_update_user PASSED                 [60%]
tests/test_api_users.py::test_delete_user PASSED                 [64%]
tests/test_api_users.py::test_duplicate_email PASSED             [68%]
tests/test_api_users.py::test_duplicate_username PASSED          [72%]
tests/test_api_users.py::test_invalid_email PASSED               [76%]
tests/test_api_users.py::test_missing_required_fields PASSED     [80%]
tests/test_api_users.py::test_user_not_found PASSED              [84%]
tests/test_api_users.py::test_consistency_admin_api PASSED       [88%]
tests/test_api_users.py::test_concurrent_requests PASSED         [92%]
tests/test_api_users.py::test_pagination PASSED                  [96%]
tests/test_api_users.py::test_role_filtering PASSED             [100%]

========================= 25 passed in 5.42s ==========================
```

## Interactive API Documentation

### Swagger UI

Navigate to http://localhost:8000/api/docs for interactive API documentation.

**Features**:
- Browse all endpoints
- View request/response schemas
- Try out API calls directly from browser
- See example requests and responses

### ReDoc

Navigate to http://localhost:8000/api/redoc for alternative documentation view.

**Features**:
- Clean, readable documentation
- Search functionality
- Example code in multiple languages
- Schema explorer

## Django Shell Testing

### Access Django Shell

```bash
uv run python manage.py shell
```

### Test User Model

```python
from app.django_app.apps.users.models import User

# Create user
user = User.objects.create_user(
    username='shelluser',
    email='shelluser@example.com',
    name='Shell User',
    password='ShellPass123!'
)

# Test role methods
print(user.get_role())  # Output: 'user'
print(user.is_admin())  # Output: False
print(user.has_staff_access())  # Output: False

# Promote to staff
user.is_staff = True
user.save()
print(user.get_role())  # Output: 'staff'

# Promote to admin
user.is_superuser = True
user.save()
print(user.get_role())  # Output: 'admin'
print(user.get_role_display())  # Output: 'Administrator'

# Query users
all_users = User.objects.all()
admins = User.objects.filter(is_superuser=True)
active_users = User.objects.filter(is_active=True)
```

## Database Inspection

### Using PostgreSQL CLI

```bash
# Connect to database
docker exec -it pynuxtbase-postgres psql -U pynuxtbase

# List tables
\dt

# Describe users table
\d users

# Query users
SELECT id, username, email, name, is_staff, is_superuser FROM users;

# Check indexes
\di users*

# Exit
\q
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Error

```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Restart PostgreSQL
docker restart pynuxtbase-postgres

# Verify .env DATABASE_URL
cat ../../.env | grep DATABASE_URL
```

### Import Errors

```bash
# Reinstall dependencies
uv pip install --force-reinstall -r requirements.txt

# Clear Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
```

### Migration Issues

```bash
# Reset migrations (DANGER: deletes data)
uv run python manage.py migrate users zero
uv run python manage.py migrate

# Or drop and recreate database
docker exec -it pynuxtbase-postgres psql -U pynuxtbase -c "DROP DATABASE pynuxtbase;"
docker exec -it pynuxtbase-postgres psql -U pynuxtbase -c "CREATE DATABASE pynuxtbase;"
uv run python manage.py migrate
```

## Next Steps

After verifying the backend core is working:

1. **Phase 3**: Implement JWT authentication system
2. **Phase 4**: Build Nuxt frontend foundation
3. **Phase 5**: Integrate frontend authentication with backend
4. **Phase 6**: Complete Django admin configuration

## Useful Commands Reference

```bash
# Backend management
uv run python main.py                          # Start server
uv run python manage.py migrate                # Run migrations
uv run python manage.py createsuperuser        # Create admin
uv run python manage.py shell                  # Django shell

# Testing
uv run pytest                                  # Run all tests
uv run pytest --cov=app                       # Run with coverage
uv run pytest -v -s                           # Verbose output

# Database
uv run python manage.py dbshell                # PostgreSQL shell
uv run python manage.py showmigrations         # List migrations
uv run python manage.py sqlmigrate users 0001  # Show migration SQL

# Development
uv run uvicorn main:app --reload              # Auto-reload server
uv run python manage.py check                 # Check for issues
uv run python manage.py makemigrations --dry-run  # Preview migrations
```

## API Testing with HTTPie

If you prefer `httpie` over `curl`:

```bash
# Install httpie
pip install httpie

# Health check
http GET :8000/api/v1/health

# Create user
http POST :8000/api/v1/users \
  username=httpuser \
  email=httpuser@example.com \
  name="HTTP User" \
  password=HttpPass123!

# Get user
http GET :8000/api/v1/users/{user_id}

# Update user
http PUT :8000/api/v1/users/{user_id} \
  name="HTTP User Updated"

# Delete user
http DELETE :8000/api/v1/users/{user_id}
```

## Support

For issues or questions:
- Check the [research.md](research.md) for implementation details
- Review the [data-model.md](data-model.md) for schema information
- Refer to the [API contract](contracts/api.yaml) for endpoint specifications
- Run tests with `-vv` flag for detailed output
