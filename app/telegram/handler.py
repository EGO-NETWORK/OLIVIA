"""Telegram message handling for OLIVIA's text-brain integration."""

import logging

from telegram import Update
from telegram.ext import ContextTypes

from app.ai.providers import AIProviderError


logger = logging.getLogger("olivia.telegram")


def build_test_reply() -> str:
    """Return a clear acknowledgement while no AI provider is configured."""
    return (
        "OLIVIA TEST MODE: MESSAGE MIL GAYA.\n"
        "AI BRAIN CONFIGURE NAHI HAI. API KEYS ADD KARNE KE BAAD TEXT REPLIES ENABLE HONGE."
    )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Reply to each incoming human message using the configured text brain."""
    message = update.effective_message
    user = update.effective_user

    if message is None or (user is not None and user.is_bot):
        return

    registry = context.application.bot_data.get("chat_registry")
    if registry is not None and update.effective_chat is not None:
        try:
            await registry.register(
                update.effective_chat.id,
                update.effective_chat.type,
            )
        except Exception:
            logger.exception("Could not register chat for owner broadcasts.")

    if (
        user is not None
        and update.effective_chat is not None
        and update.effective_chat.type == "private"
        and context.user_data.get("awaiting_broadcast_draft")
    ):
        from app.telegram.owner_panel import capture_broadcast_draft

        await capture_broadcast_draft(update, context)
        return

    ai_provider = context.application.bot_data.get("ai_provider")

    if message.text:
        if ai_provider is None or not ai_provider.is_configured:
            await message.reply_text(build_test_reply())
            return

        try:
            reply = await ai_provider.generate_text(message.text)
        except AIProviderError:
            logger.exception("Both configured AI providers failed for an incoming message.")
            await message.reply_text(
                "ABHI REPLY GENERATE NAHI HO PA RAHA. THODI DER BAAD DOBARA TRY KARO."
            )
            return
        except Exception:
            logger.exception("Unexpected error while generating an OLIVIA reply.")
            await message.reply_text(
                "MESSAGE MIL GAYA, LEKIN REPLY BANATE WAQT ERROR AA GAYA."
            )
            return

        # Telegram text messages are limited to 4096 characters.
        for start in range(0, len(reply), 4000):
            await message.reply_text(reply[start : start + 4000])
        return

    await message.reply_text(
        "MEDIA MESSAGE MILA HAI. IMAGE, VOICE AUR VIDEO UNDERSTANDING ABHI CONNECT NAHI HUI HAI."
    )
