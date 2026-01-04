# Implementation Plan: Backend Core Infrastructure

**Branch**: `003-backend-core` | **Date**: 2026-01-03 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/003-backend-core/spec.md`

## Summary

Establish the backend core infrastructure by integrating Django ORM with FastAPI in a hybrid architecture. Django provides the admin interface (at `/cp`), database ORM, and migrations, while FastAPI handles high-performance async API endpoints (at `/api`). Both frameworks share a single PostgreSQL database connection through a unified entry point. Implement a User model with UUID primary keys and role-based access control (admin, staff, regular user) to enable secure user management through both the admin interface and API endpoints.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: Django 6.0 (latest stable), FastAPI 0.115+ (latest stable), SQLAlchemy 2.x (for FastAPI), psycopg[binary] 3.x, pydantic 2.x, uvicorn
**Storage**: PostgreSQL 17.x (already configured from 002-database-foundation)
**Testing**: pytest with pytest-django and pytest-asyncio
**Target Platform**: Linux/macOS server (Docker for PostgreSQL only)
**Project Type**: Web backend (Django + FastAPI hybrid)
**Performance Goals**: API endpoints respond within 500ms, handle 100+ concurrent requests
**Constraints**: Admin and API must share same database connection, no data inconsistency between interfaces
**Scale/Scope**: Foundation for multi-user system with RBAC, designed to scale to 10,000+ users

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Verify compliance with PyNuxtBase Constitution (.specify/memory/constitution.md):**

- [x] **Latest Stable Versions**: Using current versions from official sources (Django 6.0, FastAPI 0.115+, PostgreSQL 17)
- [x] **Strict Type Safety**: Python type hints with mypy strict mode
- [x] **Modern Full-Stack Architecture**: Django ORM + FastAPI hybrid backend (per constitution III)
- [ ] **JWT Authentication**: Not applicable for this feature (deferred to Phase 3: Authentication System)
- [x] **UUID Primary Keys**: User model uses UUID primary key (per constitution V)
- [ ] **Tailwind CSS-Only**: Not applicable (backend-only feature)
- [x] **No TDD Required**: Tests written after implementation
- [x] **Repository Structure**: Code in src/backend/ (app/django_app/ and app/api/)
- [x] **Python Environment**: Using uv for package management
- [x] **Code Quality**: Black, flake8, isort, mypy configured

**Gate Status**: ✅ PASSED - All applicable principles satisfied

## Project Structure

### Documentation (this feature)

```text
specs/003-backend-core/
├── plan.md              # This file
├── research.md          # Phase 0: Django-FastAPI integration patterns
├── data-model.md        # Phase 1: User model and RBAC schema
├── quickstart.md        # Phase 1: Setup and testing guide
├── contracts/           # Phase 1: API contracts
│   └── api.yaml        # OpenAPI spec for user endpoints
└── checklists/
    └── requirements.md  # Spec validation checklist
```

### Source Code (repository root)

```text
src/backend/
├── app/
│   ├── django_app/              # Django project
│   │   ├── __init__.py
│   │   ├── settings.py          # Django settings (updated for UUID, RBAC)
│   │   ├── urls.py              # Django URLs (admin at /cp)
│   │   ├── asgi.py              # Django ASGI application
│   │   ├── wsgi.py              # Django WSGI application
│   │   └── apps/
│   │       └── users/           # Users Django app
│   │           ├── __init__.py
│   │           ├── models.py    # User model with UUID + RBAC
│   │           ├── admin.py     # Django admin configuration
│   │           ├── apps.py      # App configuration
│   │           └── migrations/  # Django migrations
│   │               └── 0001_initial.py
│   │
│   └── api/                     # FastAPI application
│       ├── __init__.py
│       ├── main.py              # FastAPI app instance
│       ├── routers/
│       │   ├── __init__.py
│       │   └── users.py         # User endpoints (/api/v1/users)
│       ├── schemas/
│       │   ├── __init__.py
│       │   └── users.py         # Pydantic models for User
│       └── dependencies.py      # Shared dependencies (DB session)
│
├── main.py                      # Unified entry point (mounts both)
├── manage.py                    # Django management commands
├── requirements.txt             # Updated with Django + FastAPI deps
└── pyproject.toml               # Updated uv configuration

tests/
└── backend/
    ├── test_user_model.py       # User model tests
    ├── test_admin.py            # Admin interface tests
    └── test_api_users.py        # API endpoint tests
```

**Structure Decision**: Using hybrid web backend architecture per constitution. Django handles ORM, migrations, and admin interface. FastAPI handles async API endpoints. Both mounted in `main.py` using ASGI, sharing the same PostgreSQL database.

## Complexity Tracking

No constitutional violations. This feature follows the prescribed architecture from constitution principle III (Modern Full-Stack Architecture).

## Phase 0: Research & Decisions

### Research Questions

1. **Django + FastAPI Integration Pattern**: How to mount both frameworks in a single application with shared database access?
2. **Database Session Management**: How to share Django ORM across FastAPI endpoints without conflicts?
3. **User Model RBAC Implementation**: What Django fields/methods best implement role-based access control?
4. **Django Admin Customization**: How to configure admin interface for UUID-based models?
5. **API Versioning Strategy**: How to structure FastAPI routers for `/api/v1/` pattern?

### Research Output

See [research.md](research.md) for detailed findings and decisions.

## Phase 1: Design Artifacts

### Data Model

See [data-model.md](data-model.md) for complete schema including:
- User model with UUID primary key
- Role fields and permissions
- Timestamps (created_at, updated_at)
- Unique constraints on email and username
- Avatar field specification

### API Contracts

See [contracts/api.yaml](contracts/api.yaml) for OpenAPI specification of:
- GET /api/v1/users - List users
- POST /api/v1/users - Create user
- GET /api/v1/users/{id} - Get user by ID
- PUT /api/v1/users/{id} - Update user
- DELETE /api/v1/users/{id} - Delete user

### Quick Start

See [quickstart.md](quickstart.md) for:
- Installation steps
- Running the backend
- Accessing admin interface
- Testing API endpoints
- Running tests

## Implementation Phases

### Phase A: Django Setup and User Model

**Goal**: Implement User model with RBAC in Django

**Steps**:
1. Update Django settings for UUID support
2. Create users Django app structure
3. Implement User model with:
   - UUID primary key (id field)
   - Core fields (name, email, username, avatar)
   - RBAC fields (role, is_staff, is_superuser, is_active)
   - Timestamps (created_at, updated_at)
   - Unique constraints on email and username
4. Configure Django admin for User model
5. Create and run initial migration
6. Test User model in Django shell

**Output**: Working Django admin interface with User management

### Phase B: FastAPI Integration

**Goal**: Mount FastAPI alongside Django with shared database

**Steps**:
1. Create FastAPI app structure (app/api/)
2. Implement database session dependency for FastAPI
3. Create Pydantic schemas for User (UserCreate, UserUpdate, UserResponse)
4. Implement user API router with CRUD endpoints
5. Create main.py mounting both Django (at /cp) and FastAPI (at /api)
6. Configure logging for both frameworks
7. Test both interfaces are accessible

**Output**: Unified backend with admin at /cp and API at /api

### Phase C: API Endpoints and Testing

**Goal**: Implement and test all user management endpoints

**Steps**:
1. Implement GET /api/v1/users (list users with pagination)
2. Implement POST /api/v1/users (create user)
3. Implement GET /api/v1/users/{id} (get user by ID)
4. Implement PUT /api/v1/users/{id} (update user)
5. Implement DELETE /api/v1/users/{id} (delete user)
6. Add input validation and error handling
7. Write pytest tests for all endpoints
8. Test consistency between admin and API

**Output**: Fully functional user management API

### Phase D: Error Handling and Logging

**Goal**: Implement comprehensive error handling and logging

**Steps**:
1. Configure Python logging with appropriate levels
2. Add FastAPI exception handlers for common errors
3. Implement request/response logging middleware
4. Add database connection error handling
5. Create custom error response formats
6. Test error scenarios (malformed input, DB errors, etc.)

**Output**: Production-ready error handling and observability

## Testing Strategy

### Unit Tests (pytest)
- User model validation (unique constraints, required fields)
- RBAC permission checks
- Model method functionality

### Integration Tests (pytest-django + pytest-asyncio)
- API endpoint CRUD operations
- Admin interface operations
- Database constraint enforcement
- Error handling scenarios

### Manual Testing
- Create user via admin, verify via API
- Create user via API, verify via admin
- Update user via admin, check API response
- Delete user via API, verify removed from admin
- Test with invalid data (duplicate email, missing fields)
- Test concurrent requests

## Deployment Considerations

### Environment Variables

```bash
# Django settings
SECRET_KEY=<django-secret-key>
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (from 002-database-foundation)
DATABASE_URL=postgresql://user:password@localhost:5432/pynuxtbase

# Server
HOST=0.0.0.0
PORT=8000
```

### Running the Backend

```bash
# Development
cd src/backend
uv pip install -r requirements.txt
uv run python main.py

# Django migrations
uv run python manage.py makemigrations
uv run python manage.py migrate

# Create superuser for admin
uv run python manage.py createsuperuser
```

### Health Checks

- Django admin: http://localhost:8000/cp/admin/
- API docs: http://localhost:8000/api/docs
- API health: http://localhost:8000/api/health

## Dependencies Update

### requirements.txt additions

```txt
# Django
Django>=6.0,<7.0
psycopg[binary]>=3.1,<4.0

# FastAPI
fastapi>=0.115.0,<1.0.0
uvicorn[standard]>=0.30.0,<1.0.0
pydantic>=2.9,<3.0
pydantic-settings>=2.5,<3.0

# Database
SQLAlchemy>=2.0,<3.0
alembic>=1.13,<2.0  # For potential FastAPI migrations

# Development
pytest>=8.3,<9.0
pytest-django>=4.9,<5.0
pytest-asyncio>=0.24,<1.0
black>=24.0,<25.0
flake8>=7.1,<8.0
isort>=5.13,<6.0
mypy>=1.11,<2.0
```

## Success Criteria Validation

*Mapping plan back to spec.md success criteria:*

- **SC-001**: Admin interface allows user creation in under 1 minute ✓ (Django admin provides instant forms)
- **SC-002**: Changes visible in both interfaces immediately ✓ (Shared database ensures consistency)
- **SC-003**: API responds within 500ms ✓ (FastAPI async performance + simple CRUD queries)
- **SC-004**: Handles 100+ concurrent requests ✓ (FastAPI async + uvicorn workers)
- **SC-005**: All CRUD operations functional in admin ✓ (Django admin provides full CRUD)
- **SC-006**: Error messages diagnostic without logs ✓ (FastAPI exception handlers + Pydantic validation)
- **SC-007**: RBAC prevents unauthorized access 100% ✓ (Django permissions + field-level checks)
- **SC-008**: Logs capture sufficient detail ✓ (Request/response logging + structured logging)

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Django and FastAPI database connection conflicts | High | Use Django's database connection pooling; FastAPI accesses via Django ORM |
| UUID performance issues on large datasets | Medium | Ensure proper indexing; PostgreSQL native UUID type performs well |
| Admin interface and API data inconsistency | High | Share same database and ORM; comprehensive integration tests |
| Complex error scenarios not caught | Medium | Extensive error handling tests; monitor production logs |

## Next Steps

After this plan is approved:

1. Run `/speckit.tasks` to generate implementation tasks
2. Execute tasks in dependency order
3. Test after each phase
4. Update AGENTS.md with new technologies
5. Commit when feature is complete
