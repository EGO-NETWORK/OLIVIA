"""Unit tests for global inventory validation and gift delegation."""

import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock

from app.games.domain.inventory import GiftReceipt, OwnedItem
from app.games.repositories.inventory_repository import InventoryRepository
from app.games.services.inventory_service import InventoryService


class InventoryServiceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.repository = AsyncMock(spec=InventoryRepository)
        self.service = InventoryService(self.repository)
        self.now = datetime.now(timezone.utc)

    async def test_inventory_is_loaded_by_global_user_id(self):
        expected = [OwnedItem("item-1", 7, "gift", self.now, {})]
        self.repository.list_owned.return_value = expected
        self.assertEqual(await self.service.list_inventory(7), expected)
        self.repository.list_owned.assert_awaited_once_with(7)

    async def test_gift_delegates_validated_global_transfer(self):
        expected = GiftReceipt("event-1", "item-1", 7, 8, self.now)
        self.repository.gift.return_value = expected
        result = await self.service.gift(
            event_id=" event-1 ", item_instance_id=" item-1 ",
            from_user_id=7, to_user_id=8,
        )
        self.repository.gift.assert_awaited_once_with(
            event_id="event-1", item_instance_id="item-1",
            from_user_id=7, to_user_id=8,
        )
        self.assertEqual(result.to_user_id, 8)

    async def test_invalid_gift_inputs_are_rejected(self):
        cases = [
            {"event_id": "e", "item_instance_id": "i", "from_user_id": 0, "to_user_id": 8},
            {"event_id": "e", "item_instance_id": "i", "from_user_id": 7, "to_user_id": 7},
            {"event_id": "", "item_instance_id": "i", "from_user_id": 7, "to_user_id": 8},
            {"event_id": "e", "item_instance_id": " ", "from_user_id": 7, "to_user_id": 8},
            {"event_id": "e", "item_instance_id": "i", "from_user_id": True, "to_user_id": 8},
        ]
        for values in cases:
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    await self.service.gift(**values)
        self.repository.gift.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
