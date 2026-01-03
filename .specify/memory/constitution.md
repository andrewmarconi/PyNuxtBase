<!--
SYNC IMPACT REPORT
==================
Version Change: INITIAL → 1.0.0
Date: 2026-01-02

Changes Made:
- Initial constitution creation based on docs/tech-stack.md
- Defined 7 core principles aligned with project technical specification
- Established governance framework
- Set development workflow requirements

Principles Defined:
1. Latest Stable Versions - Always use current versions from official sources
2. Strict Type Safety - TypeScript and Python with strictest possible configuration
3. Modern Full-Stack Architecture - Nuxt 4 + FastAPI/Django hybrid backend
4. JWT Authentication with Refresh Tokens - Token-based auth as primary method
5. UUID Primary Keys - All database models use UUIDs
6. Tailwind CSS-Only Configuration - No tailwind.config.ts (deprecated in v4)
7. No Test-Driven Development (TDD) - TDD explicitly not required per user directive

Templates Requiring Updates:
- ✅ .specify/templates/plan-template.md - Constitution Check section will reference these principles
- ✅ .specify/templates/spec-template.md - Aligned with constitution scope/requirements
- ✅ .specify/templates/tasks-template.md - Task categorization reflects principles
- ⚠️  Command files in .claude/commands/ and .opencode/command/ - May need updates if they reference TDD

Follow-up TODOs:
- None - all placeholders filled with concrete values
-->

# PyNuxtBase Constitution

## Core Principles

### I. Latest Stable Versions

**Always install the latest stable versions** of all npm and pip packages unless a version is explicitly pinned in the technical specification or lockfiles.

**When deciding versions or APIs:**
- Consult official framework and library documentation (Nuxt, Vue, Tailwind, Django, FastAPI, etc.)
- Check official package registries (npmjs.com, PyPI) for current versions
- Verify Docker Hub pages for official images and tags
- **Do not rely on built-in model knowledge** for version information

**If a conflict arises** between this spec and official documentation, prefer the latest official documentation, then adapt the spec conservatively.

**Rationale**: This ensures the project benefits from the latest security patches, performance improvements, and features while avoiding technical debt from outdated dependencies.

### II. Strict Type Safety

**TypeScript** must use the strictest possible configuration, including but not limited to:
- `"strict": true`
- `noUncheckedIndexedAccess: true`
- `exactOptionalPropertyTypes: true`
- All other available strict flags

**Python** must use:
- Type hints throughout the codebase
- mypy for static type checking
- Strict mypy configuration

**Rationale**: Strict typing catches bugs at compile/analysis time rather than runtime, improves IDE support, makes refactoring safer, and serves as inline documentation.

### III. Modern Full-Stack Architecture

**Frontend Stack:**
- Nuxt 4.x with Vue 3 (Composition API with `<script setup lang="ts">`)
- TypeScript-first development
- Tailwind CSS 4.x (CSS-only configuration)
- Pinia for state management
- Zod for runtime validation

**Backend Stack:**
- Python 3.12 with uv for package management
- Django ORM for database operations, admin interface, and migrations
- FastAPI for high-performance async API endpoints
- Both frameworks share the same database connection
- Single entry point (`main.py`) mounting Django at `/cp` and FastAPI at `/api`

**Infrastructure:**
- PostgreSQL 17.x for all environments
- Docker for local development services (Postgres, Caddy, Mailpit)
- Caddy as reverse proxy (replacing Nginx)
- Frontend and backend run locally during development (not in Docker)

**Rationale**: This hybrid architecture combines Django's mature ORM and admin capabilities with FastAPI's modern async performance, providing the best of both worlds.

### IV. JWT Authentication with Refresh Tokens

**Primary authentication method** is JWT-based with:
- Access tokens (15-minute expiration) stored in memory on frontend
- Refresh tokens (7-day expiration) stored in httpOnly cookies
- All API requests include `Authorization: Bearer <access_token>` header
- Automatic token refresh when access token expires

**Session-based authentication** is used only for:
- Django admin interface (mounted at `/cp`)
- Optional traditional views requiring CSRF protection

**Endpoints follow versioning pattern:** `/api/v1/...`

**In scope for initial implementation:**
- Password reset flow (using Mailpit for dev email testing)
- Email verification (using Mailpit for dev email testing)

**Deferred to later:**
- Social authentication (OAuth/Google/GitHub)

**Rationale**: JWT tokens enable stateless authentication, reduce database lookups, support mobile/SPA clients, and scale horizontally without session store coordination.

### V. UUID Primary Keys

**All database models MUST use UUID primary keys**, not auto-increment integers.

**PostgreSQL configuration:**
- Use native UUID type with proper indexes
- Apply to all models without exception (user-facing and internal entities)

**Rationale**: UUIDs prevent enumeration attacks, enable distributed ID generation, avoid merge conflicts in multi-developer scenarios, and provide better privacy by not exposing record counts.

### VI. Tailwind CSS-Only Configuration

**Tailwind 4.x must be configured via CSS directives** in the stylesheet (e.g., `assets/main.css`).

**Prohibited:**
- `tailwind.config.ts` or `tailwind.config.js` (deprecated in Tailwind 4.x)
- Additional aliases in `nuxt.config.ts` (use Nuxt's built-in aliases)

**Required:**
- Follow the official Nuxt installation guide from Tailwind CSS documentation
- Support dark mode via CSS configuration
- Implement responsive, mobile-first design

**Rationale**: Tailwind 4.x moves configuration to CSS for better performance, simpler setup, and alignment with CSS-first paradigms. This principle ensures the codebase follows modern Tailwind best practices.

### VII. No Test-Driven Development (TDD)

**TDD is NOT mandatory** for this project.

Tests are valuable and should be written, but the Red-Green-Refactor cycle is not enforced. Developers may:
- Write tests after implementation
- Write tests before implementation
- Write tests and implementation together

**Testing targets:**
- At least 70% code coverage across frontend code
- Unit tests for composables, utilities, and stores (Vitest)
- Component tests for critical UI surfaces (@vue/test-utils)
- E2E tests for auth flows and core business flows (Playwright with separate test database)
- Backend tests using pytest

**Rationale**: While tests are important for quality and maintainability, strict TDD can slow down exploration and prototyping. This project prioritizes flexibility in development approach while maintaining strong testing practices.

## Repository Structure

All application source code lives under `src/`. Config, CI, and infrastructure stay at the repository root.

```
.
├── src/
│   ├── frontend/                # Nuxt root directory
│   │   ├── app.vue              # Root component wrapping <NuxtPage />
│   │   ├── assets/
│   │   │   └── main.css         # Tailwind CSS configuration (CSS-only)
│   │   ├── components/
│   │   ├── composables/
│   │   │   └── api/             # API calls by resource (useUsers.ts, useAuth.ts)
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── plugins/
│   │   ├── store/               # Pinia stores
│   │   ├── nuxt.config.ts
│   │   ├── package.json
│   │   ├── tsconfig.json        # Strictest TypeScript config
│   │   └── tests/               # unit + component + e2e setup
│   │
│   └── backend/
│       ├── app/
│       │   ├── django_app/      # Django project + apps (users/accounts app)
│       │   └── api/             # FastAPI app, routers, deps
│       ├── main.py              # Entry point (Django at /cp, FastAPI at /api)
│       ├── manage.py
│       └── requirements.txt
│
├── docker/
│   ├── docker-compose.yml       # PostgreSQL, Caddy, Mailpit
│   ├── caddy/
│   └── postgres/
│
├── .env                         # Environment variables
├── .env.example                 # Complete list of required variables
├── .github/
│   └── workflows/               # CI: tests, lint, type-check
├── .husky/                      # Pre-commit hooks
└── README.md
```

**Important notes:**
- `src/frontend/` is the Nuxt app root directory
- Use Nuxt's built-in aliases; do not define additional aliases in `nuxt.config.ts`
- `app.vue` at `src/frontend/app.vue` wraps `<NuxtLayout>` and `<NuxtPage />`

## Development Workflow

### Python Environment Management

**uv is mandatory** for all Python workflows. Do not use:
- `python -m venv` or `virtualenv`
- Raw `pip` or Poetry directly

**Required commands:**
- Create environment: `uv venv`
- Install dependencies: `uv pip install ...` (or `uv add` in project mode)
- Ensure Python 3.12 interpreter

### Local Development Setup

**Infrastructure services** run in Docker Compose:
- PostgreSQL 17.x
- Caddy reverse proxy
- Mailpit email testing

**Application services** run locally:
- Frontend (Nuxt dev server)
- Backend (FastAPI + Django via uvicorn)

**Use concurrently** to run frontend and backend services together.

**Environment variables:**
- Live in `.env` at repository root
- See `.env.example` for complete list (DATABASE_URL, SECRET_KEY, JWT settings, etc.)

### Code Quality Standards

**Python:**
- Black for formatting
- flake8 for linting
- isort for import sorting
- mypy for static typing

**TypeScript/Vue:**
- ESLint with TypeScript and Vue rules
- Prettier for formatting
- Strictest TypeScript configuration enforced
- Husky pre-commit hooks (linting, formatting, type-checking)

**Vue conventions:**
- Composition API with `<script setup lang="ts">`
- `<template>` appears above `<script setup lang="ts">` in SFCs
- Do not manually import Nuxt auto-imports (e.g., `ref`, `onMounted`)
- Use SSR for first render, then hydrate to CSR

### Git & PR Guidelines

**Commit format:** Conventional Commits
- `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, etc.

**Pull requests must:**
- Be small and focused on a single feature/change set
- Pass all tests
- Pass lint and format checks
- Include relevant documentation updates (README or `/docs`)

### HTTP Client Pattern

**Use:** `useAsyncData` / `useFetch` or native `fetch` wrapped in composables

**Organize by resource:** `composables/api/useUsers.ts`, `composables/api/useAuth.ts`

**Implement:**
- Request interceptors: attach JWT in `Authorization: Bearer <token>`
- Response interceptors: handle errors and token refresh
- Retry logic for transient failures

## Governance

### Amendment Process

1. **Propose amendment** via pull request to this constitution file
2. **Document rationale** for the change in PR description
3. **Update version** according to semantic versioning:
   - MAJOR: Backward incompatible governance/principle removals or redefinitions
   - MINOR: New principle/section added or materially expanded guidance
   - PATCH: Clarifications, wording fixes, typo corrections, non-semantic refinements
4. **Update templates** affected by the amendment (plan-template.md, spec-template.md, tasks-template.md)
5. **Approval required** from technical owner before merge

### Compliance

**All development work must:**
- Verify compliance with these principles during code review
- Justify any complexity or deviation from simplicity principles
- Reference this constitution for architectural decisions

**Complexity justification:**
- Required when deviating from established patterns
- Must document why simpler alternatives were rejected
- Captured in plan.md Complexity Tracking section when applicable

### Runtime Development Guidance

For day-to-day development guidance, refer to:
- `docs/tech-stack.md` (this constitution's source document)
- `.env.example` (environment configuration reference)
- Official framework documentation (Nuxt, Vue, Django, FastAPI, Tailwind)

**Version**: 1.0.0 | **Ratified**: 2026-01-02 | **Last Amended**: 2026-01-02
