import unittest
import schedule
from src.enhanced_scheduler import EnhancedScheduler, reset_enhanced_scheduler

TEST_CONFIG = 'tests/fixtures/test_config.yaml'

class TestSchedulerSSL(unittest.TestCase):
    def setUp(self):
        reset_enhanced_scheduler()
        schedule.clear()

    def tearDown(self):
        schedule.clear()

    def test_ssl_job_scheduled_when_enabled(self):
        scheduler = EnhancedScheduler(config_path=TEST_CONFIG)
        ok = scheduler._schedule_website_checks()
        self.assertTrue(ok)
        tags = [tag for job in schedule.jobs for tag in job.tags]
        self.assertIn('ssl_checks', tags)

    def test_ssl_job_not_scheduled_when_disabled(self):
        scheduler = EnhancedScheduler(config_path=TEST_CONFIG)
        # Apply in-memory override to disable
        scheduler.config['ssl_check_enabled'] = False
        ok = scheduler._schedule_website_checks()
        self.assertTrue(ok)
        tags = [tag for job in schedule.jobs for tag in job.tags]
        self.assertNotIn('ssl_checks', tags)

if __name__ == '__main__':
    unittest.main()