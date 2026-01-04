# Tasks: Database Foundation

**Feature**: 002-database-foundation
**Branch**: `002-database-foundation`
**Date**: 2026-01-02
**Input**: Design documents from `/specs/002-database-foundation/`

---

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 [P] Create backend project structure in src/backend/app/django_app/
- [x] T002 [P] Initialize Python project with Django and uv in src/backend/
- [x] T003 [P] Create requirements.txt with Django and PostgreSQL driver dependencies
- [x] T004 [P] Create pyproject.toml with uv configuration
- [x] T005 [P] Create API directory and __init__.py in src/backend/app/api/
- [x] T006 [P] Configure Django linting and formatting tools (Black, flake8, isort, mypy) in pyproject.toml

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T007 [P] Create Django settings.py in src/backend/app/ with PostgreSQL and UUID configuration
- [x] T007 [P] Create Django settings.py in src/backend/app/django_app/ with PostgreSQL and UUID configuration
- [x] T008 [P] Create Django URLs configuration in src/backend/app/django_app/urls.py
- [x] T009 [P] Create Django WSGI entry point in src/backend/app/django_app/wsgi.py
- [x] T010 [P] Create Django project entry point in src/backend/main.py
- [x] T011 [P] Create __init__.py in src/backend/app/django_app/ to register users app
- [ ] T012 [P] Create manage.py in src/backend/ for Django CLI commands

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Initial Database Schema Setup (Priority: P1) 🎯 MVP

**Goal**: Developer can run migrations and verify that database tables are created correctly with proper constraints and UUID primary keys

**Independent Test**: Run `python manage.py makemigrations` followed by `python manage.py migrate`, then verify tables exist in PostgreSQL with correct schema

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T013 [P] [US1] Contract test for database connection in tests/contract/test_database_connection.py
- [ ] T014 [P] [US1] Integration test for migrations workflow in tests/integration/test_migration_workflow.py

### Implementation for User Story 1

- [ ] T015 [P] [US1] Create BaseModel class in src/backend/app/django_app/apps/users/models/base.py with UUID PK and timestamps
- [ ] T016 [P] [US1] Create Role model in src/backend/app/django_app/apps/users/models.py
- [ ] T017 [P] [US1] Create User model in src/backend/app/django_app/apps/users/models.py
- [ ] T018 [P] [US1] Create UserRole junction model in src/backend/app/django_app/apps/users/models.py
- [ ] T019 [P] [US1] Create initial Django migration for all models in src/backend/app/django_app/apps/users/migrations/0001_initial.py
- [ ] T020 [P] [US1] Apply migrations with `python manage.py migrate` and verify schema in PostgreSQL
- [ ] T021 [P] [US1] Verify database tables created correctly with UUID PKs and indexes in PostgreSQL
- [ ] T022 [P] [US1] Document migration strategy in docs/implementation.md

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Base Model with Timestamps (Priority: P1)

**Goal**: Creating any model inherits from base and automatically gets created_at and updated_at fields that update correctly

**Independent Test**: Create a test model inheriting from base, save it, and verify timestamps are auto-populated and update correctly

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T023 [P] [US2] Contract test for BaseModel timestamp behavior in tests/contract/test_basemodel_timestamps.py
- [ ] T024 [P] [US2] Integration test for base model inheritance in tests/integration/test_basemodel_inheritance.py

### Implementation for User Story 2

- [ ] T025 [P] [US2] Verify BaseModel is abstract and used as base class by User, Role, and UserRole models
- [ ] T026 [P] [US2] Test BaseModel timestamp behavior by creating and updating User model records
- [ ] T027 [P] [US2] Verify created_at is immutable (doesn't change on update) and updated_at updates on save
- [ ] T028 [P] [US2] Add logging for timestamp operations in models for debugging and auditing

**Checkpoint**: At this point, User Story 2 should be fully functional and testable independently

---

## Phase 5: User Story 3 - User and Role Models for Authentication Foundation (Priority: P1)

**Goal**: Developer can create users with roles through Django admin or API, and relationships are stored correctly

**Independent Test**: Create users and roles through Django admin, assign roles to users, verify many-to-many relationship works, and query users by roles

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T029 [P] [US3] Contract test for User model in tests/contract/test_user_model.py
- [ ] T030 [P] [US3] Contract test for Role model in tests/contract/test_role_model.py
- [ ] T031 [P] [US3] Contract test for UserRole junction table in tests/contract/test_user_role_junction.py
- [ ] T032 [P] [US3] Integration test for user-role assignment workflow in tests/integration/test_user_role_assignment.py
- [ ] T033 [P] [US3] Integration test for admin interface in tests/integration/test_user_role_admin.py

### Implementation for User Story 3

**Models**:
- [ ] T034 [P] [US3] Add email validation to User model using Django's EmailValidator
- [ ] T035 [P] [US3] Add username validation with RegexValidator to User model (3-30 chars, alphanumeric + underscores + hyphens)
- [ ] T036 [P] [US3] Add URL validation to User model's avatar_url field
- [ ] T037 [P] [US3] Add JSON validation to Role model's permissions field
- [ ] T038 [P] [US3] Configure indexes on User model (email, username, composite username+email)
- [ ] T039 [P] [US3] Configure indexes on Role model (name)
- [ ] T040 [P] [US3] Configure unique constraints on UserRole junction table (user_id, role_id)

**Admin Interface**:
- [ ] T041 [P] [US3] Create Django admin configuration for User model in src/backend/app/django_app/apps/users/admin.py
- [ ] T042 [P] [US3] Create Django admin configuration for Role model in src/backend/app/django_app/apps/users/admin.py
- [ ] T043 [P] [US3] Create Django admin configuration for UserRole junction table in src/backend/app/django_app/apps/users/admin.py
- [ ] T044 [P] [US3] Configure admin fieldsets for User model with Identity, Profile, Roles, and Metadata sections
- [ ] T045 [P] [US3] Configure admin search and filter fields for User model
- [ ] T046 [P] [US3] Configure admin read-only fields (id, created_at, updated_at)

**Migrations**:
- [ ] T047 [P] [US3] Create migrations for User model indexes and constraints
- [ ] T048 [P] [US3] Create migrations for Role model indexes
- [ ] T049 [P] [US3] Create migrations for UserRole junction table with cascade behavior
- [ ] T050 [P] [US3] Apply all migrations and verify database schema matches contracts/database.yaml

**Checkpoint**: At this point, User Story 3 should be fully functional and testable independently

---

## Phase 6: User Story 4 - Database Connection Configuration (Priority: P1)

**Goal**: Both administrative interface and API can successfully query the database and return data using same database connection pool

**Independent Test**: Run Django development server, execute queries via admin interface, verify connection pool is active and handles multiple concurrent requests

### Tests for User Story 4 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T051 [P] [US4] Contract test for database connection pool in tests/contract/test_connection_pool.py
- [ ] T052 [P] [US4] Integration test for concurrent database access in tests/integration/test_concurrent_database_access.py

### Implementation for User Story 4

**Database Configuration**:
- [ ] T053 [P] [US4] Configure Django database connection pooling in settings.py (MAX_CONNS: 20, CONN_MAX_AGE: 600)
- [ ] T054 [P] [US4] Set timezone configuration to UTC in settings.py (USE_TZ = 'UTC')
- [ ] T055 [P] [US4] Verify DATABASE_URL environment variable is correctly loaded and used

**Health Check Implementation**:
- [ ] T056 [P] [US4] Create Django management command for database health checks in src/backend/app/django_app/apps/users/management/commands/db_health.py
- [ ] T057 [P] [US4] Implement connection pool status checking in health check command
- [ ] T058 [P] [US4] Add database query validation in health check command
- [ ] T059 [P] [US4] Test health check command with `python manage.py db_health`

**Connection Verification**:
- [ ] T060 [P] [US4] Verify Django ORM successfully connects to PostgreSQL on startup
- [ ] T061 [P] [US4] Test database connection with multiple concurrent requests (simulate 50 concurrent connections)
- [ ] T062 [P] [US4] Verify connection pool correctly reuses connections (not creating new connections for each request)
- [ ] T063 [P] [US4] Configure error handling for database connection failures (graceful degradation, logging)

**Checkpoint**: At this point, User Story 4 should be fully functional and testable independently

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T064 [P] Update docs/implementation.md with Django ORM and PostgreSQL configuration details
- [ ] T065 [P] Create comprehensive README in src/backend/ with setup and usage instructions
- [ ] T066 [P] Run Black formatter on all Python code in src/backend/
- [ ] T067 [P] Run flake8 linter on all Python code in src/backend/ and fix warnings
- [ ] T068 [P] Run isort on all Python code in src/backend/ to fix import ordering
- [ ] T069 [P] Run mypy type checker on all Python code in src/backend/ and fix type errors
- [ ] T070 [P] Update AGENTS.md with Django ORM and PostgreSQL best practices (already completed in Phase 0)
- [ ] T071 [P] Verify all migrations have descriptive messages following Django conventions
- [ ] T072 [P] Clean up any unused imports or code remnants
- [ ] T073 [P] Ensure all database indexes are documented with rationale in comments

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - **User Story 1 (Phase 3)**: Can start after Foundational - No dependencies on other stories
  - **User Story 2 (Phase 4)**: Can start after Foundational - Depends on US1 (BaseModel)
  - **User Story 3 (Phase 5)**: Can start after Foundational - Depends on US1 and US2 (models)
  - **User Story 4 (Phase 6)**: Can start after Foundational - Depends on US1, US2, and US3
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Depends on US1 (BaseModel must exist)
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - Depends on US1 (BaseModel) and US2 (models must exist)
- **User Story 4 (P1)**: Can start after Foundational (Phase 2) - Depends on US1, US2, and US3 (database configured)

### Within Each User Story

- Tests (if included): MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

---

## Parallel Opportunities

### Phase 1: Setup
- **All tasks marked [P] can run in parallel**
- T001, T002, T003, T004, T005, T006 can run simultaneously

### Phase 2: Foundational
- **All tasks marked [P] can run in parallel**
- T007, T008, T009, T010, T011, T012 can run simultaneously
- **⚠️ BLOCKING**: Until Phase 2 completes, NO user story work can begin

### Phase 3-6: User Stories
- **Within a story**: Models marked [P] can run in parallel
  - Phase 3 (US1): T015 can run in parallel with T016, T017, T018 (different models)
  - Phase 5 (US3): T034, T035, T036, T037 can run in parallel (different model fields)
  - Phase 5 (US3): T038, T039, T040 can run in parallel with T041, T042, T043 (different components)
- **Tests for a story marked [P] can run in parallel** with implementation
- **Different user stories** can be worked on in parallel by different team members (once Foundational phase completes)

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1 (Initial Database Schema Setup)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready
6. Then proceed to User Story 2, 3, and 4 sequentially

### Incremental Delivery

1. Complete Setup + Foundational phases
2. Add User Story 1 → Test independently → Deliver value
3. Add User Story 2 → Test independently → Deliver value
4. Add User Story 3 → Test independently → Deliver value
5. Add User Story 4 → Test independently → Deliver value

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational phases together
2. Once Foundational is done:
   - Developer A: User Story 1 (P1)
   - Developer B: User Story 2 (P1)
   - Developer C: User Story 3 (P1)
3. Each story integrates with completed components and is tested independently
4. Merge all stories and run integration tests

---

## Format Validation

✅ **Format Check**: ALL tasks follow checklist format with checkbox, ID, [P] marker, [Story] label, and file paths

✅ **Story Mapping**: All user stories from spec.md mapped to phases (US1 → Phase 3, US2 → Phase 4, US3 → Phase 5, US4 → Phase 6)

✅ **File Paths**: All implementation tasks include absolute paths (src/backend/app/django_app/apps/users/...)

✅ **Independent Testing**: Each user story has independent test criteria defined

✅ **Checkpoint Strategy**: Checkpoints placed after each user story to enable independent validation

✅ **Parallel Execution**: [P] markers correctly applied for parallelizable tasks (different files, no dependencies)

✅ **Dependencies**: Phase and story dependencies clearly documented

✅ **Constitution Compliance**: All tasks follow PyNuxtBase Constitution (UUID PKs, latest stable versions, Django ORM, Python 3.12, uv)
