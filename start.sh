#!/bin/sh
python manage.py migrate
celery -A config worker --pool=solo --concurrency=1 --loglevel=info &
exec gunicorn config.wsgi --workers 1 --timeout 120 --bind 0.0.0.0:${PORT:-10000}