"""Tests for OLIVIA's player registration and dashboard."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.games import center


class FakeUser:
    id = 880001
    full_name = "Dashboard Test"


class GameCenterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "game.sqlite3"
        self.patch = patch.object(center, "DB", self.db)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.temp.cleanup()

    def test_new_player_starts_with_one_thousand(self):
        record = center.player(FakeUser())
        self.assertEqual(record[1], 1000)
        self.assertEqual(record[2:], (0, 0, 0))

    def test_existing_balance_is_not_reset(self):
        center.player(FakeUser())
        with center.connect() as conn:
            conn.execute("UPDATE players SET wallet=275 WHERE uid=?", (FakeUser.id,))
        record = center.player(FakeUser())
        self.assertEqual(record[1], 275)

    def test_dashboard_has_six_category_buttons(self):
        keyboard = center.home_keyboard()
        self.assertEqual(len(keyboard.inline_keyboard), 3)
        self.assertEqual(sum(len(row) for row in keyboard.inline_keyboard), 6)

    def test_dashboard_shows_starting_balance(self):
        text = center.dashboard(FakeUser())
        self.assertIn("$1,000", text)
        self.assertIn("/pfp", text)
        self.assertIn("/bal", text)


    def test_game_event_notifications_mention_both_players(self):
        actor = type("User", (), {"id": 11, "first_name": "Raj"})()
        target = type("User", (), {"id": 22, "first_name": "Aliza"})()
        message = center.event_notification("gift", actor, target, item="Teddy")
        self.assertIn('tg://user?id=11', message)
        self.assertIn('tg://user?id=22', message)
        self.assertIn("Teddy", message)

    def test_event_notification_escapes_user_supplied_item(self):
        actor = type("User", (), {"id": 11, "first_name": "Raj"})()
        target = type("User", (), {"id": 22, "first_name": "Aliza"})()
        message = center.event_notification("gift", actor, target, item="<script>")
        self.assertIn("&lt;script&gt;", message)
        self.assertNotIn("<script>", message)

    def test_protection_notifications_have_styled_player_mentions(self):
        actor = type("User", (), {"id": 11, "first_name": "Raj"})()
        target = type("User", (), {"id": 22, "first_name": "Aliza"})()
        active = center.event_notification("protection", actor, duration="1D")
        blocked = center.event_notification("protection_blocked", actor, target)
        self.assertIn('tg://user?id=11', active)
        self.assertIn('tg://user?id=11', blocked)
        self.assertIn('tg://user?id=22', blocked)


    def test_player_mention_works_without_username_and_escapes_name(self):
        user = type("User", (), {"id": 33, "first_name": "A&B <Raj>", "username": None})()
        mention = center.player_mention(user)
        self.assertEqual(mention, '<a href="tg://user?id=33">A&amp;B &lt;Raj&gt;</a>')

    def test_event_notification_supports_all_defined_events(self):
        actor = type("User", (), {"id": 11, "first_name": "Raj"})()
        target = type("User", (), {"id": 22, "first_name": "Aliza"})()
        cases = [
            ("rob", {"amount": 250}),
            ("rob_failed", {}),
            ("kill", {}),
            ("protection", {"duration": "1D"}),
            ("protection_blocked", {}),
            ("protection_expired", {}),
        ]
        for event, details in cases:
            with self.subTest(event=event):
                message = center.event_notification(event, actor, target, **details)
                self.assertIn('tg://user?id=11', message)
                if event in {"rob", "rob_failed", "kill", "protection_blocked"}:
                    self.assertIn('tg://user?id=22', message)

    def test_bank_open_costs_five_hundred_once(self):
        result = center.open_bank(FakeUser())
        self.assertIn("ᴏᴘᴇɴᴇᴅ", result)
        self.assertEqual(center.player(FakeUser())[1], 500)
        self.assertIn("ᴀʟʀᴇᴀᴅʏ", center.open_bank(FakeUser()).lower())

    def test_deposit_and_withdraw(self):
        center.open_bank(FakeUser())
        self.assertIn("sᴜᴄᴄᴇss", center.move_money(FakeUser(), 200, True).lower())
        self.assertEqual(center.player(FakeUser())[1:3], (300, 200))
        self.assertIn("sᴜᴄᴄᴇssғᴜʟ", center.move_money(FakeUser(), 50, False).lower())
        self.assertEqual(center.player(FakeUser())[1:3], (350, 150))

    def test_bank_requires_account_and_rejects_invalid_amount(self):
        self.assertIn("ᴏᴘᴇɴ", center.move_money(FakeUser(), 50, True).lower())
        center.open_bank(FakeUser())
        self.assertIn("ᴠᴀʟɪᴅ", center.move_money(FakeUser(), 0, True).lower())

    def test_deposit_rejects_insufficient_wallet(self):
        center.open_bank(FakeUser())
        result = center.move_money(FakeUser(), 501, True)
        self.assertIn("ɪɴsᴜғғɪᴄɪᴇɴᴛ", result.lower())
        self.assertEqual(center.player(FakeUser())[1:3], (500, 0))

    def test_withdraw_rejects_insufficient_bank(self):
        center.open_bank(FakeUser())
        result = center.move_money(FakeUser(), 1, False)
        self.assertIn("ɪɴsᴜғғɪᴄɪᴇɴᴛ", result.lower())
        self.assertEqual(center.player(FakeUser())[1:3], (500, 0))

    def test_bank_migration_preserves_existing_player_data(self):
        center.player(FakeUser())
        with center.connect() as conn:
            conn.execute(
                "UPDATE players SET wallet=725, bank=140, kills=3, robberies=2 WHERE uid=?",
                (FakeUser.id,),
            )
        with center.connect() as conn:
            center.ensure_bank_columns(conn)
            columns = {row[1] for row in conn.execute("PRAGMA table_info(players)")}
            self.assertIn("bank_open", columns)
            row = conn.execute(
                "SELECT wallet, bank, kills, robberies, bank_open FROM players WHERE uid=?",
                (FakeUser.id,),
            ).fetchone()
        self.assertEqual(row, (725, 140, 3, 2, 0))


if __name__ == "__main__":
    unittest.main()
