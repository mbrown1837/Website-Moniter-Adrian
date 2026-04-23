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
    existing_urls = {site['url'].rstrip('/').lower(): id for id, site in existing_sites.items()}
    
    # 1. Identify sites to delete (sites in DB but NOT in clients.json)
    client_urls = {client.get('url', '').rstrip('/').lower() for client in clients if client.get('url')}
    
    to_delete = []
    for url, site_id in existing_urls.items():
        if url not in client_urls:
            to_delete.append((url, site_id))
            
    if to_delete:
        print(f"🗑️  Removing {len(to_delete)} outdated sites from database...")
        for url, site_id in to_delete:
            try:
                manager.remove_website(site_id)
                print(f"   - Removed: {url}")
            except Exception as e:
                print(f"   - Failed to remove {url}: {e}")

    # 2. Refresh existing sites list after deletion
    existing_sites = manager.list_websites()
    existing_urls = {site['url'].rstrip('/').lower(): id for id, site in existing_sites.items()}

    added = 0
    updated = 0

    # 3. Add or Update sites from clients.json
    for client in clients:
        url_raw = client.get('url', '').strip()
        url = url_raw.rstrip('/').lower()
        if not url:
            continue
            
        if url in existing_urls:
            # Site exists, update its configuration to match clients.json
            site_id = existing_urls[url]
            # Get existing site data to preserve internal fields
            existing_data = existing_sites[site_id]
            
            update_data = {
                "name": client.get('name', existing_data.get('name')),
                "notification_emails": client.get('notification_emails', existing_data.get('notification_emails', [])),
                "check_interval_minutes": client.get('check_interval_minutes', existing_data.get('check_interval_minutes', 1440)),
                "is_active": True
            }
            try:
                manager.update_website(site_id, update_data)
                print(f"🔄 Updated: {url}")
                updated += 1
                
                # If site has no baselines, trigger initial checks
                if not existing_data.get('all_baselines'):
                    try:
                        from src.queue_processor import get_queue_processor
                        processor = get_queue_processor()
                        processor.add_manual_check(site_id, 'baseline')
                        processor.add_manual_check(site_id, 'full')
                        print(f"   🚀 Queued initial checks (missing baselines)")
                    except Exception as qe:
                        print(f"   ⚠️ Could not queue checks: {qe}")
            except Exception as e:
                print(f"❌ Failed to update {url}: {e}")
            continue
        
        # New site, add it
        website_data = {
            "name": client.get('name', url_raw),
            "url": url_raw,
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
            new_site = manager.add_website(website_data)
            site_id = new_site['id']
            print(f"✅ Added: {url}")
            added += 1
            
            # Trigger initial checks for the new site
            try:
                from src.queue_processor import get_queue_processor
                processor = get_queue_processor()
                processor.add_manual_check(site_id, 'baseline')
                processor.add_manual_check(site_id, 'full')
                print(f"   🚀 Queued initial baseline and full check")
            except Exception as qe:
                print(f"   ⚠️ Could not queue initial checks: {qe}")
                
        except Exception as e:
            print(f"❌ Failed to add {url}: {e}")

    print(f"\n✨ Sync Complete: {added} added, {updated} updated, {len(to_delete)} removed.")

if __name__ == "__main__":
    sync_clients()
