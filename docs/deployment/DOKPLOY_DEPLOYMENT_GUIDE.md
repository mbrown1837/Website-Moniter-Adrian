# Dokploy Deployment Guide - Complete Setup

## Overview
Yeh guide aapko step-by-step batayega ki kaise Website Monitoring System ko Dokploy pe deploy karein.

---

## What is Dokploy?

Dokploy ek self-hosted, open-source Platform-as-a-Service (PaaS) hai jo:
- ✅ Vercel/Netlify/Heroku ka alternative hai
- ✅ Docker Compose support karta hai
- ✅ Automatic deployments (Git push pe)
- ✅ Environment variables UI se manage kar sakte hain
- ✅ Automated backups support karta hai
- ✅ Free aur open-source hai

**Official Docs:** https://docs.dokploy.com

---

## Prerequisites

### 1. Dokploy Installation
Dokploy already installed hona chahiye aapke server pe:
```bash
# If not installed, run:
curl -sSL https://dokploy.com/install.sh | sh
```

### 2. Git Repository
- Repository Dokploy se connected hona chahiye
- GitHub/GitLab/Gitea/Bitbucket supported hai

### 3. Domain (Optional)
- Production ke liye domain configure kar sakte hain
- Traefik automatically SSL certificate manage karega

---

## Deployment Steps

### Step 1: Create New Application in Dokploy

1. Dokploy dashboard open karein
2. "Create Application" click karein
3. Select "Docker Compose" type
4. Repository connect karein

### Step 2: Configure Docker Compose

Dokploy UI mein `dokploy.yml` file upload karein ya paste karein:

```yaml
version: '3.8'

services:
  website-monitor:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: website-monitor
    restart: unless-stopped
    
    ports:
      - "5001:5001"
    
    # Dokploy automatically creates .env from UI
    env_file:
      - .env
    
    environment:
      - FLASK_ENV=production
      - PYTHONPATH=/app
      - PORT=5001
    
    volumes:
      - website-monitor-data:/app/data
      - website-monitor-logs:/app/logs
      - website-monitor-snapshots:/app/data/snapshots
    
    shm_size: '2gb'
    
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

volumes:
  website-monitor-data:
  website-monitor-logs:
  website-monitor-snapshots:
```

### Step 3: Set Environment Variables in Dokploy UI

Dokploy UI mein "Environment" tab pe jaayein aur yeh variables add karein:

#### Required Variables
```env
# Flask & Security
FLASK_ENV=production
SECRET_KEY=9a3b68f4e24cdb9514e8af7813a34a8e2cb921f06f71d17d
PYTHONPATH=/app

# Application
DASHBOARD_URL=https://websitemonitor.digitalclics.com
PORT=5001
LOG_LEVEL=INFO
TZ=UTC
SCHEDULER_ENABLED=true

# Database
DATABASE_URL=sqlite:///data/website_monitor.db

# WebSocket
WEBSOCKET_HOST=0.0.0.0
WEBSOCKET_PORT=8765

# SMTP Configuration
SMTP_SERVER=mail.digitalclics.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false
SMTP_USERNAME=websitecheckapp@digitalclics.com
SMTP_PASSWORD=]d1n2%|121@3
EMAIL_FROM=websitecheckapp@digitalclics.com
NOTIFICATION_EMAIL_FROM=websitecheckapp@digitalclics.com
NOTIFICATION_EMAIL_TO=digitalclicsdev@gmail.com

# Google PageSpeed (Optional)
GOOGLE_PAGESPEED_API_KEY=AIzaSyBalq6kgTjMTDlulVWnJ69Pu8mT3sZ_kZU
```

**Important:** Dokploy automatically creates `.env` file from these variables!

### Step 4: Configure Domain (Optional)

1. "Domains" tab pe jaayein
2. Domain add karein: `websitemonitor.digitalclics.com`
3. Traefik automatically SSL certificate generate karega (Let's Encrypt)
4. DNS A record point karna hoga server IP pe

### Step 5: Deploy!

1. "Deploy" button click karein
2. Real-time logs dekhein deployment ki
3. Health check pass hone ka wait karein
4. Application ready!

---

## Environment Variables Best Practices

### Method 1: UI-Based (Recommended)

Dokploy UI se variables set karein:
- ✅ Easy to manage
- ✅ Automatic `.env` file creation
- ✅ No manual file editing
- ✅ Version controlled in Dokploy

### Method 2: Shared Variables (For Multiple Services)

Agar multiple services hain to project-level shared variables use karein:

```env
# Project-level shared variable
DATABASE_URL=postgresql://user:pass@db:5432/mydb

# Service mein reference karein
DATABASE_URL=${{project.DATABASE_URL}}
```

### Method 3: Environment-Specific

Staging aur production ke liye alag variables:

```env
# Staging environment
DATABASE_PASSWORD=${{environment.STAGING_DB_PASSWORD}}

# Production environment
DATABASE_PASSWORD=${{environment.PROD_DB_PASSWORD}}
```

---

## Volume Management

### Named Volumes (Recommended)

Dokploy automatically backup kar sakta hai named volumes ko:

```yaml
volumes:
  - website-monitor-data:/app/data
  - website-monitor-snapshots:/app/data/snapshots
```

**Benefits:**
- ✅ Automated backups to S3
- ✅ Docker-managed storage
- ✅ Better portability
- ✅ Backup/restore via UI

### Bind Mounts (Alternative)

Agar direct file access chahiye:

```yaml
volumes:
  - ../files/data:/app/data
  - ../files/snapshots:/app/data/snapshots
```

**Note:** Bind mounts ke liye automated backups available nahi hain.

---

## Automated Backups Setup

### Step 1: Enable Volume Backups

1. "Volume Backups" tab pe jaayein
2. Select volumes: `website-monitor-data`, `website-monitor-snapshots`
3. Configure S3 credentials (optional)
4. Set backup schedule (daily/weekly)

### Step 2: Configure Backup Destination

```yaml
# S3 Configuration (optional)
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
S3_BUCKET=website-monitor-backups
S3_REGION=us-east-1
```

---

## Auto-Deploy on Git Push

### Step 1: Enable Webhook

1. "Deployments" tab pe jaayein
2. Copy webhook URL
3. GitHub/GitLab repository settings mein add karein

### Step 2: Configure Branch

```yaml
# Deploy on push to main branch
branch: main
auto_deploy: true
```

### Step 3: Test

```bash
git add .
git commit -m "Test auto-deploy"
git push origin main
```

Dokploy automatically deploy karega!

---

## Health Checks

### Built-in Health Check

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:5001/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

### Custom Health Endpoint

Add to `src/app.py`:

```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'scheduler': get_enhanced_scheduler_status(),
        'timestamp': datetime.now().isoformat()
    })
```

---

## Monitoring & Logs

### View Logs

1. Dokploy UI mein "Logs" tab
2. Real-time logs stream
3. Filter by service
4. Download logs

### Monitoring

1. "Monitoring" tab pe jaayein
2. CPU/Memory usage dekh sakte hain
3. Container stats
4. Network traffic

---

## Troubleshooting

### Issue 1: Container Not Starting

**Check:**
```bash
# Dokploy logs mein dekho
docker logs website-monitor

# Environment variables verify karo
docker exec website-monitor env | grep SMTP
```

**Fix:**
- Environment variables check karein
- Health check endpoint working hai?
- Port 5001 exposed hai?

### Issue 2: SMTP Not Working

**Check:**
```bash
# Container mein test karo
docker exec -it website-monitor python scripts/test_smtp_connection.py
```

**Fix:**
- SMTP credentials verify karein
- Port 587 open hai?
- TLS enabled hai?

### Issue 3: Database Not Persisting

**Check:**
```bash
# Volume mount verify karo
docker volume ls | grep website-monitor
docker volume inspect website-monitor-data
```

**Fix:**
- Named volumes use kar rahe ho?
- Volume path correct hai?
- Permissions check karo

### Issue 4: Playwright/Chrome Crashes

**Check:**
```yaml
# Shared memory size increase karo
shm_size: '2gb'
```

**Fix:**
- `shm_size` add karo docker-compose mein
- Memory limits increase karo
- Chrome flags adjust karo

### Issue 5: Auto-Deploy Not Working

**Check:**
- Webhook URL correct hai?
- Branch name match kar raha hai?
- Repository access hai?

**Fix:**
```bash
# Webhook test karo
curl -X POST https://your-dokploy-url/webhook/your-webhook-id
```

---

## Performance Optimization

### 1. Build Cache

```dockerfile
# Multi-stage build for faster rebuilds
FROM python:3.10-slim as builder
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.10-slim
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
```

### 2. Resource Limits

```yaml
services:
  website-monitor:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

### 3. Restart Policy

```yaml
restart: unless-stopped  # Better than 'always'
```

---

## Security Best Practices

### 1. Environment Variables

- ✅ Use Dokploy UI for sensitive data
- ✅ Never commit `.env` to git
- ✅ Rotate secrets regularly
- ✅ Use strong SECRET_KEY

### 2. Network Security

```yaml
networks:
  website-monitor-network:
    driver: bridge
    internal: false  # Set true if no external access needed
```

### 3. SSL/TLS

- ✅ Use Traefik for automatic SSL
- ✅ Force HTTPS redirects
- ✅ HSTS headers enabled

### 4. Container Security

```dockerfile
# Run as non-root user
RUN useradd -m -u 1000 appuser
USER appuser
```

---

## Rollback Strategy

### Automatic Rollback

Dokploy automatically keeps last 10 deployments:

1. "Deployments" tab pe jaayein
2. Previous deployment select karein
3. "Rollback" button click karein

### Manual Rollback

```bash
# Git se previous commit pe jaayein
git revert HEAD
git push origin main

# Dokploy automatically deploy karega
```

---

## Scaling (Future)

### Horizontal Scaling

```yaml
services:
  website-monitor:
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
```

### Load Balancing

Traefik automatically load balance karega multiple replicas ko.

---

## Cost Optimization

### 1. Resource Monitoring

- CPU/Memory usage track karein
- Unnecessary services disable karein
- Logs retention limit set karein

### 2. Backup Strategy

- Daily backups for critical data
- Weekly backups for snapshots
- Retention: 30 days

### 3. Image Optimization

```dockerfile
# Use slim images
FROM python:3.10-slim  # Not python:3.10

# Clean up after install
RUN apt-get clean && rm -rf /var/lib/apt/lists/*
```

---

## Checklist for Production

### Pre-Deployment
- [ ] Environment variables set in Dokploy UI
- [ ] Domain configured with SSL
- [ ] Health check endpoint working
- [ ] SMTP credentials tested
- [ ] Database volume configured
- [ ] Backup strategy defined
- [ ] Webhook configured for auto-deploy

### Post-Deployment
- [ ] Application accessible via domain
- [ ] SSL certificate active
- [ ] Scheduler running
- [ ] Email notifications working
- [ ] Logs accessible
- [ ] Monitoring enabled
- [ ] Backup tested

### Ongoing Maintenance
- [ ] Monitor logs daily
- [ ] Check disk space weekly
- [ ] Test backups monthly
- [ ] Update dependencies quarterly
- [ ] Rotate secrets annually

---

## Support & Resources

### Official Documentation
- Dokploy Docs: https://docs.dokploy.com
- Docker Compose: https://docs.docker.com/compose/
- Traefik: https://doc.traefik.io/traefik/

### Community
- Dokploy GitHub: https://github.com/Dokploy/dokploy
- Discord: https://discord.gg/dokploy

### Project-Specific
- Check `docs/TROUBLESHOOTING.md`
- Check `docs/deployment/EMAIL_CONFIGURATION_GUIDE.md`
- Check `docs/analysis/SCHEDULER_DEEP_ANALYSIS.md`

---

## Quick Reference

### Common Commands

```bash
# View logs
docker logs -f website-monitor

# Restart container
docker restart website-monitor

# Check health
curl http://localhost:5001/health

# Access container
docker exec -it website-monitor bash

# View environment
docker exec website-monitor env

# Test SMTP
docker exec website-monitor python scripts/test_smtp_connection.py
```

### Environment Variables Template

Copy-paste in Dokploy UI:

```env
FLASK_ENV=production
SECRET_KEY=9a3b68f4e24cdb9514e8af7813a34a8e2cb921f06f71d17d
PYTHONPATH=/app
DASHBOARD_URL=https://websitemonitor.digitalclics.com
PORT=5001
LOG_LEVEL=INFO
TZ=UTC
SCHEDULER_ENABLED=true
DATABASE_URL=sqlite:///data/website_monitor.db
WEBSOCKET_HOST=0.0.0.0
WEBSOCKET_PORT=8765
SMTP_SERVER=mail.digitalclics.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false
SMTP_USERNAME=websitecheckapp@digitalclics.com
SMTP_PASSWORD=]d1n2%|121@3
EMAIL_FROM=websitecheckapp@digitalclics.com
NOTIFICATION_EMAIL_FROM=websitecheckapp@digitalclics.com
NOTIFICATION_EMAIL_TO=digitalclicsdev@gmail.com
GOOGLE_PAGESPEED_API_KEY=AIzaSyBalq6kgTjMTDlulVWnJ69Pu8mT3sZ_kZU
```

---

**Last Updated:** March 31, 2026  
**Version:** 2.0  
**Status:** ✅ Production Ready for Dokploy
