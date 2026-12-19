#!/usr/bin/env bash
# =============================================================================
#  Kitale Capital — Database Backup Script
#
#  Creates a timestamped mysqldump of the production database.
#  Run before every migration or deployment.
#
#  Usage (from cPanel Terminal or cron):
#    bash scripts/backup_database.sh
#
#  Automated via cPanel Cron Jobs (runs at 02:00 daily):
#    0 2 * * * cd ~/kitale-capital && bash scripts/backup_database.sh >> ~/kitale-capital/logs/backup.log 2>&1
#
#  Backups are saved to:  backups/db/kitale_capital_YYYYMMDD_HHMMSS.sql.gz
#  Retention: 30 days (older files deleted automatically)
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# Load .env if it exists
[[ -f ".env" ]] && set -a && source .env && set +a

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
RESET='\033[0m'

# ── Configuration ─────────────────────────────────────────────────────────────

DB_NAME="${DB_NAME:-kitale_capital}"
DB_USER="${DB_USER:-}"
DB_PASSWORD="${DB_PASSWORD:-}"
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-3306}"
BACKUP_DIR="${PROJECT_ROOT}/backups/db"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/kitale_capital_${TIMESTAMP}.sql.gz"
KEEP_DAYS=30

# ── Checks ────────────────────────────────────────────────────────────────────

if [[ -z "$DB_USER" ]] || [[ -z "$DB_PASSWORD" ]]; then
    echo -e "${RED}DB_USER and DB_PASSWORD must be set in .env or environment.${RESET}"
    exit 1
fi

if ! command -v mysqldump &>/dev/null; then
    echo -e "${RED}mysqldump not found. Install MySQL client tools.${RESET}"
    exit 1
fi

# ── Create backup directory ───────────────────────────────────────────────────

mkdir -p "$BACKUP_DIR"

# ── Run backup ────────────────────────────────────────────────────────────────

echo -e "${YELLOW}Backing up database '${DB_NAME}' to ${BACKUP_FILE}...${RESET}"

MYSQL_PWD="$DB_PASSWORD" mysqldump \
    --host="$DB_HOST" \
    --port="$DB_PORT" \
    --user="$DB_USER" \
    --single-transaction \
    --routines \
    --triggers \
    --set-gtid-purged=OFF \
    "$DB_NAME" | gzip > "$BACKUP_FILE"

BACKUP_SIZE=$(du -sh "$BACKUP_FILE" | cut -f1)
echo -e "${GREEN}✓ Backup complete: ${BACKUP_FILE} (${BACKUP_SIZE})${RESET}"

# ── Remove backups older than KEEP_DAYS ──────────────────────────────────────

DELETED=$(find "$BACKUP_DIR" -name "*.sql.gz" -mtime "+${KEEP_DAYS}" -print -delete | wc -l)
if [[ "$DELETED" -gt 0 ]]; then
    echo -e "  Removed ${DELETED} backup(s) older than ${KEEP_DAYS} days."
fi

echo ""
echo "  To restore this backup:"
echo "    gunzip -c ${BACKUP_FILE} | mysql -u ${DB_USER} -p ${DB_NAME}"
echo ""
