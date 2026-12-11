"""Unit tests for global player account validation and identity."""

import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock

from app.games.domain.player import PlayerProfile
from app.games.repositories.player_repository import PlayerRepository
from app.games.services.player_service import PlayerService


class PlayerServiceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.repository = AsyncMock(spec=PlayerRepository)
        self.service = PlayerService(self.repository)
        now = datetime.now(timezone.utc)
        self.profile = PlayerProfile(123, "raj", "Raj", now, now)

    async def test_register_normalizes_username_and_name(self):
        self.repository.register_or_refresh.return_value = self.profile
        result = await self.service.register(123, "@raj", " Raj ")
        self.repository.register_or_refresh.assert_awaited_once_with(123, "raj", "Raj")
        self.assertEqual(result.user_id, 123)

    async def test_register_uses_stable_fallback_name(self):
        self.repository.register_or_refresh.return_value = self.profile
        await self.service.register(123, None, " ")
        self.repository.register_or_refresh.assert_awaited_once_with(123, None, "123")

    async def test_invalid_user_ids_are_rejected(self):
        for value in (0, -1, True, "123", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    await self.service.register(value, None, "Raj")

    async def test_profile_lookup_uses_global_user_id(self):
        self.repository.get.return_value = self.profile
        self.assertEqual(await self.service.get_profile(123), self.profile)
        self.repository.get.assert_awaited_once_with(123)


if __name__ == "__main__":
    unittest.main()
