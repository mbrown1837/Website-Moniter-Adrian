# 🎯 Dokploy UI - Environment Variables Setup Guide

## Problem Solved
Deployed app mein SMTP settings blank hain kyunki environment variables set nahi hain.

---

## ✅ Step-by-Step UI Instructions

### Step 1: Open Your Dokploy Dashboard
1. Browser mein jao: `http://161.97.152.67:3000` (ya apna Dokploy URL)
2. Login karo

### Step 2: Select Your Application
1. Left sidebar mein **"Applications"** pe click karo
2. **"website-monitor"** application select karo

### Step 3: Go to Environment Tab
1. Top menu mein **"Environment"** tab pe click karo
2. Yahan aapko environment variables add karne ka option milega

### Step 4: Add Environment Variables

**Do options hain:**

#### Option A: Bulk Add (Fastest - Recommended)
1. Agar **"Bulk Edit"** ya **"Import"** button dikhe, use karo
2. Neeche diye gaye SAARE variables copy karo
3. Paste karo aur **Save** karo

#### Option B: One by One (Manual)
1. **"Add Variable"** button pe click karo
2. Har variable manually add karo:
   - Key field mein variable name (e.g., `SMTP_SERVER`)
   - Value field mein value (e.g., `mail.digitalclics.com`)
3. Har variable ke liye repeat karo

---

## 📋 Complete Environment Variables List

**Copy-paste yeh SAARE variables (17 total):**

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

## 🔍 Important Notes

### Quotes Mat Lagao
❌ Wrong: `SMTP_PASSWORD="]d1n2%|121@3"`  
✅ Correct: `SMTP_PASSWORD=]d1n2%|121@3`

### Port Number (No Quotes)
❌ Wrong: `SMTP_PORT="587"`  
✅ Correct: `SMTP_PORT=587`

### Boolean Values
❌ Wrong: `SMTP_USE_TLS="true"`  
✅ Correct: `SMTP_USE_TLS=true`

---

## Step 5: Save Variables
1. Saare variables add karne ke baad
2. **"Save"** ya **"Apply"** button pe click karo
3. Confirmation message aana chahiye

---

## Step 6: Redeploy Application

### Why Redeploy?
Environment variables container restart pe load hote hain. Isliye redeploy zaroori hai.

### How to Redeploy:
1. Same application page pe raho
2. Top-right corner mein **"Deploy"** button dhundo
3. **"Deploy"** pe click karo
4. Wait karo 3-5 minutes (build time)
5. Container restart hoga with new environment variables

---

## ✅ Verify Setup

### After Redeploy:

1. **Open Your App:**
   - `https://websitemonitor.digitalclics.com`

2. **Go to Settings Page:**
   - Click **"Settings"** in navigation

3. **Check SMTP Section:**
   - SMTP Server field mein `mail.digitalclics.com` dikhai dena chahiye
   - SMTP Port field mein `587` dikhai dena chahiye
   - SMTP Username field mein `websitecheckapp@digitalclics.com` dikhai dena chahiye
   - Password field mein `••••••••••` (hidden) dikhai dena chahiye

4. **If All Fields Are Filled:**
   - ✅ Environment variables successfully set!
   - ✅ App is ready to use!

5. **If Fields Are Still Blank:**
   - ❌ Variables not loaded
   - Check Dokploy logs
   - Verify variables were saved
   - Try redeploying again

---

## 🎯 Quick Checklist

Before redeploying, verify:

- [ ] All 17 environment variables added
- [ ] No quotes around values
- [ ] SMTP_PORT is number (587), not string
- [ ] Boolean values are lowercase (true/false)
- [ ] Variables saved successfully
- [ ] Ready to click Deploy button

---

## 🚀 After Successful Setup

### Your app will have:
- ✅ SMTP settings auto-filled
- ✅ Email notifications working
- ✅ Scheduler running
- ✅ All features enabled
- ✅ Production-ready configuration

---

## 📞 Troubleshooting

### Problem: Variables not showing in app
**Solution:**
1. Check Dokploy Environment tab - variables saved hain?
2. Redeploy kiya?
3. Container restart hua?
4. Logs check karo: `docker logs website-monitor | grep SMTP`

### Problem: Container crash ho raha hai
**Solution:**
1. Dockerfile fix already done (CMD changed to `python src/app.py`)
2. Push changes to GitHub
3. Redeploy in Dokploy

### Problem: App open nahi ho raha
**Solution:**
1. Check container status: `docker ps | grep website-monitor`
2. Should show "Up" status, not "Restarting"
3. Check logs: `docker logs website-monitor --tail 50`

---

## 🎉 Summary

### What You Need to Do:

1. **Open Dokploy UI** → Applications → website-monitor
2. **Go to Environment tab**
3. **Add all 17 variables** (copy-paste from above)
4. **Save variables**
5. **Click Deploy button**
6. **Wait 3-5 minutes**
7. **Open app** → Settings → Verify SMTP fields filled

### Expected Result:
- ✅ App opens successfully
- ✅ SMTP settings auto-populated
- ✅ Ready to monitor websites!

---

**Time Required:** 5-10 minutes  
**Difficulty:** Easy (UI-only, no commands)  
**Status:** Ready to deploy! 🚀
