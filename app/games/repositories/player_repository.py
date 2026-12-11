"""MongoDB persistence for global player profiles."""

from __future__ import annotations

from datetime import datetime, timezone

from pymongo import ReturnDocument

from app.games.domain.player import PlayerProfile


class PlayerRepository:
    """Persists one global player document keyed only by Telegram user ID."""

    def __init__(self, collection) -> None:
        self._collection = collection

    async def ensure_indexes(self) -> None:
        await self._collection.create_index("user_id", unique=True, name="global_user_id")

    async def get(self, user_id: int) -> PlayerProfile | None:
        document = await self._collection.find_one({"user_id": user_id})
        return PlayerProfile.from_document(document) if document else None

    async def register_or_refresh(
        self, user_id: int, username: str | None, display_name: str
    ) -> PlayerProfile:
        now = datetime.now(timezone.utc)
        document = await self._collection.find_one_and_update(
            {"user_id": user_id},
            {
                "$set": {
                    "username": username,
                    "display_name": display_name,
                    "updated_at": now,
                },
                "$setOnInsert": {
                    "user_id": user_id,
                    "created_at": now,
                },
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        if document is None:
            raise RuntimeError("Player registration did not return a saved profile.")
        return PlayerProfile.from_document(document)
