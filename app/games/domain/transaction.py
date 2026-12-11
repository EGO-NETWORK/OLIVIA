"""Immutable transaction ledger domain definitions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class LedgerTransaction:
    transaction_id: str
    transaction_type: str
    from_user_id: int
    to_user_id: int
    amount: int
    created_at: datetime
