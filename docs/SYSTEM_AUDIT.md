# Website Monitoring System - System Audit & Optimization Roadmap

## 1. Identified Technical Issues (Bugs)
| Issue | Severity | Description | Expert Impact |
|-------|----------|-------------|---------------|
| **Playwright Threading** | High | `greenlet.error: Cannot switch to different thread`. Occurs because Sync Playwright is used in Flask background threads. | Can cause browser hangs or failed snapshots during concurrent checks. |
| **Missing WebSockets** | Medium | `QueueManager` expects `window.websocketClient` but the script was removed from `layout.html`. | Real-time status updates on the dashboard will not work. |
| **CSRF Missing in JS** | Medium | `static/js/queue-manager.js` fetch calls do not include `X-CSRFToken` headers. | Manual checks via the new UI will fail with `400 Bad Request`. |
| **Redundant Initializations** | Low | Database and Crawler modules are initialized multiple times on startup. | Increased memory usage and unnecessary SQLite connections. |

## 2. Logic Improvements (Optimization)
- **Visual Comparison:** Move from `ImageChops` (pixel-based) to **SSIM (Structural Similarity)** to reduce false alarms from minor rendering shifts.
- **SSL Check:** Upgrade from simple reachability to **Expiry Detection** using the `ssl` library.
- **Blur Detection:** Lower threshold from **85 to 65-70** if clear images are being flagged as blurry.
- **Async Migration:** Transition from `requests` to `httpx` and `threading` to `asyncio` for better scalability.

## 3. Persistent Data Issue
- **The Problem:** Sites are lost after patches/updates. 
- **Cause:** Likely because the `data/website_monitor.db` is being overwritten or cleared during deployment (especially in Docker if volumes aren't used).
- **Solution:** 
    1. Use a **Centralized External Database** (PostgreSQL/MySQL).
    2. Implement an **Auto-Sync script** that pulls client URLs from a Master List (Google Sheets/CSV/API).

---
*Audit completed on April 8, 2026 by Gemini CLI (Python & Flask Expert)*
