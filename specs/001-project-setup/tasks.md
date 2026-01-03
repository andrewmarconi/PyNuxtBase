# Tasks: Project Structure & Development Environment

**Input**: Design documents from `/specs/001-project-setup/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, quickstart.md

**Tests**: Tests are NOT required for this infrastructure setup feature.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: Repository root for configuration, `src/` for application code
- **Docker**: `docker/` directory for all infrastructure configuration
- All paths shown below are relative to repository root

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initial project initialization and basic tooling

- [x] T001 Create specs directory structure for this feature at specs/001-project-setup/
- [x] T002 Verify current git branch is 001-project-setup

**Checkpoint**: Basic project scaffolding ready ✓

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ NOTE**: For this feature, foundational work is minimal since all work is infrastructure setup

- [x] T003 Create scripts directory at repository root: scripts/

**Checkpoint**: Foundation ready - user story implementation can now begin ✓

---

## Phase 3: User Story 1 - Initial Project Setup (Priority: P1) 🎯 MVP

**Goal**: Establish complete directory structure and Docker infrastructure services

**Independent Test**: Developer can run `docker compose up -d` and all services (PostgreSQL, Caddy, Mailpit) start successfully

### Implementation for User Story 1

- [x] T004 [P] [US1] Create src/ directory at repository root
- [x] T005 [P] [US1] Create src/frontend/ directory with subdirectories: assets/, components/, composables/, composables/api/, layouts/, pages/, plugins/, store/, tests/
- [x] T006 [P] [US1] Create src/backend/ directory with subdirectories: app/, app/django_app/, app/api/, tests/
- [x] T007 [P] [US1] Create docker/ directory at repository root
- [x] T008 [P] [US1] Create docker/caddy/ subdirectory
- [x] T009 [P] [US1] Create docker/postgres/ subdirectory
- [x] T010 [P] [US1] Create .github/workflows/ directory at repository root
- [x] T011 [US1] Create docker/docker-compose.yml with PostgreSQL 17 service configuration
- [x] T012 [US1] Add Caddy service to docker/docker-compose.yml with port mappings (80, 443)
- [x] T013 [US1] Add Mailpit service to docker/docker-compose.yml with port mappings (1025 SMTP, 8025 Web UI)
- [x] T014 [US1] Create docker/caddy/Caddyfile with basic reverse proxy configuration for /cp, /api, and / routes
- [x] T015 [US1] Create docker/postgres/init.sql placeholder file for future database initialization
- [x] T016 [US1] Verify Docker Compose configuration with `docker compose -f docker/docker-compose.yml config`
- [x] T017 [US1] Test Docker services startup with `docker compose -f docker/docker-compose.yml up -d`
- [x] T018 [US1] Verify all three services are running with `docker compose -f docker/docker-compose.yml ps`

**Checkpoint**: Directory structure complete, Docker services running successfully ✓

---

## Phase 4: User Story 2 - Environment Configuration Management (Priority: P1)

**Goal**: Provide comprehensive environment variable management with documented template

**Independent Test**: Developer can copy .env.example to .env and all required variables are documented with clear descriptions

### Implementation for User Story 2

- [x] T019 [US2] Create .env.example at repository root with database variables (DATABASE_URL, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB)
- [x] T020 [US2] Add Django configuration variables to .env.example (SECRET_KEY, DEBUG, ALLOWED_HOSTS)
- [x] T021 [US2] Add JWT configuration variables to .env.example (JWT_SECRET_KEY, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS)
- [x] T022 [US2] Add Email/Mailpit configuration variables to .env.example (EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASSWORD, EMAIL_FROM)
- [x] T023 [US2] Add Frontend configuration variables to .env.example (NUXT_PUBLIC_API_BASE)
- [x] T024 [US2] Add inline comments to .env.example documenting each variable's purpose and expected format
- [x] T025 [US2] Add warning header to .env.example about changing default passwords in production
- [x] T026 [US2] Create .env file locally by copying .env.example (for testing - will be gitignored)
- [x] T027 [US2] Verify environment variables load correctly in Docker Compose services

**Checkpoint**: Environment configuration complete and documented ✓

---

## Phase 5: User Story 3 - Version Control Configuration (Priority: P2)

**Goal**: Configure comprehensive Git ignore patterns to prevent committing sensitive data and build artifacts

**Independent Test**: Create test files (.env, node_modules/, __pycache__/) and verify they are gitignored

### Implementation for User Story 3

- [x] T028 [P] [US3] Create .gitignore at repository root with Python patterns (__pycache__/, *.pyc, .venv/, venv/, *.egg-info/, dist/, build/)
- [x] T029 [P] [US3] Add Node.js/Frontend patterns to .gitignore (node_modules/, dist/, build/, .nuxt/, .output/, .next/)
- [x] T030 [P] [US3] Add environment file patterns to .gitignore (.env, .env.local, .env.*.local)
- [x] T031 [P] [US3] Add IDE patterns to .gitignore (.vscode/, .idea/, *.swp, *.swo, .DS_Store, Thumbs.db)
- [x] T032 [P] [US3] Add Docker patterns to .gitignore (*.log, docker-compose.override.yml)
- [x] T033 [P] [US3] Add database patterns to .gitignore (*.sqlite, *.db)
- [x] T034 [P] [US3] Create .dockerignore at repository root with patterns (node_modules/, .git/, .venv/, __pycache__/, *.pyc, .env, .env.*, *.log, .DS_Store, .idea/, .vscode/)
- [x] T035 [US3] Test .gitignore by creating test files and verifying with `git check-ignore .env node_modules __pycache__`
- [x] T036 [US3] Verify .env is not tracked by Git with `git status`
- [x] T037 [US3] Remove test files created for verification

**Checkpoint**: Version control properly configured, sensitive files protected ✓

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, validation scripts, and final verification

- [x] T038 [P] Update README.md with project overview and quick start section
- [x] T039 [P] Add "Prerequisites" section to README.md (Docker, Git, uv installation instructions)
- [x] T040 [P] Add "Quick Start" section to README.md with setup commands
- [x] T041 [P] Add "Project Structure" section to README.md referencing PyNuxtBase Constitution
- [x] T042 [P] Add "Development Workflow" section to README.md with Docker Compose and uv commands
- [x] T043 [P] Add "Contributing" section to README.md linking to constitution and coding standards
- [x] T044 [P] Create scripts/verify-setup.sh based on quickstart.md verification steps
- [x] T045 Make scripts/verify-setup.sh executable with `chmod +x scripts/verify-setup.sh`
- [x] T046 Test verification script with `./scripts/verify-setup.sh`
- [x] T047 Create docs/ directory at repository root
- [x] T048 [P] Create docs/setup.md with detailed environment setup instructions
- [x] T049 [P] Create docs/architecture.md placeholder for future technical architecture documentation
- [x] T050 Add links in README.md to docs/setup.md and docs/architecture.md
- [x] T051 Final verification: Run through all 8 quickstart.md verification steps
- [x] T052 Verify directory structure matches plan.md Project Structure section 100%
- [x] T053 Verify all .env.example variables match research.md Decision 3 requirements
- [x] T054 Verify constitution compliance: Repository structure in src/frontend and src/backend
- [x] T055 Clean up any temporary test files or artifacts

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - creates shared infrastructure
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on User Story 1 (needs directory structure)
- **User Story 3 (Phase 5)**: Can start after Foundational (independent of US1/US2)
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 (needs directory structure for path references)
- **User Story 3 (P2)**: Independent - Can run in parallel with US1/US2 after Foundational

### Within Each User Story

- US1: Directory creation tasks [P] can run in parallel → Docker Compose configuration → Service startup verification
- US2: .env.example variable additions [P] can be done in parallel → Add comments → Test loading
- US3: All .gitignore pattern additions [P] can run in parallel → Test verification → Cleanup

### Parallel Opportunities

- All Setup tasks (T001-T002) can run in sequence (minimal, not parallelizable)
- All directory creation tasks for US1 (T004-T010) marked [P] can run in parallel
- Docker Compose service additions (T011-T013) must run sequentially (same file)
- US2 variable additions to .env.example can be grouped and parallelized by category
- All .gitignore pattern additions for US3 (T028-T034) marked [P] can run in parallel
- All Polish documentation tasks (T038-T043, T047-T049) marked [P] can run in parallel

---

## Parallel Example: User Story 1 Directory Creation

```bash
# Launch all directory creation tasks together:
Task: "Create src/ directory at repository root"
Task: "Create src/frontend/ directory with subdirectories: assets/, components/, composables/, composables/api/, layouts/, pages/, plugins/, store/, tests/"
Task: "Create src/backend/ directory with subdirectories: app/, app/django_app/, app/api/, tests/"
Task: "Create docker/ directory at repository root"
Task: "Create docker/caddy/ subdirectory"
Task: "Create docker/postgres/ subdirectory"
Task: "Create .github/workflows/ directory at repository root"
```

---

## Parallel Example: User Story 3 Git Ignore Patterns

```bash
# Launch all .gitignore pattern additions together:
Task: "Create .gitignore at repository root with Python patterns"
Task: "Add Node.js/Frontend patterns to .gitignore"
Task: "Add environment file patterns to .gitignore"
Task: "Add IDE patterns to .gitignore"
Task: "Add Docker patterns to .gitignore"
Task: "Add database patterns to .gitignore"
Task: "Create .dockerignore at repository root"
```

---

## Implementation Strategy

### MVP First (User Stories 1 & 2 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational (T003)
3. Complete Phase 3: User Story 1 (T004-T018)
4. Complete Phase 4: User Story 2 (T019-T027)
5. **STOP and VALIDATE**: Test that Docker services start and .env.example exists
6. Can proceed with User Story 3 or move to Feature 1.2

### Incremental Delivery

1. Complete Setup + Foundational → Scripts directory ready
2. Add User Story 1 → Directory structure + Docker services running (MVP!)
3. Add User Story 2 → Environment variables documented
4. Add User Story 3 → Git configuration complete
5. Add Polish → Documentation and verification complete

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Directory structure + Docker)
   - Developer B: User Story 3 (Git configuration - independent)
   - Then Developer A or B: User Story 2 (needs US1 complete)
3. Team collaborates on Polish phase

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- No tests required for infrastructure setup per PyNuxtBase Constitution
- Commit after each logical group of tasks (e.g., after completing a user story)
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

## Success Criteria Validation

After completing all tasks, verify against spec.md Success Criteria:

- [x] **SC-001**: Setup completes in under 10 minutes (test with fresh clone)
- [x] **SC-002**: 100% of required variables in .env.example (verify against research.md)
- [x] **SC-003**: All three Docker services start successfully
- [x] **SC-004**: Zero sensitive files tracked by Git (verify with `git status`)
- [x] **SC-005**: Works on macOS/Linux/WSL2 (test on available platforms)
- [x] **SC-006**: Structure matches Constitution 100% (visual inspection)
- [x] **SC-007**: Python environment works with uv only (test `cd src/backend && uv venv`)
