"""Tests for OLIVIA's central MongoDB memory store."""

import unittest
from unittest.mock import patch

from app.memory import MemoryStore


class FakeCollection:
    def __init__(self):
        self.indexes = []
        self.updates = []

    async def create_index(self, keys, **kwargs):
        self.indexes.append((keys, kwargs))

    async def update_one(self, query, update, *, upsert=False):
        self.updates.append((query, update, upsert))


class FakeDatabase:
    def __init__(self, collection):
        self.collection = collection

    def __getitem__(self, name):
        return self.collection


class FakeMongoClient:
    def __init__(self, collection):
        self.database = FakeDatabase(collection)
        self.closed = False

    def __getitem__(self, name):
        return self.database

    async def close(self):
        self.closed = True


class MemoryStoreTests(unittest.IsolatedAsyncioTestCase):
    async def test_first_write_creates_indexes_before_upsert(self):
        collection = FakeCollection()
        client = FakeMongoClient(collection)

        with patch("app.memory.AsyncMongoClient", return_value=client):
            store = MemoryStore("mongodb://localhost:27017", "olivia")

        await store.remember_shared(
            "preferred_language",
            "User prefers Hinglish.",
            source="group_message",
        )

        self.assertEqual(len(collection.indexes), 3)
        self.assertEqual(len(collection.updates), 1)
        query, update, upsert = collection.updates[0]
        self.assertEqual(
            query,
            {
                "scope": "shared",
                "owner_id": 0,
                "memory_key": "preferred_language",
            },
        )
        self.assertEqual(update["$set"]["content"], "User prefers Hinglish.")
        self.assertTrue(upsert)

    async def test_private_memory_rejects_invalid_owner_id(self):
        collection = FakeCollection()
        client = FakeMongoClient(collection)

        with patch("app.memory.AsyncMongoClient", return_value=client):
            store = MemoryStore("mongodb://localhost:27017", "olivia")

        with self.assertRaises(ValueError):
            await store.remember_private(0, "key", "value")

        self.assertEqual(collection.indexes, [])
        self.assertEqual(collection.updates, [])

    async def test_empty_memory_is_rejected(self):
        collection = FakeCollection()
        client = FakeMongoClient(collection)

        with patch("app.memory.AsyncMongoClient", return_value=client):
            store = MemoryStore("mongodb://localhost:27017", "olivia")

        with self.assertRaises(ValueError):
            await store.remember_shared(" ", "value")

        self.assertEqual(collection.indexes, [])
        self.assertEqual(collection.updates, [])


if __name__ == "__main__":
    unittest.main()
