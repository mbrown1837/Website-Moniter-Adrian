#!/usr/bin/env python3
import re
from collections import Counter

def main():
    path = 'data/monitoring.log'
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()[-1000:]
    except Exception as e:
        print(f"❌ Unable to read log: {e}")
        return 1

    cats = Counter()
    for ln in lines:
        if '📡 Status update' in ln:
            cats['status_update'] += 1
        elif 'EMAIL DEBUG' in ln:
            cats['email_debug'] += 1
        elif 'Enhanced Scheduler' in ln:
            cats['scheduler'] += 1
        elif 'Queue processor' in ln:
            cats['queue'] += 1
        elif 'BlurDetector' in ln or 'blur detection' in ln.lower():
            cats['blur'] += 1
        elif 'Crawl completed' in ln:
            cats['crawl_completed'] += 1
        elif 'Performance check' in ln:
            cats['performance'] += 1

    print('📊 Log Category Counts (last 1000 lines)')
    for k, v in cats.items():
        print(f'- {k}: {v}')
    return 0

if __name__ == '__main__':
    exit(main())
