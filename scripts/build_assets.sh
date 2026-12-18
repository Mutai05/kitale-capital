#!/usr/bin/env bash
# =============================================================================
#  Kitale Capital — Build CSS Assets
#
#  Compiles Tailwind CSS for production (minified).
#  Run this before every commit that changes templates or CSS.
#
#  Usage:
#    chmod +x scripts/build_assets.sh
#    ./scripts/build_assets.sh
#
#  Watch mode (rebuilds on file change):
#    ./scripts/build_assets.sh --watch
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
RESET='\033[0m'

WATCH_MODE=false
[[ "${1:-}" == "--watch" ]] && WATCH_MODE=true

if [[ ! -f "node_modules/.bin/tailwindcss" ]]; then
    echo -e "${RED}Tailwind CLI not found. Run: npm install${RESET}"
    exit 1
fi

if $WATCH_MODE; then
    echo -e "${YELLOW}Watching for changes...${RESET} (Ctrl+C to stop)"
    node_modules/.bin/tailwindcss \
        -i static/src/css/input.css \
        -o static/dist/main.css \
        --watch
else
    echo -e "${YELLOW}Building CSS (minified)...${RESET}"
    node_modules/.bin/tailwindcss \
        -i static/src/css/input.css \
        -o static/dist/main.css \
        --minify

    CSS_SIZE=$(du -sh static/dist/main.css | cut -f1)
    echo -e "${GREEN}✓ Built: static/dist/main.css (${CSS_SIZE})${RESET}"
    echo ""
    echo "  Next steps:"
    echo "    git add static/dist/main.css && git commit -m 'build: update CSS'"
fi
