# PyNuxtBase Implementation Plan

## [DONE] Phase 1: Foundation & Infrastructure (P1 - Critical)

### [DONE] Feature 1.1: Project Structure & Development Environment

- Repository structure (src/frontend, src/backend, docker/)
- Environment variable management (.env, .env.example)
- Docker Compose setup (PostgreSQL 17, Caddy, Mailpit)
- Python environment with uv
- Git configuration and .gitignore files

### [DONE] Feature 1.2: Database Foundation

- PostgreSQL Docker configuration
- Django project initialization
- Database connection setup
- Migration framework
- UUID primary key base models

## [Done] Phase 2: Backend Core (P1 - Critical)

### [Done] Feature 2.1: Django + FastAPI Integration

- Django project structure in src/backend/app/django_app/
- FastAPI app structure in src/backend/app/api/
- Single main.py entry point (Django at /cp, FastAPI at /api)
- Shared database connection
- Basic error handling and logging

### [Done] Feature 2.2: User Model & RBAC

- User model (UUID, name, email, username, avatar, timestamps)
- Role-based access control fields
- Django migrations
- User model registration in Django admin

## [Done]Phase 3: Authentication System (P1 - Critical)

### [Done] Feature 3.1: JWT Authentication

- JWT token generation (access: 15min, refresh: 7days)
- Login endpoint (POST /api/v1/auth/login)
- Logout endpoint
- Token refresh endpoint (POST /api/v1/auth/refresh)
- FastAPI authentication dependencies
- httpOnly cookie handling

### [Done] Feature 3.2: Password Management

- Password reset flow
- Email verification flow
- Mailpit integration for dev email testing
- Password hashing with bcrypt

## [Done] Phase 4: Frontend Foundation (P1 - Critical)

### [Done] Feature 4.1: Nuxt Project Setup

- Nuxt 4.x initialization in src/frontend/
- TypeScript strictest configuration
- Tailwind CSS 4.x (CSS-only config in assets/main.css)
- Base app.vue structure
- Default layout
- Nuxt UI integration

### [Done] Feature 4.2: Frontend State & API Layer

- Pinia stores setup (auth, UI)
- API composables structure (composables/api/)
- HTTP client with interceptors
- Request/response error handling
- Token refresh logic

## Phase 5: Auth Integration (P2)

### Feature 5.1: Frontend Authentication UI

- Login page with Zod validation
- Registration page
- Password reset request/confirm pages
- Email verification page
- Protected route middleware

### Feature 5.2: Auth State Management

- Auth Pinia store (user profile, token state)
- useAuth composable
- Token storage (memory + httpOnly cookies)
- Auto-refresh mechanism
- Logout handling

## Phase 6: Admin Interface (P2)

### Feature 6.1: Django Admin Configuration

- Admin interface at /cp
- User management views
- Custom admin theme (optional)
- Admin authentication flow
- CSRF protection for admin

## Phase 7: Developer Experience (P3)

### Feature 7.1: Code Quality Tools

- Frontend: ESLint + Prettier + Husky
- Backend: Black + flake8 + isort + mypy
- Pre-commit hooks
- Git commit message linting
- TypeScript strict mode validation

### Feature 7.2: Development Workflow

- Concurrently setup for running services
- Hot reload configuration
- Development scripts (package.json, Makefile)
- Docker development optimizations

## Phase 8: Testing Infrastructure (P3 - Optional)

### Feature 8.1: Frontend Testing

- Vitest setup and configuration
- @vue/test-utils setup
- Example unit tests for composables
- Example component tests
- Test coverage reporting

### Feature 8.2: E2E Testing

- Playwright setup
- Test database configuration
- Auth flow E2E tests
- Example business flow tests
- CI integration

### Feature 8.3: Backend Testing

- Pytest setup
- Test database fixtures
- API endpoint tests
- Model tests
- Coverage configuration

## Phase 9: Production Readiness (P3)

### Feature 9.1: Production Build & Deploy

- Frontend Dockerfile
- Backend Dockerfile
- Production environment variables
- CORS configuration
- Security headers

### Feature 9.2: Caddy Reverse Proxy

- Caddy configuration
- SSL/TLS setup
- Route configuration (/cp, /api, frontend)
- Static file serving
- Compression and caching

## Phase 10: Documentation (P3)

### Feature 10.1: Project Documentation

- README with setup instructions
- Architecture documentation
- API documentation
- Contributing guidelines
- Deployment guide

### Feature 10.2: CI/CD Pipeline

- GitHub Actions workflows
- Lint and type-check jobs
- Test execution
- Build verification
- Branch protection rules (optional)

