"""Build and run OLIVIA's Telegram application."""

from telegram.ext import Application, MessageHandler, filters

from app.telegram.handler import handle_message


def build_application(token: str, ai_provider=None) -> Application:
    """Create Telegram application and attach the optional AI provider."""
    if not token.strip():
        raise ValueError("Telegram bot token cannot be empty.")

    application = Application.builder().token(token.strip()).build()
    application.bot_data["ai_provider"] = ai_provider
    application.add_handler(MessageHandler(filters.ALL, handle_message))
    return application
