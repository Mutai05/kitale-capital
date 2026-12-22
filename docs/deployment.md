# Kitale Capital — cPanel Deployment

## Application and asset architecture

- Django uses `config.settings.development` locally and
  `config.settings.production` on cPanel. The root `passenger_wsgi.py` is the
  Phusion Passenger entry point.
- Production uses MySQL, WhiteNoise, and Django staticfiles. `collectstatic`
  gathers files from `static/src/` and `static/dist/` into `staticfiles/`.
- Tailwind CSS, HTMX, and Alpine.js are build-time npm assets. Run the Node build
  locally; cPanel only needs Python. The deployable files are
  `static/dist/main.css` and `static/dist/js/{htmx.min.js,alpine.min.js}`.
- `node_modules/` is excluded by Git and must not be included in uploaded
  archives. Keep the compiled files in Git so cPanel receives them with the
  application source.

## Prerequisites

- cPanel Python Application support (Phusion Passenger), SSH/Terminal access
- A Python version supported by the Django range declared in `requirements.txt`
- A MySQL database and user created in cPanel
- An active SSL certificate for the deployed hostname
- Locally: Node.js/npm and the project Python virtualenv

## First-time cPanel setup

1. Clone the repository using cPanel Git Version Control into the application
   root (for example `~/kitale-capital`).
2. In **cPanel → Setup Python App**, create the application:
   - Application root: the repository directory
   - Application URL: the desired domain
   - Startup file: `passenger_wsgi.py`
   - Entry point: `application`
   - Python version: one supported by the Django version in `requirements.txt`
   - `DJANGO_SETTINGS_MODULE=config.settings.production`
3. Use **Update** in the Python App panel to generate its Passenger directives in
   `.htaccess`. Deployment scripts read `PassengerPython` from this file and do
   not rewrite cPanel-managed paths.
4. Create a private `.env.production` file in the application root with
   production values (or use `.env` if that is your established convention):

   ```dotenv
   DJANGO_SECRET_KEY=<unique-long-random-secret>
   DJANGO_ALLOWED_HOSTS=kitalecapital.softwaretechub.com
   SITE_URL=https://kitalecapital.softwaretechub.com
   DB_NAME=<cpanel_mysql_database>
   DB_USER=<cpanel_mysql_user>
   DB_PASSWORD=<strong-database-password>
   DB_HOST=localhost
   DB_PORT=3306
   EMAIL_HOST=<smtp-server>
   EMAIL_PORT=465
   EMAIL_USE_SSL=True
   EMAIL_USE_TLS=False
   EMAIL_HOST_USER=<smtp-user>
   EMAIL_HOST_PASSWORD=<smtp-password>
   DEFAULT_FROM_EMAIL=Kitale Capital <sender-email>
   INTERNAL_NOTIFICATION_EMAILS=<staff-email>
   ```

   Keep the file out of Git and run `chmod 600 .env.production`. Production
   settings load `.env.production` before `.env`; cPanel's process environment
   still takes precedence. The same values are used by Passenger and deployment
   commands. Production settings reject the unsafe default secret and missing
   database credentials.
5. Before the first deployment, review the database backup/restore plan and
   ensure the cPanel app can write to `logs/`, `tmp/`, `media/`,
   `private_storage/`, and `staticfiles/`.

## Build and deploy (every release)

### On the local development machine

```bash
npm ci
npm run build
```

This compiles Tailwind CSS and copies the pinned HTMX and Alpine.js browser
builds into `static/dist/`. Review and commit the generated assets with the
application changes; `scripts/deploy_production.sh` does not create commits.

```bash
git add static/dist/main.css static/dist/js/
git commit -m "build: update production static assets"
git push origin main
```

Do not run `npm install`, `npm run build`, or upload `node_modules/` on cPanel.
For ZIP uploads, include the compiled files and exclude `node_modules/`.

### On cPanel

Update the checkout with cPanel Git Version Control or `git pull`, then run:

```bash
cd ~/kitale-capital
bash scripts/deploy_cpanel.sh
bash scripts/validate_cpanel.sh
```

`deploy_cpanel.sh` resolves the Python interpreter configured by Passenger,
installs `requirements.txt` (including PyMySQL for cPanel MySQL), runs the
production system check, applies migrations, collects static files, and touches
`tmp/restart.txt`. It never invokes Node/npm. Use `--skip-migrate` or
`--skip-static` only when intentionally skipping that step.

WhiteNoise serves collected static files, not user-uploaded media. If the site
uses public CMS images, configure the domain's document root or Apache mapping to
serve `media/` at `/media/`. Do not expose `private_storage/`; application
documents there must remain behind authenticated download views.

Run an external HTTP smoke test after deployment:

```bash
bash scripts/validate_deployment.sh https://kitalecapital.softwaretechub.com
```

It checks public routes and verifies that the CSS, application JavaScript, HTMX,
and Alpine.js files are served.

## Backups

Take a database backup before schema changes:

```bash
bash scripts/backup_database.sh
```

For scheduled backups, configure the existing backup script in **cPanel → Cron
Jobs** and ensure its output path is writable and monitored.
