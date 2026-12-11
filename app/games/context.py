"""Context objects passed from Telegram adapters into the global game system."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GameContext:
    """Identifies the Telegram actor and source chat without creating chat-local accounts."""

    user_id: int
    chat_id: int
    chat_type: str
    username: str | None = None
    display_name: str | None = None
