# Dokploy Quick Setup - 5 Minutes

## Step 1: Create Application in Dokploy
1. Open Dokploy dashboard
2. Click "Create Application"
3. Select "Docker Compose"
4. Connect your Git repository

## Step 2: Upload dokploy.yml
Use the `dokploy.yml` file from repository root (already configured)

## Step 3: Set Environment Variables in Dokploy UI

Copy-paste these in "Environment" tab:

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

## Step 4: Configure Domain (Optional)
1. Go to "Domains" tab
2. Add: `websitemonitor.digitalclics.com`
3. Point DNS A record to server IP
4. Traefik will auto-generate SSL certificate

## Step 5: Deploy!
Click "Deploy" button and wait for health check to pass.

---

## Important Notes

✅ **Dokploy automatically creates `.env` file** from UI variables  
✅ **No manual file editing needed** - all via UI  
✅ **Auto-deploy on git push** - configure webhook  
✅ **Automated backups** - enable in Volume Backups tab  
✅ **SSL automatic** - via Traefik + Let's Encrypt  

---

## Verify Deployment

```bash
# Check if running
curl https://websitemonitor.digitalclics.com/health

# View logs in Dokploy UI
# Monitor tab for CPU/Memory usage
```

---

## Need Help?

See detailed guide: `docs/deployment/DOKPLOY_DEPLOYMENT_GUIDE.md`

**Status:** ✅ Ready for Dokploy Deployment
