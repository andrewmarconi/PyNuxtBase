# Implementation Plan: Database Foundation

**Branch**: `002-database-foundation` | **Date**: 2026-01-02 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/002-database-foundation/spec.md`

**Note**: This template is filled in by `/speckit.plan` command. See `.specify/templates/commands/plan.md` for execution workflow.

## Summary

Establish the foundational data layer for PyNuxtBase including base models with UUID primary keys and automatic timestamps, user and role models for authentication foundation, Django ORM configuration for PostgreSQL 17, and a migration system. This feature provides the database infrastructure required for all subsequent features.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: Django ORM (latest stable), PostgreSQL 17
**Storage**: PostgreSQL 17 with native UUID type
**Testing**: pytest
**Target Platform**: Linux server (backend web application)
**Project Type**: web (backend-focused foundation feature)
**Performance Goals**: Database queries <100ms, migrations <30s for initial schema
**Constraints**: UUID primary keys on all models, timezone-aware datetime fields, connection pooling for shared access
**Scale/Scope**: Foundation for application-wide data layer, 2 core domain models (User, Role), base model pattern for all future models

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase1 design.*

**Verify compliance with PyNuxtBase Constitution (.specify/memory/constitution.md):**

- [x] **Latest Stable Versions**: Using current versions from official sources (not model knowledge)
- [x] **Strict Type Safety**: TypeScript strictest config + Python type hints with mypy
- [x] **Modern Full-Stack Architecture**: Nuxt 4 + Vue 3 + FastAPI/Django hybrid
- [ ] **JWT Authentication**: Token-based auth with refresh tokens (if auth-related feature)
  - *Note: This feature prepares data models for JWT auth but does not implement JWT tokens yet (FR-003, FR-004 prepare the foundation)*
- [x] **UUID Primary Keys**: All new models use UUID primary keys (if database-related feature)
- [ ] **Tailwind CSS-Only**: No tailwind.config.ts, CSS-only configuration (if frontend-related feature)
  - *Note: This is a backend-only feature; Tailwind not applicable*
- [x] **No TDD Required**: Tests not mandatory before implementation (but encouraged)
- [x] **Repository Structure**: Code in src/frontend/ or src/backend/ as appropriate
- [x] **Python Environment**: Using uv (not pip/venv/poetry directly)
- [x] **Code Quality**: ESLint/Prettier (frontend), Black/flake8/isort/mypy (backend)

**Constitution Status**: ✅ PASS (with documented exemptions for non-applicable principles)

## Project Structure

### Documentation (this feature)

```text
specs/002-database-foundation/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── database.yaml    # Database schema definition
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
└── backend/
    ├── app/
    │   ├── django_app/
    │   │   ├── __init__.py
    │   │   ├── settings.py
    │   │   ├── urls.py
    │   │   ├── wsgi.py
    │   │   └── apps/
    │   │       ├── users/
    │   │       │   ├── __init__.py
    │   │       │   ├── models.py          # User, Role, Base model
    │   │       │   ├── admin.py           # User/Role admin interface
    │   │       │   └── migrations/        # Django migrations
    │   │       └── __init__.py
    │   └── api/
    │       └── __init__.py
    ├── main.py              # Entry point (Django at /cp, FastAPI at /api)
    ├── manage.py
    ├── requirements.txt       # Python dependencies
    ├── pyproject.toml       # uv configuration
    └── tests/
        ├── __init__.py
        ├── test_models.py     # Model tests
        └── test_migrations.py # Migration tests
```

**Structure Decision**: Backend-focused structure following Django conventions and PyNuxtBase Constitution. Code lives under `src/backend/app/django_app/` with Django apps pattern. Users app contains the User and Role models. API structure is prepared for future FastAPI integration.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations requiring justification. All applicable principles are followed.

## Phase 0: Research & Outline

**Status**: ✅ COMPLETED

### Research Questions

Based on technical context and feature requirements, following areas need investigation:

1. **Django ORM UUID Primary Keys**: Best practices for implementing UUID primary keys in Django with PostgreSQL native UUID type
2. **Automatic Timestamp Management**: Django patterns for created_at/updated_at fields with auto-update behavior
3. **Shared Database Connection**: How to configure Django ORM to share database connection with future FastAPI integration
4. **Migration Version Control**: Django migration best practices for team collaboration and conflict resolution
5. **Database Connection Pooling**: Recommended connection pool settings for Django ORM with PostgreSQL

### Research Tasks

Generate research.md to address:
- Django UUID primary key implementation with PostgreSQL
- Base model patterns for automatic timestamps
- Connection pooling configuration
- Migration workflow best practices
- Database health check implementation patterns

**Deliverable**: `/specs/002-database-foundation/research.md`

## Phase 1: Design & Contracts

**Status**: ✅ COMPLETED

### Design Deliverables

- **data-model.md**: Entity definitions, fields, relationships, validation rules
- **contracts/database.yaml**: Database schema definition (OpenAPI-like for database)
- **quickstart.md**: Developer setup instructions for this feature

**Deliverables**:
- `/specs/002-database-foundation/data-model.md`
- `/specs/002-database-foundation/contracts/database.yaml`
- `/specs/002-database-foundation/quickstart.md`

### Agent Context Update

Run `.specify/scripts/bash/update-agent-context.sh opencode` to add Django ORM, PostgreSQL UUID patterns, and migration practices to agent knowledge.

**Status**: ✅ COMPLETED
**Result**: Updated AGENTS.md with Django ORM, PostgreSQL 17, and UUID configuration

## Phase 2: Implementation Planning

**Status**: Pending execution via `/speckit.tasks` command

To be executed via `/speckit.tasks` command.

## Gate Review

**Pre-Research Gate**: ✅ PASSED - Constitution compliant with documented exemptions

**Post-Design Gate**: ✅ PASSED - Constitution compliant, design reviewed
- Database models use UUID primary keys (✅)
- Abstract base model pattern for consistency (✅)
- No implementation details leaked into spec (✅)
- Follows Django conventions (✅)
- PostgreSQL native UUID type used (✅)

## Implementation Notes

- This feature establishes patterns that all future features must follow (base model, UUID primary keys, timestamps)
- User and Role models prepare the foundation for JWT authentication (Feature 3.1)
- Database configuration is designed to support both Django ORM and direct SQL queries via FastAPI
- Migration system will be used throughout the application lifecycle
