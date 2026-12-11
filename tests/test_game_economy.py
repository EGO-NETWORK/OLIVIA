"""Unit tests for economy input validation and safe transfer delegation."""

import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock

from app.games.domain.economy import Balance, TransferReceipt
from app.games.repositories.economy_repository import EconomyRepository
from app.games.services.economy_service import EconomyService


class EconomyServiceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.repository = AsyncMock(spec=EconomyRepository)
        self.service = EconomyService(self.repository)
        self.now = datetime.now(timezone.utc)

    async def test_balance_lookup_uses_global_user_id(self):
        expected = Balance(10, 0, self.now)
        self.repository.get_balance.return_value = expected
        self.assertEqual(await self.service.get_balance(10), expected)
        self.repository.get_balance.assert_awaited_once_with(10)

    async def test_transfer_delegates_validated_values_without_fee(self):
        expected = TransferReceipt("req-1", 10, 20, 75, self.now)
        self.repository.transfer.return_value = expected
        result = await self.service.transfer(
            transaction_id=" req-1 ", from_user_id=10, to_user_id=20, amount=75
        )
        self.repository.transfer.assert_awaited_once_with(
            transaction_id="req-1", from_user_id=10, to_user_id=20, amount=75
        )
        self.assertEqual(result.amount, 75)

    async def test_rejects_invalid_transfer_inputs(self):
        invalid = [
            {"transaction_id": "x", "from_user_id": 0, "to_user_id": 2, "amount": 1},
            {"transaction_id": "x", "from_user_id": 1, "to_user_id": 1, "amount": 1},
            {"transaction_id": "x", "from_user_id": 1, "to_user_id": 2, "amount": 0},
            {"transaction_id": "x", "from_user_id": 1, "to_user_id": 2, "amount": True},
            {"transaction_id": "", "from_user_id": 1, "to_user_id": 2, "amount": 1},
            {"transaction_id": "x" * 129, "from_user_id": 1, "to_user_id": 2, "amount": 1},
        ]
        for values in invalid:
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    await self.service.transfer(**values)
        self.repository.transfer.assert_not_awaited()

    async def test_rejects_invalid_balance_user(self):
        for user_id in (0, -1, True, "10", None):
            with self.subTest(user_id=user_id):
                with self.assertRaises(ValueError):
                    await self.service.get_balance(user_id)


if __name__ == "__main__":
    unittest.main()
