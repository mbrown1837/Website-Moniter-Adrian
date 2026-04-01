# 🚀 Quick Start Guide

Get up and running with Website Monitoring System in 5 minutes!

---

## 📦 Installation

### Local Development (5 minutes)

```bash
# 1. Clone repository
git clone https://github.com/yourusername/website-monitoring-system.git
cd website-monitoring-system

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 4. Create .env file
cat > .env << EOF
FLASK_ENV=development
DASHBOARD_URL=http://localhost:5001
SMTP_SERVER=mail.example.com
SMTP_PORT=587
SMTP_USERNAME=your-email@example.com
SMTP_PASSWORD=your-password
NOTIFICATION_EMAIL_FROM=your-email@example.com
NOTIFICATION_EMAIL_TO=admin@example.com
EOF

# 5. Run application
python src/app.py
```

Open browser: http://localhost:5001

### Docker (2 minutes)

```bash
# 1. Clone repository
git clone https://github.com/yourusername/website-monitoring-system.git
cd website-monitoring-system

# 2. Start with Docker Compose
docker-compose up -d

# 3. View logs
docker-compose logs -f
```

Open browser: http://localhost:5001

---

## 🌐 Dokploy Deployment (10 minutes)

### Prerequisites
- Dokploy installed on server
- GitHub repository connected
- Domain name (optional)

### Steps

1. **Create Application in Dokploy**
   - Type: Docker Compose
   - Repository: Your GitHub repo
   - Branch: main
   - Compose Path: `./dokploy.yml`

2. **Configure (Optional)**
   
   Environment variables (optional - already in config):
   ```env
   DASHBOARD_URL=https://monitor.yourdomain.com
   FLASK_ENV=production
   ```

3. **Deploy**
   - Click "Deploy" button
   - Wait for deployment to complete
   - Access: https://monitor.yourdomain.com

4. **Verify**
   - Go to Settings page
   - Check SMTP credentials are populated
   - Send test email

---

## 📝 First Steps

### 1. Add Your First Website

**Via Dashboard:**
1. Click "Add Website"
2. Enter details:
   - Name: `My Website`
   - URL: `https://example.com`
   - Check Interval: `1440` (24 hours)
   - Email: `admin@example.com`
3. Click "Save"

**Via CLI:**
```bash
python main.py add-website \
  --name "My Website" \
  --url "https://example.com" \
  --interval 1440 \
  --email "admin@example.com"
```

### 2. Run Manual Check

**Via Dashboard:**
1. Go to website details
2. Click "Full Check" button
3. Wait for results

**Via CLI:**
```bash
python main.py check <website-id> --type full
```

### 3. View Results

**Dashboard:**
- Home page shows all websites
- Click website name for details
- View check history, broken links, screenshots

**API:**
```bash
# Get website status
curl http://localhost:5001/api/websites/<website-id>

# Get check history
curl http://localhost:5001/api/history/<website-id>
```

---

## ⚙️ Essential Configuration

### SMTP Settings

Edit `config/config.production.yaml`:

```yaml
smtp_server: mail.example.com
smtp_port: 587                    # 587 for TLS, 465 for SSL
smtp_username: your-email@example.com
smtp_password: your-password
smtp_use_tls: true                # true for port 587
smtp_use_ssl: false               # true for port 465
notification_email_from: noreply@example.com
notification_email_to: admin@example.com
```

### Check Intervals

```yaml
default_monitoring_interval_minutes: 1440  # 24 hours
```

Common intervals:
- `15` - Every 15 minutes
- `60` - Every hour
- `360` - Every 6 hours
- `1440` - Every 24 hours
- `10080` - Every week

### Visual Monitoring

```yaml
visual_change_alert_threshold_percent: 5.0  # Alert if >5% different
playwright_render_delay_ms: 3000            # Wait 3s for page load
```

---

## 🔧 Common Tasks

### Bulk Import Websites

Create `websites.csv`:
```csv
name,url,check_interval_minutes,notification_emails
Example Site,https://example.com,1440,admin@example.com
Another Site,https://another.com,720,admin@example.com
```

Import:
```bash
python scripts/bulk_website_import.py websites.csv
```

### Test Email Configuration

```bash
python scripts/test_email.py
```

### View Logs

```bash
# Docker
docker logs -f website-monitor

# Local
tail -f data/monitoring.log
```

### Restart Scheduler

```bash
# Via dashboard: Settings → Clear Scheduler Tasks

# Via API
curl -X POST http://localhost:5001/api/scheduler/reschedule
```

### Backup Database

```bash
# Stop application first
docker-compose down

# Backup
cp data/website_monitor.db data/website_monitor.db.backup

# Restart
docker-compose up -d
```

---

## 🐛 Quick Troubleshooting

### Issue: SMTP credentials not showing

**Solution:**
```bash
# Update to latest version
git pull origin main

# Redeploy
docker-compose down && docker-compose up -d
```

### Issue: Scheduler not running

**Solution:**
```bash
# Remove lock file
rm data/scheduler.lock

# Restart
docker-compose restart
```

### Issue: Screenshots failing

**Solution:**
```bash
# Reinstall Playwright
playwright install chromium
playwright install-deps chromium

# Increase render delay in config
playwright_render_delay_ms: 5000
```

### Issue: High memory usage

**Solution:**
```yaml
# Reduce concurrent checks in config
max_concurrent_site_checks: 4
```

---

## 📚 Next Steps

- Read full [README.md](README.md)
- Check [Deployment Guide](docs/deployment/DOKPLOY_DEPLOYMENT_GUIDE.md)
- Review [Email Configuration](docs/deployment/EMAIL_CONFIGURATION_GUIDE.md)
- Explore [API Documentation](README.md#-api-documentation)

---

## 🆘 Need Help?

- 📖 [Full Documentation](README.md)
- 🐛 [Report Issues](https://github.com/yourusername/website-monitoring-system/issues)
- 💬 [Discord Community](https://discord.gg/example)
- 📧 Email: support@example.com

---

**Happy Monitoring! 🎉**
