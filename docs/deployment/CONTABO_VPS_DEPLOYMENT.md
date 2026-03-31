# Contabo VPS Deployment Guide

## Your VPS Specs
- **Provider:** Contabo
- **CPU:** 8 vCPU
- **RAM:** 24 GB
- **Perfect for:** Website Monitoring with Playwright/Chrome

---

## Playwright Docker Build Fix

### Problem
Playwright installation fails with:
```
E: Package 'ttf-unifont' has no installation candidate
E: Package 'ttf-ubuntu-font-family' has no installation candidate
```

### Solution Applied ✅
Updated `Dockerfile` with correct package names:
- `ttf-unifont` → `fonts-unifont`
- `ttf-ubuntu-font-family` → `fonts-ubuntu`
- Added all required Chromium dependencies

---

## Deployment Options

### Option 1: Use Updated Dockerfile (Recommended)
```bash
# Main Dockerfile already fixed
docker build -t website-monitor .
```

**Benefits:**
- ✅ Smaller image size (~800MB)
- ✅ Faster builds
- ✅ Production optimized

### Option 2: Use Playwright Official Image (Fallback)
```bash
# If Option 1 fails, use this
docker build -f Dockerfile.playwright-full -t website-monitor .
```

**Benefits:**
- ✅ Pre-installed browsers
- ✅ All dependencies included
- ✅ Microsoft maintained

---

## Dokploy Setup on Contabo VPS

### Step 1: Install Dokploy

```bash
# SSH into your Contabo VPS
ssh root@your-vps-ip

# Install Dokploy
curl -sSL https://dokploy.com/install.sh | sh

# Verify installation
docker ps | grep dokploy
```

### Step 2: Access Dokploy Dashboard

```bash
# Dokploy runs on port 3000 by default
http://your-vps-ip:3000
```

**First Time Setup:**
1. Create admin account
2. Set strong password
3. Configure domain (optional)

### Step 3: Configure Firewall

```bash
# Allow required ports
ufw allow 22/tcp      # SSH
ufw allow 80/tcp      # HTTP
ufw allow 443/tcp     # HTTPS
ufw allow 3000/tcp    # Dokploy Dashboard
ufw allow 5001/tcp    # Website Monitor App
ufw enable
```

### Step 4: Create Application in Dokploy

1. Open Dokploy dashboard: `http://your-vps-ip:3000`
2. Click "Create Application"
3. Select "Docker Compose"
4. Connect GitHub repository

### Step 5: Configure Docker Compose

**Important:** Use `dokploy.yml` as compose file path:
```
Compose Path: ./dokploy.yml
```

### Step 6: Set Environment Variables

Copy-paste in Dokploy UI "Environment" tab:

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

### Step 7: Deploy

Click "Deploy" button and monitor logs.

---

## Troubleshooting Contabo VPS

### Issue 1: Playwright Build Fails

**Solution A: Use Updated Dockerfile**
```bash
# Already fixed in main Dockerfile
# Just redeploy
```

**Solution B: Use Playwright Official Image**
```bash
# In Dokploy, change Dockerfile path
Dockerfile: ./Dockerfile.playwright-full
```

**Solution C: Manual Build Test**
```bash
# SSH into VPS
ssh root@your-vps-ip

# Clone repo
git clone https://github.com/your-repo/Website-Monitor-Adrian.git
cd Website-Monitor-Adrian

# Test build
docker build -t website-monitor .

# If fails, try alternative
docker build -f Dockerfile.playwright-full -t website-monitor .
```

### Issue 2: Out of Memory During Build

**Check Memory:**
```bash
free -h
```

**Solution: Add Swap Space**
```bash
# Create 4GB swap file
fallocate -l 4G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' >> /etc/fstab

# Verify
free -h
```

### Issue 3: Docker Build Timeout

**Increase Build Timeout in Dokploy:**
```yaml
# In dokploy.yml, add build args
services:
  website-monitor:
    build:
      context: .
      dockerfile: Dockerfile
      args:
        BUILDKIT_INLINE_CACHE: 1
```

**Or use Docker BuildKit:**
```bash
# Enable BuildKit
export DOCKER_BUILDKIT=1
docker build -t website-monitor .
```

### Issue 4: Chromium Crashes in Container

**Solution: Increase Shared Memory**
```yaml
# Already configured in dokploy.yml
shm_size: '2gb'
```

**Verify:**
```bash
docker exec website-monitor df -h | grep shm
```

### Issue 5: Port 5001 Not Accessible

**Check if port is open:**
```bash
netstat -tulpn | grep 5001
```

**Check firewall:**
```bash
ufw status
ufw allow 5001/tcp
```

**Check Docker port mapping:**
```bash
docker ps | grep website-monitor
```

---

## Performance Optimization for Contabo VPS

### 1. Docker Image Caching

```bash
# Enable BuildKit for faster builds
echo '{"features": {"buildkit": true}}' > /etc/docker/daemon.json
systemctl restart docker
```

### 2. Resource Limits

```yaml
# In dokploy.yml
services:
  website-monitor:
    deploy:
      resources:
        limits:
          cpus: '6'        # Use 6 out of 8 vCPUs
          memory: 20G      # Use 20GB out of 24GB
        reservations:
          cpus: '2'
          memory: 4G
```

### 3. Disk Space Management

```bash
# Check disk usage
df -h

# Clean Docker cache
docker system prune -a --volumes

# Monitor disk usage
du -sh /var/lib/docker
```

### 4. Monitoring Setup

```bash
# Install monitoring tools
apt-get update
apt-get install -y htop iotop nethogs

# Monitor in real-time
htop
```

---

## Domain Configuration

### Step 1: Point Domain to VPS

Add A record in DNS:
```
Type: A
Name: websitemonitor (or @)
Value: your-contabo-vps-ip
TTL: 3600
```

### Step 2: Configure in Dokploy

1. Go to "Domains" tab
2. Add domain: `websitemonitor.digitalclics.com`
3. Enable SSL (automatic via Traefik)

### Step 3: Verify SSL

```bash
# Check SSL certificate
curl -I https://websitemonitor.digitalclics.com

# Should show: HTTP/2 200
```

---

## Backup Strategy for Contabo VPS

### 1. Automated Volume Backups

```bash
# Create backup script
cat > /root/backup-website-monitor.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/root/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup Docker volumes
docker run --rm \
  -v website-monitor-data:/data \
  -v $BACKUP_DIR:/backup \
  alpine tar czf /backup/data-$DATE.tar.gz -C /data .

docker run --rm \
  -v website-monitor-snapshots:/snapshots \
  -v $BACKUP_DIR:/backup \
  alpine tar czf /backup/snapshots-$DATE.tar.gz -C /snapshots .

# Keep only last 7 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
EOF

chmod +x /root/backup-website-monitor.sh
```

### 2. Schedule Backups

```bash
# Add to crontab
crontab -e

# Add this line (daily at 2 AM)
0 2 * * * /root/backup-website-monitor.sh >> /var/log/backup.log 2>&1
```

### 3. Offsite Backup (Optional)

```bash
# Install rclone for cloud backup
curl https://rclone.org/install.sh | bash

# Configure (e.g., Google Drive, S3)
rclone config

# Sync backups to cloud
rclone sync /root/backups remote:website-monitor-backups
```

---

## Security Hardening

### 1. SSH Security

```bash
# Disable root login
sed -i 's/PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config

# Create non-root user
adduser deploy
usermod -aG sudo deploy
usermod -aG docker deploy

# Restart SSH
systemctl restart sshd
```

### 2. Fail2Ban

```bash
# Install fail2ban
apt-get install -y fail2ban

# Configure
cat > /etc/fail2ban/jail.local << 'EOF'
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[sshd]
enabled = true
EOF

systemctl enable fail2ban
systemctl start fail2ban
```

### 3. Auto Updates

```bash
# Install unattended-upgrades
apt-get install -y unattended-upgrades

# Enable
dpkg-reconfigure -plow unattended-upgrades
```

---

## Monitoring & Alerts

### 1. Setup Uptime Monitoring

Use external service:
- UptimeRobot (free)
- Pingdom
- StatusCake

Monitor URL: `https://websitemonitor.digitalclics.com/health`

### 2. Email Alerts for System Issues

```bash
# Install mailutils
apt-get install -y mailutils

# Test email
echo "Test from Contabo VPS" | mail -s "Test" your-email@example.com
```

### 3. Disk Space Alert

```bash
# Create monitoring script
cat > /root/check-disk.sh << 'EOF'
#!/bin/bash
THRESHOLD=80
USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')

if [ $USAGE -gt $THRESHOLD ]; then
    echo "Disk usage is ${USAGE}% on $(hostname)" | \
    mail -s "Disk Space Alert" your-email@example.com
fi
EOF

chmod +x /root/check-disk.sh

# Add to crontab (check every hour)
crontab -e
0 * * * * /root/check-disk.sh
```

---

## Cost Optimization

### 1. Docker Image Cleanup

```bash
# Weekly cleanup cron
cat > /root/docker-cleanup.sh << 'EOF'
#!/bin/bash
docker system prune -af --volumes --filter "until=168h"
EOF

chmod +x /root/docker-cleanup.sh

# Add to crontab (weekly on Sunday 3 AM)
0 3 * * 0 /root/docker-cleanup.sh
```

### 2. Log Rotation

```bash
# Configure Docker log rotation
cat > /etc/docker/daemon.json << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

systemctl restart docker
```

---

## Quick Reference Commands

### Docker Commands
```bash
# View logs
docker logs -f website-monitor

# Restart container
docker restart website-monitor

# Check resource usage
docker stats website-monitor

# Access container shell
docker exec -it website-monitor bash

# View environment variables
docker exec website-monitor env
```

### System Commands
```bash
# Check CPU/Memory
htop

# Check disk space
df -h

# Check network
netstat -tulpn

# Check running services
systemctl status docker
systemctl status dokploy
```

### Dokploy Commands
```bash
# View Dokploy logs
docker logs -f dokploy

# Restart Dokploy
docker restart dokploy

# Check Dokploy status
curl http://localhost:3000/health
```

---

## Deployment Checklist

### Pre-Deployment
- [x] Dockerfile fixed for Playwright
- [x] Environment variables prepared
- [x] Domain DNS configured
- [x] Firewall rules set
- [x] Swap space added (if needed)

### During Deployment
- [ ] Dokploy installed on Contabo VPS
- [ ] Application created in Dokploy
- [ ] Environment variables set in UI
- [ ] Docker build successful
- [ ] Container running
- [ ] Health check passing

### Post-Deployment
- [ ] Application accessible via domain
- [ ] SSL certificate active
- [ ] Scheduler running
- [ ] Email notifications working
- [ ] Backups configured
- [ ] Monitoring enabled
- [ ] Alerts configured

---

## Support

### Contabo Support
- Website: https://contabo.com
- Support: support@contabo.com
- Documentation: https://docs.contabo.com

### Dokploy Support
- GitHub: https://github.com/Dokploy/dokploy
- Docs: https://docs.dokploy.com
- Discord: https://discord.gg/dokploy

### Project Support
- Check: `docs/TROUBLESHOOTING.md`
- Check: `docs/deployment/DOKPLOY_DEPLOYMENT_GUIDE.md`

---

**Last Updated:** March 31, 2026  
**VPS Provider:** Contabo  
**Specs:** 8 vCPU, 24GB RAM  
**Status:** ✅ Ready for Deployment
