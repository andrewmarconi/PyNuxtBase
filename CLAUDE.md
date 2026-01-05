# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Architecture Overview

PyNuxtBase is a full-stack application with a **hybrid backend architecture**:

- **Frontend**: Nuxt 4 (Vue 3 + TypeScript) at `src/frontend/`
- **Backend**: Python 3.12 with Django ORM + FastAPI at `src/backend/`
- **Database**: PostgreSQL 17 (runs in Docker)

### Backend Architecture (Critical to Understand)

The backend uses a **unique hybrid pattern** combining Django and FastAPI in a single process:

1. **Single Entry Point** (`src/backend/main.py`):
   - FastAPI app mounted at `/api/*` for async REST endpoints
   - Django WSGI mounted at `/cp/*` for admin interface
   - Both frameworks share the same PostgreSQL database
   - Uvicorn serves both applications

2. **Django Responsibilities**:
   - Database models (`app/django_app/apps/*/models.py`)
   - Migrations (`python manage.py migrate`)
   - Admin interface at `/cp/admin`
   - ORM for database operations

3. **FastAPI Responsibilities**:
   - API endpoints (`app/api/routers/*.py`)
   - Async request handling
   - API documentation at `/api/docs`
   - Pydantic schemas for validation

4. **Shared Database Connection**:
   - Django manages the database schema
   - FastAPI imports Django models directly
   - All database operations use Django ORM (even in FastAPI routes)

### Frontend Architecture

- **Nuxt 4** with strict TypeScript and Tailwind CSS 4
- **Auto-imports**: Composables, components, and Vue APIs are auto-imported (don't manually import)
- **API Integration**: All API calls use composables from `app/composables/api/`
- **State Management**: Pinia stores in `app/store/`
- **Design System**: UI components in `app/components/ui/`

## Common Development Commands

### Infrastructure Services (Docker)

```bash
# Start all infrastructure (Postgres, Caddy, Mailpit)
cd docker && docker compose up -d

# Stop services
docker compose down

# View service logs
docker compose logs -f postgres
docker compose logs -f mailpit

# Database access
docker compose exec postgres psql -U pynuxtbase -d pynuxtbase
```

### Backend Development (Python + uv)

```bash
cd src/backend

# Create and activate virtual environment (REQUIRED: use uv, not venv)
uv venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Install dependencies
uv pip install -r requirements.txt

# Run Django migrations
python manage.py migrate

# Create Django superuser for /cp/admin
python manage.py createsuperuser

# Run development server (FastAPI + Django)
python main.py
# Server runs at http://localhost:8000
# - API docs: http://localhost:8000/api/docs
# - Admin: http://localhost:8000/cp/admin

# Code quality checks
black .                    # Format code
isort .                    # Sort imports
flake8 .                   # Lint
mypy .                     # Type check

# Run tests
pytest
pytest -v                  # Verbose
pytest tests/test_auth.py  # Single file
```

### Frontend Development (Nuxt)

```bash
cd src/frontend

# Install dependencies
npm install

# Run development server
npm run dev
# Server runs at http://localhost:3000

# Build for production
npm run build

# Preview production build
npm run preview

# Code quality checks
npm run lint              # Check linting
npm run lint:fix          # Auto-fix linting issues
npm run typecheck         # TypeScript type checking

# Run tests (when configured)
npm run test              # Unit tests (Vitest)
npm run test:e2e          # E2E tests (Playwright)
```

### Concurrent Development (Both Frontend & Backend)

```bash
# Install concurrently globally if needed
npm install -g concurrently

# Run both services from project root (if configured)
concurrently "npm run dev --prefix src/frontend" "python src/backend/main.py"
```

## Key Project Conventions

### 1. Latest Stable Versions Always

- **CRITICAL**: Always check official documentation for current versions
- Do NOT rely on model knowledge for version numbers
- Consult npmjs.com, PyPI, and official framework docs
- See `.specify/memory/constitution.md` for full guidance

### 2. Type Safety is Mandatory

**TypeScript** (strictest configuration):
- All strict flags enabled in `tsconfig.json`
- No `any` types allowed
- Use Zod for runtime validation

**Python** (strict mypy):
- Type hints required on all functions
- Configured in `pyproject.toml`
- Run `mypy .` before committing

### 3. UUID Primary Keys

- ALL database models use UUID primary keys (not auto-increment integers)
- PostgreSQL native UUID type
- Prevents enumeration attacks and ID conflicts

### 4. JWT Authentication Pattern

- Access tokens: 15-minute expiration (stored in memory on frontend)
- Refresh tokens: 7-day expiration (httpOnly cookies)
- All API requests use `Authorization: Bearer <token>` header
- Automatic token refresh on expiration

### 5. Tailwind CSS 4 Configuration

- Configuration via CSS directives in `src/frontend/app/assets/main.css`
- **NO** `tailwind.config.ts` file (deprecated in v4)
- Use CSS-first paradigm per Tailwind 4 documentation

### 6. No Mandatory TDD

- Tests are valuable but Red-Green-Refactor is not enforced
- Write tests before, during, or after implementation
- Target 70% code coverage

## Directory Structure

```
src/
├── backend/
│   ├── app/
│   │   ├── django_app/           # Django project + apps
│   │   │   ├── apps/
│   │   │   │   ├── auth/        # Auth models and admin
│   │   │   │   └── users/       # User models and admin
│   │   │   ├── settings.py      # Django settings
│   │   │   ├── urls.py          # Django URL config
│   │   │   └── wsgi.py          # WSGI application
│   │   └── api/                 # FastAPI application
│   │       ├── main.py          # FastAPI app instance
│   │       └── routers/         # API route handlers
│   │           ├── auth.py      # Authentication endpoints
│   │           └── users.py     # User CRUD endpoints
│   ├── main.py                  # ENTRY POINT (mounts both Django + FastAPI)
│   ├── manage.py                # Django CLI
│   ├── requirements.txt         # Python dependencies
│   ├── pyproject.toml           # Tool configs (black, mypy, isort, flake8)
│   └── tests/                   # Backend tests (pytest)
│
└── frontend/
    ├── app/
    │   ├── assets/main.css      # Tailwind config (CSS-only)
    │   ├── components/ui/       # Design system components
    │   ├── composables/         # Auto-imported composables
    │   │   └── api/            # API client functions (useAuth, useUsers, etc.)
    │   ├── constants/          # API endpoints, config
    │   ├── layouts/            # Nuxt layouts
    │   ├── pages/              # File-based routing
    │   ├── store/              # Pinia stores
    │   └── types/              # TypeScript type definitions
    ├── app.vue                 # Root component
    ├── nuxt.config.ts          # Nuxt configuration
    ├── package.json
    └── tsconfig.json           # Extends .nuxt/tsconfig.json

docker/
├── docker-compose.yml          # Infrastructure services
├── caddy/Caddyfile            # Reverse proxy config
└── postgres/init.sql          # Database initialization

.specify/
└── memory/
    └── constitution.md         # Project principles and standards (v1.0.0)
```

## API Integration Pattern

Frontend API calls use resource-based composables:

```typescript
// In a Vue component or composable
import { useAuth } from '~/composables/api/useAuth'
import { useUsers } from '~/composables/api/useUsers'

const { login, logout, refreshToken } = useAuth()
const { fetchUsers, createUser, updateUser, deleteUser } = useUsers()
```

All API composables:
- Include auth token in request headers automatically
- Handle token refresh on 401 errors
- Provide consistent error handling
- Return typed responses (TypeScript + Zod validation)

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# Database (used by Docker Compose and backend)
POSTGRES_USER=pynuxtbase
POSTGRES_PASSWORD=dev_password_change_in_production
POSTGRES_DB=pynuxtbase
DATABASE_URL=postgresql://pynuxtbase:dev_password_change_in_production@localhost:5432/pynuxtbase

# Django
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# JWT Authentication
JWT_SECRET_KEY=your-jwt-secret-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Frontend (Nuxt)
NUXT_PUBLIC_API_BASE=http://localhost:8000/api
```

## Git Workflow

### Commit Message Format

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add user profile editing
fix: resolve token refresh race condition
docs: update API documentation
chore: upgrade dependencies to latest stable
refactor: simplify authentication middleware
test: add integration tests for login flow
```

### Pre-commit Checklist

**Backend:**
1. Run `black .` and `isort .`
2. Run `flake8 .` (must pass)
3. Run `mypy .` (must pass)
4. Run `pytest` (all tests pass)

**Frontend:**
1. Run `npm run lint:fix`
2. Run `npm run typecheck` (must pass)
3. Run `npm run build` (must succeed)

## Troubleshooting

### Backend Issues

**Django models not found in FastAPI:**
- Ensure `django.setup()` is called in `main.py` before importing models
- Check `DJANGO_SETTINGS_MODULE` environment variable

**Database connection errors:**
- Verify Docker Compose services are running: `docker compose ps`
- Check `DATABASE_URL` in `.env` matches Docker Compose config
- Test connection: `docker compose exec postgres psql -U pynuxtbase -d pynuxtbase`

**Migration conflicts:**
- Always run migrations after pulling: `python manage.py migrate`
- For conflicts: `python manage.py makemigrations --merge`

### Frontend Issues

**Module not found errors:**
- Clear Nuxt cache: `rm -rf .nuxt node_modules/.cache`
- Reinstall: `npm install`
- Restart dev server

**Auto-import not working:**
- Check file is in correct directory (`composables/`, `components/`, etc.)
- Restart dev server (Nuxt rescans on restart)
- Verify `.nuxt/tsconfig.json` is generated

**Type errors:**
- Run `npm run typecheck` to see full type errors
- Check TypeScript version matches `package.json`
- Clear `.nuxt` directory and rebuild

### Docker Issues

**Port already in use:**
- Stop conflicting services: `lsof -ti:5432 | xargs kill` (macOS/Linux)
- Or change port in `docker-compose.yml`

**Volume permission errors:**
- Reset volumes: `docker compose down -v`
- Restart with fresh volumes: `docker compose up -d`

## Testing Mailpit (Email)

During development, all emails are captured by Mailpit:

- Web UI: http://localhost:8025
- SMTP: localhost:1025
- Test password reset and email verification flows here

## Documentation Links

- **Constitution**: `.specify/memory/constitution.md` - Core principles (MUST READ)
- **README**: `README.md` - Setup and overview
- **API Docs**: http://localhost:8000/api/docs (when backend running)
- **Nuxt Docs**: https://nuxt.com/docs
- **Django Docs**: https://docs.djangoproject.com/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Tailwind CSS 4**: https://tailwindcss.com/docs

## Active Technologies
- Python 3.12 (backend), TypeScript 5.9+ (frontend), Node.js 20+ LTS (006-auth-integration)
- PostgreSQL 17.x (existing setup from 002-database-foundation) (006-auth-integration)

## Recent Changes
- 006-auth-integration: Added Python 3.12 (backend), TypeScript 5.9+ (frontend), Node.js 20+ LTS
