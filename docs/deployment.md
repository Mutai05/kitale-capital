# Kitale Capital — Deployment Guide (cPanel)

## Prerequisites

- cPanel shared hosting with Python Application support (Phusion Passenger)
- MySQL 8.0+ database created in cPanel
- SSL certificate active on the domain
- SSH access to the cPanel server

## Local preparation

Before every deployment:

```bash
# 1. Build Tailwind CSS (minified)
./scripts/build_assets.sh

# 2. Run the full deploy script (checks git, Django, migrations, CSS)
./scripts/deploy_production.sh
```

## cPanel first-time setup

### 1. Create the Python Application

In cPanel → Python App:
- Python version: 3.11 (or latest available)
- Application root: `kitale-capital/`
- Application URL: `kitalecapital.co.ke`
- Application startup file: `passenger_wsgi.py`
- Set `DJANGO_SETTINGS_MODULE` = `config.settings.production`

### 2. Create `passenger_wsgi.py`

```python
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
from config.wsgi import application
```

### 3. Set environment variables

In cPanel → Python App → Environment Variables (or `.env.production`):

```
DJANGO_SECRET_KEY=<strong unique key>
DJANGO_ALLOWED_HOSTS=kitalecapital.co.ke,www.kitalecapital.co.ke
SITE_URL=https://kitalecapital.co.ke
DB_NAME=<mysql database name>
DB_USER=<mysql user>
DB_PASSWORD=<mysql password>
DB_HOST=localhost
DB_PORT=3306
EMAIL_HOST=<smtp server>
EMAIL_HOST_USER=<smtp email>
EMAIL_HOST_PASSWORD=<smtp password>
INTERNAL_NOTIFICATION_EMAILS=admin@kitalecapital.co.ke
```

### 4. Install dependencies

In cPanel Terminal:
```bash
cd ~/kitale-capital
source venv/bin/activate
pip install -r requirements.txt
pip install mysqlclient  # requires libmysqlclient-dev
```

## Post-deployment steps (every deploy)

```bash
cd ~/kitale-capital
source venv/bin/activate

# Apply migrations
DJANGO_SETTINGS_MODULE=config.settings.production python manage.py migrate --noinput

# Collect static files
DJANGO_SETTINGS_MODULE=config.settings.production python manage.py collectstatic --noinput

# Restart Passenger
touch tmp/restart.txt

# Validate
bash scripts/validate_deployment.sh https://www.kitalecapital.co.ke
```

## Backup before every migration

```bash
bash scripts/backup_database.sh
```

## Automated backups (cPanel cron)

Schedule a daily backup via cPanel → Cron Jobs. Set it to run at 02:00 every day:

```
0 2 * * * cd ~/kitale-capital && bash scripts/backup_database.sh >> ~/kitale-capital/logs/backup.log 2>&1
```

The script keeps 30 days of compressed backups in `backups/db/` and removes older files automatically.

## Directory permissions

```bash
chmod 755 ~/kitale-capital/
chmod -R 644 ~/kitale-capital/static/
chmod 700 ~/kitale-capital/private_storage/
chmod 700 ~/kitale-capital/logs/
mkdir -p ~/kitale-capital/logs ~/kitale-capital/tmp
```
