# Deploying Saleor to Fly (fly.io)

This file documents an opinionated flow to deploy the Saleor backend to Fly using the project's `Dockerfile`.

Quick steps
1. Install `flyctl` and login:
   ```bash
   brew install superfly/tap/flyctl
   flyctl auth login
   ```
2. Create the Fly app (or use `fly launch`):
   ```bash
   flyctl apps create saleor
   ```
3. Prepare `.env.render` with production secrets and DB connection (we include an example file in the repo).
4. Run the helper script to push secrets and deploy:
   ```bash
   ./scripts/fly-deploy.sh <your-fly-app-name>
   ```
5. Open a Fly shell and run migrations & collectstatic:
   ```bash
   flyctl ssh console -a <your-fly-app-name>
   python manage.py migrate --noinput
   python manage.py collectstatic --noinput
   python manage.py shell -c "from django.contrib.sites.models import Site; Site.objects.update_or_create(id=1, defaults={'domain':'<your-app>.fly.dev','name':'Saleor'})"
   ```

Notes & recommendations
- Use Fly Postgres (`flyctl postgres create`) or supply an external `DATABASE_URL` in `.env.render`.
- Do not commit secrets to your public repo. `.env.render` in this repository is intended as a template — treat its contents as sensitive.
- Configure S3 for media files; do not rely on ephemeral container storage.
- Add a separate Fly app or machine for Celery workers and set the `CELERY_BROKER_URL` secret pointing to Redis.

See `fly.toml` for a minimal service configuration and `scripts/fly-deploy.sh` for a deploy helper.
