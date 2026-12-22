# Kitale Capital

Django application with environment-specific settings in `config/settings/`.
The production deployment uses MySQL, WhiteNoise, and Django staticfiles.

Tailwind CSS is compiled locally; the build also copies pinned HTMX and Alpine.js
assets into `static/dist/`. Commit these generated assets before deploying. cPanel
only runs the Python application and `collectstatic`; it does not need Node.js or
`node_modules`.

See [docs/deployment.md](docs/deployment.md) for local build and cPanel deployment
instructions.