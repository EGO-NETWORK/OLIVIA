"""Validated balance and player-to-player transfer use-cases."""

from __future__ import annotations

from app.games.domain.economy import Balance, TransferReceipt
from app.games.repositories.economy_repository import EconomyRepository


class EconomyService:
    """Applies input rules before delegating atomic money movement to persistence."""

    def __init__(self, repository: EconomyRepository) -> None:
        self._repository = repository

    @staticmethod
    def _validate_user_id(user_id: int) -> None:
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("A valid positive Telegram user ID is required.")

    async def get_balance(self, user_id: int) -> Balance | None:
        self._validate_user_id(user_id)
        return await self._repository.get_balance(user_id)

    async def transfer(
        self, *, transaction_id: str, from_user_id: int, to_user_id: int, amount: int
    ) -> TransferReceipt:
        self._validate_user_id(from_user_id)
        self._validate_user_id(to_user_id)
        if from_user_id == to_user_id:
            raise ValueError("A player cannot transfer funds to themselves.")
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("Transfer amount must be a positive whole number.")
        if not isinstance(transaction_id, str) or not transaction_id.strip():
            raise ValueError("A non-empty transaction ID is required for safe retries.")
        if len(transaction_id) > 128:
            raise ValueError("Transaction ID cannot exceed 128 characters.")
        return await self._repository.transfer(
            transaction_id=transaction_id.strip(),
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            amount=amount,
        )
