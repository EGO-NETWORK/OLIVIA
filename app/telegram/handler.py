"""Telegram message handling for the first OLIVIA connectivity test."""

from telegram import Update
from telegram.ext import ContextTypes


def build_test_reply() -> str:
    """Return a clear acknowledgement while the AI brain is not connected."""
    return (
        "OLIVIA TEST MODE: MESSAGE MIL GAYA.\n"
        "TELEGRAM CONNECTION SAHI HAI. AI BRAIN ABHI CONNECT NAHI HUA HAI."
    )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Acknowledge incoming human messages during connectivity testing."""
    del context
    message = update.effective_message
    user = update.effective_user

    if message is None or (user is not None and user.is_bot):
        return

    await message.reply_text(build_test_reply())
