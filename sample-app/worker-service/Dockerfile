# Intentionally using python:3.9-slim (outdated) for container security scan findings
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

USER 1001
CMD ["python", "-m", "celery", "-A", "src.worker", "worker", "--loglevel=info"]
