# 🚀 Complete Deployment Guide - Website Monitor

## 📋 Table of Contents
1. [Problem Summary](#problem-summary)
2. [Solution Overview](#solution-overview)
3. [Step-by-Step Instructions](#step-by-step-instructions)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)

---

## Problem Summary

### What You Reported:
1. **Deployed app:** SMTP settings blank (screenshot shared)
2. **Local app:** SMTP settings filled (screenshot shared)
3. **Container:** Keeps restarting with exit code 2
4. **Logs:** Showing CLI help text instead of Flask server

### Root Causes Identified:

#### Issue 1: Wrong Entry Point
```dockerfile
# Dockerfile was running:
CMD ["python", "main.py"]  # ❌ CLI tool
```
**Problem:** `main.py` is a command-line interface tool, not a web server.

#### Issue 2: Missing Environment Variables
```
Dokploy Environment Tab: [empty]
```
**Problem:** Container doesn't have access to SMTP credentials and other config.

---

## Solution Overview

### Two-Part Fix:

#### Part 1: Dockerfile (✅ Already Fixed)
```dockerfile
# Changed to:
CMD ["python", "src/app.py"]  # ✅ Flask web server
```

#### Part 2: Environment Variables (⏳ You Need to Do)
Add 17 environment variables in Dokploy UI to provide SMTP credentials and app configuration.

---

## Step-by-Step Instructions

### Prerequisites:
- Dokploy installed and running
- GitHub repository connected to Dokploy
- Domain DNS configured (websitemonitor.digitalclics.com → 161.97.152.67)

---

### Step 1: Push Code to GitHub

#### Commands:
```bash
# Navigate to project directory
cd /path/to/website-monitor

# Stage all changes
git add .

# Commit with message
git commit -m "Fix: Dockerfile CMD and add environment setup guides"

# Push to GitHub
git push origin main
```

#### What This Does:
- Uploads fixed Dockerfile to GitHub
- Dokploy will pull this new code on next deployment

#### Verification:
```bash
# Check git status
git status
# Should show: "Your branch is up to date with 'origin/main'"
```

---

### Step 2: Add Environment Variables in Dokploy UI

#### Access Dokploy:
1. Open browser
2. Navigate to: `http://161.97.152.67:3000`
3. Login with your credentials

#### Navigate to Application:
1. Click **"Applications"** in left sidebar
2. Find and click **"website-monitor"**
3. Click **"Environment"** tab in top menu

#### Add Variables:

**Method A: Bulk Add (Recommended)**
1. Look for **"Bulk Edit"**, **"Import"**, or **"Raw"** button
2. Click it
3. Copy-paste ALL variables below
4. Click **"Save"**

**Method B: One by One**
1. Click **"Add Variable"** button
2. For each variable:
   - Enter Key (e.g., `SMTP_SERVER`)
   - Enter Value (e.g., `mail.digitalclics.com`)
   - Click **"Add"** or **"Save"**
3. Repeat for all 17 variables

#### Variables to Add:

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

#### Important Rules:
- ❌ **NO quotes** around values
- ❌ **NO spaces** around `=` sign
- ✅ Port numbers are numbers, not strings
- ✅ Boolean values are lowercase: `true` / `false`

#### Verification:
1. Scroll through Environment tab
2. Verify all 17 variables are listed
3. Check values are correct (no typos)

---

### Step 3: Deploy Application

#### In Dokploy UI:
1. Stay on same application page
2. Look for **"Deploy"** button (usually top-right corner)
3. Click **"Deploy"**

#### What Happens:
1. Dokploy pulls latest code from GitHub
2. Builds Docker image (3-5 minutes)
3. Starts new container with environment variables
4. Old container is stopped and removed

#### Monitor Deployment:
1. Look for **"Logs"** or **"Build Logs"** tab
2. Watch build progress
3. Wait for completion message

#### Expected Build Output:
```
Step 1/10 : FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy
Step 2/10 : ENV PYTHONDONTWRITEBYTECODE=1
...
Step 10/10 : CMD ["python", "src/app.py"]
Successfully built abc123def456
Successfully tagged website-monitor:latest
Starting container...
Container started successfully
```

#### Expected Container Logs:
```
2026-03-31 22:45:00 - WebsiteMonitor - INFO - Starting Flask web server on http://0.0.0.0:5001, Debug: False
 * Serving Flask app 'app'
 * Running on http://0.0.0.0:5001
 * Press CTRL+C to quit
2026-03-31 22:45:05 - WebsiteMonitor - INFO - SCHEDULER: Enhanced scheduler started successfully
2026-03-31 22:45:05 - WebsiteMonitor - INFO - Background services initialized successfully
```

#### ❌ Wrong Logs (Old Problem):
```
Usage: main.py [OPTIONS] COMMAND [ARGS]...
A CLI for managing the Website Monitoring System.
```
If you see this, Dockerfile wasn't updated. Check GitHub push.

---

## Verification

### Step 1: Check Container Status

#### Via Dokploy UI:
1. Go to application page
2. Look for **"Status"** indicator
3. Should show: **"Running"** or **"Healthy"** (green)

#### Via SSH (Optional):
```bash
docker ps | grep website-monitor
```

**Expected Output:**
```
abc123def456   website-monitor   "python src/app.py"   2 minutes ago   Up 2 minutes   0.0.0.0:5001->5001/tcp
```

**Key Indicators:**
- ✅ Status: `Up X minutes` (not "Restarting")
- ✅ Command: `python src/app.py` (not `python main.py`)

---

### Step 2: Access Application

#### Open in Browser:
```
https://websitemonitor.digitalclics.com
```

**Expected Result:**
- ✅ Dashboard loads
- ✅ Shows website list (may be empty initially)
- ✅ Navigation menu works

**If Not Accessible:**
- Check container is running
- Check Traefik routing in Dokploy
- Check DNS is pointing to correct IP
- Check firewall allows port 443

---

### Step 3: Verify SMTP Settings

#### Navigate to Settings:
1. Click **"Settings"** in navigation menu
2. Scroll to **"SMTP Configuration"** section

#### Check Fields:

**Expected Values:**
```
SMTP Server:   mail.digitalclics.com ✅
SMTP Port:     587 ✅
SMTP Username: websitecheckapp@digitalclics.com ✅
SMTP Password: ••••••••••• (hidden) ✅
Email From:    websitecheckapp@digitalclics.com ✅
Email To:      digitalclicsdev@gmail.com ✅
Use TLS:       ✓ (checked) ✅
```

**If All Fields Filled:**
🎉 **SUCCESS! Environment variables loaded correctly!**

**If Fields Still Blank:**
❌ Environment variables not loaded. See troubleshooting below.

---

### Step 4: Test Email Functionality

#### Send Test Email:
1. On Settings page
2. Scroll to SMTP section
3. Click **"Send Test Email"** button

**Expected Result:**
- ✅ Success message appears
- ✅ Email received at `digitalclicsdev@gmail.com`

**If Email Fails:**
- Check SMTP credentials are correct
- Check SMTP server is accessible from VPS
- Check firewall allows outbound port 587

---

### Step 5: Verify Scheduler

#### Check Scheduler Status:
1. Dashboard should show "Scheduler: Running"
2. Add a test website
3. Wait for scheduled check (based on interval)

**Expected Behavior:**
- ✅ Scheduler runs checks automatically
- ✅ History updates after each check
- ✅ Emails sent on issues detected

---

## Troubleshooting

### Problem 1: Container Keeps Restarting

#### Symptoms:
```bash
docker ps | grep website-monitor
# Shows: Restarting (2) 37 seconds ago
```

#### Diagnosis:
```bash
docker logs website-monitor --tail 100
```

#### Possible Causes:

**A. Still Running main.py (CLI)**
**Logs show:**
```
Usage: main.py [OPTIONS] COMMAND [ARGS]...
```
**Solution:**
1. Verify Dockerfile has `CMD ["python", "src/app.py"]`
2. Push to GitHub: `git push origin main`
3. Redeploy in Dokploy

**B. Missing Dependencies**
**Logs show:**
```
ModuleNotFoundError: No module named 'flask'
```
**Solution:**
1. Check `requirements.txt` is in repository
2. Verify Dockerfile has `RUN pip install -r requirements.txt`
3. Redeploy

**C. Port Already in Use**
**Logs show:**
```
OSError: [Errno 98] Address already in use
```
**Solution:**
1. Check no other service using port 5001
2. Stop conflicting service
3. Restart container

---

### Problem 2: SMTP Fields Still Blank

#### Symptoms:
- App loads successfully
- Settings page accessible
- But SMTP fields are empty

#### Diagnosis:

**Check Environment Variables in Dokploy:**
1. Go to Environment tab
2. Verify all 17 variables are listed
3. Check values are correct (no typos)

**Check Container Environment:**
```bash
docker exec website-monitor env | grep SMTP
```

**Expected Output:**
```
SMTP_SERVER=mail.digitalclics.com
SMTP_PORT=587
SMTP_USERNAME=websitecheckapp@digitalclics.com
SMTP_PASSWORD=]d1n2%|121@3
```

**If Variables Missing:**
1. Re-add variables in Dokploy Environment tab
2. Save variables
3. Redeploy application

**If Variables Present but Fields Blank:**
1. Check `src/app.py` loads environment variables correctly
2. Check logs for errors: `docker logs website-monitor | grep -i smtp`
3. May need code fix (contact developer)

---

### Problem 3: App Not Accessible

#### Symptoms:
```
https://websitemonitor.digitalclics.com
# Result: Connection timeout or refused
```

#### Diagnosis Steps:

**A. Check Container is Running:**
```bash
docker ps | grep website-monitor
```
Should show "Up" status.

**B. Check Container Logs:**
```bash
docker logs website-monitor --tail 50
```
Should show Flask server started.

**C. Check Port Binding:**
```bash
docker ps | grep website-monitor
```
Should show: `0.0.0.0:5001->5001/tcp`

**D. Test Local Access:**
```bash
curl http://localhost:5001/health
```
Should return: `{"status": "healthy"}`

**E. Check Traefik Routing:**
1. In Dokploy, check application settings
2. Verify domain is configured
3. Verify Traefik labels are correct

**F. Check DNS:**
```bash
nslookup websitemonitor.digitalclics.com
```
Should return: `161.97.152.67`

**G. Check Firewall:**
```bash
# Check if port 443 is open
sudo ufw status
```
Should allow port 443 (HTTPS).

---

### Problem 4: Build Fails

#### Symptoms:
Dokploy shows build error during deployment.

#### Common Causes:

**A. Playwright Installation Fails**
**Error:**
```
failed to solve: process "/bin/sh -c apt-get install..." did not complete successfully
```
**Solution:**
Already fixed! Using Microsoft Playwright image.
Verify Dockerfile starts with:
```dockerfile
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy
```

**B. Requirements Installation Fails**
**Error:**
```
ERROR: Could not find a version that satisfies the requirement...
```
**Solution:**
1. Check `requirements.txt` syntax
2. Verify package names are correct
3. Update package versions if needed

**C. Out of Disk Space**
**Error:**
```
no space left on device
```
**Solution:**
```bash
# Clean up Docker
docker system prune -a
```

---

### Problem 5: Scheduler Not Running

#### Symptoms:
- App loads successfully
- But websites not being checked automatically

#### Diagnosis:

**Check Scheduler Status:**
1. Dashboard should show scheduler status
2. Check logs: `docker logs website-monitor | grep SCHEDULER`

**Expected Logs:**
```
SCHEDULER: Enhanced scheduler started successfully
SCHEDULER: Loaded X websites for monitoring
```

**If Scheduler Not Starting:**
1. Check `SCHEDULER_ENABLED=true` in environment variables
2. Check logs for errors
3. Verify database is accessible

---

## Success Criteria

### ✅ Deployment is Successful When:

1. **Container Status:**
   - [ ] Shows "Up" (not "Restarting")
   - [ ] Command is `python src/app.py`
   - [ ] No errors in logs

2. **App Access:**
   - [ ] `https://websitemonitor.digitalclics.com` loads
   - [ ] Dashboard displays correctly
   - [ ] Navigation works

3. **SMTP Configuration:**
   - [ ] Settings page shows filled SMTP fields
   - [ ] Values match environment variables
   - [ ] Test email sends successfully

4. **Functionality:**
   - [ ] Can add websites
   - [ ] Can run manual checks
   - [ ] Scheduler runs automatically
   - [ ] Email notifications work

5. **Matches Local App:**
   - [ ] Deployed app behavior = Local app behavior
   - [ ] All features working
   - [ ] No differences in functionality

---

## Post-Deployment Tasks

### 1. Add Websites to Monitor
1. Click "Add Website" button
2. Enter website details
3. Configure check intervals
4. Save

### 2. Configure Notifications
1. Go to Settings
2. Verify SMTP settings
3. Add notification email addresses
4. Test email delivery

### 3. Set Up Monitoring Schedule
1. Configure check intervals per website
2. Enable/disable specific check types
3. Set alert thresholds

### 4. Monitor System Health
1. Check dashboard regularly
2. Review check history
3. Monitor email alerts
4. Check container logs periodically

---

## Maintenance

### Regular Tasks:

**Daily:**
- Check dashboard for alerts
- Review email notifications

**Weekly:**
- Review check history
- Verify all websites being monitored
- Check container logs for errors

**Monthly:**
- Update dependencies if needed
- Review and optimize check intervals
- Clean up old snapshots/data

### Backup:

**Database:**
```bash
# Backup SQLite database
docker cp website-monitor:/app/data/website_monitor.db ./backup/
```

**Snapshots:**
```bash
# Backup snapshots directory
docker cp website-monitor:/app/data/snapshots ./backup/
```

---

## Summary

### What Was Fixed:

1. **Dockerfile:**
   - Changed CMD from `python main.py` to `python src/app.py`
   - Now runs Flask web server instead of CLI tool

2. **Environment Variables:**
   - Added 17 variables in Dokploy UI
   - Provides SMTP credentials and app configuration
   - Matches local `.env` file behavior

### What You Need to Do:

1. ✅ Push code to GitHub
2. ⏳ Add environment variables in Dokploy UI
3. ⏳ Click Deploy button
4. ⏳ Wait 3-5 minutes for build
5. ✅ Verify app is working

### Expected Result:

- ✅ Container runs stable (no restarts)
- ✅ App accessible at https://websitemonitor.digitalclics.com
- ✅ SMTP settings auto-filled (same as local app)
- ✅ All features working
- ✅ Ready to monitor websites!

---

## Quick Reference

### Dokploy Access:
- URL: `http://161.97.152.67:3000`
- Application: `website-monitor`

### App Access:
- URL: `https://websitemonitor.digitalclics.com`
- Port: `5001`

### Environment Variables:
- Total: 17 variables
- Location: Dokploy → Environment tab
- Format: `KEY=value` (no quotes)

### Deployment Time:
- Code push: 1 minute
- Add variables: 5 minutes
- Build: 3-5 minutes
- Verify: 1 minute
- **Total: ~10 minutes**

---

## Additional Resources

### Documentation Files:
- `DO_THIS_NOW.md` - Quick step-by-step guide
- `DOKPLOY_UI_GUIDE.md` - Detailed UI instructions
- `FINAL_SOLUTION_URDU.md` - Urdu/Roman Urdu guide
- `BEFORE_AFTER_COMPARISON.md` - Visual comparison
- `QUICK_REFERENCE.md` - Quick reference card

### Support:
- Check logs: `docker logs website-monitor`
- Check status: `docker ps | grep website-monitor`
- Test health: `curl http://localhost:5001/health`

---

**Status:** Ready to Deploy! 🚀  
**Next Step:** Follow Step 1 (Push Code to GitHub)  
**Expected Time:** 10 minutes  
**Result:** Fully working app with auto-filled SMTP settings!
