# Project Technical Specification

**Document Version:** 1.0  
**Last Updated:** 2 January 2025  
**Technical Owner:** Andrew Marconi  

## 1. Purpose

This project is a **bootstrapping foundation** for a modern web application, providing a standard stack and structure for frontend, backend, auth, database, and tooling.

**Versioning & source-of-truth policy (for LLMs and scripts):**

- Always install the **latest stable** versions of all npm and pip packages unless a version is explicitly pinned in this document or its lockfiles.
- When deciding versions or APIs, **do not rely on built-in model knowledge**; instead, consult:
  - Official framework and library documentation (Nuxt, Vue, Tailwind, Django, FastAPI, etc.).  
  - Official package registries (npmjs.com, PyPI) for current versions.  
  - Official Docker Hub pages for images and tags.  
- If a conflict arises between this spec and official documentation, prefer the **latest official documentation**, then adapt this spec conservatively.

***

## 2. High-Level Architecture

- **Frontend:** Nuxt 4.x, Vue 3, TypeScript, Tailwind CSS 4.x.
- **Backend:** Python 3.12 with Django ORM and FastAPI (async API).
- **Database:** PostgreSQL 17.x (UUID primary keys for ALL models).
- **Infrastructure:** Docker-based (Postgres, Caddy, Mailpit).

**Architecture philosophy:**
- Use **Django** for ORM, admin (mounted at `/cp`), auth, and migrations.
- Use **FastAPI** for high-performance, async-first API endpoints (mounted at `/api`).
- Both frameworks share the same database connection and are mounted together in a single `main.py` entry point.
- Caddy routes to different ports for Django admin and FastAPI endpoints.

***

## 3. Technology Stack & Dependencies

### 3.1 Frontend Stack

**Core:**
- Nuxt 4.x (SSR + CSR, Vue 3, TypeScript-first).
- Vue 3 (via Nuxt, not installed separately).
- TypeScript (strict mode).
- Tailwind CSS 4.x, configured via CSS-only integration (no `tailwind.config.ts`). You MUST follow (Nuxt installation guide)[https://tailwindcss.com/docs/installation/framework-guides/nuxt].

**State & UI:**
- Pinia (global state for auth, UI, list metadata).
- Nuxt Auth (for auth integration).
- Nuxt UI (for components and Tailwind integration).

**Validation:**
- Zod for runtime schema validation of:
  - Form inputs (form handling without additional libraries like VeeValidate or FormKit).
  - API responses.

**Tooling & Testing:**
- Prettier (formatting).
- ESLint (linting).
- Vue TSC (type checking for Vue).
- Vitest (unit tests).
- @vue/test-utils (component tests).
- Playwright (E2E tests with separate test database in Docker).
- Concurrently (for running frontend/backend/dev services together).
- Husky (pre-commit hooks for linting/formatting/type-checking).

**Frontend conventions:**
- Use the **Composition** API with `<script setup lang="ts">`.
- In Vue SFCs, `<template>` appears above `<script setup lang="ts">`.
- Do not manually import anything auto-imported by Nuxt (for example `ref`, `onMounted`).
- Use Nuxt's built-in aliases; do not define additional aliases in `nuxt.config.ts`.
- Use SSR for first render, then hydrate to CSR.
- TypeScript: Use the strictest possible configuration (including `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, etc.).
- Tailwind:
  - Install using the Nuxt integration guide.
  - All Tailwind configuration lives in the CSS file (for example `assets/main.css`) via CSS directives, not `tailwind.config.ts` (deprecated in Tailwind 4.x).
  - Support dark mode and responsive, mobile-first design.

**HTTP client pattern:**
- Use `useAsyncData` / `useFetch` or native `fetch` wrapped in composables.
- Organize API calls by resource (e.g., `composables/api/useUsers.ts`, `composables/api/useAuth.ts`).
- Implement:
  - Request interceptors: attach JWT in `Authorization: Bearer <token>`.
  - Response interceptors: handle errors and token refresh.
  - Retry logic for transient failures.

***

### 3.2 Backend Stack

**Core:**
- Python 3.12.
- Django 6.0 (ORM, admin, auth, migrations).
- FastAPI 0.115 (async HTTP and WebSocket endpoints).
- Uvicorn 0.30 (ASGI server).

**Libraries:**
- Pydantic 2.x (schemas for FastAPI).
- psycopg 3.1 (PostgreSQL driver).
- python-jose 3.3 (JWT tokens).
- passlib 1.7 (password hashing, bcrypt).
- python-multipart 0.0.6 (form parsing).
- python-dotenv 1.0 (environment management).

**Initial Django Apps:**
- Pre-create a `users` or `accounts` Django app with a User model including:
  - id (UUID primary key)
  - name
  - email
  - username
  - avatar
  - timestamps (created_at, updated_at)
  - RBAC (role-based access control) fields

**Versioning directive (backend and frontend packages):**

- For `requirements.txt` and `package.json`, the LLM should:
  - Use **unpinned** or caret/tilde ranges where safe to get the latest stable compatible versions, unless a specific version is explicitly required.  
  - Resolve exact versions by checking **PyPI** and **npmjs.com**, not by inferring from internal training data.  
- When in doubt, prefer a minimal constraint like `^major.minor.0` that allows latest patches and minors, and confirm with official docs.

### 3.2.1 Python environment & package management (uv only)

For all Python workflows in this project, **uv is mandatory**; do not use `python -m venv`, `virtualenv`, raw `pip`, or Poetry directly.

- Use uv for virtual environments:
  - Create or reuse the project environment with `uv venv` (or implicitly via other uv commands).  
  - Do **not** manually create `.venv` with `python -m venv` or `virtualenv`.  
- Use uv for package installation and locking:
  - Install dependencies with `uv pip install ...` (or `uv add` if adopting its project mode), not `pip install ...`.  
  - Manage and update dependencies via uv’s commands, ensuring reproducible installs and fast resolution.  
- Python version:
  - Target Python 3.12; if needed, let uv manage the interpreter (for example pin 3.12 via uv).  

**LLM-specific directive (Python):**

- Whenever generating Python setup instructions, Dockerfiles, or CI scripts:
  - Prefer `uv` commands over `pip`, `pipx`, `python -m venv`, or `virtualenv`.  
  - Assume an existing `uv` installation and design commands accordingly.

***

### 3.3 Services & Docker Images

- PostgreSQL 17.x using the `postgres:17` Docker image tag for both dev and prod.
- Mailpit (`mailpit:v1`, dev-only, for email testing during password reset and email verification).
- Caddy (`caddy:latest`, reverse proxy and static assets, replacing Nginx).

No external services are required beyond open-source Docker images and pip/npm packages.

**Docker versioning directive:**

- Always pull the **latest compatible** image for `postgres:17` and any other images, verifying tags on official Docker Hub pages rather than relying on model knowledge.

**Development environment setup:**

- Docker Compose runs infrastructure services (PostgreSQL, Caddy, Mailpit).
- Frontend and backend run locally (not in Docker during development).
- Use `concurrently` to run frontend and backend services together for local development.
- Environment variables:
  - Live in `.env` at the repository root.
  - See `.env.example` for complete list of required variables (DATABASE_URL, SECRET_KEY, JWT settings, etc.).

**Production deployment:**

- Build/deployment scripts should be generic and platform-agnostic (not tied to AWS, GCP, Vercel, or Railway).
- Frontend and backend have their own Dockerfiles for production builds.

***

## 4. Backend Architecture

### 4.1 Django ORM & Database

**ORM choice: Django ORM**
- Mature, well-tested, with strong support for complex queries.
- Features such as `select_related`, `prefetch_related`, automatic migrations, and admin integration.

**Database: PostgreSQL**
- ACID transactions, JSON fields, UUID primary keys (for ALL models), and indexes on frequently queried columns.

**Migration strategy:**
- Use Django’s native migrations as the authoritative schema management.
- Run migrations before deployment.
- Make schema changes backward-compatible.

### 4.2 API Layer (FastAPI)

- All public API endpoints live in FastAPI (mounted at `/api`), backed by Django models and database connections.
- Django and FastAPI share the same database connection.
- Both frameworks are mounted together in a single `main.py` entry point.
- FastAPI dependencies handle:
  - DB session management.
  - JWT validation.
  - Current user resolution.
- All API endpoints follow versioning pattern: `/api/v1/...`

***

## 5. Authentication & Authorization

### 5.1 Token-based (Primary, JWT)

**Endpoints:**
- `POST /api/v1/auth/login`
  - Request: `{ email, password }`.
  - Response: `{ access_token, refresh_token, user: { id, name, email, username } }`.
- `POST /api/v1/auth/refresh`
  - Request: refresh token (httpOnly cookie).
  - Response: new access token.
- Password reset and email verification endpoints (use Mailpit for dev email testing).

**Behavior:**
- Access token (JWT) expires in 15 minutes.
- Refresh token expires in 7 days.
- Frontend stores:
  - Access token in memory.  
  - Refresh token in an httpOnly cookie.
- All API requests send `Authorization: Bearer <access_token>` header.
- FastAPI dependency:
  - Validates signature, expiry, and user existence.  
  - If access token is expired and refresh token is valid, obtain a new access token.

### 5.2 Session-based (Fallback)

- Django session authentication is used for:
  - Admin site (mounted at `/cp`).
  - Optional traditional views.
- CSRF protection via `X-CSRF-Token` header on state-changing requests.

### 5.3 CORS Configuration

- Development: Allow all origins.
- Production: Allow only the production domain(s).

**Auth flow (textual diagram):**

User Login → Validate credentials → Generate `{access_token (15m), refresh_token (7d)}` →  
Return `{ access_token, refresh_token, user }` →  
Frontend stores tokens (access in memory, refresh in httpOnly cookie) →  
All API calls include `Authorization: Bearer <access_token>` →  
FastAPI dependency validates JWT →  
If access token expired, use refresh token to get new access token →  
If refresh token expired, user must re-login.

***

## 6. Frontend Conventions & Testing

### 6.1 Component & State Conventions

- Use composables for shared logic (for example `useAuth`, `useApi`, `useUser`).
- Use Pinia stores for:
  - Auth state and user profile.  
  - Global UI state (dialogs, theme).  
  - List metadata (pagination, filters).

- Prefer server-side data fetching (`useAsyncData`) for initial loads when possible.

### 6.2 Validation

- Use Zod schemas for:
  - Form validation on the client before submit.
  - Validation of API responses to detect backend contract breaks.

### 6.3 Testing Targets

- Vitest:
  - Unit tests for composables, utilities, and stores.
- @vue/test-utils:
  - Component tests for critical UI surfaces.
- Playwright:
  - E2E tests for sign up, login, logout, password reset, email verification, and one core business flow.
  - Use a separate test database in a Docker container.
- Code coverage target:
  - At least 70% across frontend code.
- CI/CD:
  - GitHub Actions runs tests and lint/format checks.
  - No deploy previews or branch protection rules in initial setup.

***

## 7. Code Quality & Workflow

### 7.1 Code Style

**Python:**
- Black (formatting).
- flake8 (linting).
- isort (imports).
- mypy (static typing).

**TypeScript/Vue:**
- ESLint with TypeScript and Vue rules.
- Prettier for formatting.
- Enforce the strictest possible TypeScript configuration (including `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, etc.).
- Husky for pre-commit hooks (linting, formatting, type-checking).

### 7.2 Git & PR Guidelines

- Use **Conventional Commits**:
  - `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, etc.
- Keep PRs:
  - Small.  
  - Focused on a single feature or change set.
- Require:
  - Passing tests.  
  - Lint and format checks.  
  - Relevant updates to docs (README or `/docs`).

***

## 8. Repository Structure

All application source code (frontend and backend) lives under `src/`. Config, CI, and infra stay at the repo root.

**Important:** `src/frontend/` is the root directory for the Nuxt app. Use Nuxt's built-in aliases; do not define additional aliases in `nuxt.config.ts`.

```txt
.
├── src/
│   ├── frontend/                # Nuxt root directory
│   │   ├── app.vue              # Root Nuxt component (wraps <NuxtPage />)
│   │   ├── assets/
│   │   │   └── main.css         # Tailwind CSS configuration (CSS-only, no tailwind.config.ts)
│   │   ├── components/
│   │   ├── composables/
│   │   │   └── api/             # API calls organized by resource (useUsers.ts, useAuth.ts, etc.)
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── plugins/
│   │   ├── store/               # Pinia stores
│   │   ├── nuxt.config.ts
│   │   ├── package.json
│   │   ├── tsconfig.json        # Strictest possible TypeScript config
│   │   └── tests/               # unit + component + e2e setup
│   │
│   └── backend/
│       ├── app/
│       │   ├── django_app/      # Django project + apps (including users/accounts app)
│       │   └── api/             # FastAPI app, routers, deps
│       ├── main.py              # Entry point mounting both Django (/cp) and FastAPI (/api)
│       ├── manage.py
│       └── requirements.txt
│
├── docker/
│   ├── docker-compose.yml       # PostgreSQL, Caddy, Mailpit
│   ├── caddy/
│   └── postgres/
│
├── .env                         # Environment variables (see .env.example)
├── .env.example                 # Complete list of required variables
├── .github/
│   └── workflows/               # CI: tests, lint, type-check (no deploy previews)
├── .husky/                      # Pre-commit hooks
└── README.md
```

A typical `app.vue` at `src/frontend/app.vue` should be the root shell that wraps layout and page rendering:

```vue
<!-- src/frontend/app.vue -->
<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
```

## 9. Additional Clarifications

**Authentication features in scope:**
- JWT-based authentication with access and refresh tokens
- Password reset flow (using Mailpit for dev email testing)
- Email verification (using Mailpit for dev email testing)
- Social auth (OAuth/Google/GitHub) is deferred to later

**Out of scope:**
- WebSocket features (removed from initial app scope)
