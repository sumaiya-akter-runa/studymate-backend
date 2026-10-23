# FILE: Dockerfile
# PURPOSE: Recipe for the Django container (a self-contained box):
#          start from Python 3.12 -> install libraries -> copy our code.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD python manage.py migrate && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-10000}
