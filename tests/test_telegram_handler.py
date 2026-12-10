"""Tests for the first Telegram message handler."""

import unittest

from app.telegram.handler import build_test_reply


class TelegramHandlerTests(unittest.TestCase):
    def test_test_reply_confirms_message_receipt(self):
        reply = build_test_reply()
        self.assertIn("MESSAGE MIL GAYA", reply)
        self.assertIn("TELEGRAM CONNECTION SAHI HAI", reply)
        self.assertIn("AI BRAIN ABHI CONNECT NAHI HUA", reply)


if __name__ == "__main__":
    unittest.main()
