"""Global player identity and profile domain model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class PlayerProfile:
    """One account per Telegram user, shared across every OLIVIA chat."""

    user_id: int
    username: str | None
    display_name: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_document(cls, document: dict) -> "PlayerProfile":
        return cls(
            user_id=int(document["user_id"]),
            username=document.get("username"),
            display_name=str(document.get("display_name") or ""),
            created_at=document["created_at"],
            updated_at=document["updated_at"],
        )
