"""Tests for OLIVIA configuration loading and validation."""

import os
import unittest
from unittest.mock import patch

from config.settings import ConfigurationError, Settings


class SettingsTests(unittest.TestCase):
    def test_defaults_load_without_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.load(dotenv_path="/path/that/does/not/exist")
        self.assertEqual(settings.mongodb_database, "olivia")
        self.assertEqual(settings.timezone, "Asia/Kolkata")
        self.assertEqual(settings.log_level, "INFO")
        self.assertEqual(settings.sudo_user_ids, ())

    def test_sudo_ids_are_parsed(self):
        with patch.dict(os.environ, {"SUDO_USER_IDS": "123, 456"}, clear=True):
            settings = Settings.load(dotenv_path="/path/that/does/not/exist")
        self.assertEqual(settings.sudo_user_ids, (123, 456))

    def test_invalid_sudo_ids_raise_clear_error(self):
        with patch.dict(os.environ, {"SUDO_USER_IDS": "123,abc"}, clear=True):
            with self.assertRaisesRegex(ConfigurationError, "SUDO_USER_IDS"):
                Settings.load(dotenv_path="/path/that/does/not/exist")

    def test_invalid_timezone_is_rejected(self):
        with patch.dict(os.environ, {"TIMEZONE": "Not/A_Real_Zone"}, clear=True):
            with self.assertRaisesRegex(ConfigurationError, "TIMEZONE"):
                Settings.load(dotenv_path="/path/that/does/not/exist")

    def test_missing_feature_key_is_reported_only_when_required(self):
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.load(dotenv_path="/path/that/does/not/exist")
        with self.assertRaisesRegex(ConfigurationError, "telegram_bot_token"):
            settings.require("telegram")

    def test_unknown_feature_is_rejected(self):
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.load(dotenv_path="/path/that/does/not/exist")
        with self.assertRaisesRegex(ConfigurationError, "Unknown"):
            settings.require("not-a-feature")


if __name__ == "__main__":
    unittest.main()
