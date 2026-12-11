"""MongoDB persistence for global item ownership and gift history."""

from __future__ import annotations

from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from app.games.domain.inventory import GiftReceipt, OwnedItem


class InventoryRepositoryError(RuntimeError):
    """Base class for expected inventory persistence failures."""


class ItemNotOwnedError(InventoryRepositoryError):
    """The sender does not own the requested item."""


class RecipientNotFoundError(InventoryRepositoryError):
    """The recipient has no global player account."""


class DuplicateGiftError(InventoryRepositoryError):
    """The gift event ID has already been processed."""


class InventoryRepository:
    """Stores item ownership globally and changes it atomically when gifting."""

    def __init__(self, client, items_collection, players_collection, events_collection) -> None:
        self._client = client
        self._items = items_collection
        self._players = players_collection
        self._events = events_collection

    async def ensure_indexes(self) -> None:
        await self._items.create_index(
            "item_instance_id", unique=True, name="unique_item_instance"
        )
        await self._items.create_index(
            [("owner_user_id", 1), ("acquired_at", -1)], name="global_owner_inventory"
        )
        await self._events.create_index("event_id", unique=True, name="unique_inventory_event")
        await self._events.create_index(
            [("from_user_id", 1), ("created_at", -1)], name="gift_sender_history"
        )
        await self._events.create_index(
            [("to_user_id", 1), ("created_at", -1)], name="gift_recipient_history"
        )

    async def list_owned(self, user_id: int) -> list[OwnedItem]:
        cursor = self._items.find({"owner_user_id": user_id}).sort("acquired_at", -1)
        result = []
        async for document in cursor:
            result.append(OwnedItem(
                item_instance_id=document["item_instance_id"],
                owner_user_id=int(document["owner_user_id"]),
                item_type=document["item_type"],
                acquired_at=document["acquired_at"],
                metadata=document.get("metadata", {}),
            ))
        return result

    async def gift(
        self, *, event_id: str, item_instance_id: str, from_user_id: int, to_user_id: int
    ) -> GiftReceipt:
        now = datetime.now(timezone.utc)
        try:
            async with await self._client.start_session() as session:
                async with session.start_transaction():
                    if await self._events.find_one({"event_id": event_id}, session=session):
                        raise DuplicateGiftError("Gift event ID has already been used.")
                    recipient = await self._players.find_one(
                        {"user_id": to_user_id}, {"_id": 1}, session=session
                    )
                    if recipient is None:
                        raise RecipientNotFoundError("Recipient must have a global player account.")
                    changed = await self._items.update_one(
                        {"item_instance_id": item_instance_id, "owner_user_id": from_user_id},
                        {"$set": {"owner_user_id": to_user_id, "updated_at": now}},
                        session=session,
                    )
                    if changed.modified_count != 1:
                        raise ItemNotOwnedError("Item is not owned by the sending player.")
                    await self._events.insert_one(
                        {
                            "event_id": event_id,
                            "event_type": "gift",
                            "item_instance_id": item_instance_id,
                            "from_user_id": from_user_id,
                            "to_user_id": to_user_id,
                            "created_at": now,
                        },
                        session=session,
                    )
        except DuplicateKeyError as exc:
            raise DuplicateGiftError("Gift event ID has already been used.") from exc
        return GiftReceipt(event_id, item_instance_id, from_user_id, to_user_id, now)
