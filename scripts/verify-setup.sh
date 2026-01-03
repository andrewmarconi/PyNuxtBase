#!/bin/bash
# PyNuxtBase Environment Verification Script
# Based on specs/001-project-setup/quickstart.md

set -e  # Exit on error

echo "=== PyNuxtBase Environment Verification ==="
echo ""

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

success_count=0
fail_count=0

check_pass() {
    echo -e "${GREEN}✓${NC} $1"
    ((success_count++))
}

check_fail() {
    echo -e "${RED}✗${NC} $1"
    ((fail_count++))
}

check_warn() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# 1. Docker services
echo "1. Checking Docker services..."
if docker compose -f docker/docker-compose.yml ps 2>/dev/null | grep -q "Up"; then
    check_pass "Docker services running"
else
    check_fail "Docker services down (run: cd docker && docker compose up -d)"
fi

# 2. Database
echo "2. Checking database..."
if docker compose -f docker/docker-compose.yml exec -T postgres psql -U pynuxtbase -d pynuxtbase -c "SELECT 1;" >/dev/null 2>&1; then
    check_pass "Database accessible"
else
    check_fail "Database not accessible"
fi

# 3. Caddy
echo "3. Checking Caddy..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost 2>/dev/null | grep -q "200\|404\|502"; then
    check_pass "Caddy responding"
else
    check_fail "Caddy not responding"
fi

# 4. Mailpit
echo "4. Checking Mailpit..."
if nc -zv localhost 1025 2>&1 | grep -q "succeeded\|open"; then
    check_pass "Mailpit SMTP ready"
else
    check_fail "Mailpit SMTP down"
fi

# 5. Environment config
echo "5. Checking environment configuration..."
if [ -f .env ]; then
    check_pass ".env exists"
else
    check_warn ".env missing (copy from .env.example)"
fi

# 6. Python environment
echo "6. Checking Python environment..."
if [ -d src/backend/.venv ]; then
    check_pass "Python venv created"
else
    check_warn "Python venv not created (run: cd src/backend && uv venv)"
fi

# 7. Directory structure
echo "7. Checking directory structure..."
if [ -d src/frontend ] && [ -d src/backend ] && [ -d docker ]; then
    check_pass "Directory structure exists"
else
    check_fail "Directory structure incomplete"
fi

# 8. Git configuration
echo "8. Checking Git configuration..."
if git check-ignore .env >/dev/null 2>&1; then
    check_pass ".env is gitignored"
else
    check_fail ".env is NOT gitignored (security risk!)"
fi

echo ""
echo "=== Verification Complete ==="
echo -e "Passed: ${GREEN}${success_count}${NC} | Failed: ${RED}${fail_count}${NC}"
echo ""

if [ $fail_count -eq 0 ]; then
    echo -e "${GREEN}✓ Environment is ready for development!${NC}"
    exit 0
else
    echo -e "${RED}✗ Please fix the failed checks above${NC}"
    exit 1
fi
