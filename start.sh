#!/bin/sh
# Starts the database migration, the Celery worker (background jobs) and the web server.

# Safe check: only says whether REDIS_URL exists, never prints its value.
if [ -z "$REDIS_URL" ]; then
  echo "WARNING: REDIS_URL is NOT SET. PDF upload will fail. Add it in Render > Environment."
else
  echo "REDIS_URL is set (scheme: ${REDIS_URL%%://*})"
fi

python manage.py migrate
celery -A config worker --pool=solo --concurrency=1 --loglevel=info &
exec gunicorn config.wsgi --workers 1 --timeout 120 --bind 0.0.0.0:${PORT:-10000}