# Tasks: Backend Core Infrastructure

**Input**: Design documents from `/specs/003-backend-core/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.yaml

**Tests**: Tests are NOT included as they are not required per constitution (Principle VII: No TDD Required). Tests will be written after implementation as part of future testing infrastructure work.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- Backend: `src/backend/` at repository root
- Tests: `tests/backend/` (tests written after implementation)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency management

- [X] T001 Update requirements.txt with Django 6.0, FastAPI 0.115+, and all dependencies per plan.md in src/backend/requirements.txt
- [X] T002 Update pyproject.toml for uv package management configuration in src/backend/pyproject.toml
- [X] T003 [P] Create .env configuration for Django SECRET_KEY, DATABASE_URL, and server settings in repository root
- [X] T004 [P] Configure mypy for strict type checking in src/backend/pyproject.toml or src/backend/mypy.ini
- [X] T005 [P] Configure Black, flake8, and isort in src/backend/pyproject.toml

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core Django infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Initialize Django 6.0 project structure in src/backend/app/django_app/ with settings.py, urls.py, asgi.py, wsgi.py
- [X] T007 Configure Django settings.py for UUID support and PostgreSQL 17 connection in src/backend/app/django_app/settings.py
- [X] T008 Configure Django DATABASES setting to use DATABASE_URL from environment in src/backend/app/django_app/settings.py
- [X] T009 Create Django users app structure in src/backend/app/django_app/apps/users/ with __init__.py, apps.py, models.py, admin.py
- [X] T010 Register users app in INSTALLED_APPS in src/backend/app/django_app/settings.py
- [X] T011 Configure AUTH_USER_MODEL setting to point to users.User in src/backend/app/django_app/settings.py
- [X] T012 Create manage.py Django management script in src/backend/manage.py

**Checkpoint**: Django foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 + 2 - Admin Interface & RBAC (Priority: P1) 🎯 MVP

**Combined Goal**: Implement Django User model with RBAC and configure admin interface for complete user management

**Why Combined**: User Stories 1 and 2 both depend on the same User model implementation. RBAC fields (is_staff, is_superuser) are integral to the model, not a separate feature. Combining them creates a cohesive, independently testable MVP.

**Independent Test**:
1. Run `uv run python manage.py migrate` to create database tables
2. Run `uv run python manage.py createsuperuser` to create admin account
3. Start backend with `uv run python src/backend/main.py` (after Phase 5)
4. Access http://localhost:8000/cp/admin/ and log in
5. Create user with role=admin (is_superuser=True, is_staff=True)
6. Create user with role=staff (is_staff=True, is_superuser=False)
7. Create user with role=user (is_staff=False, is_superuser=False)
8. Verify all users appear in list with correct roles
9. Update user information and verify changes persist
10. Verify role display shows correct labels (Administrator, Staff Member, Regular User)

### Implementation for User Stories 1 & 2

- [X] T013 [P] [US1] [US2] Create User model extending AbstractUser with UUID primary key in src/backend/app/django_app/apps/users/models.py
- [X] T014 [US1] [US2] Add core fields (username, email, name, avatar) to User model in src/backend/app/django_app/apps/users/models.py
- [X] T015 [US1] [US2] Add RBAC fields (is_active, is_staff, is_superuser) to User model in src/backend/app/django_app/apps/users/models.py
- [X] T016 [US1] [US2] Add timestamp fields (created_at, updated_at) with auto_now/auto_now_add in src/backend/app/django_app/apps/users/models.py
- [X] T017 [US1] [US2] Add unique constraints for email and username in User model Meta class in src/backend/app/django_app/apps/users/models.py
- [X] T018 [US1] [US2] Add database indexes for email, is_active, and created_at in User model Meta class in src/backend/app/django_app/apps/users/models.py
- [X] T019 [US2] Implement get_role() method to compute role from is_staff/is_superuser flags in src/backend/app/django_app/apps/users/models.py
- [X] T020 [US2] Implement is_admin() and has_staff_access() helper methods in src/backend/app/django_app/apps/users/models.py
- [X] T021 [US2] Implement get_role_display() method to return human-readable role names in src/backend/app/django_app/apps/users/models.py
- [X] T022 [US1] Configure UserAdmin class with fieldsets for user information in src/backend/app/django_app/apps/users/admin.py
- [X] T023 [US1] Configure UserAdmin list_display to show id, username, email, name, role in src/backend/app/django_app/apps/users/admin.py
- [X] T024 [US1] [US2] Add custom display methods for UUID (truncated and full) and role in UserAdmin in src/backend/app/django_app/apps/users/admin.py
- [X] T025 [US1] Configure UserAdmin search_fields for username and email (not UUID) in src/backend/app/django_app/apps/users/admin.py
- [X] T026 [US1] Configure UserAdmin readonly_fields to make UUID id readonly in src/backend/app/django_app/apps/users/admin.py
- [X] T027 [US1] Register User model with UserAdmin in Django admin in src/backend/app/django_app/apps/users/admin.py
- [X] T028 [US1] Create initial migration for User model in src/backend/app/django_app/apps/users/migrations/0001_initial.py
- [X] T029 [US1] Configure Django admin URLs to mount at /cp in src/backend/app/django_app/urls.py

**Checkpoint**: User Stories 1 & 2 MVP complete - Admin interface functional with full RBAC support

---

## Phase 4: User Story 3 - API Endpoint Access (Priority: P1)

**Goal**: Implement FastAPI application with user management API endpoints

**Independent Test**:
1. Ensure backend is running (uv run python src/backend/main.py)
2. Access http://localhost:8000/api/docs for Swagger documentation
3. Test GET /api/v1/health - should return {"status": "ok", "database": "connected"}
4. Test POST /api/v1/users with valid user data - should create user and return 201
5. Test GET /api/v1/users - should list all users with pagination
6. Test GET /api/v1/users/{id} with created user's UUID - should return user details
7. Test PUT /api/v1/users/{id} to update user - should return updated user
8. Test DELETE /api/v1/users/{id} - should return 204 and remove user
9. Verify created/updated users appear in Django admin (data consistency)
10. Test error cases: duplicate email (409), invalid email (400), user not found (404)

### Implementation for User Story 3

- [X] T030 [P] [US3] Create FastAPI app structure with __init__.py in src/backend/app/api/
- [X] T031 [P] [US3] Create FastAPI app instance with metadata and CORS in src/backend/app/api/main.py
- [X] T032 [P] [US3] Create Pydantic schemas package with __init__.py in src/backend/app/api/schemas/
- [X] T033 [US3] Create UserResponse Pydantic schema matching User model fields in src/backend/app/api/schemas/users.py
- [X] T034 [US3] Create UserCreate Pydantic schema with required fields for user creation in src/backend/app/api/schemas/users.py
- [X] T035 [US3] Create UserUpdate Pydantic schema with optional fields for user updates in src/backend/app/api/schemas/users.py
- [X] T036 [P] [US3] Create routers package with __init__.py in src/backend/app/api/routers/
- [X] T037 [US3] Create database session dependency using Django ORM in src/backend/app/api/dependencies.py
- [X] T038 [US3] Create APIRouter for users endpoints in src/backend/app/api/routers/users.py
- [X] T039 [US3] Implement GET /api/v1/health endpoint with database check in src/backend/app/api/routers/users.py
- [X] T040 [US3] Implement GET /api/v1/users with pagination (page, page_size parameters) in src/backend/app/api/routers/users.py
- [X] T041 [US3] Add filtering support (is_active, role, search) to GET /api/v1/users in src/backend/app/api/routers/users.py
- [X] T042 [US3] Implement POST /api/v1/users to create new user with validation in src/backend/app/api/routers/users.py
- [X] T043 [US3] Implement GET /api/v1/users/{id} to retrieve user by UUID in src/backend/app/api/routers/users.py
- [X] T044 [US3] Implement PUT /api/v1/users/{id} to update existing user in src/backend/app/api/routers/users.py
- [X] T045 [US3] Implement DELETE /api/v1/users/{id} to delete user in src/backend/app/api/routers/users.py
- [X] T046 [US3] Add input validation and Pydantic error handling to all endpoints in src/backend/app/api/routers/users.py
- [X] T047 [US3] Add exception handlers for unique constraint violations (duplicate email/username) in src/backend/app/api/routers/users.py
- [X] T048 [US3] Add exception handler for User.DoesNotExist returning 404 in src/backend/app/api/routers/users.py
- [X] T049 [US3] Register users router with /api/v1 prefix in src/backend/app/api/main.py

**Checkpoint**: User Story 3 complete - API endpoints functional and returning proper responses

---

## Phase 5: User Story 4 - Unified Backend System (Priority: P2)

**Goal**: Create unified entry point mounting both Django admin and FastAPI

**Independent Test**:
1. Stop any running backend instances
2. Run `uv run python src/backend/main.py`
3. Verify server starts on http://0.0.0.0:8000
4. Access http://localhost:8000/cp/admin/ - Django admin should load
5. Access http://localhost:8000/api/docs - FastAPI Swagger should load
6. Access http://localhost:8000/api/v1/health - API endpoint should work
7. Create user via admin, verify via GET /api/v1/users
8. Create user via POST /api/v1/users, verify in admin
9. Verify both interfaces show same data (consistency check)
10. Stop server with Ctrl+C - should shut down cleanly

### Implementation for User Story 4

- [X] T050 [US4] Create main.py entry point in src/backend/main.py
- [X] T051 [US4] Initialize Django in main.py before creating FastAPI app in src/backend/main.py
- [X] T052 [US4] Import FastAPI app from app.api.main in src/backend/main.py
- [X] T053 [US4] Mount Django WSGI application at /cp using WSGIMiddleware in src/backend/main.py
- [X] T054 [US4] Configure uvicorn server to run on 0.0.0.0:8000 in src/backend/main.py
- [X] T055 [US4] Add logging configuration for both Django and FastAPI in src/backend/main.py
- [X] T056 [US4] Add __main__ block to start uvicorn when executed directly in src/backend/main.py

**Checkpoint**: User Story 4 complete - Unified backend serving both admin and API

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements and error handling that affect multiple user stories

- [X] T057 [P] Configure Python logging with INFO level and structured format in src/backend/app/api/main.py
- [X] T058 [P] Add FastAPI global exception handler for unexpected errors in src/backend/app/api/main.py
- [X] T059 [P] Add FastAPI exception handler for validation errors with field-level messages in src/backend/app/api/main.py
- [X] T060 [P] Add request/response logging middleware to FastAPI in src/backend/app/api/main.py
- [X] T061 [P] Add database connection error handling in src/backend/app/api/dependencies.py
- [X] T062 [P] Create custom error response format matching OpenAPI spec in src/backend/app/api/schemas/users.py
- [X] T063 [P] Add type hints throughout codebase for mypy strict compliance in all Python files
- [X] T064 Verify quickstart.md instructions work end-to-end by following setup steps
- [X] T065 Update CLAUDE.md to reflect completed feature technologies (already done by update-agent-context.sh)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories 1 & 2 (Phase 3)**: Depends on Foundational phase completion
- **User Story 3 (Phase 4)**: Depends on Foundational phase completion (User model must exist)
- **User Story 4 (Phase 5)**: Depends on Phases 3 AND 4 completion (needs both Django admin and FastAPI app)
- **Polish (Phase 6)**: Depends on Phase 5 completion (needs unified backend running)

### User Story Dependencies

```
Setup (Phase 1) → Foundational (Phase 2) → ┬→ US1+US2 (Phase 3) ┐
                                            │                     ├→ US4 (Phase 5) → Polish (Phase 6)
                                            └→ US3 (Phase 4)     ┘
```

- **User Stories 1 & 2 (P1)**: Can start after Foundational - No dependencies on other stories - **MVP READY**
- **User Story 3 (P1)**: Can start after Foundational - Needs User model from US1+US2 for API
- **User Story 4 (P2)**: Requires both US1+US2 (Django admin) AND US3 (FastAPI app) to be complete

### Within Each Phase

**Phase 3 (US1+US2):**
- T013-T021: User model implementation (can work in parallel after T013)
- T022-T027: Admin configuration (depends on T013-T021)
- T028-T029: Migration and URL config (depends on T022-T027)

**Phase 4 (US3):**
- T030-T036: FastAPI structure setup (all can run in parallel)
- T037-T038: Dependencies and router creation (sequential)
- T039-T049: Endpoint implementation (sequential, but can be done per endpoint)

**Phase 5 (US4):**
- T050-T056: All sequential (mounting order matters)

**Phase 6 (Polish):**
- T057-T062: All marked [P] can run in parallel
- T063-T065: Sequential verification tasks

### Parallel Opportunities

- **Phase 1**: All tasks marked [P] (T003, T004, T005) can run in parallel
- **Phase 2**: T006-T012 are sequential (Django requires specific order)
- **Phase 3**: T013-T021 model fields can be developed in parallel after T013
- **Phase 4**: T030-T036 FastAPI structure tasks can run in parallel
- **Phase 6**: T057-T062 error handling tasks can run in parallel

---

## Parallel Example: Phase 3 (User Stories 1 & 2)

```bash
# After completing T013 (User model class created), these can run in parallel:
Task T014: "Add core fields (username, email, name, avatar)"
Task T015: "Add RBAC fields (is_active, is_staff, is_superuser)"
Task T016: "Add timestamp fields (created_at, updated_at)"

# After model is complete, admin config can be built:
Task T022: "Configure UserAdmin fieldsets"
Task T023: "Configure list_display"
Task T024: "Add custom display methods"
```

---

## Parallel Example: Phase 4 (User Story 3)

```bash
# These FastAPI structure tasks can all run in parallel:
Task T030: "Create FastAPI app structure"
Task T031: "Create FastAPI app instance"
Task T032: "Create Pydantic schemas package"
Task T036: "Create routers package"
```

---

## Implementation Strategy

### MVP First (User Stories 1 & 2 Only)

1. Complete **Phase 1: Setup** (T001-T005)
2. Complete **Phase 2: Foundational** (T006-T012) - CRITICAL, blocks all stories
3. Complete **Phase 3: User Stories 1 & 2** (T013-T029)
4. **STOP and VALIDATE**:
   - Run migrations
   - Create superuser
   - Access admin interface
   - Create users with different roles
   - Verify RBAC works correctly
5. **MVP READY** - Can deploy/demo Django admin with full user management and RBAC

### Incremental Delivery

1. **Foundation** (Phases 1-2) → Database and Django core ready
2. **Add MVP** (Phase 3) → Test independently → Deploy/Demo (Admin interface with RBAC!)
3. **Add API** (Phase 4) → Test independently → Deploy/Demo (Programmatic access enabled)
4. **Add Unified Entry** (Phase 5) → Test independently → Deploy/Demo (Single backend server)
5. **Add Polish** (Phase 6) → Final testing → Production-ready deployment

Each phase adds value without breaking previous functionality.

### Parallel Team Strategy

With multiple developers:

1. **Everyone together**: Complete Setup + Foundational (Phases 1-2)
2. **Once Foundational done:**
   - **Developer A**: User Stories 1 & 2 (Phase 3) - Django admin + RBAC
   - **Developer B**: User Story 3 (Phase 4) - FastAPI endpoints (after A finishes T013-T021 for User model)
3. **Developer A or B**: User Story 4 (Phase 5) - Integration (after both Phase 3 & 4 done)
4. **Both together**: Phase 6 - Polish (can split error handling tasks)

---

## Task Count Summary

- **Total Tasks**: 65
- **Phase 1 (Setup)**: 5 tasks - ALL COMPLETE
- **Phase 2 (Foundational)**: 7 tasks (BLOCKING) - ALL COMPLETE
- **Phase 3 (US1+US2 - MVP)**: 17 tasks - ALL COMPLETE
- **Phase 4 (US3)**: 20 tasks - ALL COMPLETE
- **Phase 5 (US4)**: 7 tasks - ALL COMPLETE
- **Phase 6 (Polish)**: 9 tasks - ALL COMPLETE

**All 65 tasks completed**

**Parallel Opportunities**: 15 tasks marked [P] can run in parallel within their phases

**MVP Scope**: Phases 1-3 (29 tasks total) = Django admin with RBAC

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [US#] label maps task to specific user story for traceability
- Each user story should be independently testable at its checkpoint
- Tests are NOT included (per constitution - TDD not required)
- Commit after each task or logical group (every 3-5 tasks)
- Stop at any checkpoint to validate story independently
- Validate against quickstart.md instructions at T064
- All paths are absolute from repository root
- Type hints required for mypy strict compliance (T063)
