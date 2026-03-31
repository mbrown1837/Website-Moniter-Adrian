#!/usr/bin/env python3
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.website_manager_sqlite import WebsiteManagerSQLite
from src.history_manager_sqlite import HistoryManager

def main():
    wm = WebsiteManagerSQLite()
    sites = wm.list_websites()
    print("📊 Last Checked Verification")
    print("=" * 60)
    hm = HistoryManager()
    for site_id, site in sites.items():
        latest = hm.get_latest_check_for_site(site_id)
        last_check = site.get('last_checked_utc')
        print(f"- {site.get('name')} ({site.get('url')})")
        print(f"  last_checked_utc (from website data): {last_check}")
        print(f"  latest history timestamp: {(latest or {}).get('timestamp_utc') or (latest or {}).get('timestamp')}\n")

if __name__ == '__main__':
    main()
