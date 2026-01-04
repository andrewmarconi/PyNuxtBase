# PyNuxtBase Development Guidelines

## Tech Stack
- **Backend**: Python 3.12, Django 6.x ORM, FastAPI 0.115+, PostgreSQL 17
- **Frontend**: Nuxt 4.x, Vue 3, TypeScript 5.7+, Tailwind CSS 4.x
- **Package Managers**: uv (Python), npm (frontend)

## Commands

### Backend (cd src/backend)
```bash
# Development server
uvicorn main:app --reload

# Formatting and linting
black . --line-length 88
flake8 . --max-line-length 88
isort . --profile black
mypy . --strict

# Testing
pytest                          # Run all tests
pytest path/to/test.py          # Run specific test file
pytest path/to/test.py::test_func  # Run single test
pytest -v                       # Verbose output
pytest --cov                    # With coverage

# Django migrations
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### Frontend (cd src/frontend)
```bash
# Development
npm run dev

# Build and quality
npm run build
npm run typecheck
npm run lint
npm run lint:fix
```

## Code Style

### Python
- **Type hints**: Required on all functions, variables, and class attributes
- **Formatting**: Black (88 char line length), auto-formatted
- **Import order**: stdlib → third-party → local (isort with black profile)
- **Naming**: snake_case for variables/functions, PascalCase for classes, UPPER_CASE for constants
- **String quotes**: Use double quotes for strings, f-strings for interpolation
- **Error handling**: Catch specific exceptions (e.g., `IntegrityError`, `ValidationError`), use `HTTPException` for API responses
- **Type checking**: mypy strict mode - all code must pass without errors
- **Docstrings**: Google-style docstrings for all public functions and classes

### TypeScript/Vue
- **Strict mode**: All TypeScript strict flags enabled
- **Component format**: `<template>` before `<script setup lang="ts">`
- **Auto-imports**: Never manually import Nuxt composables (ref, onMounted, etc.)
- **Naming**: camelCase for variables/functions, PascalCase for components
- **Style**: Tailwind CSS utility classes, no custom CSS unless necessary
- **API calls**: Use useAsyncData/useFetch or wrap in composables under `composables/api/`

### Database
- **Primary keys**: UUIDs only (no auto-increment integers)
- **Indexes**: Add indexes on frequently queried fields
- **Timestamps**: Use `created_at` and `updated_at` with auto_now_add/auto_now

### API Design
- **Versioning**: All endpoints under `/api/v1/`
- **Response format**: Consistent Pydantic schemas for all responses
- **Pagination**: Use page/page_size pattern with total count
- **Error responses**: HTTP 400/404/409/500 with descriptive messages
- **Async**: All FastAPI endpoints use async/await

### Git Workflow
- **Commits**: Conventional Commits (feat:, fix:, docs:, refactor:, test:, chore:)
- **Branching**: feature/xxx, fix/xxx
- **PRs**: Small, focused, pass all checks before merge

## File Locations
- Backend API routers: `src/backend/app/api/routers/`
- Backend schemas: `src/backend/app/api/schemas/`
- Django models: `src/backend/app/django_app/apps/*/models.py`
- Frontend composables: `src/frontend/composables/`
- Frontend components: `src/frontend/components/`
- Environment config: `.env` at repository root

## Key Principles
- Use latest stable versions from official sources
- UUID primary keys for all database models
- JWT authentication (15-min access, 7-day refresh tokens)
- Type safety first (strict typing in both Python and TypeScript)
- Tailwind CSS-only configuration (no tailwind.config.ts)
- TDD not required, but maintain 70%+ code coverage

## Active Technologies
- Python 3.12 (per constitution - latest stable) + Django ORM 6.x, FastAPI 0.115+, Pydantic 2.x, PyJWT 3.x, python-jose, passlib (004-auth-system)
- PostgreSQL 17 (shared database with Django ORM) (004-auth-system)
- TypeScript 5.7+ (per constitution - latest stable) + Nuxt 4.x, Vue 3 (Composition API), Tailwind CSS 4.x, Pinia, Zod (005-frontend-foundation)
- Local state (Pinia), API responses (server-side caching) (005-frontend-foundation)

## Recent Changes
- 004-auth-system: Added Python 3.12 (per constitution - latest stable) + Django ORM 6.x, FastAPI 0.115+, Pydantic 2.x, PyJWT 3.x, python-jose, passlib
