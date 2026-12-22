#!/usr/bin/env bash
# Validate the deployed cPanel application without changing its database or assets.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/cpanel_common.sh"
cd "$PROJECT_ROOT"

GREEN='\033[0;32m'; RED='\033[0;31m'; YELLOW='\033[1;33m'; RESET='\033[0m'
FAILURES=0

pass() { echo -e "  ${GREEN}✓${RESET} $*"; }
fail() { echo -e "  ${RED}✗${RESET} $*"; FAILURES=$((FAILURES + 1)); }
warn() { echo -e "  ${YELLOW}!${RESET} $*"; }

if ! PYTHON="$(resolve_cpanel_python "$PROJECT_ROOT")"; then
    fail "Could not resolve the cPanel Python environment"
    echo "Fix the Python app in cPanel or activate its virtualenv, then rerun this script."
    exit "$FAILURES"
fi

export DJANGO_SETTINGS_MODULE="config.settings.production"
pass "Python: $("$PYTHON" --version 2>&1)"

for asset in \
    static/dist/main.css \
    static/dist/js/htmx.min.js \
    static/dist/js/alpine.min.js
do
    if [[ -s "$asset" ]]; then
        pass "Built asset exists: $asset"
    else
        fail "Built asset missing or empty: $asset (build locally before deployment)"
    fi
done

if [[ -f .htaccess ]] && grep -Eiq '^[[:space:]]*PassengerAppRoot[[:space:]]' .htaccess; then
    pass "PassengerAppRoot is configured"
else
    fail "PassengerAppRoot is missing from .htaccess; create/update the Python app in cPanel"
fi

if [[ -f .htaccess ]] && grep -Eiq '^[[:space:]]*PassengerPython[[:space:]]' .htaccess; then
    pass "PassengerPython is configured"
else
    fail "PassengerPython is missing from .htaccess; create/update the Python app in cPanel"
fi

if [[ -f passenger_wsgi.py ]]; then
    pass "Passenger startup file exists"
else
    fail "passenger_wsgi.py is missing"
fi

if [[ -d node_modules ]]; then
    warn "node_modules exists on cPanel; it is not needed at runtime and should be excluded from uploads"
else
    pass "No node_modules directory on cPanel"
fi

if "$PYTHON" -c 'from importlib.metadata import version; import django, pymysql; print("Django", django.get_version(), "| PyMySQL", version("PyMySQL"))'; then
    pass "Django and PyMySQL are importable"
else
    fail "Python dependencies are missing; run scripts/deploy_cpanel.sh"
fi

if "$PYTHON" manage.py check --deploy; then
    pass "Django production checks passed"
else
    fail "Django production checks failed"
fi

if "$PYTHON" manage.py migrate --check; then
    pass "Database is reachable and migrations are current"
else
    fail "Database check failed or migrations are pending; run scripts/deploy_cpanel.sh"
fi

for directory in logs tmp media private_storage staticfiles; do
    if [[ -d "$directory" && -w "$directory" ]]; then
        pass "$directory/ exists and is writable"
    else
        warn "$directory/ is missing or not writable; deployment creates logs/ and tmp/"
    fi
done

if [[ -f tmp/restart.txt ]]; then
    pass "Passenger restart marker exists"
else
    warn "tmp/restart.txt is missing"
fi

if [[ "$FAILURES" -gt 0 ]]; then
    echo "$FAILURES cPanel validation check(s) failed."
    exit "$FAILURES"
fi

echo "cPanel validation passed."
