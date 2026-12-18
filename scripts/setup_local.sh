#!/usr/bin/env bash
# =============================================================================
#  Kitale Capital — Local Development Environment Setup
#
#  Run once after cloning the repository on a new machine.
#
#  Usage:
#    chmod +x scripts/setup_local.sh
#    ./scripts/setup_local.sh
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
RESET='\033[0m'

step() { echo -e "\n${BOLD}── $* ──${RESET}"; }
ok()   { echo -e "  ${GREEN}✓${RESET}  $*"; }
info() { echo -e "  ${YELLOW}→${RESET}  $*"; }

echo -e "\n${BOLD}Kitale Capital — Setting up local environment${RESET}\n"

# ── Python virtual environment ────────────────────────────────────────────────
step "Python virtual environment"
if [[ ! -d "venv" ]]; then
    python3 -m venv venv
    ok "Virtual environment created."
else
    ok "Virtual environment already exists."
fi

step "Installing Python dependencies"
venv/bin/pip install --upgrade pip -q
venv/bin/pip install -r requirements.txt -q
ok "Python dependencies installed."

# ── Node / Tailwind ───────────────────────────────────────────────────────────
step "Node dependencies (Tailwind CSS)"
if command -v npm &>/dev/null; then
    npm install --silent
    ok "Node dependencies installed."
else
    echo -e "  ${YELLOW}npm not found — skipping Tailwind install.${RESET}"
    echo "  Install Node.js from https://nodejs.org then run: npm install"
fi

# ── Environment file ──────────────────────────────────────────────────────────
step ".env file"
if [[ ! -f ".env" ]]; then
    cp .env.example .env
    ok "Created .env from .env.example — edit it with your local credentials."
else
    ok ".env already exists."
fi

# ── Database migrations ───────────────────────────────────────────────────────
step "Database migrations"
venv/bin/python manage.py migrate --run-syncdb -q
ok "Migrations applied."

# ── Seed data ─────────────────────────────────────────────────────────────────
step "Seed data"
read -r -p "  Load demo seed data? (products, branches, FAQs) [Y/n] " SEED
if [[ ! "$SEED" =~ ^[Nn]$ ]]; then
    venv/bin/python manage.py shell < scripts/seed_data.py
    ok "Seed data loaded."
else
    info "Skipped seed data."
fi

# ── Superuser ─────────────────────────────────────────────────────────────────
step "Superuser account"
HAS_SUPER=$(venv/bin/python manage.py shell -c \
    "from apps.accounts.models import User; print(User.objects.filter(is_superuser=True).count())" 2>/dev/null || echo "0")
if [[ "$HAS_SUPER" -gt 0 ]]; then
    ok "Superuser already exists."
else
    echo "  Create a superuser account:"
    venv/bin/python manage.py createsuperuser --email admin@kitalecapital.co.ke
fi

# ── Build CSS ─────────────────────────────────────────────────────────────────
step "Build CSS"
if [[ -f "node_modules/.bin/tailwindcss" ]]; then
    bash scripts/build_assets.sh
else
    info "Skipping CSS build (npm not installed)."
    if [[ -f "static/dist/main.css" ]]; then
        ok "Pre-built static/dist/main.css exists in repo — pages will render correctly."
    fi
fi

# ── Done ──────────────────────────────────────────────────────────────────────
echo -e "\n${BOLD}╔══════════════════════════════════════════════╗${RESET}"
echo -e "${BOLD}║   Setup complete!                            ║${RESET}"
echo -e "${BOLD}╚══════════════════════════════════════════════╝${RESET}\n"
echo "  Start the dev server:"
echo "    ./scripts/start_dev.sh"
echo ""
echo "  Or manually:"
echo "    venv/bin/python manage.py runserver"
echo ""
echo "  URLs:"
echo "    Public site:   http://localhost:8000/"
echo "    Admin:         http://localhost:8000/administration/login/"
echo "    CMS:           http://localhost:8000/cms/login/"
echo "    Django admin:  http://localhost:8000/django-admin/"
echo ""
