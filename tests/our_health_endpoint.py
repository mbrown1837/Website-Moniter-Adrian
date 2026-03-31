import unittest
from src.app import app

class TestHealthEndpoints(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_basic_health(self):
        resp = self.client.get('/health')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('status', data)

    def test_detailed_health(self):
        resp = self.client.get('/health/detailed')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('components', data)
        self.assertIn('database', data['components'])
        self.assertIn('scheduler', data['components'])
        self.assertIn('filesystem', data['components'])

    def test_ready(self):
        resp = self.client.get('/health/ready')
        self.assertIn(resp.status_code, (200, 503))
        data = resp.get_json()
        self.assertIn('ready', data)

if __name__ == '__main__':
    unittest.main()