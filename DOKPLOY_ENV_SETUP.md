# 🔧 Dokploy Environment Variables - Complete Setup

## Problem
Deployed app mein SMTP settings blank hain because environment variables properly set nahi hain.

---

## ✅ Complete Environment Variables for Dokploy

### In Dokploy UI → Environment Tab

**Copy-paste yeh SAARE variables:**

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

# SMTP Configuration (IMPORTANT!)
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

---

## 📋 Step-by-Step in Dokploy UI

### Step 1: Open Environment Tab
1. Dokploy dashboard open karo
2. Apna application select karo
3. **"Environment"** tab pe click karo

### Step 2: Add Variables
**Do tarike hain:**

#### Option A: Bulk Add (Recommended)
1. Agar "Bulk Edit" ya "Raw" option hai, use karo
2. Upar wale saare variables copy-paste karo
3. Save karo

#### Option B: One by One
Har variable manually add karo:

**Example:**
```
Key: SMTP_SERVER
Value: mail.digitalclics.com
```

```
Key: SMTP_PORT
Value: 587
```

```
Key: SMTP_USERNAME
Value: websitecheckapp@digitalclics.com
```

```
Key: SMTP_PASSWORD
Value: ]d1n2%|121@3
```

...and so on

### Step 3: Save
- **Save** button click karo
- Changes apply ho jayenge

---

## 🎯 Critical Variables (Must Have)

### For App to Start:
```env
FLASK_ENV=production
PORT=5001
PYTHONPATH=/app
SECRET_KEY=9a3b68f4e24cdb9514e8af7813a34a8e2cb921f06f71d17d
```

### For SMTP to Work:
```env
SMTP_SERVER=mail.digitalclics.com
SMTP_PORT=587
SMTP_USERNAME=websitecheckapp@digitalclics.com
SMTP_PASSWORD=]d1n2%|121@3
EMAIL_FROM=websitecheckapp@digitalclics.com
NOTIFICATION_EMAIL_FROM=websitecheckapp@digitalclics.com
NOTIFICATION_EMAIL_TO=digitalclicsdev@gmail.com
SMTP_USE_TLS=true
```

### For Scheduler:
```env
SCHEDULER_ENABLED=true
```

---

## 🔍 Verify Variables Set Hain

### After Setting Variables:

1. **Environment tab** mein scroll karo
2. Check karo yeh variables dikhai de rahe hain:
   - ✅ SMTP_SERVER
   - ✅ SMTP_PORT
   - ✅ SMTP_USERNAME
   - ✅ SMTP_PASSWORD
   - ✅ EMAIL_FROM
   - ✅ PORT
   - ✅ SECRET_KEY

3. Agar sab dikhai de rahe hain = ✅ Correct

---

## 🚀 After Setting Variables

### Redeploy Karo:
1. Variables save karne ke baad
2. **"Deploy"** button click karo
3. New deployment environment variables ke saath hogi

### Why Redeploy?
- Environment variables container restart pe load hote hain
- Redeploy = Fresh container with new variables

---

## 📊 Comparison

### Before (Deployed App - Blank):
```
SMTP Server: [empty]
SMTP Port: [empty]
SMTP Username: [empty]
SMTP Password: [empty]
```

### After (With Environment Variables):
```
SMTP Server: mail.digitalclics.com
SMTP Port: 587
SMTP Username: websitecheckapp@digitalclics.com
SMTP Password: ••••••••••
```

---

## 🔐 Security Note

**Environment variables Dokploy mein secure hain:**
- UI mein passwords hidden dikhte hain (••••)
- Container mein properly inject hote hain
- Git mein commit nahi hote

**Isliye safe hai credentials Dokploy Environment tab mein dalna!**

---

## 📝 Complete Checklist

### Environment Variables to Set:

**Application (5 variables):**
- [ ] FLASK_ENV=production
- [ ] SECRET_KEY=9a3b68f4e24cdb9514e8af7813a34a8e2cb921f06f71d17d
- [ ] PYTHONPATH=/app
- [ ] PORT=5001
- [ ] DASHBOARD_URL=https://websitemonitor.digitalclics.com

**SMTP (8 variables):**
- [ ] SMTP_SERVER=mail.digitalclics.com
- [ ] SMTP_PORT=587
- [ ] SMTP_USE_TLS=true
- [ ] SMTP_USERNAME=websitecheckapp@digitalclics.com
- [ ] SMTP_PASSWORD=]d1n2%|121@3
- [ ] EMAIL_FROM=websitecheckapp@digitalclics.com
- [ ] NOTIFICATION_EMAIL_FROM=websitecheckapp@digitalclics.com
- [ ] NOTIFICATION_EMAIL_TO=digitalclicsdev@gmail.com

**Other (4 variables):**
- [ ] SCHEDULER_ENABLED=true
- [ ] LOG_LEVEL=INFO
- [ ] TZ=UTC
- [ ] DATABASE_URL=sqlite:///data/website_monitor.db

**Total: 17 variables** ✅

---

## 🎯 Quick Copy-Paste Format

### For Dokploy Bulk Edit:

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

---

## ✅ After Setup

### Test SMTP:
1. App open karo
2. Settings page pe jao
3. SMTP settings filled dikhni chahiye
4. "Send Test Email" button try karo

### Verify in Logs:
```
docker logs website-monitor | grep SMTP
```
Should show: SMTP configuration loaded

---

## 🚨 Common Mistakes

### ❌ Wrong:
```
SMTP_PASSWORD=]d1n2%|121@3   (with quotes)
```

### ✅ Correct:
```
SMTP_PASSWORD=]d1n2%|121@3   (without quotes)
```

### ❌ Wrong:
```
SMTP_PORT="587"   (string)
```

### ✅ Correct:
```
SMTP_PORT=587   (number)
```

---

## 📞 Summary

### Problem:
- Deployed app mein SMTP blank
- Environment variables missing

### Solution:
1. Dokploy → Environment tab
2. Add all 17 variables
3. Save
4. Redeploy

### Result:
- ✅ SMTP settings auto-fill
- ✅ Credentials secure
- ✅ App fully configured

---

**Status:** 🔧 NEEDS ENV VARIABLES  
**Action:** Set in Dokploy Environment tab  
**Time:** 5 minutes  
**Then:** Redeploy
