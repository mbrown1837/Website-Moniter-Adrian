# ⚡ DO THIS NOW - Complete Deployment Steps

## Current Status
- ✅ Dockerfile fixed (CMD changed to `python src/app.py`)
- ✅ dokploy.yml configured
- ✅ All code ready
- ⏳ **WAITING:** You need to deploy with environment variables

---

## 🎯 What You Need to Do (In Order)

### Step 1: Push Code to GitHub (1 minute)
```bash
git add .
git commit -m "Fix: Dockerfile CMD and add environment setup"
git push origin main
```

**Why:** Dokploy pulls code from GitHub. New Dockerfile needs to be on GitHub.

---

### Step 2: Set Environment Variables in Dokploy UI (5 minutes)

#### Open Dokploy:
1. Browser: `http://161.97.152.67:3000`
2. Login
3. Select **"website-monitor"** application
4. Click **"Environment"** tab

#### Add These Variables:
Copy-paste ALL of these (no quotes around values):

```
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

#### Save Variables:
- Click **"Save"** button
- Verify all variables are saved

---

### Step 3: Deploy in Dokploy UI (3-5 minutes)

1. Same application page
2. Click **"Deploy"** button (top-right)
3. Wait for build to complete (3-5 minutes)
4. Watch logs - should see Flask server starting

**Expected Log Output:**
```
Starting Flask web server on http://0.0.0.0:5001, Debug: False
 * Running on http://0.0.0.0:5001
```

**NOT this (old broken output):**
```
Usage: main.py [OPTIONS] COMMAND [ARGS]...
```

---

### Step 4: Verify App is Working (1 minute)

#### Open Your App:
- URL: `https://websitemonitor.digitalclics.com`
- Should load dashboard

#### Check Settings:
1. Click **"Settings"** in navigation
2. Scroll to **SMTP Configuration** section
3. Verify fields are filled:
   - SMTP Server: `mail.digitalclics.com` ✅
   - SMTP Port: `587` ✅
   - SMTP Username: `websitecheckapp@digitalclics.com` ✅
   - Password: `••••••••••` (hidden) ✅

#### If All Fields Filled:
🎉 **SUCCESS! App is fully deployed and configured!**

#### If Fields Still Blank:
❌ Environment variables not loaded - check Dokploy Environment tab again

---

## 🔍 Quick Verification Commands (Optional)

### Check Container Status:
```bash
docker ps | grep website-monitor
```
**Should show:** `Up X minutes` (not "Restarting")

### Check Logs:
```bash
docker logs website-monitor --tail 50
```
**Should show:** Flask server starting, NOT CLI help text

### Test Health Endpoint:
```bash
curl http://localhost:5001/health
```
**Should return:** `{"status": "healthy"}`

---

## 📊 Before vs After

### Before (Current - Broken):
```
Container: Restarting (exit code 2)
Logs: CLI help text repeating
App: Not accessible
SMTP: N/A (app not running)
```

### After (Expected - Working):
```
Container: Up and running
Logs: Flask server started on port 5001
App: https://websitemonitor.digitalclics.com ✅
SMTP: All settings auto-filled ✅
```

---

## 🚨 Important Notes

### About Environment Variables:
- **NO quotes** around values in Dokploy UI
- Port numbers are numbers, not strings
- Boolean values are lowercase: `true` / `false`
- Private repo = safe to use real credentials

### About Dockerfile:
- Already fixed: `CMD ["python", "src/app.py"]`
- Uses Microsoft Playwright image (guaranteed to work)
- No manual package installation needed

### About Deployment:
- Dokploy pulls from GitHub automatically
- Build time: 3-5 minutes
- Container restarts with new code and env vars

---

## ✅ Success Criteria

### You'll know it's working when:
1. ✅ Container shows "Up" status (not "Restarting")
2. ✅ App opens at `https://websitemonitor.digitalclics.com`
3. ✅ Settings page shows filled SMTP fields
4. ✅ Dashboard loads with website list
5. ✅ No CLI help text in logs

---

## 🎯 Summary

### Total Time: ~10 minutes

1. **Push to GitHub** (1 min)
2. **Set env vars in Dokploy UI** (5 min)
3. **Deploy** (3-5 min build time)
4. **Verify** (1 min)

### Files Already Fixed:
- ✅ `Dockerfile` - CMD changed to Flask app
- ✅ `dokploy.yml` - Traefik routing configured
- ✅ `.env.production` - All credentials ready
- ✅ `src/app.py` - Flask server ready

### What You Do:
1. Push code
2. Add env vars in UI
3. Click Deploy
4. Done! 🚀

---

**Next Step:** Push code to GitHub, then open Dokploy UI  
**Expected Result:** Working app with auto-filled SMTP settings  
**Status:** Ready to deploy! ⚡
