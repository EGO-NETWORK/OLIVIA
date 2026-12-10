"""Tests for OLIVIA logging setup."""

import logging
import tempfile
import unittest
from pathlib import Path

from app.core.logging import configure_logging


class LoggingTests(unittest.TestCase):
    def setUp(self):
        self.logger = logging.getLogger("olivia")
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
            handler.close()

    def tearDown(self):
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
            handler.close()

    def test_creates_log_file_and_writes_message(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            logger = configure_logging("INFO", temporary_directory)
            logger.info("logging test message")

            log_file = Path(temporary_directory) / "olivia.log"
            self.assertTrue(log_file.is_file())
            self.assertIn("logging test message", log_file.read_text(encoding="utf-8"))

    def test_repeated_setup_does_not_duplicate_handlers(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            logger = configure_logging("INFO", temporary_directory)
            first_handler_count = len(logger.handlers)

            configure_logging("DEBUG", temporary_directory)

            self.assertEqual(len(logger.handlers), first_handler_count)
            self.assertEqual(logger.level, logging.DEBUG)

    def test_invalid_level_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(ValueError, "Invalid log level"):
                configure_logging("LOUD", temporary_directory)


if __name__ == "__main__":
    unittest.main()
