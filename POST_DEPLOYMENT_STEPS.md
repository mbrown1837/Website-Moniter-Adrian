# Post-Deployment Steps - Application Access Fix

## ✅ Deployment Successful!

Aapka deployment complete ho gaya hai. Ab application access karne ke liye yeh steps follow karein.

---

## Current Status

### ✅ What's Working
- Deployment: Done (6 minutes ago)
- Container: Running
- Domain: websitemonitor.digitalclics.com configured
- DNS: Valid ✅
- SSL: Let's Encrypt certificate
- Port: 5001

### ❌ What's Not Working
- Application not accessible on domain
- Direct IP access also not working

---

## Problem Analysis

### Issue 1: Port Mapping
Dokploy Traefik proxy port 5001 ko expose nahi kar raha.

### Issue 2: Container Port
Container internal port 5001 pe chal raha hai but external access nahi hai.

---

## Solution Steps

### Step 1: Check Container Status

SSH into your Contabo VPS:
```bash
ssh root@161.97.152.67

# Check if container is running
docker ps | grep website-monitor

# Should show:
# website-monitor   Up X minutes   0.0.0.0:5001->5001/tcp
```

### Step 2: Check Container Logs

```bash
# View logs
docker logs website-monitor

# Look for:
# ✅ Playwright ready
# ✅ Starting Flask web server on http://0.0.0.0:5001
# ✅ Enhanced Scheduler: Started successfully
```

### Step 3: Test Internal Access

```bash
# Test from VPS itself
curl http://localhost:5001/health

# Should return JSON with status
```

### Step 4: Fix Port Exposure in dokploy.yml

The issue is that Dokploy needs proper port configuration. Update `dokploy.yml`:

```yaml
version: '3.8'

services:
  website-monitor:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: website-monitor
    restart: unless-stopped
    
    ports:
      - "5001:5001"  # ✅ This exposes port to host
    
    env_file:
      - .env
    
    environment:
      - FLASK_ENV=production
      - PYTHONPATH=/app
      - PORT=5001
    
    volumes:
      - website-monitor-data:/app/data
      - website-monitor-logs:/app/logs
      - website-monitor-snapshots:/app/data/snapshots
    
    shm_size: '2gb'
    
    networks:
      - website-monitor-network
    
    # Add labels for Traefik
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.website-monitor.rule=Host(`websitemonitor.digitalclics.com`)"
      - "traefik.http.routers.website-monitor.entrypoints=websecure"
      - "traefik.http.routers.website-monitor.tls.certresolver=letsencrypt"
      - "traefik.http.services.website-monitor.loadbalancer.server.port=5001"
    
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

volumes:
  website-monitor-data:
    driver: local
  website-monitor-logs:
    driver: local
  website-monitor-snapshots:
    driver: local

networks:
  website-monitor-network:
    driver: bridge
```

### Step 5: Update Firewall Rules

```bash
# Allow port 5001
ufw allow 5001/tcp

# Reload firewall
ufw reload

# Check status
ufw status
```

### Step 6: Redeploy in Dokploy

1. Update `dokploy.yml` with above configuration
2. Commit and push to GitHub
3. In Dokploy UI, click "Deploy" again
4. Wait for deployment to complete

---

## Alternative: Use Traefik Proxy (Recommended)

If you want to use Dokploy's built-in Traefik proxy (better for SSL):

### Option A: Let Dokploy Handle Routing

In Dokploy UI:

1. Go to "Domains" tab
2. Click on `websitemonitor.digitalclics.com`
3. Set these options:
   - **Container Port:** 5001
   - **Path:** /
   - **HTTPS:** Enabled
   - **Certificate:** Let's Encrypt

4. Save and redeploy

### Option B: Direct Port Access (Quick Test)

For immediate testing, access via IP:

```bash
# From VPS, test if app is running
curl http://localhost:5001

# If working, the issue is with external access
```

---

## Quick Fix Commands

### On Contabo VPS:

```bash
# 1. SSH into VPS
ssh root@161.97.152.67

# 2. Check container
docker ps | grep website-monitor

# 3. Check logs
docker logs website-monitor | tail -50

# 4. Test internal access
curl http://localhost:5001/health

# 5. Check port binding
netstat -tulpn | grep 5001

# 6. If port not bound, restart container
docker restart website-monitor

# 7. Check firewall
ufw status | grep 5001

# 8. If not allowed, add rule
ufw allow 5001/tcp
ufw reload
```

---

## Verification Steps

### After Fix:

1. **Test Direct IP Access:**
   ```bash
   curl http://161.97.152.67:5001/health
   ```

2. **Test Domain Access:**
   ```bash
   curl https://websitemonitor.digitalclics.com/health
   ```

3. **Test in Browser:**
   - Open: https://websitemonitor.digitalclics.com
   - Should show dashboard

---

## Common Issues & Solutions

### Issue 1: "Connection Refused"
**Cause:** Container not running or port not exposed
**Solution:**
```bash
docker restart website-monitor
docker logs website-monitor
```

### Issue 2: "502 Bad Gateway"
**Cause:** Traefik can't reach container
**Solution:** Add Traefik labels to dokploy.yml (see Step 4)

### Issue 3: "SSL Certificate Error"
**Cause:** Let's Encrypt not configured
**Solution:** Wait 2-3 minutes for certificate generation

### Issue 4: "Timeout"
**Cause:** Firewall blocking port
**Solution:**
```bash
ufw allow 5001/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw reload
```

---

## Expected Results

### After Successful Fix:

1. **Direct IP Access:**
   ```
   http://161.97.152.67:5001
   ✅ Dashboard loads
   ```

2. **Domain Access:**
   ```
   https://websitemonitor.digitalclics.com
   ✅ Dashboard loads with SSL
   ```

3. **Health Check:**
   ```bash
   curl https://websitemonitor.digitalclics.com/health
   # Returns: {"status": "healthy", ...}
   ```

---

## Dokploy Traefik Configuration

### Understanding Dokploy Routing:

Dokploy uses Traefik as reverse proxy:
```
Internet → Traefik (port 80/443) → Container (port 5001)
```

### Required Labels:
```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.website-monitor.rule=Host(`websitemonitor.digitalclics.com`)"
  - "traefik.http.services.website-monitor.loadbalancer.server.port=5001"
```

---

## Next Steps After Access Working

### 1. Test Application Features
```bash
# Add a test website
# Check screenshot capture
# Verify email notifications
# Test scheduler
```

### 2. Configure Monitoring
```bash
# Setup uptime monitoring
# Configure alerts
# Enable backups
```

### 3. Optimize Performance
```bash
# Monitor resource usage
# Adjust container limits
# Configure log rotation
```

---

## Quick Checklist

- [ ] Container running (`docker ps`)
- [ ] Logs show no errors (`docker logs website-monitor`)
- [ ] Internal access works (`curl localhost:5001`)
- [ ] Port exposed in dokploy.yml (`ports: - "5001:5001"`)
- [ ] Firewall allows port (`ufw allow 5001/tcp`)
- [ ] Traefik labels added (for domain access)
- [ ] DNS pointing to VPS IP (already done ✅)
- [ ] SSL certificate generated (wait 2-3 min)

---

## Support Commands

### Debug Container:
```bash
# Enter container
docker exec -it website-monitor bash

# Check Python process
ps aux | grep python

# Check port binding
netstat -tulpn | grep 5001

# Test Flask app
curl http://localhost:5001/health
```

### Debug Traefik:
```bash
# Check Traefik logs
docker logs dokploy-traefik

# Check Traefik configuration
docker exec dokploy-traefik cat /etc/traefik/traefik.yml
```

---

## Contact Points

### If Still Not Working:

1. **Check Dokploy Logs:**
   - UI → Logs tab
   - Look for routing errors

2. **Check Container Logs:**
   ```bash
   docker logs website-monitor -f
   ```

3. **Check Traefik Dashboard:**
   - Usually at: http://161.97.152.67:8080
   - Check if route exists

4. **Verify DNS:**
   ```bash
   nslookup websitemonitor.digitalclics.com
   # Should return: 161.97.152.67
   ```

---

## Summary

### Current State:
- ✅ Deployment successful
- ✅ Container running
- ✅ DNS configured
- ❌ Application not accessible

### Required Actions:
1. Update dokploy.yml with port mapping and Traefik labels
2. Configure firewall to allow port 5001
3. Redeploy in Dokploy
4. Wait 2-3 minutes for SSL certificate
5. Test access

### Expected Time:
- Fix: 5-10 minutes
- SSL generation: 2-3 minutes
- Total: ~15 minutes

---

**Status:** 🔧 NEEDS PORT CONFIGURATION  
**Next Step:** Update dokploy.yml and redeploy  
**ETA:** 15 minutes to full access
