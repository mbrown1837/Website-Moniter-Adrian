import unittest
import os
import sys
import json
import tempfile
import sqlite3
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

# Import app (this might trigger some imports, so we need to be careful about side effects)
from src.app import app
import src.app as app_module
from src.website_manager_sqlite import WebsiteManager
from src.history_manager_sqlite import HistoryManager

class TestEndToEnd(unittest.TestCase):
    def setUp(self):
        # Create a temporary file for the test database
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        os.close(self.db_fd)
        
        # Configuration for testing
        self.test_config = {
            'database_path': self.db_path,
            'log_level': 'DEBUG',
            'default_monitoring_interval_minutes': 60,
            'snapshot_directory': 'data/snapshots',
            'notification_email_from': 'test@example.com',
            'notification_email_to': 'test@example.com',
            'smtp_server': 'smtp.example.com',
            'smtp_port': 587
        }
        
        # Patch get_config to return our test config
        self.config_patcher = patch('src.app.get_app_config', return_value=self.test_config)
        self.mock_config = self.config_patcher.start()
        
        self.original_website_manager = app_module.website_manager
        self.original_history_manager = app_module.history_manager
        
        # Create new managers with test DB
        # Patch get_config in the modules where it is used
        with patch('src.website_manager_sqlite.get_config', return_value=self.test_config), \
             patch('src.history_manager_sqlite.get_config', return_value=self.test_config):
             app_module.website_manager = WebsiteManager()
             app_module.history_manager = HistoryManager()
             
        # Also need to ensure the app uses these new managers in its routes
        # Since the routes use the global variables, modifying the module globals should work
        
        self.client = app.test_client()
        self.client.testing = True

    def tearDown(self):
        self.config_patcher.stop()
        
        # Restore original managers
        app_module.website_manager = self.original_website_manager
        app_module.history_manager = self.original_history_manager
        
        # Close DB connections if any
        try:
            os.remove(self.db_path)
        except PermissionError:
            pass # Windows might hold a lock sometimes

    def test_index_route(self):
        """Test the home page loads successfully."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Website Monitor', response.data)

    def test_settings_route(self):
        """Test updating settings."""
        response = self.client.get('/settings')
        self.assertEqual(response.status_code, 200)
        
        # Test POST
        data = {
            'log_level': 'INFO',
            'default_monitoring_interval_minutes': 30,
            'visual_change_alert_threshold_percent': 5.0,
            'smtp_server': 'smtp.test.com',
            'smtp_port': 25,
            'notification_email_from': 'admin@test.com',
            'notification_email_to': 'user@test.com'
        }
        response = self.client.post('/settings', data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Settings updated successfully', response.data)

    def test_website_lifecycle(self):
        """Test adding, editing, checking, and removing a website."""
        
        # 1. Add Website
        website_data = {
            'name': 'Test Google',
            'url': 'google.com',
            'check_interval_minutes': 60,
            'notification_emails': 'test@example.com'
        }
        response = self.client.post('/website/add', data=website_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Google', response.data)
        
        # Get the site ID
        websites = app_module.website_manager.list_websites()
        self.assertEqual(len(websites), 1)
        site_id = list(websites.keys())[0]
        
        # 2. View Website History/Details
        response = self.client.get(f'/website/history/{site_id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Google', response.data)
        
        # 3. Edit Website
        edit_data = {
            'name': 'Test Google Updated',
            'url': 'https://www.google.com',
            'check_interval_minutes': 120,
            'notification_emails': 'updated@example.com'
        }
        response = self.client.post(f'/website/edit/{site_id}', data=edit_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Google Updated', response.data)
        
        # Verify update in DB
        website = app_module.website_manager.get_website(site_id)
        self.assertEqual(website['name'], 'Test Google Updated')
        self.assertEqual(website['check_interval_minutes'], 120)
        
        # 4. Manual Check (Mocking the queue processor to avoid actual background tasks)
        with patch('src.queue_processor.QueueProcessor.add_manual_check') as mock_add_check:
            mock_add_check.return_value = 'test_queue_id'
            with patch('src.queue_processor.QueueProcessor.get_queue_status') as mock_get_status:
                mock_get_status.return_value = [{'status': 'queued'}]
                
                response = self.client.post(f'/website/{site_id}/manual_check', 
                                          data={'check_type': 'full'},
                                          follow_redirects=True)
                self.assertEqual(response.status_code, 200)
                # The response is JSON
                json_data = response.get_json()
                self.assertEqual(json_data['status'], 'success')
                self.assertEqual(json_data['queue_id'], 'test_queue_id')

        # 5. Remove Website
        response = self.client.post(f'/website/remove/{site_id}', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'removed successfully', response.data)
        
        # Verify removal
        websites = app_module.website_manager.list_websites()
        self.assertEqual(len(websites), 0)

    def test_ssl_check_all(self):
        """Test the SSL check all endpoint."""
        # Add a website first
        app_module.website_manager.add_website({
            "url": "https://example.com",
            "name": "Example",
            "check_interval_minutes": 60,
            "is_active": True
        })
        
        with patch('src.queue_processor.QueueProcessor.add_manual_check') as mock_add_check:
            mock_add_check.return_value = 'ssl_queue_id'
            
            response = self.client.post('/ssl/check-all')
            self.assertEqual(response.status_code, 200)
            json_data = response.get_json()
            self.assertEqual(json_data['status'], 'success')
            self.assertEqual(json_data['count'], 1)

    def test_crawler_routes(self):
        """Test crawler related routes."""
        # Add a website
        app_module.website_manager.add_website({
            "url": "https://example.com",
            "name": "Crawler Test Site",
            "check_interval_minutes": 60,
            "is_active": True
        })
        websites = app_module.website_manager.list_websites()
        site_id = list(websites.keys())[0]

        # Test crawler results page
        response = self.client.get(f'/website/{site_id}/crawler')
        self.assertEqual(response.status_code, 200)
        # Should redirect or show page depending on if results exist (initially empty)
        
        # Test broken links page
        response = self.client.get(f'/website/{site_id}/broken-links', follow_redirects=True)
        self.assertEqual(response.status_code, 200)

        # Test missing meta tags page
        response = self.client.get(f'/website/{site_id}/missing-meta-tags', follow_redirects=True)
        self.assertEqual(response.status_code, 200)

    def test_api_endpoints(self):
        """Test various API endpoints."""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertEqual(json_data['status'], 'healthy')

        response = self.client.get('/api/scheduler/status')
        self.assertEqual(response.status_code, 200)

    def test_admin_scheduler_clear(self):
        """Test admin scheduler clear route."""
        # Mock the scheduler functions to avoid actual scheduling
        with patch('src.enhanced_scheduler.reset_enhanced_scheduler') as mock_reset, \
             patch('src.enhanced_scheduler.start_enhanced_scheduler', return_value=True) as mock_start:
            
            response = self.client.post('/admin/clear_scheduler_tasks', follow_redirects=True)
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Scheduler restarted successfully', response.data)
            
            mock_reset.assert_called_once()
            mock_start.assert_called_once()

if __name__ == '__main__':
    unittest.main()
