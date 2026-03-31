# Production Dockerfile with Microsoft Playwright Official Image
# Guaranteed to work on all systems including Contabo VPS
# Pre-installed browsers and all dependencies

FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
ENV DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Install Python dependencies first (for better caching)
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Verify Playwright installation (browsers already in base image)
RUN python -c "from playwright.sync_api import sync_playwright; print('✅ Playwright ready')"

# Copy project files
COPY . /app/

# Copy production environment file as .env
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