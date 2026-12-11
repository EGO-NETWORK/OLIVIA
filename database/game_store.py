"""MongoDB collections used by OLIVIA's isolated global game subsystem."""

from __future__ import annotations

from pymongo import AsyncMongoClient

from app.games.repositories.economy_repository import EconomyRepository
from app.games.repositories.inventory_repository import InventoryRepository
from app.games.repositories.player_repository import PlayerRepository


class GameStore:
    """Owns game collections without coupling them to OLIVIA's AI or chat memory."""

    def __init__(self, uri: str, database_name: str) -> None:
        if not uri.strip():
            raise ValueError("MONGODB_URI is required for the global game system.")
        self._client = AsyncMongoClient(uri.strip(), serverSelectionTimeoutMS=5000)
        database = self._client[database_name]
        self.players = PlayerRepository(database["game_players"])
        self.transactions = database["game_transactions"]
        self.balances = database["game_balances"]
        self.economy = EconomyRepository(
            self._client,
            self.balances,
            self.transactions,
        )
        self.items = database["game_items"]
        self.inventory_events = database["game_inventory_events"]
        self.inventory = InventoryRepository(
            self._client, self.items, database["game_players"], self.inventory_events
        )

    async def initialize(self) -> None:
        """Create required indexes before game handlers are enabled."""
        await self.players.ensure_indexes()
        await self.inventory.ensure_indexes()
        await self.balances.create_index("user_id", unique=True, name="global_balance_user")
        await self.transactions.create_index(
            "transaction_id", unique=True, name="unique_transaction_id"
        )
        await self.transactions.create_index(
            [("from_user_id", 1), ("created_at", -1)], name="sender_history"
        )
        await self.transactions.create_index(
            [("to_user_id", 1), ("created_at", -1)], name="recipient_history"
        )

    async def close(self) -> None:
        await self._client.close()
