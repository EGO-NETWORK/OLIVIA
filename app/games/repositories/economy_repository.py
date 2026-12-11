"""MongoDB balance and auditable transfer ledger persistence."""

from __future__ import annotations

from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from app.games.domain.economy import Balance, TransferReceipt


class EconomyRepositoryError(RuntimeError):
    """Base class for expected economy persistence failures."""


class BalanceNotFoundError(EconomyRepositoryError):
    """A player does not yet have an explicitly provisioned balance."""


class InsufficientFundsError(EconomyRepositoryError):
    """The sender does not have enough available funds."""


class DuplicateTransactionError(EconomyRepositoryError):
    """An idempotency key has already been used."""


class EconomyRepository:
    """Moves funds atomically and records the matching immutable ledger entry."""

    def __init__(self, client, balances_collection, transactions_collection) -> None:
        self._client = client
        self._balances = balances_collection
        self._transactions = transactions_collection

    async def get_balance(self, user_id: int) -> Balance | None:
        document = await self._balances.find_one({"user_id": user_id})
        if document is None:
            return None
        return Balance(
            user_id=int(document["user_id"]),
            amount=int(document["amount"]),
            updated_at=document["updated_at"],
        )

    async def transfer(
        self, *, transaction_id: str, from_user_id: int, to_user_id: int, amount: int
    ) -> TransferReceipt:
        """Transfer without an assumed fee; MongoDB transaction support is required."""
        now = datetime.now(timezone.utc)
        try:
            async with await self._client.start_session() as session:
                async with session.start_transaction():
                    if await self._transactions.find_one(
                        {"transaction_id": transaction_id}, session=session
                    ):
                        raise DuplicateTransactionError("Transaction ID has already been used.")

                    sender = await self._balances.find_one(
                        {"user_id": from_user_id}, {"_id": 1}, session=session
                    )
                    recipient = await self._balances.find_one(
                        {"user_id": to_user_id}, {"_id": 1}, session=session
                    )
                    if sender is None or recipient is None:
                        raise BalanceNotFoundError(
                            "Both players must have provisioned balances before transferring."
                        )

                    debit = await self._balances.update_one(
                        {"user_id": from_user_id, "amount": {"$gte": amount}},
                        {"$inc": {"amount": -amount}, "$set": {"updated_at": now}},
                        session=session,
                    )
                    if debit.modified_count != 1:
                        raise InsufficientFundsError("Insufficient available balance.")

                    credit = await self._balances.update_one(
                        {"user_id": to_user_id},
                        {"$inc": {"amount": amount}, "$set": {"updated_at": now}},
                        session=session,
                    )
                    if credit.modified_count != 1:
                        raise BalanceNotFoundError("Recipient balance disappeared during transfer.")

                    await self._transactions.insert_one(
                        {
                            "transaction_id": transaction_id,
                            "transaction_type": "player_transfer",
                            "from_user_id": from_user_id,
                            "to_user_id": to_user_id,
                            "amount": amount,
                            "created_at": now,
                        },
                        session=session,
                    )
        except DuplicateKeyError as exc:
            raise DuplicateTransactionError("Transaction ID has already been used.") from exc

        return TransferReceipt(
            transaction_id=transaction_id,
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            amount=amount,
            created_at=now,
        )
