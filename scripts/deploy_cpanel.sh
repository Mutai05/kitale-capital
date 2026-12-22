#!/usr/bin/env bash
# Run on cPanel after updating the application checkout or uploading a release.
# Node/npm are intentionally not used here; compiled static assets must be in Git.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/cpanel_common.sh"
cd "$PROJECT_ROOT"

SKIP_MIGRATE=false
SKIP_STATIC=false

usage() {
    cat <<'EOF'
Usage: bash scripts/deploy_cpanel.sh [--skip-migrate] [--skip-static]

Run on cPanel after deploying the compiled application files.
EOF
}

for arg in "$@"; do
    case "$arg" in
        --skip-migrate) SKIP_MIGRATE=true ;;
        --skip-static) SKIP_STATIC=true ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown option: $arg" >&2; usage >&2; exit 2 ;;
    esac
done

if [[ ! -f manage.py || ! -f requirements.txt ]]; then
    echo "Run this script from a deployed Kitale Capital application checkout." >&2
    exit 1
fi

PYTHON="$(resolve_cpanel_python "$PROJECT_ROOT")"
export DJANGO_SETTINGS_MODULE="config.settings.production"

for asset in \
    static/dist/main.css \
    static/dist/js/htmx.min.js \
    static/dist/js/alpine.min.js
do
    if [[ ! -s "$asset" ]]; then
        echo "Required built asset is missing or empty: $asset" >&2
        echo "Build locally with 'npm ci && npm run build', then deploy the generated files." >&2
        exit 1
    fi
done

mkdir -p logs tmp media private_storage
chmod 700 logs tmp private_storage
chmod 755 media
for env_file in .env.production .env; do
    if [[ -f "$env_file" ]]; then
        chmod 600 "$env_file"
    fi
done

echo "Using cPanel Python: $("$PYTHON" --version 2>&1)"
echo "Installing Python dependencies..."
"$PYTHON" -m pip install -r requirements.txt

echo "Checking production settings..."
"$PYTHON" manage.py check --deploy

if [[ "$SKIP_MIGRATE" == false ]]; then
    echo "Applying database migrations..."
    "$PYTHON" manage.py migrate --noinput
else
    echo "Skipping database migrations (--skip-migrate)."
fi

if [[ "$SKIP_STATIC" == false ]]; then
    echo "Collecting compiled static assets..."
    "$PYTHON" manage.py collectstatic --noinput
else
    echo "Skipping static collection (--skip-static)."
fi

touch tmp/restart.txt
echo "Deployment steps completed; Passenger will restart on the next request."
