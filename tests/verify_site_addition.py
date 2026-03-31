import requests
import sqlite3
import time
import os
import sys

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.config_loader import get_config

def test_add_and_verify_site():
    print(">>> Starting End-to-End Test: Add Site & Verify Processing")
    
    base_url = "http://127.0.0.1:5001"
    db_path = "data/website_monitor.db"
    
    # 1. Add a Test Website
    site_name = f"E2E Test Site {int(time.time())}"
    site_url = "https://example.com"
    payload = {
        "name": site_name,
        "url": site_url,
        "check_interval_minutes": 60,
        "notification_emails": "test@example.com"
    }
    
    print(f"[1] Sending POST request to add site: '{site_name}'...")
    try:
        response = requests.post(f"{base_url}/website/add", data=payload)
        if response.status_code == 200 or response.status_code == 302:
            print("    [OK] Request successful (Status: OK/Redirect)")
        else:
            print(f"    [FAIL] Request failed with status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"    [FAIL] Connection failed: {e}")
        print("           Make sure the app is running on port 5001!")
        return False

    # 2. Verify in Database
    print("[2] Verifying site exists in database...")
    site_id = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM websites WHERE name = ?", (site_name,))
        row = cursor.fetchone()
        if row:
            site_id = row[0]
            print(f"    [OK] Site found in DB! ID: {site_id}")
        else:
            print("    [FAIL] Site NOT found in DB.")
            conn.close()
            return False
    except Exception as e:
        print(f"    [FAIL] Database error: {e}")
        return False

    # 3. Wait for Processing (Crawler/Queue)
    print("[3] Waiting for background worker to process the site (timeout: 60s)...")
    start_time = time.time()
    processed = False
    
    while time.time() - start_time < 60:
        try:
            cursor.execute("SELECT COUNT(*) FROM crawl_results WHERE website_id = ?", (site_id,))
            count = cursor.fetchone()[0]
            
            # Also check history table just in case
            cursor.execute("SELECT COUNT(*) FROM check_history WHERE website_id = ?", (site_id,))
            history_count = cursor.fetchone()[0]
            
            if count > 0 or history_count > 0:
                print(f"    [OK] Processing detected! Found {count} crawl results and {history_count} history records.")
                processed = True
                break
        except Exception as e:
            print(f"    [WARN] DB Read Error: {e}")
        
        time.sleep(2)
        print(".", end="", flush=True)
    
    print("") # Newline
    conn.close()
    
    if processed:
        print(">>> E2E TEST PASSED: Site added and processed successfully.")
        return True
    else:
        print(">>> E2E TEST FAILED: Site added but NOT processed within timeout.")
        return False

if __name__ == "__main__":
    if test_add_and_verify_site():
        sys.exit(0)
    else:
        sys.exit(1)
