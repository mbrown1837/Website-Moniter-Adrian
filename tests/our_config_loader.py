import unittest
import os
from unittest.mock import patch

from src.config_loader import get_config_path_for_environment, get_config


class TestConfigLoader(unittest.TestCase):
    def test_config_path_by_environment(self):
        with patch.dict(os.environ, {"ENVIRONMENT": "production"}, clear=False):
            p = get_config_path_for_environment()
            self.assertTrue(p.endswith('config.production.yaml'))

        with patch.dict(os.environ, {"ENVIRONMENT": "staging"}, clear=False):
            p = get_config_path_for_environment()
            self.assertTrue(p.endswith('config.staging.yaml'))

        with patch.dict(os.environ, {"FLASK_ENV": "testing"}, clear=False):
            p = get_config_path_for_environment()
            self.assertTrue(p.endswith('config.testing.yaml'))

        with patch.dict(os.environ, {}, clear=True):
            p = get_config_path_for_environment()
            self.assertTrue(p.endswith('config.yaml'))

    def test_environment_overrides_applied(self):
        with patch.dict(os.environ, {"WEBSITE_MONITOR_LOG_LEVEL": "DEBUG"}, clear=False):
            cfg = get_config(force_reload=True)
            self.assertEqual(cfg.get('log_level'), 'DEBUG')


if __name__ == '__main__':
    unittest.main()

