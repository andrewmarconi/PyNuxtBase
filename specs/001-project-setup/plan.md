# Implementation Plan: Project Structure & Development Environment

**Branch**: `001-project-setup` | **Date**: 2026-01-02 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-project-setup/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Establish the foundational repository structure and development environment for PyNuxtBase. This includes creating the complete directory hierarchy, Docker Compose configuration for infrastructure services (PostgreSQL, Caddy, Mailpit), environment variable management, and Git configuration. The goal is to enable developers to clone the repository and have a fully functional development environment running in under 10 minutes.

## Technical Context

**Language/Version**: Python 3.12, Node.js/TypeScript (latest LTS)
**Primary Dependencies**: Docker & Docker Compose, uv (Python package manager), Git
**Storage**: PostgreSQL 17.x (Docker container for development)
**Testing**: N/A (no code to test in this infrastructure feature)
**Target Platform**: Developer workstations (macOS, Linux, Windows WSL2)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: Environment setup completes in <10 minutes
**Constraints**: Requires Docker installed, minimum 2GB disk space for images
**Scale/Scope**: Single developer local environment, extensible to team development

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Verify compliance with PyNuxtBase Constitution (.specify/memory/constitution.md):**

- [x] **Latest Stable Versions**: Using current versions from official sources (PostgreSQL 17, latest Docker images)
- [x] **Strict Type Safety**: N/A for infrastructure setup (future frontend/backend features)
- [x] **Modern Full-Stack Architecture**: Establishes structure for Nuxt 4 + FastAPI/Django
- [x] **JWT Authentication**: N/A for infrastructure setup
- [x] **UUID Primary Keys**: N/A for infrastructure setup
- [x] **Tailwind CSS-Only**: N/A for infrastructure setup
- [x] **No TDD Required**: No tests required for infrastructure configuration
- [x] **Repository Structure**: Creates src/frontend/ and src/backend/ per constitution
- [x] **Python Environment**: Using uv exclusively (not pip/venv/poetry)
- [x] **Code Quality**: Establishes configuration files for future use

**Constitution compliance**: PASS ✓

All applicable principles are followed. Infrastructure setup principles not yet applicable will be enforced in subsequent features.

## Project Structure

### Documentation (this feature)

```text
specs/001-project-setup/
├── plan.md              # This file
├── research.md          # Phase 0 output (decisions on Docker setup)
├── quickstart.md        # Phase 1 output (setup verification steps)
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
.
├── src/
│   ├── frontend/                # Nuxt 4 application root
│   │   ├── assets/             # Future: Tailwind CSS config
│   │   ├── components/         # Future: Vue components
│   │   ├── composables/        # Future: Composition API composables
│   │   │   └── api/            # Future: API client composables
│   │   ├── layouts/            # Future: Nuxt layouts
│   │   ├── pages/              # Future: Nuxt pages
│   │   ├── plugins/            # Future: Nuxt plugins
│   │   ├── store/              # Future: Pinia stores
│   │   └── tests/              # Future: Frontend tests
│   │
│   └── backend/                # Python backend root
│       ├── app/
│       │   ├── django_app/     # Future: Django project + apps
│       │   └── api/            # Future: FastAPI app, routers
│       └── tests/              # Future: Backend tests
│
├── docker/
│   ├── docker-compose.yml      # PostgreSQL 17, Caddy, Mailpit
│   ├── caddy/
│   │   └── Caddyfile           # Reverse proxy configuration
│   └── postgres/
│       └── init.sql            # Future: Initial DB setup
│
├── .github/
│   └── workflows/              # Future: CI/CD workflows
│
├── .env                        # Environment variables (gitignored)
├── .env.example                # Template with all required variables
├── .gitignore                  # Python, Node.js, Docker, IDE ignores
├── .dockerignore               # Docker build context excludes
└── README.md                   # Updated with setup instructions
```

**Structure Decision**: Web application structure (Option 2 from template) selected because PyNuxtBase is a full-stack web application with separate frontend (Nuxt) and backend (Django + FastAPI) components. The src/ directory consolidates all application code, while docker/ contains infrastructure configuration. This aligns with the PyNuxtBase Constitution repository structure requirements.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations to justify. All constitution principles applicable to infrastructure setup are followed.
