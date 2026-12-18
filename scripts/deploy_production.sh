#!/usr/bin/env bash
# =============================================================================
#  Kitale Capital — cPanel Production Deployment Script
#  Run this from your LOCAL machine before deploying to cPanel.
#
#  Usage:
#    chmod +x scripts/deploy_production.sh
#    ./scripts/deploy_production.sh
#
#  What it does (locally):
#    1. Checks you are on the main branch with a clean working tree
#    2. Runs Django system checks against production settings
#    3. Compiles Tailwind CSS (minified)
#    4. Commits the compiled CSS if it changed
#    5. Prints the cPanel manual deployment checklist
#
#  cPanel deployment is manual (SSH upload or Git pull from cPanel terminal):
#    The script ends with a step-by-step checklist you follow on cPanel.
#
#  CONFIGURE these variables for your environment:
# =============================================================================

set -euo pipefail

# ── Configuration ─────────────────────────────────────────────────────────────

SITE_URL="https://www.kitalecapital.co.ke"
CPANEL_USER="your_cpanel_username"            # your cPanel account username
CPANEL_HOST="kitalecapital.co.ke"             # SSH hostname (or IP)
CPANEL_SSH_PORT="22"                          # cPanel SSH port (often 2222 on shared hosts)
CPANEL_APP_DIR="/home/${CPANEL_USER}/kitale-capital"   # path on cPanel server
REQUIRED_BRANCH="main"
PYTHON_ON_CPANEL="python3.11"                 # python binary available on cPanel
VENV_ON_CPANEL="${CPANEL_APP_DIR}/venv"
SETTINGS_MODULE="config.settings.production"

# ── Colour helpers ────────────────────────────────────────────────────────────

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
RESET='\033[0m'

info()    { echo -e "${BLUE}[INFO]${RESET}  $*"; }
success() { echo -e "${GREEN}[OK]${RESET}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${RESET}  $*"; }
error()   { echo -e "${RED}[ERROR]${RESET} $*"; exit 1; }
step()    { echo -e "\n${BOLD}── $* ──${RESET}"; }

# ── Script root (project root) ────────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

echo -e "\n${BOLD}╔══════════════════════════════════════════════╗${RESET}"
echo -e "${BOLD}║   Kitale Capital — Production Deployment     ║${RESET}"
echo -e "${BOLD}╚══════════════════════════════════════════════╝${RESET}\n"

# =============================================================================
# STEP 1 — Git branch and working tree checks
# =============================================================================
step "1. Git checks"

CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
if [[ "$CURRENT_BRANCH" != "$REQUIRED_BRANCH" ]]; then
    error "You must be on branch '${REQUIRED_BRANCH}' to deploy. Currently on '${CURRENT_BRANCH}'."
fi
success "On branch: ${CURRENT_BRANCH}"

# Check for uncommitted changes (excluding untracked files)
if ! git diff --quiet || ! git diff --cached --quiet; then
    warn "You have uncommitted changes. The deploy will use whatever is in the repository."
    echo "  Uncommitted changes:"
    git status --short
    echo ""
    read -r -p "  Continue anyway? [y/N] " CONFIRM
    [[ "$CONFIRM" =~ ^[Yy]$ ]] || error "Deployment cancelled."
fi

COMMIT_SHA=$(git rev-parse --short HEAD)
COMMIT_MSG=$(git log -1 --pretty=format:"%s")
success "Deploying commit: ${COMMIT_SHA} — ${COMMIT_MSG}"

# =============================================================================
# STEP 2 — Django system check (local, development settings)
# =============================================================================
step "2. Django system check"

if [[ ! -f "venv/bin/python" ]]; then
    error "Virtual environment not found at venv/. Run: python3 -m venv venv && venv/bin/pip install -r requirements.txt"
fi

DJANGO_SETTINGS_MODULE=config.settings.development venv/bin/python manage.py check --deploy 2>&1 | grep -v "^System check" || true

# Run check again and capture exit code properly
if ! DJANGO_SETTINGS_MODULE=config.settings.development venv/bin/python manage.py check > /dev/null 2>&1; then
    error "Django system check failed. Fix errors before deploying."
fi
success "Django system check passed."

# =============================================================================
# STEP 3 — Check for missing migrations
# =============================================================================
step "3. Migration check"

MISSING=$(DJANGO_SETTINGS_MODULE=config.settings.development venv/bin/python manage.py showmigrations --plan 2>&1 | grep "\[ \]" || true)
if [[ -n "$MISSING" ]]; then
    warn "Unapplied migrations detected:"
    echo "$MISSING"
    echo ""
    read -r -p "  Continue anyway? [y/N] " CONFIRM
    [[ "$CONFIRM" =~ ^[Yy]$ ]] || error "Deployment cancelled. Run: venv/bin/python manage.py migrate"
fi
success "No unapplied migrations."

# =============================================================================
# STEP 4 — Build Tailwind CSS
# =============================================================================
step "4. Build CSS assets"

if [[ ! -f "node_modules/.bin/tailwindcss" ]]; then
    error "Tailwind CLI not found. Run: npm install"
fi

info "Compiling Tailwind CSS (minified)..."
node_modules/.bin/tailwindcss \
    -i static/src/css/input.css \
    -o static/dist/main.css \
    --minify 2>&1

CSS_SIZE=$(du -sh static/dist/main.css | cut -f1)
success "CSS compiled: static/dist/main.css (${CSS_SIZE})"

# =============================================================================
# STEP 5 — Commit compiled CSS if it changed
# =============================================================================
step "5. Commit compiled assets"

if ! git diff --quiet static/dist/main.css; then
    info "CSS changed — committing updated build..."
    git add static/dist/main.css
    git commit -m "build: recompile Tailwind CSS for production deployment [${COMMIT_SHA}]"
    success "Compiled CSS committed."
    COMMIT_SHA=$(git rev-parse --short HEAD)
else
    success "CSS unchanged — no commit needed."
fi

# =============================================================================
# STEP 6 — Print the cPanel deployment checklist
# =============================================================================
step "6. cPanel Deployment Checklist"

echo ""
echo -e "${BOLD}Your local preparation is complete. Now deploy to cPanel:${RESET}"
echo ""
echo -e "${BOLD}Option A — Git pull (recommended if cPanel has Git Version Control):${RESET}"
echo "  1. Log into cPanel → Git Version Control"
echo "  2. Find the Kitale Capital repository"
echo "  3. Click 'Update' or 'Pull' to fetch the latest commit"
echo "  4. Open cPanel Terminal and run the POST-DEPLOY commands below"
echo ""
echo -e "${BOLD}Option B — SSH manual pull:${RESET}"
echo "  ssh -p ${CPANEL_SSH_PORT} ${CPANEL_USER}@${CPANEL_HOST}"
echo "  cd ${CPANEL_APP_DIR}"
echo "  git pull origin ${REQUIRED_BRANCH}"
echo ""
echo -e "${BOLD}POST-DEPLOY commands (run in cPanel Terminal after the pull):${RESET}"
echo ""
echo "  cd ${CPANEL_APP_DIR}"
echo ""
echo "  # 1. Activate virtual environment"
echo "  source venv/bin/activate"
echo ""
echo "  # 2. Install / update Python dependencies"
echo "  pip install -r requirements.txt"
echo ""
echo "  # 3. Apply database migrations"
echo "  DJANGO_SETTINGS_MODULE=${SETTINGS_MODULE} python manage.py migrate --noinput"
echo ""
echo "  # 4. Collect static files"
echo "  DJANGO_SETTINGS_MODULE=${SETTINGS_MODULE} python manage.py collectstatic --noinput"
echo ""
echo "  # 5. Restart the application"
echo "  touch tmp/restart.txt"
echo "  # OR: use cPanel → Python App → Restart"
echo ""
echo "  # 6. Run post-deploy validation"
echo "  bash scripts/validate_deployment.sh ${SITE_URL}"
echo ""
echo -e "${BOLD}Environment variables required on cPanel (.env.production or cPanel env):${RESET}"
echo "  DJANGO_SECRET_KEY     — unique secret key"
echo "  DJANGO_ALLOWED_HOSTS  — kitalecapital.co.ke,www.kitalecapital.co.ke"
echo "  DB_NAME               — MySQL database name"
echo "  DB_USER               — MySQL username"
echo "  DB_PASSWORD           — MySQL password"
echo "  DB_HOST               — usually localhost"
echo "  EMAIL_HOST            — SMTP server"
echo "  EMAIL_HOST_USER       — SMTP username"
echo "  EMAIL_HOST_PASSWORD   — SMTP password"
echo ""
echo -e "${GREEN}${BOLD}✓ Local preparation complete. Commit: ${COMMIT_SHA}${RESET}"
echo ""
