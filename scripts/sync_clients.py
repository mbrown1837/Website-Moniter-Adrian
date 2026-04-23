#!/usr/bin/env python3
"""
🔄 CLIENT SYNC TOOL
Synchronizes websites from clients.json to the SQLite database.
"""

import os
import sys
import json
import sqlite3
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from src.website_manager_sqlite import WebsiteManager
    from src.config_loader import get_config
    from src.path_utils import get_database_path
except ImportError as e:
    print(f"❌ Error: {e}")
    sys.exit(1)

def sync_clients():
    clients_file = Path('clients.json')
    if not clients_file.exists():
        print("❌ clients.json not found!")
        return

    try:
        with open(clients_file, 'r') as f:
            clients = json.load(f)
    except Exception as e:
        print(f"❌ Error reading clients.json: {e}")
        return

    print(f"🔄 Syncing {len(clients)} clients...")
    
    manager = WebsiteManager()
    existing_sites = manager.list_websites()
    existing_urls = {site['url'].rstrip('/'): id for id, site in existing_sites.items()}
    
    added = 0
    updated = 0

    for client in clients:
        url = client.get('url', '').rstrip('/')
        if not url:
            continue
            
        if url in existing_urls:
            # Site exists, we could update it here if needed
            print(f"ℹ️  Skipping {url} (already exists)")
            continue
        
        # New site, add it
        website_data = {
            "name": client.get('name', url),
            "url": url,
            "check_interval_minutes": client.get('check_interval_minutes', 1440),
            "is_active": True,
            "notification_emails": client.get('notification_emails', []),
            "capture_subpages": True,
            "max_crawl_depth": 2,
            "render_delay": 6,
            "enable_blur_detection": True,
            "auto_full_check_enabled": True
        }
        
        try:
            manager.add_website(website_data)
            print(f"✅ Added: {url}")
            added += 1
        except Exception as e:
            print(f"❌ Failed to add {url}: {e}")

    print(f"\n✨ Sync Complete: {added} added, {updated} updated.")

if __name__ == "__main__":
    sync_clients()
