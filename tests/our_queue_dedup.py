import unittest
import os
from src.website_manager_sqlite import WebsiteManagerSQLite

TEST_CONFIG = 'tests/fixtures/test_config.yaml'

class TestQueueDedup(unittest.TestCase):
    def setUp(self):
        from src.path_utils import resolve_path
        from src.config_loader import get_config
        cfg = get_config(config_path=TEST_CONFIG)
        db_path = resolve_path(cfg.get('database_path'))
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except PermissionError:
                pass
        self.manager = WebsiteManagerSQLite(config_path=TEST_CONFIG)
        self.site = self.manager.add_website({'name':'Dedup Site','url':'https://example.com','check_interval_minutes':60,'is_active':True})

    def test_prevent_duplicate_pending(self):
        site_id = self.site['id']
        q1 = self.manager.add_to_queue(site_id, 'full')
        q2 = self.manager.add_to_queue(site_id, 'full')
        self.assertEqual(q1, q2)

if __name__ == '__main__':
    unittest.main()