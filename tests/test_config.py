import os
import unittest
from unittest.mock import patch

from pcagent.config import Config


class ConfigTests(unittest.TestCase):
    def test_default_config_is_loopback(self):
        with patch.dict(os.environ, {}, clear=True):
            config = Config.from_environment()
        self.assertEqual(config.base_url, "http://127.0.0.1:1234/v1")

    def test_remote_host_is_rejected(self):
        with patch.dict(os.environ, {"PCAGENT_BASE_URL": "https://example.com/v1"}, clear=True):
            with self.assertRaisesRegex(ValueError, "Offline mode"):
                Config.from_environment()

    def test_localhost_is_allowed(self):
        with patch.dict(os.environ, {"PCAGENT_BASE_URL": "http://localhost:1234/v1"}, clear=True):
            config = Config.from_environment()
        self.assertEqual(config.base_url, "http://localhost:1234/v1")


if __name__ == "__main__":
    unittest.main()
