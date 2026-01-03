# Clarifications

## Environment & Deployment

1. [Q] Development environment setup: What's the expected workflow for initial setup? Should there be a single make dev or docker-compose up command that starts all services? [A] docker compose for the services, frontend and backend should run locally. The local services should use concurrently to run the frontend and backend services.

2. [Q] Environment variables: Where should .env files live (root, src/backend/, both)? What's the complete list of required variables (DATABASE_URL, SECRET_KEY, JWT settings, etc.)? [A] .env files should live in the root directory. The complete list of required variables should be specified in the .env.example file.

3. [Q] Docker configuration: Should the frontend and backend have their own Dockerfiles, or run locally during development while only Postgres/Nginx/Mailpit run in Docker? [A] The frontend and backend should have their own Dockerfiles. The frontend should use the Nuxt Dockerfile and the backend should use the Django Dockerfile. See the answer to question 1 for more details when working on dev.

4. [Q] Production deployment: Are we targeting a specific platform (AWS, GCP, Vercel, Railway)? This affects build/deployment scripts. [A] No specific platform is targeted. The build/deployment scripts should be generic and work for any platform.

## Backend Architecture Details

5. [Q] Django + FastAPI integration: How exactly should these two frameworks share the database connection? Same connection pool? Separate ASGI apps mounted together? Nginx routing to different ports? [A] The two frameworks should share the same database connection. The two frameworks should be mounted together and Caddy should route to different ports. Also, use Caddy instead of Nginx.

6. [Q] File structure: The spec shows backend/app/django_app/ and backend/app/api/ - should there be a single entry point (e.g., main.py) that mounts both Django and FastAPI? [A] The entry point should be main.py and it should mount both Django and FastAPI. For the django admin, use /cp and all of the fastapi endpoints should be mounted at /api.

7. [Q] Django apps: Should we pre-create a users or accounts Django app, or wait for feature requirements? [A] We should pre-create a users or accounts Django app. 

8. [Q] API versioning: The auth endpoints show /api/v1/ - should all endpoints follow this pattern from the start? [A] Yes, all endpoints should follow this pattern from the start.

## Authentication Implementation

9. [Q] Refresh token storage: The spec mentions "httpOnly cookie or body" for refresh tokens - which should be the primary method? If cookies, what's the cookie name and path? [A] The refresh token should be stored in a httpOnly cookie.

10. [Q] Password reset & email verification: Are these features in scope for the initial setup, or deferred to later? [A] These features are in-scope. For development, the mock email service in Docker should be used (mailpit).

11. [Q] User model fields: Beyond id, name, email, what other fields are needed initially (username, avatar, role/permissions, timestamps)? [A] The user model should have the following fields: id, name, email, username, avatar, timestamps. Also, implement RBAC.

12. [Q] Social auth: Is OAuth/social login (Google, GitHub) planned, or JWT-only? [A] Social auth should be deferred to later.

## Frontend Structure

13. [Q] Nuxt directory: The spec shows src/frontend/app/ - should nuxt.config.ts use srcDir: './app' to point to this, or should the structure be different? [A] The structure should be different. src/frontend/ is the root directory for the Nuxt app. Nuxt has built-in aliases to facilitate this, and they must be used (do not define additional aliases in the nuxt.config.ts)

14. [Q] UI component library: Beyond Nuxt UI, are there other component libraries or should we build custom components as needed? [A] Nuxt UI should be used.

15. [Q] Form handling: Should we use a form library (VeeValidate, FormKit) or build custom form components with Zod validation? [A] Zod should be used.

16. [Q] API client organization: Should API calls be organized by resource (e.g., composables/api/useUsers.ts, composables/api/useAuth.ts) or a different pattern? [A] API calls should be organized by resource.

## Testing & Quality

17. [Q] Test database: Should E2E and integration tests use a separate test database? Docker container or in-memory SQLite? [A] A separate test database should be used. It should be a Docker container.
18. [Q] CI/CD pipeline: What should run in GitHub Actions - just tests/lint, or also deploy previews? Branch protection rules? [A] Just tests/lint should run in GitHub Actions.
19. [Q] Pre-commit hooks: Should we set up Husky for pre-commit linting/formatting/type-checking? [A] Yes, Husky should be used.

## Specific Technical Decisions

20. [Q] Tailwind 4.x CSS-only config: The spec mentions no tailwind.config.ts - should we document the specific CSS directives pattern expected in main.css? [A] No. You MUST configure tailwind with the main.css file, and not the tailwind.config.ts, which is depreciated in the current version of Tailwind.
21. [Q] TypeScript strictness: What specific strict flags beyond "strict": true (noUncheckedIndexedAccess, exactOptionalPropertyTypes, etc.)? [A] Yes, you MUST use the strictest possible configuration for TypeScript.
22. [Q] Database UUID vs auto-increment: The spec mentions UUID primary keys - should this apply to ALL models, or just user-facing entities? [A] UUID primary keys should apply to ALL models.
23. [Q] CORS configuration: What origins should be allowed in development vs production? [A] In development, all origins should be allowed. In production, only the production domain should be allowed.
24. [Q] WebSocket scalability: For later: Redis pub/sub for multi-instance WebSocket support, or single-instance only initially? [A] Adding websocket features is not in scope for the initial app. Please remove.

