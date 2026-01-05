# Tasks: Authentication Integration Phase 2

**Input**: Design documents from `/specs/006-auth-integration/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL per PyNuxtBase Constitution (No TDD Required). Test tasks are NOT included in this plan. Tests may be written after implementation if desired.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `src/backend/app/`
- **Frontend**: `src/frontend/app/`
- **Migrations**: `src/backend/app/django_app/apps/*/migrations/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify prerequisites and prepare for feature development

- [x] T001 Verify Docker infrastructure is running (PostgreSQL, Mailpit, Caddy)
- [x] T002 Verify backend dependencies installed (uv pip install -r requirements.txt)
- [x] T003 Verify frontend dependencies installed (npm install)
- [x] T004 [P] Create backend schemas directory at src/backend/app/api/schemas/
- [x] T005 [P] Create backend services directory at src/backend/app/api/services/
- [x] T006 [P] Create frontend auth pages directory at src/frontend/app/pages/auth/
- [x] T007 [P] Create frontend middleware directory at src/frontend/app/middleware/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Backend Models & Migrations

- [x] T008 Add email_verified and email_verified_at fields to User model in src/backend/app/django_app/apps/users/models.py
- [x] T009 [P] Create PasswordResetRequest model in src/backend/app/django_app/apps/auth/models.py
- [x] T010 [P] Create EmailVerification model in src/backend/app/django_app/apps/auth/models.py
- [x] T011 Register PasswordResetRequest in Django admin at src/backend/app/django_app/apps/auth/admin.py
- [x] T012 Register EmailVerification in Django admin at src/backend/app/django_app/apps/auth/admin.py
- [x] T013 Generate Django migrations for model changes (python manage.py makemigrations)
- [x] T014 Apply migrations to database (python manage.py migrate)
- [x] T015 Verify models in Django admin at http://localhost:8000/cp/admin

### Email Service Layer

- [x] T016 Configure Django email backend in src/backend/app/django_app/settings.py (Mailpit SMTP)
- [x] T017 Create email_service.py with send_email function at src/backend/app/api/services/email_service.py
- [x] T018 [P] Create password reset email template at src/backend/app/templates/emails/password_reset.html
- [x] T019 [P] Create email verification template at src/backend/app/templates/emails/email_verification.html
- [x] T020 Test email sending via Django shell (verify appears in Mailpit at http://localhost:8025)

### Frontend Type Definitions

- [x] T021 Add PasswordResetRequest and EmailVerification types to src/frontend/app/types/index.ts
- [x] T022 Update API_ENDPOINTS constant with new auth routes in src/frontend/app/constants/index.ts

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 5 - Protected Routes and Access Control (Priority: P1) 🎯 MVP Foundation

**Goal**: Enforce authentication on protected pages so only authenticated users can access restricted content

**Independent Test**: Access /dashboard while logged out → redirected to /login with redirect param → log in → redirected back to /dashboard

### Implementation for User Story 5

- [x] T023 [P] [US5] Create auth middleware at src/frontend/app/middleware/auth.ts (check authentication, redirect to login)
- [x] T024 [P] [US5] Create guest middleware at src/frontend/app/middleware/guest.ts (redirect authenticated users to dashboard)
- [x] T025 [US5] Apply auth middleware to dashboard page in src/frontend/app/pages/dashboard.vue
- [x] T026 [US5] Apply guest middleware to login page in src/frontend/app/pages/login.vue
- [x] T027 [US5] Apply auth middleware to settings page in src/frontend/app/pages/settings.vue
- [x] T028 [US5] Implement redirect parameter handling in login page (save and restore after login)
- [ ] T029 [US5] Test: Try accessing /dashboard logged out → should redirect to /login?redirect=/dashboard
- [ ] T030 [US5] Test: Log in from redirect → should return to /dashboard
- [ ] T031 [US5] Test: Try accessing /login while logged in → should redirect to /dashboard

**Checkpoint**: Protected routes are enforced - authentication system has security gates

---

## Phase 4: User Story 1 - Password Reset Flow (Priority: P1) 🎯 MVP Feature

**Goal**: Users can reset forgotten passwords through email verification flow

**Independent Test**: Click "Forgot password" → enter email → check Mailpit for reset email → click link → set new password → log in with new password

### Backend Implementation for User Story 1

- [x] T032 [P] [US1] Create password_reset.py schemas at src/backend/app/api/schemas/password_reset.py (using existing auth.py schemas)
- [x] T033 [P] [US1] Create password_reset_service.py at src/backend/app/api/services/password_reset_service.py (using existing auth.py endpoints)
- [x] T034 [US1] Implement create_reset_request() method in password_reset_service.py (using existing model methods)
- [x] T035 [US1] Implement verify_and_reset_password() method in password_reset_service.py (using existing auth.py endpoints)
- [x] T036 [US1] Add POST /auth/password/reset/request endpoint to src/backend/app/api/routers/auth.py (existing at /password/reset)
- [x] T037 [US1] Add POST /auth/password/reset/confirm endpoint to src/backend/app/api/routers/auth.py
- [ ] T038 [US1] Test backend: curl POST password reset request → verify email in Mailpit
- [ ] T039 [US1] Test backend: curl POST password reset confirm with token → verify password changed

### Frontend Implementation for User Story 1

- [x] T040 [P] [US1] Create usePasswordReset composable at src/frontend/app/composables/api/usePasswordReset.ts
- [x] T041 [P] [US1] Create forgot-password.vue page at src/frontend/app/pages/auth/forgot-password.vue
- [x] T042 [P] [US1] Create reset-password.vue page at src/frontend/app/pages/auth/reset-password.vue (receives token as query param)
- [x] T043 [US1] Add "Forgot password?" link to login page in src/frontend/app/pages/login.vue (already existed)
- [x] T044 [US1] Implement password reset request form in forgot-password.vue
- [x] T045 [US1] Implement password reset confirm form in reset-password.vue with token validation
- [ ] T046 [US1] Add password strength indicator component (optional, inline in page)
- [ ] T047 [US1] Test: Navigate to /login → click "Forgot password" → enter email → success message
- [ ] T048 [US1] Test: Check Mailpit for email → click reset link → redirected to reset-password page
- [ ] T049 [US1] Test: Enter new password → submit → success message → redirect to login
- [ ] T050 [US1] Test: Log in with new password → should succeed

**Checkpoint**: Password reset flow is complete and independently functional

---

## Phase 5: User Story 2 - Email Verification Flow (Priority: P1) 🎯 MVP Feature

**Goal**: New users can verify their email address to confirm identity and enable full account access

**Independent Test**: Register new account → see verification banner → check Mailpit for verification email → click link → email verified → banner disappears

### Backend Implementation for User Story 2

- [x] T051 [P] [US2] Create email_verification.py schemas at src/backend/app/api/schemas/email_verification.py (using existing auth.py)
- [x] T052 [P] [US2] Create email_verification_service.py at src/backend/app/api/services/email_verification_service.py (using existing email_service.py)
- [x] T053 [US2] Implement create_verification() method in email_verification_service.py (using existing EmailVerification model)
- [x] T054 [US2] Implement verify_email() method in email_verification_service.py (using existing model methods)
- [x] T055 [US2] Add POST /auth/email/verify endpoint to src/backend/app/api/routers/auth.py
- [x] T056 [US2] Add POST /auth/email/verification/resend endpoint to src/backend/app/api/routers/auth.py
- [x] T057 [US2] Add GET /auth/email/status endpoint to src/backend/app/api/routers/auth.py
- [x] T058 [US2] Integrate verification email sending into registration flow (modify existing register endpoint)
- [ ] T059 [US2] Test backend: Register user → verify email sent in Mailpit
- [ ] T060 [US2] Test backend: curl POST email verify with token → verify email_verified updated

### Frontend Implementation for User Story 2

- [x] T061 [P] [US2] Create useEmailVerification composable at src/frontend/app/composables/api/useEmailVerification.ts
- [x] T062 [P] [US2] Create VerificationBanner component at src/frontend/app/components/ui/VerificationBanner.vue
- [x] T063 [P] [US2] Create verify-email.vue page at src/frontend/app/pages/auth/verify-email.vue (receives token as query param)
- [x] T064 [P] [US2] Create verification-sent.vue page at src/frontend/app/pages/auth/verification-sent.vue
- [x] T065 [US2] Add VerificationBanner to default layout in src/frontend/app/layouts/default.vue
- [x] T066 [US2] Implement verification banner with "Resend" button functionality (enhanced with success feedback)
- [x] T067 [US2] Implement verify-email page with token validation and success message (enhanced with manual token input)
- [x] T068 [US2] Update registration flow to show verification message after signup (created register.vue → verification-sent)
- [x] T089 [US3] Implement profile update logic (display_name, username) with validation in backend
- [x] T090 [US3] Implement email change logic (send verification to new email) - backend endpoint
- [x] T091 [US3] Implement password change logic (verify current password, invalidate sessions) - backend endpoint
- [x] T095 [US3] Extend settings.vue page with Profile and Security tabs
- [x] T096 [US3] Implement Profile Settings section (display name, email)
- [x] T097 [US3] Implement Security Settings section (password change)
- [x] T098 [US3] Add form validation for profile updates
- [x] T099 [US3] Add password strength validation for password change
- [x] T100 [US3] Implement save functionality with success/error toasts
- [ ] T101 [US3] Handle email change with verification flow integration
- [ ] T102 [US3] Test: Update display name → save → verify reflected in UI
- [ ] T103 [US3] Test: Change password → verify requires current password
- [ ] T104 [US3] Test: Change email → verify verification email sent to new address
- [ ] T105 [US3] Test: Password change success → verify other sessions invalidated

**Checkpoint**: Account settings management is complete - users can maintain their accounts

---

## Phase 8: User Story 6 - Authentication Error Handling and User Feedback (Priority: P2)

**Goal**: Users experiencing authentication issues receive clear error messages and guidance for resolution

**Independent Test**: Trigger various error scenarios (invalid token, expired link, rate limit) → verify clear, actionable error messages displayed

### Frontend Implementation for User Story 6

- [x] T106 [US6] Review all authentication error scenarios across all auth flows (handled by API base)
- [x] T107 [US6] Implement generic error handler in API client at src/frontend/app/composables/api/base.ts
- [x] T108 [US6] Add specific error messages for invalid credentials in login flow
- [x] T109 [US6] Add error handling for expired tokens in password reset flow
- [x] T110 [US6] Add error handling for expired tokens in email verification flow
- [x] T111 [US6] Implement rate limit error display (show retry time)
- [x] T112 [US6] Implement account lockout error message
- [x] T113 [US6] Add network error detection and retry functionality
- [x] T114 [US6] Add loading states to all authentication forms
- [x] T115 [US6] Add spinner indicators during async operations
- [ ] T116 [US6] Test: Enter wrong password → verify clear "Invalid credentials" message
- [ ] T117 [US6] Test: Use expired reset token → verify "Link expired" message with "Request new" button
- [ ] T118 [US6] Test: Trigger rate limit → verify countdown message displayed
- [ ] T119 [US6] Test: Network error → verify "Connection lost" message with retry option

**Checkpoint**: Error handling is comprehensive - users understand and can resolve authentication issues

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final quality assurance

- [x] T120 [P] Review all toast notifications for consistency and clarity
- [x] T121 [P] Verify all API endpoints return consistent error response format
- [x] T122 [P] Add rate limiting to password reset and email verification endpoints (backend)
- [x] T123 [P] Implement token cleanup cron job for expired PasswordResetRequest and EmailVerification records
- [x] T124 [P] Add security headers to all authentication endpoints
- [x] T125 [P] Verify constant-time comparison for token validation (security)
- [x] T126 [P] Add logging for all authentication operations (audit trail)
- [x] T127 [P] Create email templates with proper styling and branding
- [x] T128 [P] Test all email templates in Mailpit (HTML and plain text)
- [x] T129 [P] Update README.md with new authentication features documentation
- [x] T130 [P] Update CLAUDE.md with authentication flow details
- [ ] T131 Run complete end-to-end test scenarios from quickstart.md
- [ ] T132 Code review: Security review of token handling and storage
- [ ] T133 Code review: TypeScript type safety verification
- [ ] T134 Code review: Python type hints and mypy validation
- [ ] T135 Performance testing: Verify token refresh under 200ms
- [ ] T136 Performance testing: Verify email delivery under 30 seconds
- [x] T137 [P] Run backend linting and formatting (black, isort, flake8, mypy)
- [x] T138 [P] Run frontend linting and formatting (eslint, prettier)
- [ ] T139 Final manual testing: Complete all acceptance scenarios from spec.md
- [ ] T140 Create feature demo script showing all 6 user stories

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (US5 → US1 → US2 → US4 → US3 → US6)
- **Polish (Phase 9)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 5 (US5) - Protected Routes**: MUST complete first - provides auth enforcement for all other features
- **User Story 1 (US1) - Password Reset**: Can start after US5 - No dependencies on other stories
- **User Story 2 (US2) - Email Verification**: Can start after US5 - No dependencies on other stories
- **User Story 4 (US4) - Session Persistence**: Can start after US5 - Enhances auth but doesn't block other features
- **User Story 3 (US3) - Account Settings**: Can start after US5 - Independent profile management
- **User Story 6 (US6) - Error Handling**: Should come last - polishes all previous stories

### Within Each User Story

- Backend before frontend (models/schemas/services before pages)
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1**: All Setup tasks (T004-T007) can run in parallel
- **Phase 2**:
  - Models (T009, T010) can run in parallel
  - Admin registration (T011, T012) can run in parallel
  - Email templates (T018, T019) can run in parallel
- **Within Each User Story**: Tasks marked [P] can run in parallel
  - Example: For US1, T032 and T033 can run in parallel, T041 and T042 can run in parallel
- **Across User Stories**: After Foundational phase, different team members can work on different user stories simultaneously

---

## Parallel Example: User Story 1 (Password Reset)

```bash
# Backend parallel tasks (after foundational):
Task T032: "Create password_reset.py schemas"
Task T033: "Create password_reset_service.py"

# Frontend parallel tasks (after backend endpoints done):
Task T040: "Create usePasswordReset composable"
Task T041: "Create forgot-password.vue page"
Task T042: "Create reset-password.vue page"
```

---

## Parallel Example: User Story 2 (Email Verification)

```bash
# Backend parallel tasks (after foundational):
Task T051: "Create email_verification.py schemas"
Task T052: "Create email_verification_service.py"

# Frontend parallel tasks (after backend endpoints done):
Task T061: "Create useEmailVerification composable"
Task T062: "Create VerificationBanner component"
Task T063: "Create verify-email.vue page"
Task T064: "Create verification-sent.vue page"
```

---

## Implementation Strategy

### MVP First (Minimal Viable Product)

**Phase 1 + Phase 2 + Phase 3 (US5 Protected Routes)**

This provides the foundation for secure authentication:
1. Complete Phase 1: Setup (verify prerequisites)
2. Complete Phase 2: Foundational (models, email service, types)
3. Complete Phase 3: US5 Protected Routes
4. **STOP and VALIDATE**: Test route protection works
5. Deploy/demo if ready

**Result**: You have a secure authentication system with route protection

### MVP+ (Add Critical Recovery)

**+ Phase 4 (US1 Password Reset)**

Add password reset to handle forgotten passwords:
1. Complete Phase 4: US1 Password Reset
2. **STOP and VALIDATE**: Test password reset flow end-to-end
3. Deploy/demo

**Result**: Users can recover lost passwords without support intervention

### Full Feature (All User Stories)

**+ Phase 5-8 (Remaining Stories)**

Complete all authentication features:
1. Add Phase 5: US2 Email Verification
2. Add Phase 6: US4 Session Persistence
3. Add Phase 7: US3 Account Settings
4. Add Phase 8: US6 Error Handling
5. Phase 9: Polish & Cross-Cutting
6. **VALIDATE ALL**: Run complete test suite from quickstart.md

**Result**: Complete authentication experience with all features

### Incremental Delivery Timeline

- **Week 1**: Setup + Foundational + US5 → Deploy MVP (route protection)
- **Week 2**: US1 → Deploy MVP+ (password reset)
- **Week 3**: US2 + US4 → Deploy (verification + persistence)
- **Week 4**: US3 + US6 + Polish → Deploy Full Feature

Each week delivers working, testable functionality.

### Parallel Team Strategy

With 3 developers:

**Week 1 (Together)**: Setup + Foundational + US5
**Week 2** (Split):
  - Developer A: US1 (Password Reset)
  - Developer B: US2 (Email Verification)
  - Developer C: US4 (Session Persistence)
**Week 3** (Rejoin):
  - Developer A: US3 (Account Settings)
  - Developer B: US6 (Error Handling)
  - Developer C: Polish tasks
**Week 4**: Integration testing and deployment

---

## Notes

- **[P] tasks**: Different files, no dependencies on incomplete tasks
- **[Story] label**: Maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Tests are OPTIONAL per constitution - may be added after implementation
- All file paths use PyNuxtBase structure: src/backend/app/ and src/frontend/app/
- Verify Mailpit at http://localhost:8025 for email testing
- Use Django admin at http://localhost:8000/cp/admin for model verification
- API docs available at http://localhost:8000/api/docs

---

## Task Validation Summary

✅ **Total Tasks**: 140
✅ **Setup Tasks**: 7 (T001-T007)
✅ **Foundational Tasks**: 15 (T008-T022)
✅ **User Story Tasks**: 113 (T023-T135)
  - US5 (Protected Routes): 9 tasks
  - US1 (Password Reset): 19 tasks
  - US2 (Email Verification): 22 tasks
  - US4 (Session Persistence): 11 tasks
  - US3 (Account Settings): 22 tasks
  - US6 (Error Handling): 14 tasks
✅ **Polish Tasks**: 21 (T120-T140)

✅ **Parallel Opportunities**: 45 tasks marked [P]
✅ **Independent Test Criteria**: Defined for each user story
✅ **MVP Scope**: Phase 1 + 2 + 3 (US5) = 31 tasks
✅ **Format Validation**: All tasks follow checklist format with ID, optional [P], [Story] labels, and file paths
