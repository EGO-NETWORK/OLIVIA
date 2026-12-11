"""Economy value objects. No currency name or starting amount is assumed."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Balance:
    user_id: int
    amount: int
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class TransferReceipt:
    transaction_id: str
    from_user_id: int
    to_user_id: int
    amount: int
    created_at: datetime
