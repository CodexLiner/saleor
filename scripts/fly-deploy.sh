#!/usr/bin/env bash
set -euo pipefail
# Helper script to deploy Saleor to Fly and push secrets from .env.render
# Usage: ./scripts/fly-deploy.sh <fly-app-name>

APP_NAME=${1:-}
if [ -z "$APP_NAME" ]; then
  echo "Usage: $0 <fly-app-name>"
  exit 2
fi

if ! command -v flyctl >/dev/null 2>&1; then
  echo "flyctl not found. Install it first: https://fly.io/docs/hands-on/install-flyctl/"
  exit 1
fi

if [ ! -f .env.render ]; then
  echo ".env.render not found in repository root. Create it or pass secrets manually in Fly dashboard."
  exit 1
fi

echo "Using Fly app: $APP_NAME"

echo "Reading .env.render and setting secrets on Fly (skips commented lines)..."
# Parse .env.render lines of form KEY=VALUE and set as fly secrets
while IFS= read -r line; do
  # skip empty and comment lines
  if [[ -z "$line" || "$line" =~ ^# ]]; then
    continue
  fi
  # ensure it contains an equals sign
  if [[ "$line" != *"="* ]]; then
    continue
  fi
  key=${line%%=*}
  value=${line#*=}
  # trim whitespace
  key=$(echo "$key" | xargs)
  value=$(echo "$value" | xargs)
  if [[ -z "$key" || -z "$value" ]]; then
    continue
  fi
  echo "Setting secret: $key"
  flyctl secrets set "$key=$value" -a "$APP_NAME"
done < .env.render

echo "Secrets set. Deploying to Fly ($APP_NAME)..."
flyctl deploy -a "$APP_NAME"

cat <<'EOF'
Deployment triggered. Next steps (run in your terminal):

# 1) Open a remote shell on a running instance:
#    flyctl ssh console -a <app-name>

# 2) Inside the container, run the migrations and collectstatic:
#    python manage.py migrate --noinput
#    python manage.py collectstatic --noinput

# 3) Create/update the Site entry (replace domain with your Fly domain):
#    python manage.py shell -c "from django.contrib.sites.models import Site; Site.objects.update_or_create(id=1, defaults={'domain':'<your-app>.fly.dev','name':'Saleor'})"

# 4) Create superuser (optional):
#    python manage.py createsuperuser

EOF

echo "Done. Check logs with: flyctl logs -a $APP_NAME"
