"""OLIVIA application entry point."""

from config import ConfigurationError, Settings
from app.core.logging import configure_logging
from app.telegram.runtime import build_application


def main() -> None:
    """Load configuration and start Telegram polling."""
    settings = Settings.load()
    logger = configure_logging(settings.log_level)

    try:
        settings.require("telegram")
        application = build_application(settings.telegram_bot_token)
    except (ConfigurationError, ValueError) as exc:
        logger.error("OLIVIA could not start: %s", exc)
        raise SystemExit(1) from exc

    logger.info("OLIVIA Telegram test bot is starting.")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
