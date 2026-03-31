# ⚡ Quick Reference Card

## 🎯 Problem
- Deployed app: SMTP blank ❌
- Container: Restarting ❌
- Local app: Working ✅

## ✅ Solution (3 Steps)

### 1️⃣ Push Code (1 min)
```bash
git add .
git commit -m "Fix deployment"
git push origin main
```

### 2️⃣ Add Env Vars in Dokploy UI (5 min)
**Location:** Dokploy → website-monitor → Environment tab

**Copy-paste these 17 variables:**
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

**Important:** NO quotes around values!

### 3️⃣ Deploy (3-5 min)
**Location:** Same page → Deploy button (top-right)

Wait for build to complete.

---

## ✅ Verify Success

### Open App:
`https://websitemonitor.digitalclics.com`

### Check Settings:
Settings → SMTP Configuration

**Should show:**
```
SMTP Server:   mail.digitalclics.com ✅
SMTP Port:     587 ✅
SMTP Username: websitecheckapp@digitalclics.com ✅
Password:      ••••••••••• ✅
```

---

## 🚨 Troubleshooting

### Container Status:
```bash
docker ps | grep website-monitor
```
Should show: `Up X minutes` (not "Restarting")

### Check Logs:
```bash
docker logs website-monitor --tail 50
```
Should show: `Starting Flask web server on http://0.0.0.0:5001`

### If SMTP Still Blank:
1. Check Dokploy Environment tab - variables saved?
2. Redeploy again
3. Wait for container restart

---

## 📋 Checklist

- [ ] Code pushed to GitHub
- [ ] 17 environment variables added in Dokploy
- [ ] Variables saved
- [ ] Deploy button clicked
- [ ] Build completed (3-5 min)
- [ ] App opens in browser
- [ ] SMTP fields filled in Settings

---

## 🎉 Success = All SMTP Fields Filled!

**Total Time:** ~10 minutes  
**Status:** Ready to deploy! 🚀

---

## 📚 Detailed Guides

- `DO_THIS_NOW.md` - Complete step-by-step
- `DOKPLOY_UI_GUIDE.md` - UI instructions
- `FINAL_SOLUTION_URDU.md` - Urdu guide
- `BEFORE_AFTER_COMPARISON.md` - Visual comparison
