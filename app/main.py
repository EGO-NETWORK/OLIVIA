"""OLIVIA application entry point."""

from config import ConfigurationError, Settings
from app.ai.providers import AIProviderManager
from app.core.logging import configure_logging
from app.telegram.runtime import build_application


def main() -> None:
    """Load configuration, prepare the AI providers, and start Telegram."""
    settings = Settings.load()
    logger = configure_logging(settings.log_level)

    try:
        settings.require("telegram")
        ai_provider = AIProviderManager(
            gemini_api_key=settings.gemini_api_key,
            groq_api_key=settings.groq_api_key,
            logger=logger,
        )
        application = build_application(
            settings.telegram_bot_token,
            ai_provider=ai_provider,
        )
    except (ConfigurationError, ValueError, ImportError) as exc:
        logger.error("OLIVIA could not start: %s", exc)
        raise SystemExit(1) from exc

    if ai_provider.is_configured:
        logger.info("OLIVIA text brain is configured (Gemini primary, Groq fallback).")
    else:
        logger.warning("No AI provider keys configured; OLIVIA will remain in test-reply mode.")

    logger.info("OLIVIA Telegram worker is starting.")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
