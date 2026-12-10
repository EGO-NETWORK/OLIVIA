"""Central, validated application settings for OLIVIA."""

from __future__ import annotations

import os
from dataclasses import dataclass
from logging import getLevelName
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv


class ConfigurationError(ValueError):
    """Raised when an environment setting is invalid."""


@dataclass(frozen=True, slots=True)
class Settings:
    telegram_bot_token: str
    gemini_api_key: str
    groq_api_key: str
    mongodb_uri: str
    mongodb_database: str
    sudo_user_ids: tuple[int, ...]
    log_level: str
    timezone: str

    @classmethod
    def load(cls, *, dotenv_path: str | None = None) -> "Settings":
        """Load settings from the environment, optionally reading a .env file."""
        load_dotenv(dotenv_path=dotenv_path, override=False)

        raw_ids = os.getenv("SUDO_USER_IDS", "").strip()
        try:
            sudo_ids = tuple(
                int(value.strip())
                for value in raw_ids.split(",")
                if value.strip()
            )
        except ValueError as exc:
            raise ConfigurationError(
                "SUDO_USER_IDS must be comma-separated numeric Telegram user IDs."
            ) from exc

        log_level = os.getenv("LOG_LEVEL", "INFO").strip().upper()
        if getLevelName(log_level) not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ConfigurationError(
                "LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR, or CRITICAL."
            )

        timezone = os.getenv("TIMEZONE", "Asia/Kolkata").strip()
        try:
            ZoneInfo(timezone)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ConfigurationError(
                f"TIMEZONE '{timezone}' is not a valid IANA timezone."
            ) from exc

        return cls(
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", "").strip(),
            gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
            groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
            mongodb_uri=os.getenv("MONGODB_URI", "").strip(),
            mongodb_database=os.getenv("MONGODB_DATABASE", "olivia").strip() or "olivia",
            sudo_user_ids=sudo_ids,
            log_level=log_level,
            timezone=timezone,
        )

    def require(self, *names: str) -> None:
        """Ensure credentials needed by a feature are present when that feature starts."""
        allowed = {
            "telegram": ("telegram_bot_token",),
            "gemini": ("gemini_api_key",),
            "groq": ("groq_api_key",),
            "mongodb": ("mongodb_uri",),
        }
        missing: list[str] = []
        for name in names:
            if name not in allowed:
                raise ConfigurationError(f"Unknown configuration feature: {name}")
            missing.extend(
                field for field in allowed[name] if not getattr(self, field)
            )
        if missing:
            labels = ", ".join(sorted(set(missing)))
            raise ConfigurationError(
                f"Missing settings: {labels}. Add them to your local .env file."
            )
