"""Build and run OLIVIA's Telegram application."""

from telegram.ext import Application, MessageHandler, filters

from app.telegram.handler import handle_message


def build_application(token: str) -> Application:
    """Create the Telegram application and register the message handler."""
    if not token.strip():
        raise ValueError("Telegram bot token cannot be empty.")

    application = Application.builder().token(token.strip()).build()
    application.add_handler(MessageHandler(filters.ALL, handle_message))
    return application
