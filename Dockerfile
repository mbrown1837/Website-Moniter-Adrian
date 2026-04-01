# Production Dockerfile - Simple Python base
FROM python:3.11-slim-bullseye

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Default environment variables (can be overridden by Dokploy)
# These serve as fallbacks if no external env vars are provided
ENV FLASK_ENV=${FLASK_ENV:-production}
ENV SECRET_KEY=${SECRET_KEY:-9a3b68f4e24cdb9514e8af7813a34a8e2cb921f06f71d17d}
ENV PYTHONPATH=${PYTHONPATH:-/app}
ENV PORT=${PORT:-5001}
ENV SMTP_SERVER=${SMTP_SERVER:-mail.digitalclics.com}
ENV SMTP_PORT=${SMTP_PORT:-587}
ENV SMTP_USE_TLS=${SMTP_USE_TLS:-true}
ENV SMTP_USERNAME=${SMTP_USERNAME:-websitecheckapp@digitalclics.com}
ENV SMTP_PASSWORD=${SMTP_PASSWORD:-]d1n2%|121@3}
ENV EMAIL_FROM=${EMAIL_FROM:-websitecheckapp@digitalclics.com}
ENV NOTIFICATION_EMAIL_FROM=${NOTIFICATION_EMAIL_FROM:-websitecheckapp@digitalclics.com}
ENV NOTIFICATION_EMAIL_TO=${NOTIFICATION_EMAIL_TO:-digitalclicsdev@gmail.com}

# Set work directory
WORKDIR /app

# Install system dependencies for Playwright
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium
RUN playwright install-deps chromium

# Copy project files
COPY . /app/

# Copy production environment file as .env (fallback for local development)
# Dokploy will override these with environment variables from UI
COPY .env.production /app/.env

# Create necessary directories
RUN mkdir -p data/snapshots data/logs

# Expose port
EXPOSE 5001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:5001/health', timeout=5)" || exit 1

# Run Flask app (NOT CLI)
CMD ["python", "src/app.py"]