import unittest
from unittest.mock import patch, MagicMock
from src.app import app

class TestAddWebsiteQueues(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch('src.queue_processor.get_queue_processor')
    def test_add_website_queues_baseline_and_full(self, mock_get_proc):
        proc = MagicMock()
        proc.add_manual_check.side_effect = ['baseline-id', 'full-id']
        mock_get_proc.return_value = proc

        payload = {
            'name': 'Test Site',
            'url': 'example.com',
            'check_interval_minutes': '60',
            'notification_emails': 'alerts@example.com'
        }
        resp = self.client.post('/website/add', data=payload, follow_redirects=False)
        self.assertIn(resp.status_code, (302, 303))
        self.assertEqual(proc.add_manual_check.call_count, 2)
        calls = [c.args for c in proc.add_manual_check.call_args_list]
        check_types = [args[1] for args in calls]
        self.assertIn('baseline', check_types)
        self.assertIn('full', check_types)

if __name__ == '__main__':
    unittest.main()
