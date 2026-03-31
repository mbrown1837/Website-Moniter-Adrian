# Environment Setup Guide

## Overview
Yeh guide aapko batayega ki kaise environment variables setup karein local development aur production deployment ke liye.

---

## Quick Start (Local Development)

### Step 1: Copy Environment File
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

### Step 2: Update Values
`.env` file mein apne values update karein:

```env
# Local Development
DASHBOARD_URL=http://localhost:5000
SECRET_KEY=your-random-secret-key-here
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Step 3: Start Application
```bash
python main.py
```

---

## Environment Files Structure

### `.env.example`
- Template file with all available variables
- Production values shown for reference (private repo)
- Safe to commit to git
- Used for documentation

### `.env` (Local Development)
- Your personal development settings
- **NEVER commit to git** (in .gitignore)
- Copy from `.env.example` and customize

### `.env.production` (Production)
- Production server settings
- Contains actual production credentials
- **NEVER commit to git** (in .gitignore)
- Used by Docker Compose via `env_file`

---

## Available Environment Variables

### Application Settings

```env
# Flask Environment
FLASK_ENV=development              # development | production
PYTHONPATH=/app                    # Python path for imports

# Security
SECRET_KEY=random-secret-key       # Flask session encryption key

# Dashboard
DASHBOARD_URL=http://localhost:5000  # Your dashboard URL

# Logging
LOG_LEVEL=INFO                     # DEBUG | INFO | WARNING | ERROR

# Timezone
TZ=UTC                             # Timezone for timestamps

# Scheduler
SCHEDULER_ENABLED=true             # Enable/disable automatic checks
```

### Database Settings

```env
# SQLite (Default)
DATABASE_URL=sqlite:///data/website_monitor.db

# PostgreSQL (Future)
# DATABASE_URL=postgresql://user:pass@host:5432/dbname

# MySQL (Future)
# DATABASE_URL=mysql://user:pass@host:3306/dbname
```

### WebSocket Settings

```env
WEBSOCKET_HOST=0.0.0.0            # Listen on all interfaces
WEBSOCKET_PORT=8765               # WebSocket port
```

### SMTP Configuration

#### Option 1: Gmail (Recommended for Testing)

```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
EMAIL_FROM=your-email@gmail.com
NOTIFICATION_EMAIL_FROM=your-email@gmail.com
NOTIFICATION_EMAIL_TO=recipient@example.com
```

**Gmail App Password Setup:**
1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and "Other (Custom name)"
3. Enter "Website Monitor"
4. Copy the 16-character password
5. Use this password in `SMTP_PASSWORD`

#### Option 2: Custom SMTP Server (Production)

```env
SMTP_SERVER=mail.yourdomain.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false
SMTP_USERNAME=noreply@yourdomain.com
SMTP_PASSWORD=your-smtp-password
EMAIL_FROM=noreply@yourdomain.com
NOTIFICATION_EMAIL_FROM=noreply@yourdomain.com
NOTIFICATION_EMAIL_TO=admin@yourdomain.com
```

#### Option 3: Outlook/Office365

```env
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
EMAIL_FROM=your-email@outlook.com
```

### Google PageSpeed API

```env
# Optional - for performance monitoring
GOOGLE_PAGESPEED_API_KEY=your-api-key-here
```

**Get API Key:**
1. Go to https://console.cloud.google.com/
2. Create new project or select existing
3. Enable "PageSpeed Insights API"
4. Create credentials → API Key
5. Copy and paste here

---

## Security Best Practices

### ✅ DO:
- Use strong random SECRET_KEY in production
- Use App Passwords for Gmail (not account password)
- Keep `.env` and `.env.production` in `.gitignore`
- Use different credentials for dev and production
- Rotate passwords regularly
- Use environment-specific email addresses

### ❌ DON'T:
- Commit `.env` or `.env.production` to git
- Share credentials in chat/email
- Use same password for multiple services
- Use weak/predictable SECRET_KEY
- Hardcode credentials in source code

---

## Generating Secure SECRET_KEY

### Method 1: Python
```python
import secrets
print(secrets.token_hex(32))
```

### Method 2: OpenSSL
```bash
openssl rand -hex 32
```

### Method 3: Online (Use with caution)
```
https://randomkeygen.com/
```

---

## Environment Variable Priority

Application loads configuration in this order (later overrides earlier):

1. **Default values** in `config/config.yaml`
2. **Environment-specific config** (`config.production.yaml`)
3. **Environment variables** (`.env` file)
4. **System environment variables** (Docker, OS)

Example:
```yaml
# config.yaml
smtp_port: 25

# .env
SMTP_PORT=587

# Result: 587 (env var wins)
```

---

## Docker Deployment

### docker-compose.yml
```yaml
services:
  app:
    env_file:
      - .env.production    # Loads all variables from file
    environment:
      - FLASK_ENV=production  # Can override specific vars
```

### Dockerfile
```dockerfile
# Environment variables can be set at build time
ARG FLASK_ENV=production
ENV FLASK_ENV=${FLASK_ENV}

# Or at runtime via docker-compose
```

---

## Troubleshooting

### Issue: SMTP Authentication Failed

**Check:**
1. Username/password correct?
2. Using App Password for Gmail?
3. SMTP_PORT correct (587 for TLS)?
4. SMTP_USE_TLS=true?
5. Firewall blocking port 587?

**Test SMTP:**
```bash
python scripts/test_smtp_connection.py
```

### Issue: SECRET_KEY Warning

**Error:** "Using default SECRET_KEY"

**Fix:**
```env
# Add to .env
SECRET_KEY=your-random-32-char-hex-string
```

### Issue: Database Not Found

**Error:** "No such file or directory: data/website_monitor.db"

**Fix:**
```bash
# Create data directory
mkdir data

# Run application (will create database)
python main.py
```

### Issue: Scheduler Not Starting

**Check:**
```env
SCHEDULER_ENABLED=true  # Must be lowercase 'true'
```

**Verify:**
```bash
# Check logs
tail -f data/monitoring.log

# Look for: "Enhanced Scheduler: Started successfully"
```

---

## Environment Validation

### Automatic Validation
Application validates environment on startup:

```
✅ SECRET_KEY: Set
✅ SMTP_SERVER: Configured
✅ DATABASE_URL: Valid
⚠️  GOOGLE_PAGESPEED_API_KEY: Not set (optional)
```

### Manual Validation
```bash
# Run validation script
python scripts/verify_env.py
```

---

## Production Checklist

Before deploying to production:

- [ ] Copy `.env.example` to `.env.production`
- [ ] Update `FLASK_ENV=production`
- [ ] Set strong `SECRET_KEY` (32+ characters)
- [ ] Update `DASHBOARD_URL` to production domain
- [ ] Configure production SMTP server
- [ ] Set `LOG_LEVEL=INFO` or `WARNING`
- [ ] Test SMTP connection
- [ ] Verify database path is correct
- [ ] Enable `SCHEDULER_ENABLED=true`
- [ ] Set correct `TZ` timezone
- [ ] Add Google PageSpeed API key (optional)
- [ ] Test all environment variables
- [ ] Backup `.env.production` securely

---

## Example Configurations

### Local Development (Minimal)
```env
FLASK_ENV=development
SECRET_KEY=dev-key-not-for-production
DASHBOARD_URL=http://localhost:5000
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=test@gmail.com
SMTP_PASSWORD=app-password-here
EMAIL_FROM=test@gmail.com
```

### Production (Full)
```env
FLASK_ENV=production
PYTHONPATH=/app
SECRET_KEY=9a3b68f4e24cdb9514e8af7813a34a8e2cb921f06f71d17d
DASHBOARD_URL=https://monitor.yourdomain.com
LOG_LEVEL=INFO
TZ=America/New_York
SCHEDULER_ENABLED=true
DATABASE_URL=sqlite:///data/website_monitor.db
SMTP_SERVER=mail.yourdomain.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USERNAME=noreply@yourdomain.com
SMTP_PASSWORD=secure-password-here
EMAIL_FROM=noreply@yourdomain.com
NOTIFICATION_EMAIL_TO=admin@yourdomain.com
GOOGLE_PAGESPEED_API_KEY=your-api-key
```

### Docker Production
```env
FLASK_ENV=production
PYTHONPATH=/app
SECRET_KEY=${SECRET_KEY}  # From Docker secrets
DASHBOARD_URL=https://monitor.example.com
DATABASE_URL=sqlite:///data/website_monitor.db
SMTP_SERVER=${SMTP_SERVER}
SMTP_PORT=587
SMTP_USERNAME=${SMTP_USERNAME}
SMTP_PASSWORD=${SMTP_PASSWORD}
```

---

## Support

### Need Help?
1. Check logs: `data/monitoring.log`
2. Run diagnostics: `python scripts/verify_env.py`
3. Test SMTP: `python scripts/test_smtp_connection.py`
4. Check documentation: `docs/`

### Common Issues
- SMTP errors → Check `docs/deployment/EMAIL_CONFIGURATION_GUIDE.md`
- Database errors → Check `docs/TROUBLESHOOTING.md`
- Scheduler issues → Check `docs/analysis/SCHEDULER_DEEP_ANALYSIS.md`

---

**Last Updated:** March 31, 2026  
**Version:** 2.0  
**Status:** ✅ Production Ready
