#!/usr/bin/env bash
# =============================================================================
#  Kitale Capital — Local Development Server
#
#  Starts the Django dev server AND Tailwind CSS watcher in parallel.
#  Press Ctrl+C once to stop both.
#
#  Usage:
#    chmod +x scripts/start_dev.sh
#    ./scripts/start_dev.sh
#
#  Optional port override:
#    PORT=8080 ./scripts/start_dev.sh
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

PORT="${PORT:-8000}"

# ── Colour helpers ────────────────────────────────────────────────────────────

BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
RESET='\033[0m'

# ── Pre-flight checks ─────────────────────────────────────────────────────────

if [[ ! -f "venv/bin/python" ]]; then
    echo -e "${YELLOW}Virtual environment not found.${RESET}"
    echo "Run: python3 -m venv venv && venv/bin/pip install -r requirements.txt"
    exit 1
fi

if [[ ! -f "node_modules/.bin/tailwindcss" ]]; then
    echo -e "${YELLOW}Tailwind CLI not found.${RESET}"
    echo "Run: npm install"
    exit 1
fi

if [[ ! -f ".env" ]]; then
    echo -e "${YELLOW}.env file not found — copying from .env.example${RESET}"
    cp .env.example .env
fi

# ── Kill existing processes on clean exit ─────────────────────────────────────

TAILWIND_PID=""
DJANGO_PID=""

cleanup() {
    echo -e "\n\n${YELLOW}Shutting down...${RESET}"
    [[ -n "$TAILWIND_PID" ]] && kill "$TAILWIND_PID" 2>/dev/null || true
    [[ -n "$DJANGO_PID" ]]   && kill "$DJANGO_PID"   2>/dev/null || true
    wait 2>/dev/null || true
    echo -e "${GREEN}Done.${RESET}"
}
trap cleanup EXIT INT TERM

# ── Banner ────────────────────────────────────────────────────────────────────

echo -e "\n${BOLD}╔══════════════════════════════════════════════╗${RESET}"
echo -e "${BOLD}║   Kitale Capital — Development Server        ║${RESET}"
echo -e "${BOLD}╚══════════════════════════════════════════════╝${RESET}\n"
echo -e "  ${BLUE}→${RESET} Django:   http://localhost:${PORT}"
echo -e "  ${BLUE}→${RESET} Admin:    http://localhost:${PORT}/administration/login/"
echo -e "  ${BLUE}→${RESET} CMS:      http://localhost:${PORT}/cms/login/"
echo -e "  ${BLUE}→${RESET} Tailwind: watching for template changes"
echo -e "\n  Press ${BOLD}Ctrl+C${RESET} to stop.\n"

# ── Start Tailwind watcher ────────────────────────────────────────────────────

echo -e "${YELLOW}[Tailwind]${RESET} Starting CSS watcher..."
node_modules/.bin/tailwindcss \
    -i static/src/css/input.css \
    -o static/dist/main.css \
    --watch \
    2>&1 | sed "s/^/$(echo -e "${YELLOW}[CSS]${RESET}") /" &
TAILWIND_PID=$!

# Give Tailwind a moment to do its first build
sleep 2

# ── Start Django dev server ───────────────────────────────────────────────────

echo -e "${GREEN}[Django]${RESET}  Starting development server on port ${PORT}..."
DJANGO_SETTINGS_MODULE=config.settings.development \
    venv/bin/python manage.py runserver "0.0.0.0:${PORT}" \
    2>&1 | sed "s/^/$(echo -e "${GREEN}[Django]${RESET}") /" &
DJANGO_PID=$!

# ── Wait ──────────────────────────────────────────────────────────────────────

wait "$DJANGO_PID"
