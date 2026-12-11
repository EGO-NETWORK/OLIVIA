"""Central MongoDB memory with shared and private access scopes."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pymongo import ASCENDING, DESCENDING, TEXT, AsyncMongoClient


class MemoryStore:
    """One memory store; shared facts and private records keep separate access."""

    def __init__(self, uri: str, database_name: str) -> None:
        if not uri.strip():
            raise ValueError("MONGODB_URI is required for OLIVIA memory.")
        self._client = AsyncMongoClient(uri.strip(), serverSelectionTimeoutMS=5000)
        self._collection = self._client[database_name]["olivia_memory"]
        self._indexes_ready = False

    async def ensure_indexes(self) -> None:
        """Create indexes used by memory lookup and de-duplication."""
        await self._collection.create_index(
            [("scope", ASCENDING), ("owner_id", ASCENDING), ("updated_at", DESCENDING)]
        )
        await self._collection.create_index([("content", TEXT)])
        await self._collection.create_index(
            [("scope", ASCENDING), ("owner_id", ASCENDING), ("memory_key", ASCENDING)],
            unique=True,
            partialFilterExpression={"memory_key": {"$type": "string"}},
        )
        self._indexes_ready = True

    async def remember_shared(self, memory_key: str, content: str, *, source: str = "") -> None:
        """Save a fact explicitly approved for use across chats."""
        await self._upsert("shared", 0, memory_key, content, source)

    async def remember_private(
        self, owner_id: int, memory_key: str, content: str, *, source: str = ""
    ) -> None:
        """Save a private fact for its owner only."""
        if not isinstance(owner_id, int) or owner_id <= 0:
            raise ValueError("owner_id must be a positive Telegram user ID.")
        await self._upsert("private", owner_id, memory_key, content, source)

    async def _upsert(
        self, scope: str, owner_id: int, memory_key: str, content: str, source: str
    ) -> None:
        key = memory_key.strip()
        value = content.strip()
        if not key or not value:
            raise ValueError("memory_key and content cannot be empty.")
        if not self._indexes_ready:
            await self.ensure_indexes()
        now = datetime.now(timezone.utc)
        await self._collection.update_one(
            {"scope": scope, "owner_id": owner_id, "memory_key": key},
            {
                "$set": {"content": value, "source": source, "updated_at": now},
                "$setOnInsert": {"created_at": now},
            },
            upsert=True,
        )

    async def search(
        self, query: str, *, owner_id: int | None = None, limit: int = 8
    ) -> list[dict[str, Any]]:
        """Search shared facts and, when identified, the requesting user's private facts."""
        if not self._indexes_ready:
            await self.ensure_indexes()
        terms = query.strip()
        if not terms:
            return []
        if not 1 <= limit <= 20:
            raise ValueError("limit must be between 1 and 20.")
        access: list[dict[str, Any]] = [{"scope": "shared", "owner_id": 0}]
        if owner_id is not None:
            if not isinstance(owner_id, int) or owner_id <= 0:
                raise ValueError("owner_id must be a positive Telegram user ID.")
            access.append({"scope": "private", "owner_id": owner_id})
        cursor = self._collection.find(
            {"$or": access, "$text": {"$search": terms}},
            {
                "_id": 0,
                "scope": 1,
                "content": 1,
                "memory_key": 1,
                "source": 1,
                "updated_at": 1,
            },
        ).sort("updated_at", DESCENDING).limit(limit)
        return [item async for item in cursor]

    async def close(self) -> None:
        """Close the shared MongoDB client."""
        await self._client.close()
