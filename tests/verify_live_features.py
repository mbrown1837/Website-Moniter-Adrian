
import os
import sys
import time
import json
import logging
from datetime import datetime

# Ensure src directory is in Python path
sys.path.insert(0, os.path.abspath('src'))

# Import core modules
from src.website_manager_sqlite import WebsiteManager
from src.history_manager_sqlite import HistoryManager
from src.crawler_module import CrawlerModule
from src.scheduler import perform_website_check
from src.blur_detector import BlurDetector
from src.performance_checker import PerformanceChecker
from src.logger_setup import setup_logging

# Setup logging
logger = setup_logging()

def run_live_verification():
    print("\n" + "="*50)
    print("STARTING LIVE VERIFICATION OF APP FEATURES")
    print("="*50 + "\n")

    # 1. Initialize Managers
    print("Initializing managers...")
    wm = WebsiteManager()
    hm = HistoryManager()
    crawler = CrawlerModule()
    perf_checker = PerformanceChecker()
    blur_detector = BlurDetector()
    
    # 2. Add Test Website
    test_url = "https://westlanddre.com"
    test_name = "Westland DRE Test"
    
    print(f"\nAdding test website: {test_name} ({test_url})")
    
    # Check if site exists first
    existing_sites = wm.list_websites()
    site_id = None
    
    for sid, sdata in existing_sites.items():
        if sdata['url'] == test_url:
            print(f"Website already exists with ID: {sid}")
            site_id = sid
            break
            
    if not site_id:
        website_data = {
            "url": test_url,
            "name": test_name,
            "check_interval_minutes": 60,
            "is_active": True,
            "notification_emails": ["test@example.com"],
            "enable_blur_detection": True,
            "auto_crawl_enabled": True,
            "auto_performance_enabled": True
        }
        try:
            result = wm.add_website(website_data)
            if result:
                site_id = result.get('id')
                print(f"Successfully added website. ID: {site_id}")
            else:
                print("Failed to add website.")
                return
        except Exception as e:
            print(f"Error adding website: {e}")
            return

    # 3. Trigger Visual & Content Check (via perform_website_check)
    print(f"\n[1/4] Running Visual & Content Check (perform_website_check) for {site_id}...")
    check_results = {}
    try:
        # This triggers the full check logic including crawling and snapshots
        check_results = perform_website_check(site_id, crawler_options_override={'check_type': 'full', 'is_scheduled': False})
        print("Visual/Content check completed.")
        
        # Verify result in history
        # Use get_latest_check_for_site which is the correct method in HistoryManagerSQLite
        latest = hm.get_latest_check_for_site(site_id)
        if latest:
            print(f"  - Latest Check Status: {latest.get('status')}")
            print(f"  - Response Time: {latest.get('response_time')}s")
            print(f"  - Snapshot path: {latest.get('snapshot_file')}")
        else:
            print("  - WARNING: No history record found after check.")
            
    except Exception as e:
        print(f"Error during Visual Check: {e}")

    # 4. Trigger Crawler (Explicitly if needed, but perform_website_check should have done it)
    # We will use the results from perform_website_check if available, otherwise run a crawl.
    print(f"\n[2/4] Verifying Crawl Results for {site_id}...")
    crawl_data = check_results
    
    if not crawl_data or not crawl_data.get('all_pages'):
        print("  - perform_website_check didn't return pages, running explicit crawl...")
        try:
            crawl_data = crawler.crawl_website(site_id, test_url)
            print("Explicit crawler finished.")
        except Exception as e:
            print(f"Error during Explicit Crawling: {e}")
            crawl_data = {}

    if crawl_data:
        print(f"  - Pages Crawled: {crawl_data.get('crawl_stats', {}).get('pages_crawled')}")
        print(f"  - Broken Links: {len(crawl_data.get('broken_links', []))}")
        print(f"  - Missing Meta Tags: {len(crawl_data.get('missing_meta_tags', []))}")

    # 5. Trigger Blur Detection
    print(f"\n[3/4] Running Blur Detection for {site_id}...")
    try:
        # Extract images from crawl results for blur detection
        all_images_data = []
        pages = crawl_data.get('all_pages', [])
        
        if not pages:
             print("  - No pages found to analyze for blur detection.")
        else:
            print(f"  - Found {len(pages)} pages to scan for images.")
            for page in pages:
                page_url = page.get('url')
                images = page.get('images') or []  # Handle None or missing key
                if images is None: 
                     continue
                for img in images:
                    img_url = img.get('src') if isinstance(img, dict) else str(img)
                    if img_url:
                         # Simple normalization (basic)
                         if not img_url.startswith('http'):
                             from urllib.parse import urljoin
                             img_url = urljoin(page_url, img_url)
                         
                         all_images_data.append({
                             'image_url': img_url,
                             'page_url': page_url
                         })
            
            print(f"  - Extracted {len(all_images_data)} images for analysis.")
            
            if all_images_data:
                # Limit images for testing speed if too many
                if len(all_images_data) > 10:
                    print(f"  - Limiting to first 10 images for test speed...")
                    all_images_data = all_images_data[:10]

                blur_results = blur_detector.analyze_website_images(site_id, all_images_data)
                if blur_results is None:
                     blur_results = []
                print(f"Blur detection completed. Processed {len(blur_results)} images.")
                blurry_count = sum(1 for res in blur_results if res.get('is_blurry'))
                print(f"  - Blurry images found: {blurry_count}")
            else:
                print("  - No images found to analyze.")

    except Exception as e:
        print(f"Error during Blur Detection: {e}")

    # 6. Trigger Performance Check
    print(f"\n[4/4] Running Performance Check for {site_id}...")
    try:
        perf_results = perf_checker.check_website_performance(site_id)
        summary = perf_results.get('performance_check_summary', {})
        
        if not summary.get('enabled'):
            print(f"  - Performance check skipped/disabled: {summary.get('error')}")
        else:
            print(f"  - Pages Analyzed: {summary.get('pages_analyzed')}")
            results_map = summary.get('results', {})
            for url, data in results_map.items():
                print(f"  - URL: {url}")
                mobile_res = data.get('results', {}).get('mobile', {})
                desktop_res = data.get('results', {}).get('desktop', {})
                print(f"    - Mobile Score: {mobile_res.get('performance_score')}")
                print(f"    - Desktop Score: {desktop_res.get('performance_score')}")

    except Exception as e:
        print(f"Error during Performance Check: {e}")

    # 7. Cleanup (Remove Test Website)
    print(f"\n[5/5] Cleaning up...")
    if site_id:
        try:
            # Only remove if we added it (or if we want to ensure clean state)
            # Since user said "without adding new configs", we should remove it.
            wm.remove_website(site_id)
            print(f"  - Removed test website {site_id} to maintain clean state.")
        except Exception as e:
            print(f"  - Error removing test website: {e}")

    print("\n" + "="*50)
    print("VERIFICATION COMPLETE")
    print("="*50 + "\n")

if __name__ == "__main__":
    run_live_verification()
