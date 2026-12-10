"""Authorization checks for OLIVIA's owner panel."""

import unittest
from types import SimpleNamespace

from app.telegram.owner_panel import is_owner


class OwnerPanelAuthorizationTests(unittest.TestCase):
    def test_configured_owner_is_authorized(self):
        context = SimpleNamespace(application=SimpleNamespace(
            bot_data={"owner_ids": (123456789,)}
        ))
        self.assertTrue(is_owner(123456789, context))

    def test_non_owner_is_rejected(self):
        context = SimpleNamespace(application=SimpleNamespace(
            bot_data={"owner_ids": (123456789,)}
        ))
        self.assertFalse(is_owner(987654321, context))

    def test_missing_user_is_rejected(self):
        context = SimpleNamespace(application=SimpleNamespace(
            bot_data={"owner_ids": (123456789,)}
        ))
        self.assertFalse(is_owner(None, context))

    def test_empty_owner_list_denies_everyone(self):
        context = SimpleNamespace(application=SimpleNamespace(
            bot_data={"owner_ids": ()}
        ))
        self.assertFalse(is_owner(123456789, context))


if __name__ == "__main__":
    unittest.main()
