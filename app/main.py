"""OLIVIA application entry point."""

from config import ConfigurationError, Settings
from app.ai.providers import AIProviderManager
from app.core.logging import configure_logging
from app.telegram.runtime import build_application
from app.memory import MemoryStore


def main() -> None:
    """Load configuration, prepare providers, and start Telegram."""
    settings = Settings.load()
    logger = configure_logging(settings.log_level)

    try:
        settings.require("telegram")
        ai_provider = AIProviderManager(
            gemini_api_key=settings.gemini_api_key,
            groq_api_key=settings.groq_api_key,
            logger=logger,
        )

        chat_registry = None
        if settings.mongodb_uri:
            from database.chat_registry import ChatRegistry

            chat_registry = ChatRegistry(
                settings.mongodb_uri,
                settings.mongodb_database,
            )
            logger.info("MongoDB chat registry is enabled for owner broadcasts.")
        else:
            logger.warning(
                "MONGODB_URI is not configured; owner broadcast is unavailable."
            )

        memory_store = None
        if settings.mongodb_uri:
            memory_store = MemoryStore(
                settings.mongodb_uri,
                settings.mongodb_database,
            )
            logger.info("Central OLIVIA memory is enabled.")

        if not settings.sudo_user_ids:
            logger.warning(
                "SUDO_USER_IDS is empty; no Telegram account can access the owner panel."
            )

        application = build_application(
            settings.telegram_bot_token,
            ai_provider=ai_provider,
            owner_ids=settings.sudo_user_ids,
            chat_registry=chat_registry,
            memory_store=memory_store,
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
