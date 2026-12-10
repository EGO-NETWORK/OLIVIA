"""Owner-only controls and confirmed text broadcasts."""

from __future__ import annotations

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger("olivia.owner")


def is_owner(user_id: int | None, context: ContextTypes.DEFAULT_TYPE) -> bool:
    owners = context.application.bot_data.get("owner_ids", ())
    return user_id is not None and user_id in owners


async def owner_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the private owner panel."""
    user = update.effective_user
    message = update.effective_message
    if message is None or not is_owner(user.id if user else None, context):
        return
    if update.effective_chat is None or update.effective_chat.type != "private":
        await message.reply_text("OWNER PANEL SIRF PRIVATE CHAT MEIN KHULTA HAI.")
        return

    registry = context.application.bot_data.get("chat_registry")
    if registry is None:
        await message.reply_text(
            "BROADCAST ABHI AVAILABLE NAHI HAI. MONGODB_URI CONFIGURE KARNA ZAROORI HAI."
        )
        return

    await message.reply_text(
        "OLIVIA OWNER PANEL\n\nBroadcast bhejne ke liye button dabao. "
        "Message bhejne se pehle confirmation milega.",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("📢 Broadcast", callback_data="owner:broadcast")]]
        ),
    )


async def start_broadcast(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    query = update.callback_query
    if query is None:
        return
    user = query.from_user
    if not is_owner(user.id, context):
        await query.answer("Not authorized.", show_alert=True)
        return
    if query.message is None or query.message.chat.type != "private":
        await query.answer("Use the owner panel in private chat.", show_alert=True)
        return

    context.user_data["awaiting_broadcast_draft"] = True
    context.user_data.pop("broadcast_draft", None)
    await query.answer()
    await query.message.reply_text(
        "BROADCAST KA TEXT BHEJO. ABHI KUCH SEND NAHI HOGA. "
        "PEHLE PREVIEW AAYEGA, PHIR CONFIRM KARNA HOGA. CANCEL KE LIYE /cancel."
    )


async def cancel_broadcast(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    user = update.effective_user
    if not is_owner(user.id if user else None, context):
        return
    context.user_data.pop("awaiting_broadcast_draft", None)
    context.user_data.pop("broadcast_draft", None)
    if update.effective_message:
        await update.effective_message.reply_text("BROADCAST CANCEL KAR DIYA.")


async def capture_broadcast_draft(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    user = update.effective_user
    message = update.effective_message
    if message is None or not is_owner(user.id if user else None, context):
        return
    if not context.user_data.get("awaiting_broadcast_draft"):
        return
    if update.effective_chat is None or update.effective_chat.type != "private":
        return
    if not message.text or message.text.startswith("/"):
        await message.reply_text("BROADCAST KE LIYE PLAIN TEXT BHEJO, YA /cancel KARO.")
        return

    context.user_data["awaiting_broadcast_draft"] = False
    context.user_data["broadcast_draft"] = message.text
    await message.reply_text(
        "BROADCAST PREVIEW:\n\n"
        + message.text
        + "\n\nIS MESSAGE KO REGISTERED CHATS PAR BHEJNA HAI?",
        reply_markup=InlineKeyboardMarkup(
            [[
                InlineKeyboardButton("✅ Confirm Send", callback_data="owner:broadcast:confirm"),
                InlineKeyboardButton("❌ Cancel", callback_data="owner:broadcast:cancel"),
            ]]
        ),
    )


async def handle_broadcast_confirmation(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    query = update.callback_query
    if query is None:
        return
    if not is_owner(query.from_user.id, context):
        await query.answer("Not authorized.", show_alert=True)
        return

    if query.data == "owner:broadcast:cancel":
        context.user_data.pop("broadcast_draft", None)
        context.user_data.pop("awaiting_broadcast_draft", None)
        await query.answer("Broadcast cancelled.")
        if query.message:
            await query.message.reply_text("BROADCAST CANCEL KAR DIYA.")
        return

    if query.data != "owner:broadcast:confirm":
        await query.answer()
        return

    draft = context.user_data.pop("broadcast_draft", None)
    registry = context.application.bot_data.get("chat_registry")
    if not draft or registry is None:
        await query.answer("Draft ya database available nahi hai.", show_alert=True)
        return

    await query.answer("Broadcast started.")
    if query.message:
        await query.message.reply_text("BROADCAST START HO GAYA. RESULT KA WAIT KARO.")

    sent = 0
    failed = 0
    owner_chat_id = query.message.chat_id if query.message else None
    try:
        chat_ids = await registry.list_broadcast_chat_ids()
    except Exception:
        logger.exception("Could not load broadcast recipients.")
        if query.message:
            await query.message.reply_text("RECIPIENT LIST NAHI MILI. BROADCAST NAHI BHEJA.")
        return

    for chat_id in chat_ids:
        if chat_id == owner_chat_id:
            continue
        try:
            await context.bot.send_message(chat_id=chat_id, text=draft)
            sent += 1
        except Exception as exc:
            failed += 1
            logger.info("Broadcast delivery failed for chat %s: %s", chat_id, type(exc).__name__)

    if query.message:
        await query.message.reply_text(
            f"BROADCAST COMPLETE\nSent: {sent}\nFailed: {failed}\n"
            f"Total attempted: {sent + failed}"
        )
