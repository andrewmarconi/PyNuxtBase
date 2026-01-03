# Quickstart: Project Structure & Development Environment

**Feature**: 001-project-setup
**Purpose**: Verify that the development environment is correctly set up
**Time**: ~5 minutes

## Prerequisites Check

Before starting, verify you have:

```bash
# Check Docker
docker --version
docker compose version

# Check Git
git --version

# Check uv
uv --version
```

**Expected**: All commands return version numbers without errors.

If any tool is missing, install it before proceeding.

---

## Setup Verification Steps

### Step 1: Verify Directory Structure

```bash
# From repository root
tree -L 2 src/
tree -L 2 docker/
```

**Expected output**:
```
src/
├── backend
│   ├── app
│   └── tests
└── frontend
    ├── assets
    ├── components
    ├── composables
    ├── layouts
    ├── pages
    ├── plugins
    ├── store
    └── tests

docker/
├── caddy
│   └── Caddyfile
├── docker-compose.yml
└── postgres
    └── init.sql
```

**✓ Success**: Directory structure matches expected layout
**✗ Failure**: Run the setup scripts to create missing directories

---

### Step 2: Verify Environment Configuration

```bash
# Check .env.example exists
ls -la .env.example

# Check .env is gitignored
git check-ignore .env
```

**Expected**:
- `.env.example` file exists
- `.env` returns: `.env` (confirmed ignored)

**Action**:
```bash
# Copy template if .env doesn't exist
cp .env.example .env

# Edit .env with your local values
# (passwords, secrets, etc.)
```

**✓ Success**: .env.example documented, .env is gitignored
**✗ Failure**: Check .gitignore contains `.env` entry

---

### Step 3: Start Docker Services

```bash
cd docker
docker compose up -d
```

**Expected**: All services start without errors
```
✓ postgres-17 Started
✓ caddy Started
✓ mailpit Started
```

**Verify services are running**:
```bash
docker compose ps
```

**Expected**: All services show status "Up"

**✓ Success**: All infrastructure services running
**✗ Failure**: Check Docker logs: `docker compose logs [service-name]`

---

### Step 4: Verify Database Connection

```bash
# Test PostgreSQL connection
docker compose exec postgres psql -U pynuxtbase -d pynuxtbase -c "SELECT version();"
```

**Expected**: Returns PostgreSQL version string

**✓ Success**: Database is accessible
**✗ Failure**: Check DATABASE_URL in .env, verify postgres container running

---

### Step 5: Verify Caddy Reverse Proxy

```bash
# Check Caddy is responding
curl -I http://localhost
```

**Expected**: HTTP response (may be 404 if no backend yet - that's OK)

**✓ Success**: Caddy is serving requests
**✗ Failure**: Check `docker compose logs caddy`

---

### Step 6: Verify Mailpit Email Service

```bash
# Check SMTP port
nc -zv localhost 1025

# Access web UI
open http://localhost:8025
# or visit http://localhost:8025 in browser
```

**Expected**:
- SMTP port 1025 is open
- Web UI loads showing "Mailpit" interface

**✓ Success**: Email testing service is ready
**✗ Failure**: Check `docker compose logs mailpit`

---

### Step 7: Verify Python Environment

```bash
cd src/backend

# Create virtual environment with uv
uv venv

# Verify activation works
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate     # Windows

# Check Python version
python --version
```

**Expected**: Python 3.12.x

**✓ Success**: Python environment created with correct version
**✗ Failure**: Ensure Python 3.12 is available to uv

---

### Step 8: Verify Git Configuration

```bash
# Check .gitignore is working
git status
```

**Expected**:
- `.env` is NOT shown (gitignored)
- `node_modules/` is NOT shown (gitignored)
- `.venv/` is NOT shown (gitignored)
- `__pycache__/` is NOT shown (gitignored)

**Test gitignore**:
```bash
# Create test files
touch .env
mkdir -p node_modules && touch node_modules/test
mkdir -p __pycache__ && touch __pycache__/test.pyc

# Verify ignored
git check-ignore .env node_modules __pycache__
```

**Expected**: All three paths are confirmed as ignored

**✓ Success**: Sensitive and generated files are properly ignored
**✗ Failure**: Check .gitignore patterns

---

## Complete Environment Verification

Run this comprehensive check:

```bash
#!/bin/bash
echo "=== PyNuxtBase Environment Verification ==="

echo "1. Docker services..."
docker compose -f docker/docker-compose.yml ps | grep "Up" && echo "✓ Docker services running" || echo "✗ Docker services down"

echo "2. Database..."
docker compose -f docker/docker-compose.yml exec -T postgres psql -U pynuxtbase -d pynuxtbase -c "SELECT 1;" >/dev/null 2>&1 && echo "✓ Database accessible" || echo "✗ Database not accessible"

echo "3. Caddy..."
curl -s -o /dev/null -w "%{http_code}" http://localhost >/dev/null && echo "✓ Caddy responding" || echo "✗ Caddy not responding"

echo "4. Mailpit..."
nc -zv localhost 1025 2>&1 | grep succeeded >/dev/null && echo "✓ Mailpit SMTP ready" || echo "✗ Mailpit SMTP down"

echo "5. Environment config..."
[ -f .env ] && echo "✓ .env exists" || echo "✗ .env missing (copy from .env.example)"

echo "6. Python environment..."
[ -d src/backend/.venv ] && echo "✓ Python venv created" || echo "⚠ Python venv not created (run: cd src/backend && uv venv)"

echo "=== Verification Complete ==="
```

**Save as**: `scripts/verify-setup.sh`
**Make executable**: `chmod +x scripts/verify-setup.sh`
**Run**: `./scripts/verify-setup.sh`

---

## Expected Final State

After successful verification:

✓ Directory structure matches PyNuxtBase Constitution
✓ Docker Compose running 3 services (PostgreSQL, Caddy, Mailpit)
✓ Environment variables configured in .env
✓ Database accessible on localhost:5432
✓ Caddy proxy accessible on localhost:80
✓ Mailpit accessible on localhost:1025 (SMTP) and localhost:8025 (Web UI)
✓ Python 3.12 virtual environment created with uv
✓ Git properly ignoring sensitive and generated files

---

## Troubleshooting

### Docker services won't start

```bash
# Check Docker is running
docker info

# Check for port conflicts
lsof -i :5432  # PostgreSQL
lsof -i :80    # Caddy HTTP
lsof -i :8025  # Mailpit Web UI

# View logs
docker compose -f docker/docker-compose.yml logs
```

### Database connection fails

```bash
# Verify DATABASE_URL in .env matches docker-compose.yml settings
grep DATABASE_URL .env
grep POSTGRES_ docker/docker-compose.yml

# Check postgres container health
docker compose -f docker/docker-compose.yml exec postgres pg_isready
```

### uv not found

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (follow installer instructions)
```

---

## Next Steps

After successful verification:

1. **Feature 1.2**: Database Foundation (Django setup, migrations)
2. **Feature 2.1**: Django + FastAPI Integration (main.py entry point)
3. **Feature 4.1**: Nuxt Project Setup (frontend initialization)

Ready to proceed with `/speckit.tasks` to generate implementation tasks.
