"""Use-cases for global player registration and profile lookup."""

from __future__ import annotations

from app.games.domain.player import PlayerProfile
from app.games.repositories.player_repository import PlayerRepository


class PlayerService:
    """Coordinates profile validation and global account persistence."""

    def __init__(self, repository: PlayerRepository) -> None:
        self._repository = repository

    async def register(
        self, user_id: int, username: str | None, display_name: str | None
    ) -> PlayerProfile:
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("A valid positive Telegram user ID is required.")
        clean_username = username.strip().lstrip("@") if username else None
        clean_name = (display_name or "").strip()
        if not clean_name:
            clean_name = clean_username or str(user_id)
        return await self._repository.register_or_refresh(
            user_id, clean_username or None, clean_name
        )

    async def get_profile(self, user_id: int) -> PlayerProfile | None:
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("A valid positive Telegram user ID is required.")
        return await self._repository.get(user_id)
