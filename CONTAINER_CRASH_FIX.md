# 🚨 Container Crash Fix - URGENT

## Problem Identified
```
Status: Restarting (2) 37 seconds ago
Error: Container keeps crashing and restarting
```

---

## Step 1: Check Container Logs (CRITICAL)

```bash
# View last 100 lines of logs
docker logs website-monitor --tail 100

# Or view real-time logs
docker logs website-monitor -f
```

**Look for error messages like:**
- `ModuleNotFoundError`
- `ImportError`
- `FileNotFoundError`
- `Permission denied`
- `Port already in use`

---

## Common Causes & Fixes

### Cause 1: Missing main.py or Wrong Path

**Check:**
```bash
docker exec website-monitor ls -la /app/main.py
```

**Fix:** Update Dockerfile CMD
```dockerfile
# If main.py doesn't exist, use:
CMD ["python", "src/app.py"]
```

### Cause 2: Python Import Errors

**Check logs for:**
```
ModuleNotFoundError: No module named 'flask'
ModuleNotFoundError: No module named 'playwright'
```

**Fix:** Rebuild with requirements
```bash
docker build --no-cache -t website-monitor .
```

### Cause 3: Port Already in Use

**Check:**
```bash
netstat -tulpn | grep 5001
```

**Fix:** Kill process or change port
```bash
# Kill process using port
kill -9 $(lsof -t -i:5001)

# Or change port in .env
PORT=5002
```

### Cause 4: Database/File Permissions

**Check:**
```bash
docker exec website-monitor ls -la /app/data
```

**Fix:** Create directories
```bash
docker exec website-monitor mkdir -p /app/data/snapshots
docker exec website-monitor chmod -R 777 /app/data
```

### Cause 5: Missing Environment Variables

**Check:**
```bash
docker exec website-monitor env | grep -E "FLASK|PORT|SMTP"
```

**Fix:** Ensure .env file has all variables

---

## Quick Diagnostic Commands

```bash
# 1. Stop the crashing container
docker stop website-monitor

# 2. Remove it
docker rm website-monitor

# 3. Check logs from stopped container
docker logs website-monitor

# 4. Check if image built correctly
docker images | grep website-monitor

# 5. Try running manually to see error
docker run -it --rm \
  -p 5001:5001 \
  -e PORT=5001 \
  -e FLASK_ENV=production \
  website-monitering-adrian-vb20fb-website-monitor \
  python main.py
```

---

## Most Likely Issue: main.py Location

### Check File Structure:
```bash
# List files in container
docker run --rm website-monitering-adrian-vb20fb-website-monitor ls -la /app/

# Check if main.py exists
docker run --rm website-monitering-adrian-vb20fb-website-monitor ls -la /app/main.py

# Check if src/app.py exists
docker run --rm website-monitering-adrian-vb20fb-website-monitor ls -la /app/src/app.py
```

### Fix Dockerfile:
```dockerfile
# If main.py is in root
CMD ["python", "main.py"]

# If app.py is in src
CMD ["python", "src/app.py"]

# Or use absolute path
CMD ["python", "/app/main.py"]
```

---

## Emergency Fix - Run Container Manually

```bash
# Stop current container
docker stop website-monitor
docker rm website-monitor

# Run with shell to debug
docker run -it --name website-monitor \
  -p 5001:5001 \
  -e PORT=5001 \
  -e FLASK_ENV=production \
  -e PYTHONPATH=/app \
  website-monitering-adrian-vb20fb-website-monitor \
  /bin/bash

# Inside container, try:
ls -la
python main.py
# Or
python src/app.py
```

---

## Fix Based on Error Type

### Error: "No such file or directory: main.py"
```dockerfile
# Update Dockerfile CMD to:
CMD ["python", "src/app.py"]
```

### Error: "ModuleNotFoundError: No module named 'flask'"
```dockerfile
# Rebuild with:
docker build --no-cache -t website-monitor .
```

### Error: "Permission denied"
```dockerfile
# Add to Dockerfile:
RUN chmod +x /app/main.py
RUN mkdir -p /app/data && chmod -R 777 /app/data
```

### Error: "Address already in use"
```bash
# Change port:
docker run -p 5002:5001 ...
```

---

## Immediate Action Required

### Run This Now:
```bash
# Get the actual error
docker logs website-monitor --tail 50

# Copy the error message and we'll fix it
```

---

## Temporary Workaround

### Use src/app.py Instead:
```bash
# Stop container
docker stop website-monitor

# Update Dokploy compose to use src/app.py
# In Dokploy UI, add environment variable:
CMD=python src/app.py
```

---

## Rebuild Steps

### If Need to Rebuild:

1. **Update Dockerfile:**
```dockerfile
# Change last line to:
CMD ["python", "src/app.py"]
```

2. **Commit and Push:**
```bash
git add Dockerfile
git commit -m "Fix: Use src/app.py instead of main.py"
git push
```

3. **Redeploy in Dokploy:**
- Click "Deploy" button
- Wait for build
- Check logs

---

## Health Check Fix

### If Health Check Failing:

```yaml
# In dokploy.yml, comment out health check temporarily:
# healthcheck:
#   test: ["CMD", "curl", "-f", "http://localhost:5001/health"]
```

---

## Next Steps

1. **Get logs:** `docker logs website-monitor --tail 50`
2. **Identify error:** Look for Python traceback
3. **Apply fix:** Based on error type
4. **Rebuild:** If needed
5. **Test:** `curl http://localhost:5001/health`

---

**Status:** 🚨 CONTAINER CRASHING  
**Action:** GET LOGS IMMEDIATELY  
**Command:** `docker logs website-monitor --tail 50`
