"""Global inventory ownership value objects."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class OwnedItem:
    item_instance_id: str
    owner_user_id: int
    item_type: str
    acquired_at: datetime
    metadata: dict[str, Any]


@dataclass(frozen=True, slots=True)
class GiftReceipt:
    event_id: str
    item_instance_id: str
    from_user_id: int
    to_user_id: int
    created_at: datetime
