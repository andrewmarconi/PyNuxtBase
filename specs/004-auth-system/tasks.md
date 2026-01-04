# Tasks: Authentication System

**Input**: Design documents from `/specs/004-auth-system/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.yaml

**Tests**: Tests are NOT included as they are not required per constitution (Principle VII: No TDD Required). Tests will be written after implementation as part of future testing infrastructure work.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Backend: `src/backend/` at repository root
- Frontend: `src/frontend/` at repository root
- Tests: `tests/backend/` (tests written after implementation)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency management

- [ ] T001 Update requirements.txt with PyJWT, python-jose, passlib per plan.md in src/backend/requirements.txt
- [ ] T002 Add JWT configuration environment variables to .env at repository root

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core authentication infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [ ] T003 Create auth Django app structure in src/backend/app/django_app/apps/auth/ with __init__.py, apps.py, migrations/__init__.py
- [ ] T004 Register auth app in INSTALLED_APPS in src/backend/app/django_app/settings.py
- [ ] T005 [P] Create RefreshToken model with UUID primary key in src/backend/app/django_app/apps/auth/models.py
- [ ] T006 [P] Create PasswordResetToken model with UUID primary key in src/backend/app/django_app/apps/auth/models.py
- [ ] T007 [P] Create LoginAttempt model with UUID primary key in src/backend/app/django_app/apps/auth/models.py
- [ ] T008 Add get_token_payload() method to User model in src/backend/app/django_app/apps/users/models.py
- [ ] T009 Create initial migration for auth app in src/backend/app/django_app/apps/auth/migrations/0001_initial.py
- [ ] T010 Apply auth migrations with uv run python manage.py migrate

**Checkpoint**: Authentication foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Account Registration (Priority: P1) 🎯 MVP

**Goal**: Allow new users to create accounts with username, email, and password

**Why this priority**: Account registration is the entry point for all users. Without it, users cannot access any features. This is foundational for the entire system.

**Independent Test**: Can be fully tested by submitting registration form with valid data and verifying account is created in the system.

### Implementation for User Story 1

- [ ] T011 [P] [US1] Create UserRegistration Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T012 [P] [US1] Create UserResponse Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T013 [US1] Create register endpoint in src/backend/app/api/routers/auth.py
- [ ] T014 [US1] Add username/email uniqueness validation logic in src/backend/app/api/routers/auth.py
- [ ] T015 [US1] Add password strength validation in src/backend/app/api/routers/auth.py
- [ ] T016 [US1] Add register endpoint to auth router in src/backend/app/api/routers/auth.py

**Checkpoint**: User Story 1 complete - Users can register new accounts

---

## Phase 4: User Story 2 - User Login (Priority: P1) 🎯 MVP

**Goal**: Allow registered users to authenticate with credentials and receive tokens

**Why this priority**: Login is the core authentication mechanism. Without it, registered users cannot access the system.

**Independent Test**: Can be fully tested by logging in with valid credentials and receiving authentication tokens.

### Implementation for User Story 2

- [ ] T017 [P] [US2] Create UserLogin Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T018 [P] [US2] Create AuthResponse Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T019 [US2] Create TokenService for JWT token generation in src/backend/app/api/services/token_service.py
- [ ] T020 [US2] Create login endpoint in src/backend/app/api/routers/auth.py
- [ ] T021 [US2] Implement credential validation with generic error messages in src/backend/app/api/routers/auth.py
- [ ] T022 [US2] Implement refresh token generation and httpOnly cookie setting in src/backend/app/api/routers/auth.py
- [ ] T023 [US2] Create LoginAttempt recording logic in src/backend/app/api/routers/auth.py
- [ ] T024 [US2] Add login endpoint to auth router in src/backend/app/api/routers/auth.py

**Checkpoint**: User Story 2 complete - Users can log in and receive tokens

---

## Phase 5: User Story 3 - Token-Based Session Management (Priority: P1) 🎯 MVP

**Goal**: Manage authenticated sessions via tokens with automatic refresh capability

**Why this priority**: Token-based sessions provide secure, stateless authentication that scales horizontally.

**Independent Test**: Can be fully tested by obtaining tokens after login and making authenticated requests.

### Implementation for User Story 3

- [ ] T025 [P] [US3] Create TokenRefreshResponse Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T026 [US3] Create refresh endpoint in src/backend/app/api/routers/auth.py
- [ ] T027 [US3] Create get_current_user endpoint in src/backend/app/api/routers/auth.py
- [ ] T028 [US3] Create update_current_user endpoint in src/backend/app/api/routers/auth.py
- [ ] T029 [US3] Create auth dependency for token validation in src/backend/app/api/dependencies.py
- [ ] T030 [US3] Implement JWT token validation and expiration checking in src/backend/app/api/dependencies.py
- [ ] T031 [US3] Add refresh token lookup and validation in src/backend/app/api/dependencies.py
- [ ] T032 [US3] Add refresh and user endpoints to auth router in src/backend/app/api/routers/auth.py

**Checkpoint**: User Story 3 complete - Token management and protected endpoints work

---

## Phase 6: User Story 4 - Secure Logout (Priority: P2)

**Goal**: Allow users to end their session securely by invalidating tokens

**Why this priority**: Logout is important for user security, allowing them to end sessions on shared devices.

**Independent Test**: Can be fully tested by logging out and verifying tokens are invalidated.

### Implementation for User Story 4

- [ ] T033 [P] [US4] Create logout endpoint in src/backend/app/api/routers/auth.py
- [ ] T034 [US4] Implement refresh token revocation in src/backend/app/api/routers/auth.py
- [ ] T035 [US4] Add logout endpoint to auth router in src/backend/app/api/routers/auth.py

**Checkpoint**: User Story 4 complete - Users can securely log out

---

## Phase 7: User Story 5 - Password Reset (Priority: P2)

**Goal**: Allow users to reset their password via email when they forget it

**Why this priority**: Password reset is critical for account recovery. When users forget passwords, quick resolution is needed.

**Independent Test**: Can be fully tested by initiating password reset flow and verifying password is changed.

### Implementation for User Story 5

- [ ] T036 [P] [US5] Create PasswordResetRequest Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T037 [P] [US5] Create PasswordResetConfirm Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T038 [P] [US5] Create PasswordChange Pydantic schema in src/backend/app/api/schemas/auth.py
- [ ] T039 [US5] Create password_reset_request endpoint in src/backend/app/api/routers/auth.py
- [ ] T040 [US5] Create password_reset_confirm endpoint in src/backend/app/api/routers/auth.py
- [ ] T041 [US5] Create password_change endpoint in src/backend/app/api/routers/auth.py
- [ ] T042 [US5] Implement token invalidation on password change in src/backend/app/api/routers/auth.py
- [ ] T043 [US5] Add password endpoints to auth router in src/backend/app/api/routers/auth.py

**Checkpoint**: User Story 5 complete - Password reset flow works

---

## Phase 8: User Story 6 - Account Security (Priority: P2)

**Goal**: Protect user accounts from unauthorized access and brute force attacks

**Why this priority**: Security features protect users from account takeover.

**Independent Test**: Can be fully tested by verifying security controls are enforced.

### Implementation for User Story 6

- [ ] T044 [P] [US6] Create rate limiting logic in src/backend/app/api/middleware/rate_limit.py
- [ ] T045 [US6] Implement failed login attempt tracking in src/backend/app/api/routers/auth.py
- [ ] T046 [US6] Implement account lockout after 5 failed attempts in src/backend/app/api/routers/auth.py
- [ ] T047 [US6] Add rate limiting middleware to FastAPI app in src/backend/app/api/main.py

**Checkpoint**: User Story 6 complete - Account security features are active

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements and error handling that affect multiple user stories

- [ ] T048 [P] Add error response schemas to src/backend/app/api/schemas/auth.py
- [ ] T049 [P] Implement consistent error handling in src/backend/app/api/routers/auth.py
- [ ] T050 [P] Add auth router to FastAPI main app in src/backend/app/api/main.py
- [ ] T051 Add CORS configuration for authentication endpoints in src/backend/app/api/main.py
- [ ] T052 Verify quickstart.md instructions work end-to-end by following setup steps
- [ ] T053 Update CLAUDE.md to reflect completed feature technologies

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on Foundational phase completion (can work in parallel with US1)
- **User Story 3 (Phase 5)**: Depends on Foundational + User Story 2 (needs token service)
- **User Story 4 (Phase 6)**: Depends on Foundational + User Story 3 (needs token validation)
- **User Story 5 (Phase 7)**: Depends on Foundational phase completion
- **User Story 6 (Phase 8)**: Depends on Foundational phase completion
- **Polish (Phase 9)**: Depends on Phase 8 completion

### User Story Dependencies

```
Phase 1 (Setup) → Phase 2 (Foundational) → ┬→ Phase 3 (US1 - Registration) ─┐
                                            │                              ├→ Phase 5 (US3 - Tokens) ─┐
                                            ├→ Phase 4 (US2 - Login) ───────┤                          ├→ Phase 6 (US4 - Logout)
                                            │                              └→ Phase 8 (US6 - Security)┘
                                            ├→ Phase 7 (US5 - Password Reset)
                                            └→ Phase 8 (US6 - Security)

→ Phase 9 (Polish) → Complete
```

### Parallel Opportunities

- **Phase 1**: T001, T002 can run in parallel
- **Phase 2**: T005, T006, T007 can run in parallel (model creation)
- **Phase 3**: T011, T012 can run in parallel (schemas)
- **Phase 4**: T017, T018, T019 can run in parallel (schemas, service)
- **Phase 5**: T025, T036, T037, T038 can run in parallel (schemas)
- **Phase 6**: T033 can run in parallel with other phases
- **Phase 7**: T036, T037, T038 can run in parallel with other phases
- **Phase 8**: T044 can run in parallel with other phases
- **Phase 9**: T048, T049, T050 can run in parallel

---

## Parallel Example: Phase 2 (Foundational)

```bash
# After completing T003 (auth app structure), these can run in parallel:
Task T005: "Create RefreshToken model"
Task T006: "Create PasswordResetToken model"
Task T007: "Create LoginAttempt model"
```

---

## Parallel Example: Phase 3 (US1 - Registration)

```bash
# These schema creation tasks can run in parallel:
Task T011: "Create UserRegistration schema"
Task T012: "Create UserResponse schema"

# After schemas are done, implement the endpoint:
Task T013: "Create register endpoint"
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 + 3)

1. Complete **Phase 1: Setup** (T001-T002)
2. Complete **Phase 2: Foundational** (T003-T010) - CRITICAL, blocks all stories
3. Complete **Phase 3: User Story 1** (T011-T016) - Registration
4. Complete **Phase 4: User Story 2** (T017-T024) - Login
5. Complete **Phase 5: User Story 3** (T025-T032) - Token Management
6. **STOP and VALIDATE**:
   - Run migrations
   - Register a new user
   - Log in and receive tokens
   - Access protected endpoint with token
   - Refresh token
7. **MVP READY** - Can deploy/demo basic authentication!

### Incremental Delivery

1. **Foundation** (Phases 1-2) → Database and auth models ready
2. **Add Registration** (Phase 3) → Test independently → Deploy/Demo (User signup!)
3. **Add Login** (Phase 4) → Test independently → Deploy/Demo (Authentication works!)
4. **Add Token Management** (Phase 5) → Test independently → Deploy/Demo (Secure sessions!)
5. **Add Logout** (Phase 6) → Test independently → Deploy/Demo (Session control)
6. **Add Password Reset** (Phase 7) → Test independently → Deploy/Demo (Account recovery)
7. **Add Security** (Phase 8) → Test independently → Deploy/Demo (Brute force protection)
8. **Add Polish** (Phase 9) → Final testing → Production-ready

Each phase adds value without breaking previous functionality.

### Parallel Team Strategy

With multiple developers:

1. **Everyone together**: Complete Setup + Foundational (Phases 1-2)
2. **Once Foundational done:**
   - **Developer A**: User Story 1 + 2 (Registration + Login) - Phases 3-4
   - **Developer B**: User Story 3 (Token Management) - Phase 5
3. **Developer A or B**: User Stories 4-6 (Logout, Password Reset, Security) - Phases 6-8
4. **Both together**: Phase 9 - Polish

---

## Task Count Summary

- **Total Tasks**: 53
- **Phase 1 (Setup)**: 2 tasks
- **Phase 2 (Foundational)**: 8 tasks (BLOCKING)
- **Phase 3 (US1 - Registration)**: 6 tasks
- **Phase 4 (US2 - Login)**: 8 tasks
- **Phase 5 (US3 - Tokens)**: 8 tasks
- **Phase 6 (US4 - Logout)**: 3 tasks
- **Phase 7 (US5 - Password Reset)**: 8 tasks
- **Phase 8 (US6 - Security)**: 4 tasks
- **Phase 9 (Polish)**: 6 tasks

**Parallel Opportunities**: 17 tasks marked [P] can run in parallel within their phases

**MVP Scope**: Phases 1-5 (18 tasks total) = Registration, Login, Token Management

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [US#] label maps task to specific user story for traceability
- Each user story should be independently testable at its checkpoint
- Tests are NOT included (per constitution - TDD not required)
- Commit after each task or logical group (every 3-5 tasks)
- Stop at any checkpoint to validate story independently
- Validate against quickstart.md instructions at T052
- All paths are absolute from repository root
- Type hints required for mypy strict compliance
