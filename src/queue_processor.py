"""
Queue Processor for Manual Checks

This module handles the processing of manual check requests in a queue system
with priority handling and real-time status updates.
"""

import time
import threading
import json
from datetime import datetime, timezone
import requests
import socket
import ssl
from urllib.parse import urlparse
from typing import Dict, Any, Optional
from src.website_manager_sqlite import WebsiteManagerSQLite
from src.history_manager_sqlite import HistoryManager
from src.crawler_module import CrawlerModule
from src.logger_setup import setup_logging
from src.config_loader import get_config
from src.scheduler import determine_significance

class QueueProcessor:
    def __init__(self, config_path=None):
        self.config = get_config(config_path=config_path) if config_path else get_config()
        self.logger = setup_logging(config_path=config_path) if config_path else setup_logging()
        
        # Initialize managers
        self.website_manager = WebsiteManagerSQLite(config_path=config_path)
        self.history_manager = HistoryManager(config_path=config_path)
        self.crawler_module = CrawlerModule(config_path=config_path)
        
        # Force load websites to ensure cache is populated
        self.website_manager._load_websites(force_reload=True)
        self.logger.info(f"Queue processor loaded {len(self.website_manager._websites_cache)} websites")
        if self.website_manager._websites_cache:
            website_ids = list(self.website_manager._websites_cache.keys())
            self.logger.info(f"Website IDs in cache: {website_ids}")
        else:
            self.logger.warning("No websites found in cache after loading!")
        
        # Queue processing control
        self._running = False
        self._processing_thread = None
        self._stop_event = threading.Event()
        
        # Thread Pool for concurrent checks
        # Default to 3 workers if not specified in config
        self._max_workers = self.config.get('max_concurrent_checks', 3)
        self._executor = None
        self._futures = {}  # Track active futures: {future: queue_id}
        
        # WebSocket connections for real-time updates
        self._websocket_connections = set()
        
        self.logger.info(f"Queue Processor initialized with max_workers={self._max_workers}")
    
    def start(self):
        """Start the queue processor in a background thread."""
        if self._running:
            self.logger.warning("Queue processor is already running")
            return
        
        self._running = True
        self._stop_event.clear()
        
        # Initialize ThreadPoolExecutor
        import concurrent.futures
        self._executor = concurrent.futures.ThreadPoolExecutor(
            max_workers=self._max_workers,
            thread_name_prefix="QueueWorker"
        )
        
        self._processing_thread = threading.Thread(target=self._process_queue_loop, daemon=True)
        self._processing_thread.start()
        self.logger.info(f"🚀 Queue processor started with {self._max_workers} worker threads")
    
    def stop(self):
        """Stop the queue processor."""
        if not self._running:
            return
        
        self._running = False
        self._stop_event.set()
        
        if self._processing_thread and self._processing_thread.is_alive():
            self._processing_thread.join(timeout=10)
        
        # Shutdown executor
        if self._executor:
            self.logger.info("⏳ Shutting down thread pool executor...")
            self._executor.shutdown(wait=False)
            self._executor = None
        
        self.logger.info("🛑 Queue processor stopped")
    
    def _process_queue_loop(self):
        """Main queue processing loop with concurrent processing support."""
        self.logger.info("🔄 Starting queue processing loop")
        
        while self._running and not self._stop_event.is_set():
            try:
                # Clean up completed futures
                done_futures = [f for f in self._futures if f.done()]
                for f in done_futures:
                    queue_id = self._futures.pop(f)
                    # Check for exceptions in the future
                    try:
                        f.result() # This will raise if the thread crashed
                    except Exception as e:
                        self.logger.error(f"Worker thread for queue item {queue_id} crashed: {e}", exc_info=True)
                
                # Check if we have capacity for more tasks
                if len(self._futures) >= self._max_workers:
                    time.sleep(1) # Wait for a slot to open
                    continue
                
                # Get next item from queue
                queue_item = self.website_manager.get_next_queue_item()
                
                if queue_item:
                    queue_id = queue_item['id']
                    website_name = queue_item['website_name']
                    check_type = queue_item['check_type']
                    
                    self.logger.info(f"⚡ Submitting queue item {queue_id} to thread pool ({len(self._futures) + 1}/{self._max_workers} active)")
                    
                    # Submit task to executor
                    future = self._executor.submit(self._process_queue_item, queue_item)
                    self._futures[future] = queue_id
                    
                    # Small delay to prevent hammering the DB if queue is full
                    time.sleep(0.2)
                else:
                    # No items in queue, wait a bit
                    time.sleep(2)
                    
            except Exception as e:
                self.logger.error(f"Error in queue processing loop: {e}", exc_info=True)
                time.sleep(5)  # Wait before retrying
        
        self.logger.info("🔄 Queue processing loop ended")
    
    def _run_ssl_check_logic(self, website):
        """Helper to run SSL check logic for a website."""
        website_name = website.get('name', 'Unknown')
        self.logger.info(f"🔒 Running SSL check for {website_name} ({website['url']})")
        ssl_ok = False
        expiry_date = None
        days_left = None
        error_message = None
        
        try:
            parsed = urlparse(website['url'])
            host = parsed.netloc or parsed.path
            
            # 1. Check reachability via HTTPS
            test_url = f"https://{host}"
            requests.head(test_url, timeout=10, verify=True, allow_redirects=True)
            ssl_ok = True
            
            # 2. Get Certificate Expiry
            context = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    # Parse expiry date (e.g., 'May 20 12:00:00 2026 GMT')
                    exp_str = cert.get('notAfter')
                    if exp_str:
                        expiry_dt = datetime.strptime(exp_str, '%b %d %H:%M:%S %Y %Z').replace(tzinfo=timezone.utc)
                        expiry_date = expiry_dt.isoformat()
                        delta = expiry_dt - datetime.now(timezone.utc)
                        days_left = delta.days
        except requests.exceptions.SSLError as e:
            error_message = f"SSL error: {str(e)}"
        except Exception as e:
            error_message = f"Unexpected error: {str(e)}"
        
        status_text = 'SSL OK' if ssl_ok else 'SSL Missing'
        if ssl_ok and days_left is not None:
            if days_left < 15:
                status_text = f"SSL Expiring soon ({days_left} days)"
            else:
                status_text = f"SSL OK ({days_left} days left)"

        return {
            'website_id': website['id'],
            'status': status_text,
            'ssl_ok': ssl_ok,
            'expiry_date': expiry_date,
            'days_left': days_left,
            'error': error_message,
        }

    def _process_queue_item(self, queue_item):
        """Process a single queue item."""
        queue_id = queue_item['id']
        website_id = queue_item['website_id']
        check_type = queue_item['check_type']
        website_name = queue_item['website_name']
        
        self.logger.info(f"🔄 Processing queue item {queue_id}: {check_type} check for {website_name}")
        
        try:
            # Update status to processing
            # NOTE: Status is now updated atomically in get_next_queue_item to prevent race conditions
            # self.website_manager.update_queue_status(queue_id, 'processing')
            self._broadcast_status_update(queue_id, 'processing', f"Processing {check_type} check for {website_name}")
            
            # Get website configuration - use direct database query for reliability
            self.logger.info(f"Loading website {website_id} for manual check... (UPDATED CODE)")
            
            # Query database directly to avoid cache issues
            import sqlite3
            import json
            try:
                with sqlite3.connect(self.website_manager.db_path, timeout=30.0) as conn:
                    # Enable WAL mode for this connection too
                    conn.execute("PRAGMA journal_mode=WAL;")
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM websites WHERE id = ?", (website_id,))
                    row = cursor.fetchone()
                    if row:
                        columns = [description[0] for description in cursor.description]
                        website = dict(zip(columns, row))
                        
                        # Parse JSON fields like the normal load method
                        if website.get('tags'):
                            try:
                                website['tags'] = json.loads(website['tags'])
                            except (json.JSONDecodeError, TypeError) as e:
                                logger.warning(f"Failed to parse tags for website {website.get('id')}: {e}")
                                website['tags'] = []
                        if website.get('notification_emails'):
                            try:
                                website['notification_emails'] = json.loads(website['notification_emails'])
                            except (json.JSONDecodeError, TypeError) as e:
                                logger.warning(f"Failed to parse notification_emails for website {website.get('id')}: {e}")
                                website['notification_emails'] = []
                        if website.get('all_baselines'):
                            try:
                                website['all_baselines'] = json.loads(website['all_baselines'])
                            except (json.JSONDecodeError, TypeError) as e:
                                logger.warning(f"Failed to parse all_baselines for website {website.get('id')}: {e}")
                                website['all_baselines'] = {}
                        if website.get('exclude_pages_keywords'):
                            try:
                                website['exclude_pages_keywords'] = json.loads(website['exclude_pages_keywords'])
                            except (json.JSONDecodeError, TypeError) as e:
                                logger.warning(f"Failed to parse exclude_pages_keywords for website {website.get('id')}: {e}")
                                website['exclude_pages_keywords'] = []
                        
                        # Convert boolean fields
                        website['is_active'] = bool(website['is_active'])
                        website['capture_subpages'] = bool(website['capture_subpages'])
                        website['has_subpage_baselines'] = bool(website['has_subpage_baselines'])
                        website['enable_blur_detection'] = bool(website['enable_blur_detection'])
                        website['blur_detection_scheduled'] = bool(website['blur_detection_scheduled'])
                        website['blur_detection_manual'] = bool(website['blur_detection_manual'])
                        website['auto_crawl_enabled'] = bool(website['auto_crawl_enabled'])
                        website['auto_visual_enabled'] = bool(website['auto_visual_enabled'])
                        website['auto_blur_enabled'] = bool(website['auto_blur_enabled'])
                        website['auto_performance_enabled'] = bool(website['auto_performance_enabled'])
                        website['auto_full_check_enabled'] = bool(website['auto_full_check_enabled'])
                        
                        self.logger.info(f"Successfully loaded website {website_id} from database: {website.get('name', 'Unknown')}")
                    else:
                        raise Exception(f"Website {website_id} not found in database")
            except Exception as e:
                self.logger.error(f"Failed to load website {website_id} from database: {e}")
                raise Exception(f"Website {website_id} not found")
            
            # Run SSL check logic if this is an SSL check OR a Full check
            ssl_result = None
            if check_type in ['ssl', 'full']:
                ssl_result = self._run_ssl_check_logic(website)
                ssl_ok = ssl_result.get('ssl_ok', False)
                
                # If this was specifically an SSL check, we're done after recording it
                if check_type == 'ssl':
                    try:
                        self.history_manager.add_check_record(
                            site_id=website_id,
                            status=ssl_result.get('status', 'SSL Check'),
                            timestamp_utc=datetime.now(timezone.utc).isoformat(),
                            url=website['url'],
                            website_id=website_id
                        )
                    except Exception as e:
                        self.logger.error(f"Error recording SSL check history for {website_name}: {e}")
                    
                    if not ssl_ok:
                        try:
                            from src.alerter import send_ssl_alert
                            send_ssl_alert(website, ssl_result)
                        except Exception as e:
                            self.logger.error(f"Error sending SSL alert: {e}")
                    
                    serializable_results = self._make_json_serializable(ssl_result)
                    self.website_manager.update_queue_status(queue_id, 'completed', result_data=serializable_results)
                    self._broadcast_status_update(queue_id, 'completed', f"Completed SSL check for {website_name}")
                    return

            check_config = self.website_manager.get_manual_check_config(website_id, check_type)
            has_baselines = bool(website.get('all_baselines'))
            create_baseline = (check_type == 'baseline') or (check_type == 'full' and not has_baselines)
            self.logger.info(f"Baseline creation decision for {website_name}: check_type={check_type}, has_baselines={has_baselines}, create_baseline={create_baseline}")
            results = self.crawler_module.crawl_website(
                website_id=website_id,
                url=website['url'],
                check_config=check_config,
                is_scheduled=False,
                create_baseline=create_baseline
            )
            
            # Add SSL results to the main results dictionary if we ran an SSL check
            if ssl_result:
                results['ssl_status'] = ssl_result.get('status')
                results['ssl_result'] = ssl_result
            
            # Check if the crawler returned an error result
            if results.get('status') == 'error' and results.get('error'):
                error_message = results.get('error', 'Unknown error occurred')
                self.logger.warning(f"⚠️ Crawler returned error for {website_name}: {error_message}")
                
                # Update status to failed with user-friendly error message
                self.website_manager.update_queue_status(
                    queue_id, 
                    'failed', 
                    error_message=error_message
                )
                
                self._broadcast_status_update(queue_id, 'failed', f"Failed {check_type} check for {website_name}: {error_message}")
                return
            
            # Run significance detection for manual checks (same logic as scheduled checks)
            if not create_baseline:  # Don't run significance detection for baseline creation
                self.logger.info(f"🔍 Running significance detection for {website_name} manual check...")
                significant_changes = determine_significance(results, website)
                
                if significant_changes:
                    results.update({
                        'significant_change_detected': True, 
                        'status': 'Change Detected',
                        'reasons': significant_changes
                    })
                    self.logger.info(f"✅ Significant changes detected for {website_name}: {significant_changes}")
                else:
                    results['status'] = 'No significant change'
                    self.logger.info(f"ℹ️ No significant changes detected for {website_name}")
            else:
                # For baseline creation, set appropriate status
                results['status'] = 'Baseline Created'
                self.logger.info(f"📸 Baseline created for {website_name}")
            
            # Send email notification for the check
            try:
                from src.alerter import send_report, flush_success_buffer

                # Mark as manual check for email template purposes
                results['is_manual'] = True

                # Ensure baseline data is properly included for email templates
                if 'all_baselines' in results and not results.get('visual_baselines'):
                    # Convert all_baselines to visual_baselines format for email template
                    all_baselines = results.get('all_baselines', {})
                    if isinstance(all_baselines, dict):
                        results['visual_baselines'] = [{'url': url, 'path': data['path']} for url, data in all_baselines.items()]

                # send_report() sends error emails immediately; success sites go
                # into the buffer. For manual (single-site) checks we flush
                # right after so the user gets instant feedback.
                self.logger.info(f"📧 Sending email notification for {website_name} {check_type} check")
                email_result = send_report(website, results)
                flush_success_buffer()   # flush buffered success for this site
                if email_result:
                    self.logger.info(f"✅ Email sent successfully for {website_name} {check_type} check")
                else:
                    self.logger.warning(f"⚠️ Failed to send email for {website_name} {check_type} check")
            except Exception as e:
                self.logger.error(f"❌ Error sending email for {website_name} {check_type} check: {e}")
            
            # Update status to completed
            # Convert results to JSON-serializable format
            serializable_results = self._make_json_serializable(results)
            try:
                self.history_manager.add_check_record(
                    site_id=website_id,
                    status=serializable_results.get('status', 'Completed'),
                    timestamp_utc=serializable_results.get('timestamp'),
                    timestamp=serializable_results.get('timestamp'),
                    url=website['url'],
                    website_id=website_id,
                    broken_links=serializable_results.get('broken_links', []),
                    missing_meta_tags=serializable_results.get('missing_meta_tags', []),
                    all_pages=serializable_results.get('all_pages', []),
                    visual_diff_score=serializable_results.get('visual_diff_score'),
                    visual_diff_image_path=serializable_results.get('visual_diff_image_path'),
                    performance_metrics=serializable_results.get('performance_check', {}),
                    blur_detection_results=serializable_results.get('blur_detection_summary', {}),
                    significant_change_detected=bool(serializable_results.get('significant_change_detected'))
                )
            except Exception as e:
                self.logger.error(f"Error recording manual check history for {website_name}: {e}")
            self.website_manager.update_queue_status(
                queue_id, 
                'completed', 
                result_data=serializable_results
            )
            # Invalidate cache so dashboard shows latest 'Last Checked'
            try:
                self.website_manager.invalidate_website_cache(website_id)
            except Exception:
                pass
            
            self.logger.info(f"✅ Completed queue item {queue_id}: {check_type} check for {website_name}")
            self._broadcast_status_update(queue_id, 'completed', f"Completed {check_type} check for {website_name}")
            
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"❌ Failed queue item {queue_id}: {error_msg}")
            
            # Convert technical error to user-friendly message
            user_friendly_error = self._convert_error_to_user_friendly(e, check_type)
            
            # Update status to failed
            self.website_manager.update_queue_status(
                queue_id, 
                'failed', 
                error_message=user_friendly_error
            )
            
            self._broadcast_status_update(queue_id, 'failed', f"Failed {check_type} check for {website_name}: {user_friendly_error}")
        
        finally:
            # No lock to release in concurrent mode
            pass
    
    def add_manual_check(self, website_id, check_type, user_id=None):
        """Add a manual check to the queue."""
        try:
            queue_id = self.website_manager.add_to_queue(website_id, check_type, user_id)
            
            # Get website info for status
            website = self.website_manager.get_website(website_id)
            website_name = website.get('name', 'Unknown') if website else 'Unknown'
            
            self.logger.info(f"➕ Added {check_type} check for {website_name} to queue (ID: {queue_id})")
            self._broadcast_status_update(queue_id, 'pending', f"Added {check_type} check for {website_name} to queue")
            
            return queue_id
            
        except Exception as e:
            self.logger.error(f"Error adding manual check to queue: {e}")
            raise
    
    def get_queue_status(self, queue_id=None, website_id=None):
        """Get queue status."""
        return self.website_manager.get_queue_status(queue_id, website_id)
    
    def _make_json_serializable(self, obj):
        """Convert objects to JSON-serializable format."""
        if isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, set):
            return list(obj)  # Convert sets to lists
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            # For other types, convert to string
            return str(obj)
    
    def _convert_error_to_user_friendly(self, error, check_type):
        """Convert technical errors to user-friendly messages."""
        error_str = str(error).lower()
        
        # Network-related errors
        if 'connection' in error_str or 'timeout' in error_str:
            return f"Unable to connect to the website. Please check if the website is accessible and try again."
        elif 'dns' in error_str or 'name resolution' in error_str:
            return f"Website domain could not be found. Please verify the website URL is correct."
        elif 'ssl' in error_str or 'certificate' in error_str:
            return f"SSL certificate issue detected. The website may have security certificate problems."
        elif 'permission' in error_str or 'forbidden' in error_str:
            return f"Access denied to the website. The website may be blocking automated requests."
        elif 'not found' in error_str or '404' in error_str:
            return f"Website page not found. The requested page may have been moved or deleted."
        elif 'server error' in error_str or '500' in error_str:
            return f"Website server error. The website may be experiencing technical difficulties."
        elif 'rate limit' in error_str or 'too many requests' in error_str:
            return f"Too many requests to the website. Please wait a moment before trying again."
        elif 'timeout' in error_str:
            return f"Request timed out. The website is taking too long to respond."
        
        # Check-specific errors
        if check_type == 'visual':
            return f"Visual check failed. Unable to capture website screenshots. This may be due to website restrictions or technical issues."
        elif check_type == 'crawl':
            return f"Crawl check failed. Unable to analyze website content. The website may be blocking automated crawlers."
        elif check_type == 'performance':
            return f"Performance check failed. Unable to analyze website performance. The performance analysis service may be unavailable."
        elif check_type == 'blur':
            return f"Blur detection failed. Unable to analyze images for blur. This may be due to image access restrictions."
        elif check_type == 'baseline':
            return f"Baseline creation failed. Unable to create baseline images. This may be due to website access restrictions."
        
        # Generic fallback
        return f"Check failed due to an unexpected error. Please try again or contact support if the issue persists."
    
    def _broadcast_status_update(self, queue_id, status, message):
        """Broadcast status update to all WebSocket connections."""
        try:
            update_data = {
                'type': 'status_update',
                'queue_id': queue_id,
                'status': status,
                'message': message,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
            # TODO: Implement WebSocket broadcasting
            # For now, just log the update
            self.logger.debug(f"📡 Status update: {json.dumps(update_data)}")
            
        except Exception as e:
            self.logger.error(f"Error broadcasting status update: {e}")
    
    def add_websocket_connection(self, websocket):
        """Add a WebSocket connection for real-time updates."""
        self._websocket_connections.add(websocket)
        self.logger.info(f"📡 Added WebSocket connection (total: {len(self._websocket_connections)})")
    
    def remove_websocket_connection(self, websocket):
        """Remove a WebSocket connection."""
        self._websocket_connections.discard(websocket)
        self.logger.info(f"📡 Removed WebSocket connection (total: {len(self._websocket_connections)})")
    
    def clear_all_pending_items(self):
        """Clear all pending and processing items from the queue."""
        try:
            cleared_count = self.website_manager.clear_pending_queue_items()
            self.logger.info(f"🧹 Cleared {cleared_count} pending/processing items from queue")
            return cleared_count
        except Exception as e:
            self.logger.error(f"Error clearing pending items: {e}")
            raise

# Global queue processor instance
_queue_processor = None

def get_queue_processor(config_path=None):
    """Get the global queue processor instance."""
    global _queue_processor
    if _queue_processor is None:
        _queue_processor = QueueProcessor(config_path)
    return _queue_processor

def start_queue_processor(config_path=None):
    """Start the global queue processor."""
    processor = get_queue_processor(config_path)
    processor.start()
    return processor

def stop_queue_processor():
    """Stop the global queue processor."""
    global _queue_processor
    if _queue_processor:
        _queue_processor.stop()
        _queue_processor = None
