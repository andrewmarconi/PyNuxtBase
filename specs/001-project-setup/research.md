# Research: Project Structure & Development Environment

**Feature**: 001-project-setup
**Date**: 2026-01-02
**Status**: Complete

## Overview

This document captures the key technical decisions for establishing the PyNuxtBase development environment. Since the technical stack is already defined in the PyNuxtBase Constitution and tech-stack.md, this research focuses on implementation details and best practices.

## Decision 1: Directory Structure Layout

### Decision
Use src/ as the root for all application code (frontend and backend), with docker/ for infrastructure configuration and separate .github/ for CI/CD.

### Rationale
- **Clarity**: Clear separation between application code (src/), infrastructure (docker/), and automation (.github/)
- **Constitution Compliance**: Matches PyNuxtBase Constitution requirement that "all application source code lives under src/"
- **Scalability**: Easy to add new service types (e.g., src/workers, src/shared) as project grows
- **Tooling**: Most modern tools expect source code in well-defined directories

### Alternatives Considered
1. **Flat structure** (frontend/, backend/ at root) - Rejected because constitution explicitly requires src/
2. **Monorepo tools** (Nx, Turborepo) - Deferred to future; unnecessary complexity for initial setup

### Implementation
```
src/
├── frontend/  # Nuxt 4 app root
└── backend/   # Python backend root
docker/        # Infrastructure as code
.github/       # CI/CD workflows
```

---

## Decision 2: Docker Compose Service Configuration

### Decision
Run three infrastructure services in Docker Compose:
1. PostgreSQL 17.x (database)
2. Caddy (reverse proxy)
3. Mailpit (development email)

Frontend and backend run locally (not in Docker during development).

### Rationale
- **Developer Experience**: Local frontend/backend enable fast hot-reload without Docker overhead
- **Infrastructure Isolation**: Database and services in Docker ensure consistent environment
- **Performance**: Native execution faster than Docker on macOS (no virtualization layer for app)
- **Flexibility**: Easy to attach debuggers to local processes

### Alternatives Considered
1. **Everything in Docker** - Rejected due to slow hot-reload on macOS, complicated debugging
2. **Everything local** - Rejected because database version inconsistencies across team members

### Implementation
- Docker Compose mounts volumes for data persistence
- Services expose ports to localhost for local app access
- Use official Docker images: `postgres:17`, `caddy:latest`, `mailpit:v1`

### Port Allocation
- PostgreSQL: 5432
- Caddy HTTP: 80
- Caddy HTTPS: 443
- Mailpit SMTP: 1025
- Mailpit Web UI: 8025

---

## Decision 3: Environment Variable Management

### Decision
Use `.env` file at repository root, with `.env.example` template checked into Git.

### Rationale
- **Security**: .env is gitignored; prevents accidental secret commits
- **Documentation**: .env.example documents all required variables for new developers
- **Simplicity**: Single source of truth for all services (frontend, backend, Docker)
- **Industry Standard**: Widely adopted pattern with excellent tooling support

### Alternatives Considered
1. **Multiple env files** (.env.local, .env.dev) - Rejected as unnecessarily complex for initial setup
2. **Config service** (Vault, AWS Secrets Manager) - Deferred to production deployment

### Required Variables (Initial)
```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/pynuxtbase
POSTGRES_USER=pynuxtbase
POSTGRES_PASSWORD=dev_password_change_in_production
POSTGRES_DB=pynuxtbase

# Django
SECRET_KEY=django-insecure-dev-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# JWT
JWT_SECRET_KEY=jwt-secret-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Email (Mailpit for development)
EMAIL_HOST=localhost
EMAIL_PORT=1025
EMAIL_USER=
EMAIL_PASSWORD=
EMAIL_FROM=noreply@pynuxtbase.local

# Frontend
NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1
```

---

## Decision 4: Python Package Management with uv

### Decision
Use `uv` exclusively for all Python package management. Prohibit pip, virtualenv, and Poetry.

### Rationale
- **Constitution Requirement**: PyNuxtBase Constitution mandates uv (Principle: Python Environment Management)
- **Performance**: uv is 10-100x faster than pip for dependency resolution
- **Reproducibility**: Better lockfile support than pip
- **Modern**: Built in Rust, designed for modern Python workflows

### Alternatives Considered
- **pip + venv**: Rejected per constitution
- **Poetry**: Rejected per constitution
- **pipenv**: Rejected (slower than uv, less active development)

### Implementation
```bash
# Create environment
uv venv

# Install dependencies
uv pip install -r requirements.txt

# Add new dependency
uv pip install package-name
```

---

## Decision 5: Git Ignore Configuration

### Decision
Create comprehensive .gitignore covering Python, Node.js, Docker, and common IDEs.

### Rationale
- **Security**: Prevents committing secrets (.env, credentials)
- **Cleanliness**: Excludes build artifacts, dependencies, cache files
- **Team Consistency**: Works across different operating systems and IDEs

### Key Patterns
**Python**: `__pycache__/`, `*.pyc`, `.venv/`, `venv/`, `*.egg-info/`
**Node.js**: `node_modules/`, `dist/`, `build/`, `.nuxt/`, `.output/`
**Environment**: `.env`, `.env.local`
**IDE**: `.vscode/`, `.idea/`, `.DS_Store`
**Docker**: `.dockerignore` for build contexts

---

## Decision 6: Caddy vs Nginx

### Decision
Use Caddy as the reverse proxy instead of Nginx.

### Rationale
- **Constitution Requirement**: Tech-stack.md specifies Caddy (replacing Nginx)
- **Automatic HTTPS**: Caddy auto-provisions Let's Encrypt certificates
- **Simpler Config**: Caddyfile syntax more intuitive than Nginx
- **Modern**: Better HTTP/2 and HTTP/3 support out of the box

### Routing Plan
- `/cp` → Django admin (session-based auth)
- `/api` → FastAPI endpoints (JWT auth)
- `/` → Nuxt frontend (SSR + static)

---

## Decision 7: Documentation Approach

### Decision
Update README.md with quick start guide and link to detailed docs/.

### Rationale
- **Discoverability**: README is first file developers see
- **Quick Start**: Essential commands in README (clone, setup, run)
- **Detail**: Deeper docs in docs/ directory to avoid overwhelming README

### Structure
- README.md: Quick start (< 5 minutes to running)
- docs/setup.md: Detailed environment setup
- docs/architecture.md: Technical architecture (future)

---

## Research Validation

All decisions align with:
- ✅ PyNuxtBase Constitution v1.0.0
- ✅ docs/tech-stack.md specifications
- ✅ Industry best practices for modern web development

No unresolved questions or NEEDS CLARIFICATION items remaining.
