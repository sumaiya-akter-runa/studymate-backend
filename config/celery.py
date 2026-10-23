"""
FILE: config/celery.py
PURPOSE: Sets up Celery, the system that runs slow jobs in the BACKGROUND.

How it fits together:
  Django (web)  --puts a job on the queue-->  Redis  --worker picks it up-->  Celery worker

Why? Processing a PDF (reading, chunking, calling Gemini for embeddings) can take
a minute or more. Without a background worker the user's phone would wait that
whole time, and a slow Gemini reply would freeze the request.
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")

# Explicit settings below win over anything in settings.py
app.conf.update(
    broker_url=os.getenv("REDIS_URL", "redis://redis:6379/0"),  # where the job queue lives
    broker_connection_retry_on_startup=True,  # wait for Redis instead of crashing at start
    task_ignore_result=True,                  # we store results in PostgreSQL, not in Redis
)

# Look for a tasks.py file in every installed Django app
app.autodiscover_tasks()
