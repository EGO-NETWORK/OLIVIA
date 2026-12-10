"""MongoDB-backed registry of chats OLIVIA has interacted with."""

from __future__ import annotations

from typing import Any

from pymongo import AsyncMongoClient


class ChatRegistry:
    """Store chat IDs for opt-in operational broadcasts."""

    def __init__(self, uri: str, database_name: str) -> None:
        if not uri.strip():
            raise ValueError("MONGODB_URI is required for chat registration.")
        self._client = AsyncMongoClient(uri.strip(), serverSelectionTimeoutMS=5000)
        self._collection = self._client[database_name]["known_chats"]

    async def register(self, chat_id: int, chat_type: str) -> None:
        """Upsert a chat after OLIVIA receives an update from it."""
        await self._collection.update_one(
            {"chat_id": chat_id},
            {"$set": {"chat_type": chat_type}, "$setOnInsert": {"broadcast_enabled": True}},
            upsert=True,
        )

    async def list_broadcast_chat_ids(self) -> list[int]:
        """Return chats that have not opted out of bot broadcasts."""
        cursor = self._collection.find(
            {"broadcast_enabled": {"$ne": False}},
            {"_id": 0, "chat_id": 1},
        )
        return [int(item["chat_id"]) async for item in cursor if "chat_id" in item]

    async def close(self) -> None:
        await self._client.close()
