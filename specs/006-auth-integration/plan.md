# Implementation Plan: Authentication Integration Phase 2

**Branch**: `006-auth-integration` | **Date**: 2026-01-04 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/006-auth-integration/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

This feature completes the authentication system by integrating password reset, email verification, protected routes, session persistence, account settings management, and comprehensive error handling into the frontend. Building on the backend authentication system (004-auth-system) and frontend foundation (005-frontend-foundation), this phase delivers the complete user-facing authentication experience with 6 prioritized user stories covering password recovery, email verification, account management, persistent sessions, route protection, and error handling.

**Technical Approach**: Extend existing Nuxt 4 frontend with new pages for password reset and email verification flows, implement Nuxt middleware for route protection, enhance auth store for session persistence and token refresh, create account settings UI, and integrate comprehensive error handling across all authentication operations. Backend API endpoints for password reset and email verification will be implemented using FastAPI with Django ORM for data persistence. Mailpit will be used for email testing in development.

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5.9+ (frontend), Node.js 20+ LTS
**Primary Dependencies**:
  - Frontend: Nuxt 4.x, Vue 3.5+, Pinia 3.0+, @nuxt/ui 3.0+, Zod (validation)
  - Backend: Django 6.0+, FastAPI 0.115+, Pydantic 2.9+, PyJWT 2.9+, python-jose 3.3+
**Storage**: PostgreSQL 17.x (existing setup from 002-database-foundation)
**Testing**: pytest (backend), Vitest (frontend unit), Playwright (E2E - optional for this phase)
**Target Platform**: Web application (SSR + CSR hybrid via Nuxt 4)
**Project Type**: Web application (frontend + backend)
**Performance Goals**:
  - Password reset/verification flows complete in <5 minutes end-to-end
  - Token refresh in <200ms (transparent to user)
  - Route protection redirect in <100ms
  - Email delivery in <30 seconds (95th percentile)
**Constraints**:
  - Session persistence for 7 days without re-authentication
  - Token refresh must be automatic and transparent
  - All protected routes must redirect unauthenticated users
  - Error messages must be security-conscious (no information leakage)
**Scale/Scope**:
  - 6 new frontend pages (password reset request, reset confirm, email verify, verify success, account settings)
  - 1 new middleware (auth protection)
  - 4 new backend API endpoints (password reset request, reset confirm, email verify, resend verification)
  - Extension of existing auth store and composables
  - ~8 UI components (forms, banners, error states)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Verify compliance with PyNuxtBase Constitution (.specify/memory/constitution.md):**

- [x] **Latest Stable Versions**: Using current versions from official sources (not model knowledge)
  - ✅ Will verify Nuxt 4.x, Vue 3.5+, Django 6.0+, FastAPI 0.115+ from official docs
- [x] **Strict Type Safety**: TypeScript strictest config + Python type hints with mypy
  - ✅ Extending existing strict TypeScript config from 005-frontend-foundation
  - ✅ All backend code will use Python type hints with mypy validation
- [x] **Modern Full-Stack Architecture**: Nuxt 4 + Vue 3 + FastAPI/Django hybrid
  - ✅ Building on existing architecture from 003-backend-core and 005-frontend-foundation
  - ✅ FastAPI for API endpoints, Django ORM for data persistence
- [x] **JWT Authentication**: Token-based auth with refresh tokens (if auth-related feature)
  - ✅ APPLICABLE - This feature implements JWT-based password reset tokens and email verification tokens
  - ✅ Extends existing JWT auth from 004-auth-system
- [x] **UUID Primary Keys**: All new models use UUID primary keys (if database-related feature)
  - ✅ APPLICABLE - PasswordResetRequest and EmailVerification models will use UUID primary keys
  - ✅ Follows existing User model pattern from 003-backend-core
- [x] **Tailwind CSS-Only**: No tailwind.config.ts, CSS-only configuration (if frontend-related feature)
  - ✅ APPLICABLE - All new UI components use Tailwind CSS classes
  - ✅ No tailwind.config.ts file will be created (using CSS-only config from 005-frontend-foundation)
- [x] **No TDD Required**: Tests not mandatory before implementation (but encouraged)
  - ✅ Tests will be written but not required before implementation
  - ✅ Focus on delivering functional features first, then comprehensive testing
- [x] **Repository Structure**: Code in src/frontend/ or src/backend/ as appropriate
  - ✅ Frontend code in src/frontend/app/
  - ✅ Backend code in src/backend/app/
- [x] **Python Environment**: Using uv (not pip/venv/poetry directly)
  - ✅ All Python dependencies managed via uv
  - ✅ Following established pattern from 003-backend-core
- [x] **Code Quality**: ESLint/Prettier (frontend), Black/flake8/isort/mypy (backend)
  - ✅ Frontend: ESLint + Prettier from 005-frontend-foundation
  - ✅ Backend: Black + flake8 + isort + mypy from 003-backend-core

**Constitution Compliance**: ✅ PASS - All principles verified and compliant

## Project Structure

### Documentation (this feature)

```text
specs/006-auth-integration/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   ├── password-reset.yaml       # Password reset API contract
│   ├── email-verification.yaml   # Email verification API contract
│   └── account-settings.yaml     # Account settings API contract
├── checklists/
│   └── requirements.md  # Spec quality checklist (completed)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── backend/
│   ├── app/
│   │   ├── django_app/
│   │   │   ├── apps/
│   │   │   │   ├── auth/                    # EXTEND EXISTING
│   │   │   │   │   ├── models.py           # Add PasswordResetRequest, EmailVerification models
│   │   │   │   │   ├── admin.py            # Register new models in Django admin
│   │   │   │   │   └── migrations/         # New migrations for models
│   │   │   │   └── users/                   # EXTEND EXISTING
│   │   │   │       └── models.py           # Add email_verified field to User model
│   │   │   └── settings.py                  # Email backend configuration
│   │   └── api/
│   │       ├── routers/
│   │       │   ├── auth.py                  # EXTEND: Add password reset + email verification endpoints
│   │       │   └── users.py                 # EXTEND: Add account settings endpoints
│   │       ├── schemas/                     # NEW: Pydantic schemas
│   │       │   ├── password_reset.py        # Password reset request/confirm schemas
│   │       │   ├── email_verification.py    # Email verification schemas
│   │       │   └── account_settings.py      # Account settings update schemas
│   │       └── services/                    # NEW: Business logic layer
│   │           ├── email_service.py         # Email sending abstraction (Mailpit integration)
│   │           ├── password_reset_service.py # Password reset logic
│   │           └── email_verification_service.py # Email verification logic
│   └── tests/                               # EXTEND: Backend tests
│       ├── test_password_reset.py          # Password reset flow tests
│       ├── test_email_verification.py      # Email verification tests
│       └── test_account_settings.py        # Account settings tests
│
└── frontend/
    ├── app/
    │   ├── components/
    │   │   └── ui/                          # EXTEND: Add auth-specific components
    │   │       ├── PasswordStrength.vue     # Password strength indicator
    │   │       ├── VerificationBanner.vue   # Email verification banner
    │   │       └── AccountSettingsForm.vue  # Account settings form wrapper
    │   ├── composables/
    │   │   └── api/                         # EXTEND: Add new API composables
    │   │       ├── useAuth.ts              # EXTEND: Add password reset methods
    │   │       ├── usePasswordReset.ts     # NEW: Password reset composable
    │   │       └── useEmailVerification.ts # NEW: Email verification composable
    │   ├── middleware/                      # EXTEND: Add auth middleware
    │   │   ├── auth.ts                     # NEW: Protected route middleware
    │   │   └── guest.ts                    # NEW: Guest-only route middleware (login/register)
    │   ├── pages/                           # EXTEND: Add new pages
    │   │   ├── auth/                       # NEW: Auth-related pages directory
    │   │   │   ├── forgot-password.vue     # Password reset request page
    │   │   │   ├── reset-password.vue      # Password reset confirm page (with token)
    │   │   │   ├── verify-email.vue        # Email verification page (with token)
    │   │   │   └── verification-sent.vue   # Verification email sent confirmation
    │   │   ├── settings.vue                # EXTEND: Add account settings tab
    │   │   └── login.vue                   # EXTEND: Add "Forgot password" link
    │   ├── store/
    │   │   └── auth.ts                     # EXTEND: Add session persistence, token refresh
    │   ├── types/
    │   │   └── auth.ts                     # EXTEND: Add password reset, verification types
    │   └── constants/
    │       └── index.ts                    # EXTEND: Add new API endpoints
    └── tests/                               # EXTEND: Frontend tests
        ├── composables/
        │   ├── usePasswordReset.test.ts    # Password reset composable tests
        │   └── useEmailVerification.test.ts # Email verification tests
        └── components/
            └── ui/
                └── VerificationBanner.test.ts # Verification banner tests
```

**Structure Decision**: Web application structure with frontend and backend separation. This feature extends existing auth infrastructure (004-auth-system) and frontend foundation (005-frontend-foundation) by adding:

1. **Backend Extensions**:
   - 2 new Django models (PasswordResetRequest, EmailVerification) in existing auth app
   - 1 new field on User model (email_verified)
   - 4 new FastAPI endpoints in existing auth router
   - 3 new service modules for email, password reset, and email verification logic
   - 3 new Pydantic schema modules

2. **Frontend Extensions**:
   - 6 new pages for auth flows (password reset, email verification, account settings)
   - 2 new middleware (auth protection, guest-only)
   - 3 new UI components (password strength, verification banner, settings form)
   - 2 new composables (password reset, email verification)
   - Extensions to existing auth store and useAuth composable

3. **No New Infrastructure**: Leverages existing PostgreSQL (002-database-foundation), Mailpit (002-database-foundation), auth backend (004-auth-system), and frontend setup (005-frontend-foundation).

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All constitution principles are followed.
