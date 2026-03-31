#!/usr/bin/env python3
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.website_manager_sqlite import WebsiteManagerSQLite
from src.queue_processor import get_queue_processor
from src.logger_setup import setup_logging

logger = setup_logging()

def main():
    wm = WebsiteManagerSQLite()
    qp = get_queue_processor()
    qp.start()

    # Find a site to stress; prefer existing Westland, else first site
    sites = wm.list_websites()
    if not sites:
        print("❌ No sites available for stress test")
        return 1
    site_id, site = next(iter(sites.items()))
    print(f"🚀 Stress testing queue on site: {site.get('name')} ({site.get('url')})")

    check_types = ['visual', 'crawl', 'blur', 'performance', 'baseline']
    total = 30
    queue_ids = []
    for i in range(total):
        ct = check_types[i % len(check_types)]
        try:
            qid = qp.add_manual_check(site_id, ct)
            queue_ids.append(qid)
        except Exception as e:
            print(f"❌ Failed to enqueue {ct}: {e}")
        time.sleep(0.05)

    print(f"📨 Enqueued {len(queue_ids)} checks. Waiting for processing...")
    time.sleep(5)
    statuses = wm.get_queue_status()
    counts = {'pending':0,'processing':0,'completed':0,'failed':0}
    for s in statuses:
        st = s.get('status'); counts[st] = counts.get(st,0)+1
    print(f"📊 Queue status counts: {counts}")
    qp.stop()
    return 0

if __name__ == '__main__':
    exit(main())
