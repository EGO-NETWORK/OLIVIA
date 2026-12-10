# Shared container image for VPS Docker deployments and Heroku Container Stack.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Telegram is a worker process; it does not expose an HTTP port.
CMD ["python", "-m", "app.main"]
