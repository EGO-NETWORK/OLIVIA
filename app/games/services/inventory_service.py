"""Validated global inventory lookup and gifting use-cases."""

from __future__ import annotations

from app.games.domain.inventory import GiftReceipt, OwnedItem
from app.games.repositories.inventory_repository import InventoryRepository


class InventoryService:
    """Keeps item ownership rules out of Telegram handlers."""

    def __init__(self, repository: InventoryRepository) -> None:
        self._repository = repository

    @staticmethod
    def _validate_user_id(user_id: int) -> None:
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("A valid positive Telegram user ID is required.")

    async def list_inventory(self, user_id: int) -> list[OwnedItem]:
        self._validate_user_id(user_id)
        return await self._repository.list_owned(user_id)

    async def gift(
        self, *, event_id: str, item_instance_id: str, from_user_id: int, to_user_id: int
    ) -> GiftReceipt:
        self._validate_user_id(from_user_id)
        self._validate_user_id(to_user_id)
        if from_user_id == to_user_id:
            raise ValueError("A player cannot gift an item to themselves.")
        for value, label in ((event_id, "Event ID"), (item_instance_id, "Item ID")):
            if not isinstance(value, str) or not value.strip() or len(value) > 128:
                raise ValueError(f"{label} must contain 1 to 128 characters.")
        return await self._repository.gift(
            event_id=event_id.strip(),
            item_instance_id=item_instance_id.strip(),
            from_user_id=from_user_id,
            to_user_id=to_user_id,
        )
