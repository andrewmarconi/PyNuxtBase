# PyNuxtBase Setup Guide

Detailed instructions for setting up the PyNuxtBase development environment.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Initial Setup](#initial-setup)
- [Docker Services](#docker-services)
- [Backend Setup](#backend-setup)
- [Frontend Setup](#frontend-setup)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

1. **Docker Desktop** (v20.10+)
   - Download: https://www.docker.com/products/docker-desktop
   - Verify installation: `docker --version` and `docker compose version`

2. **Git** (v2.30+)
   - Download: https://git-scm.com/downloads
   - Verify installation: `git --version`

3. **uv** (Python package manager)
   - Install: `curl -LsSf https://astral.sh/uv/install.sh | sh`
   - Add to PATH (follow installer instructions)
   - Verify installation: `uv --version`

### Optional (for local development)

4. **Node.js** (v20 LTS or higher)
   - Download: https://nodejs.org/
   - Recommended: Use nvm (Node Version Manager)
   - Verify installation: `node --version` and `npm --version`

5. **Python 3.12**
   - Download: https://www.python.org/downloads/
   - Verify installation: `python --version`

### System Requirements

- **Disk Space**: Minimum 5GB free space
- **Memory**: Minimum 8GB RAM (16GB recommended)
- **Operating System**: macOS, Linux, or Windows with WSL2

## Initial Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd PyNuxtBase
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your preferred editor
# For development, default values usually work fine
nano .env  # or vim, code, etc.
```

**Important Variables to Review:**

- `POSTGRES_PASSWORD`: Change for production
- `SECRET_KEY`: Generate new one for production
- `JWT_SECRET_KEY`: Generate new one for production
- `DATABASE_URL`: Update if using different credentials

### 3. Verify Git Configuration

```bash
# Ensure .env is gitignored
git check-ignore .env

# Should output: .env
```

## Docker Services

### Starting Services

```bash
cd docker
docker compose up -d
```

This command starts three services:

1. **PostgreSQL 17** (port 5432)
2. **Caddy** (ports 80, 443)
3. **Mailpit** (SMTP: 1025, Web UI: 8025)

### Checking Service Status

```bash
# View running services
docker compose ps

# View logs for all services
docker compose logs -f

# View logs for specific service
docker compose logs -f postgres
```

### Stopping Services

```bash
# Stop all services (preserves data)
docker compose down

# Stop and remove volumes (⚠️ deletes all data)
docker compose down -v
```

### Accessing Services

**PostgreSQL:**
```bash
# Connect via psql
docker compose exec postgres psql -U pynuxtbase -d pynuxtbase
```

**Mailpit Web UI:**
- Open browser: http://localhost:8025
- View all emails sent by the application during development

**Caddy:**
- HTTP: http://localhost
- HTTPS: https://localhost (with self-signed cert in dev)

## Backend Setup

### 1. Navigate to Backend Directory

```bash
cd src/backend
```

### 2. Create Virtual Environment

```bash
# Create environment with uv
uv venv

# Activate environment
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate     # Windows
```

### 3. Install Dependencies

When `requirements.txt` is available:

```bash
uv pip install -r requirements.txt
```

### 4. Database Migrations

When Django is configured:

```bash
# Run migrations
python manage.py migrate

# Create superuser for admin
python manage.py createsuperuser
```

### 5. Run Development Server

When configured:

```bash
# Run combined Django + FastAPI server
python main.py
```

Access points:
- Django Admin: http://localhost:8000/cp/admin
- FastAPI Docs: http://localhost:8000/api/docs

## Frontend Setup

### 1. Navigate to Frontend Directory

```bash
cd src/frontend
```

### 2. Install Dependencies

```bash
# Using npm
npm install

# Or using pnpm (recommended for speed)
pnpm install
```

### 3. Run Development Server

```bash
npm run dev
# or
pnpm dev
```

The Nuxt development server runs on: http://localhost:3000

### 4. Available Scripts

```bash
# Development with hot-reload
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Type checking
npm run type-check

# Lint code
npm run lint

# Format code
npm run format
```

## Verification

### Automated Verification

Run the verification script:

```bash
./scripts/verify-setup.sh
```

Expected output:
- ✓ Docker services running
- ✓ Database accessible
- ✓ Caddy responding
- ✓ Mailpit SMTP ready
- ✓ .env exists
- ✓ Directory structure exists
- ✓ .env is gitignored

### Manual Verification Steps

**1. Database Connection:**
```bash
docker compose -f docker/docker-compose.yml exec postgres psql -U pynuxtbase -d pynuxtbase -c "SELECT version();"
```

**2. Mailpit:**
- Visit: http://localhost:8025
- Should see Mailpit interface

**3. Python Environment:**
```bash
cd src/backend
source .venv/bin/activate
python --version  # Should show Python 3.12.x
```

**4. Git Ignore:**
```bash
git status
# Should NOT show .env in untracked files
```

## Troubleshooting

### Docker Issues

**Services won't start:**
```bash
# Check Docker is running
docker info

# View detailed logs
docker compose logs

# Check for port conflicts
lsof -i :5432  # PostgreSQL
lsof -i :80    # Caddy
lsof -i :8025  # Mailpit
```

**Port already in use:**
```bash
# Find process using port
lsof -i :5432

# Kill process (replace PID)
kill -9 <PID>

# Or change port in docker-compose.yml
```

### Database Connection Issues

**Can't connect to PostgreSQL:**

1. Verify service is running:
   ```bash
   docker compose ps postgres
   ```

2. Check DATABASE_URL in .env matches docker-compose.yml:
   ```bash
   grep DATABASE_URL .env
   grep POSTGRES_ docker/docker-compose.yml
   ```

3. Wait for health check:
   ```bash
   docker compose ps
   # Wait until postgres shows "healthy"
   ```

### Python/uv Issues

**uv not found:**
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (add to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.cargo/bin:$PATH"

# Reload shell
source ~/.bashrc  # or ~/.zshrc
```

**Wrong Python version:**
```bash
# Check available Python versions
python3.12 --version

# Specify Python version for uv
uv venv --python python3.12
```

### Frontend Issues

**npm install fails:**
```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

**Port 3000 already in use:**
```bash
# Change Nuxt port in nuxt.config.ts
export default defineNuxtConfig({
  devServer: {
    port: 3001
  }
})
```

### General Issues

**Environment variables not loading:**

1. Ensure .env exists: `ls -la .env`
2. Check for syntax errors in .env
3. Restart Docker services: `docker compose restart`

**Git tracking sensitive files:**

```bash
# Check what's tracked
git status

# If .env is showing up
git rm --cached .env
git commit -m "Remove .env from tracking"
```

## Next Steps

After successful setup:

1. **Backend Development**: Start with Feature 1.2 (Database Foundation)
2. **Frontend Development**: Start with Feature 4.1 (Nuxt Project Setup)
3. **Authentication**: Proceed to Phase 3 features (JWT auth implementation)

## Additional Resources

- [PyNuxtBase Constitution](../.specify/memory/constitution.md)
- [Architecture Overview](./architecture.md)
- [Technical Specification](./tech-stack.md)
- [Quickstart Verification](../specs/001-project-setup/quickstart.md)

## Getting Help

- Check [GitHub Issues](https://github.com/your-repo/issues)
- Review [Troubleshooting](#troubleshooting) section above
- Consult project documentation in `docs/` directory
