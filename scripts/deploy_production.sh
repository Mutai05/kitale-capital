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
#    1. Checks the deployment branch and reports uncommitted changes
#    2. Runs Django system checks against local development settings
#    3. Compiles Tailwind CSS and copies local HTMX / Alpine assets
#    4. Reports generated assets for review and commit (never commits automatically)
#    5. Prints the cPanel manual deployment checklist
#
#  cPanel deployment is manual (SSH upload or Git pull from cPanel terminal):
#    The script ends with a step-by-step checklist you follow on cPanel.
#
#  CONFIGURE these variables for your environment:
# =============================================================================

set -euo pipefail

# ── Configuration ─────────────────────────────────────────────────────────────

SITE_URL="https://kitalecapital.softwaretechub.com"
CPANEL_USER="your_cpanel_username"            # your cPanel account username
CPANEL_HOST="kitalecapital.softwaretechub.com" # SSH hostname (or IP)
CPANEL_SSH_PORT="22"                          # cPanel SSH port (often 2222 on shared hosts)
CPANEL_APP_DIR="/home/${CPANEL_USER}/kitale-capital"   # path on cPanel server
REQUIRED_BRANCH="main"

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
# STEP 4 — Build static assets
# =============================================================================
step "4. Build CSS assets"

if [[ ! -f "node_modules/.bin/tailwindcss" ]]; then
    error "Node dependencies not found. Run: npm ci"
fi

bash scripts/build_assets.sh

CSS_SIZE=$(du -sh static/dist/main.css | cut -f1)
success "Compiled assets ready: static/dist/main.css (${CSS_SIZE})"

# =============================================================================
# STEP 5 — Report generated assets
# =============================================================================
step "5. Review generated assets"

ASSET_STATUS=$(git status --short -- static/dist/main.css static/dist/js)
if [[ -n "$ASSET_STATUS" ]]; then
    info "Generated assets need review and must be committed before deployment:"
    echo "$ASSET_STATUS"
    echo "  git add static/dist/main.css static/dist/js/"
    echo "  git commit -m 'build: update production static assets'"
else
    success "Compiled static assets are unchanged."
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
echo "  4. Open cPanel Terminal and run the deployment script below"
echo ""
echo -e "${BOLD}Option B — SSH manual pull:${RESET}"
echo "  ssh -p ${CPANEL_SSH_PORT} ${CPANEL_USER}@${CPANEL_HOST}"
echo "  cd ${CPANEL_APP_DIR}"
echo "  git pull origin ${REQUIRED_BRANCH}"
echo ""
echo -e "${BOLD}POST-DEPLOY commands (run in cPanel Terminal after the pull):${RESET}"
echo ""
echo "  cd ${CPANEL_APP_DIR}"
echo "  bash scripts/deploy_cpanel.sh"
echo "  bash scripts/validate_cpanel.sh"
echo "  # Optional public HTTP smoke test:"
echo "  bash scripts/validate_deployment.sh ${SITE_URL}"
echo ""
echo -e "${BOLD}Environment variables required in the private cPanel .env file:${RESET}"
echo "  DJANGO_SECRET_KEY     — unique secret key"
echo "  DJANGO_ALLOWED_HOSTS  — kitalecapital.softwaretechub.com"
echo "  DB_NAME               — MySQL database name"
echo "  DB_USER               — MySQL username"
echo "  DB_PASSWORD           — MySQL password"
echo "  DB_HOST               — usually localhost"
echo "  EMAIL_HOST            — SMTP server"
echo "  EMAIL_PORT            — 465"
echo "  EMAIL_USE_SSL         — True"
echo "  EMAIL_USE_TLS         — False"
echo "  EMAIL_HOST_USER       — SMTP username"
echo "  EMAIL_HOST_PASSWORD   — SMTP password"
echo ""
echo -e "${GREEN}${BOLD}✓ Local preparation complete. Source commit: ${COMMIT_SHA}${RESET}"
echo "  Commit any generated assets before deploying them to cPanel."
echo ""
