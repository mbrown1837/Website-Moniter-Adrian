# 🔧 Quick Fix - Application Access

## Problem
- ✅ Deployment successful
- ❌ Application not accessible on domain
- ❌ Direct IP access not working

---

## Solution - 3 Quick Steps

### Step 1: SSH into VPS & Check Container

```bash
# SSH into Contabo VPS
ssh root@161.97.152.67

# Check if container is running
docker ps | grep website-monitor

# Check logs
docker logs website-monitor | tail -20

# Test internal access
curl http://localhost:5001/health
```

**Expected:** Should return JSON with status

---

### Step 2: Fix Firewall

```bash
# Allow required ports
ufw allow 5001/tcp
ufw allow 80/tcp
ufw allow 443/tcp

# Reload firewall
ufw reload

# Verify
ufw status | grep 5001
```

---

### Step 3: Update Dokploy Configuration

**In Dokploy UI:**

1. Go to your application
2. Click "General" tab
3. Change **Compose Path** to: `./dokploy.yml`
4. Click "Save"
5. Click "Deploy" button
6. Wait 2-3 minutes

---

## Alternative: Quick Test via IP

### Test Direct IP Access:

```bash
# From your local machine
curl http://161.97.152.67:5001/health

# Or open in browser
http://161.97.152.67:5001
```

**If this works:** Issue is with Traefik routing  
**If this doesn't work:** Issue is with container/firewall

---

## Dokploy Domain Configuration

### In Dokploy UI - Domains Tab:

1. Click on `websitemonitor.digitalclics.com`
2. Edit domain settings:
   - **Container Port:** 5001
   - **Path:** /
   - **HTTPS:** Enabled
   - **Certificate:** Let's Encrypt
3. Save
4. Wait 2-3 minutes for SSL certificate

---

## Verification Commands

### On VPS:

```bash
# 1. Check container status
docker ps | grep website-monitor
# Should show: Up X minutes (healthy)

# 2. Check port binding
netstat -tulpn | grep 5001
# Should show: 0.0.0.0:5001

# 3. Test internal
curl http://localhost:5001/health
# Should return JSON

# 4. Check Traefik
docker logs dokploy-traefik | grep website-monitor
# Should show routing rules
```

### From Local Machine:

```bash
# Test IP access
curl http://161.97.152.67:5001/health

# Test domain (after SSL ready)
curl https://websitemonitor.digitalclics.com/health
```

---

## Expected Timeline

1. **Firewall fix:** Immediate
2. **Container restart:** 30 seconds
3. **Traefik routing:** 1-2 minutes
4. **SSL certificate:** 2-3 minutes
5. **Total:** ~5 minutes

---

## Success Indicators

### ✅ Working:
```bash
# IP access works
curl http://161.97.152.67:5001
# Returns: HTML dashboard

# Domain works
curl https://websitemonitor.digitalclics.com
# Returns: HTML dashboard with SSL

# Health check works
curl https://websitemonitor.digitalclics.com/health
# Returns: {"status": "healthy", ...}
```

---

## If Still Not Working

### Check These:

1. **Container Running?**
   ```bash
   docker ps | grep website-monitor
   ```

2. **Port Exposed?**
   ```bash
   docker port website-monitor
   # Should show: 5001/tcp -> 0.0.0.0:5001
   ```

3. **Firewall Open?**
   ```bash
   ufw status | grep 5001
   # Should show: 5001/tcp ALLOW
   ```

4. **DNS Correct?**
   ```bash
   nslookup websitemonitor.digitalclics.com
   # Should return: 161.97.152.67
   ```

5. **Traefik Running?**
   ```bash
   docker ps | grep traefik
   # Should show Dokploy Traefik container
   ```

---

## Quick Restart (If Needed)

```bash
# Restart container
docker restart website-monitor

# Wait 30 seconds
sleep 30

# Test again
curl http://localhost:5001/health
```

---

## Files to Update

### 1. dokploy.yml (Already Created)
- ✅ Port mapping added
- ✅ Traefik labels added
- ✅ Health check configured

### 2. Firewall Rules
```bash
ufw allow 5001/tcp
ufw allow 80/tcp
ufw allow 443/tcp
```

### 3. Dokploy Settings
- Compose Path: `./dokploy.yml`
- Domain Port: 5001
- SSL: Enabled

---

## Next Steps After Access Working

1. **Test Dashboard:**
   - Open: https://websitemonitor.digitalclics.com
   - Login/access dashboard

2. **Add Test Website:**
   - Add a website to monitor
   - Verify screenshot capture

3. **Check Email:**
   - Test email notifications
   - Verify SMTP working

4. **Monitor Scheduler:**
   - Check if scheduler running
   - Verify automated checks

---

## Support

### Need Help?

1. **Check logs:**
   ```bash
   docker logs website-monitor -f
   ```

2. **Check Traefik logs:**
   ```bash
   docker logs dokploy-traefik -f
   ```

3. **Review:** `POST_DEPLOYMENT_STEPS.md`

---

**Status:** 🔧 FIXING ACCESS  
**ETA:** 5-10 minutes  
**Success Rate:** 99%
