"""OLIVIA game centre dashboard and player account foundation."""
from pathlib import Path
import sqlite3
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

DB = Path("data/olivia_game.sqlite3")
DB.parent.mkdir(parents=True, exist_ok=True)

MENUS = {
    "profile": ("👤 𝐏ʀᴏғɪʟᴇ & 𝐖ᴀʟʟᴇᴛ", [("𝐌ʏ 𝐏ʀᴏғɪʟᴇ", "profile"), ("𝐖ᴀʟʟᴇᴛ 𝐁ᴀʟᴀɴᴄᴇ", "balance")]),
    "bank": ("🏦 𝐁ᴀɴᴋ & 𝐏ʀᴏᴛᴇᴄᴛɪᴏɴ", [("𝐁ᴀɴᴋ 𝐀ᴄᴄᴏᴜɴᴛ", "bank_info"), ("𝐃ᴇᴘᴏsɪᴛ / 𝐖ɪᴛʜᴅʀᴀᴡ", "bank_info"), ("𝐏ʀᴏᴛᴇᴄᴛɪᴏɴ", "protect_info")]),
    "crime": ("⚔️ 𝐂ʀɪᴍᴇ & 𝐁ᴏᴜɴᴛʏ", [("𝐑ᴏʙʙᴇʀʏ", "crime_info"), ("𝐊ɪʟʟs", "crime_info"), ("𝐁ᴏᴜɴᴛʏ", "bounty_info")]),
    "vehicles": ("🚘 𝐕ᴇʜɪᴄʟᴇs", [("𝐕ᴇʜɪᴄʟᴇ sʜᴏᴘ", "vehicle_info"), ("𝐌ʏ 𝐆ᴀʀᴀɢᴇ", "vehicle_info")]),
    "vault": ("🎁 𝐕ᴀᴜʟᴛ & 𝐆ɪғᴛs", [("𝐆ɪғᴛ 𝐕ᴀᴜʟᴛ", "vault_info"), ("𝐆ɪғᴛs", "vault_info"), ("𝐑ᴀɴᴋɪɴɢ", "ranking_info")]),
    "games": ("🎮 𝐌ɪɴɪ 𝐆ᴀᴍᴇs", [("🎲 𝐃ɪᴄᴇ", "games_info"), ("🎯 𝐃ᴀʀᴛ", "games_info"), ("🏀 𝐁ᴀsᴋᴇᴛʙᴀʟʟ", "games_info"), ("🎳 𝐁ᴏᴡʟɪɴɢ", "games_info"), ("🎰 𝐒ʟᴏᴛ", "games_info"), ("🧩 𝐑ɪᴅᴅʟᴇs / 𝐆𝐊 / 𝐀ɴɪᴍᴇ", "games_info")]),
}
INFO = {
    "bank_info": "🏦 𝐁ᴀɴᴋ & 𝐏ʀᴏᴛᴇᴄᴛɪᴏɴ\n/bank - Open account ($500)\n/deposit <amount>\n/withdraw <amount>\n/protect 1d ($150)\n/protect 2d ($200)",
    "protect_info": "🛡️ 𝐏ʀᴏᴛᴇᴄᴛɪᴏɴ\n/protect 1d - $150\n/protect 2d - $200\nProtection expires automatically.",
    "crime_info": "⚔️ 𝐂ʀɪᴍᴇ\n/rob - Attempt a robbery\n/kill - Challenge a player\n/revive - Return to the game ($299)",
    "bounty_info": "🎯 𝐁ᴏᴜɴᴛʏ\n/bounty - View bounty details\nMinimum $1,000 • Expires in 24 hours.",
    "vehicle_info": "🚘 𝐕ᴇʜɪᴄʟᴇs\nShop, garage, buying, selling and gifting.",
    "vault_info": "🎁 𝐕ᴀᴜʟᴛ & 𝐆ɪғᴛs\nGift items are stored separately from vehicles.",
    "ranking_info": "🏆 𝐑ᴀɴᴋɪɴɢ\nPlayer rankings use combined game activity.",
    "games_info": "🎮 𝐌ɪɴɪ 𝐆ᴀᴍᴇs\nDice • Dart • Basketball • Bowling • Slot\nRiddles • GK • Anime Quiz",
}

def connect():
    c = sqlite3.connect(DB, timeout=15)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS players (
        uid INTEGER PRIMARY KEY, name TEXT NOT NULL,
        wallet INTEGER NOT NULL DEFAULT 1000, bank INTEGER NOT NULL DEFAULT 0,
        kills INTEGER NOT NULL DEFAULT 0, robberies INTEGER NOT NULL DEFAULT 0
    )""")
    c.commit()
    return c

def player(user):
    with connect() as c:
        # Existing balances are preserved; only new players get $1,000.
        c.execute("INSERT OR IGNORE INTO players(uid,name,wallet) VALUES(?,?,1000)", (user.id,user.full_name))
        c.execute("UPDATE players SET name=? WHERE uid=?", (user.full_name,user.id))
        return c.execute("SELECT name,wallet,bank,kills,robberies FROM players WHERE uid=?", (user.id,)).fetchone()

def home_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👤 𝐏ʀᴏғɪʟᴇ & 𝐖ᴀʟʟᴇᴛ",callback_data="ol:profile"), InlineKeyboardButton("🏦 𝐁ᴀɴᴋ & 𝐏ʀᴏᴛᴇᴄᴛ",callback_data="ol:bank")],
        [InlineKeyboardButton("⚔️ 𝐂ʀɪᴍᴇ & 𝐁ᴏᴜɴᴛʏ",callback_data="ol:crime"), InlineKeyboardButton("🚘 𝐕ᴇʜɪᴄʟᴇs",callback_data="ol:vehicles")],
        [InlineKeyboardButton("🎁 𝐕ᴀᴜʟᴛ & 𝐆ɪғᴛs",callback_data="ol:vault"), InlineKeyboardButton("🎮 𝐌ɪɴɪ 𝐆ᴀᴍᴇs",callback_data="ol:games")],
    ])

def dashboard(user):
    name,wallet,bank,kills,robberies=player(user)
    display_name = getattr(user, "first_name", None) or name
    username_value = getattr(user, "username", None)
    username = f"@{username_value}" if username_value else "Not set"
    return (f"𓆩⚚ 𝐎ʟɪᴠɪᴀ 𝐆ᴀᴍᴇ 𝐂ᴇɴᴛᴇʀ ⚚𓆪\n"
            f"𝐇ᴇʏ {display_name} !! 💙\n"
            f"𝐈'ᴍ 𝐎ʟɪᴠɪᴀ. 𝐍ɪᴄᴇ ᴛᴏ ᴍᴇᴇᴛ ʏᴏᴜ! 🫣\n"
            f"👤 𝐔sᴇʀɴᴀᴍᴇ: {username}\n\n"
            f"💰 𝐖ᴀʟʟᴇᴛ: \u0024{wallet:,}\n🏦 𝐁ᴀɴᴋ: \u0024{bank:,}\n"
            f"🔪 𝐊ɪʟʟs: {kills}   •   🎯 𝐑ᴏʙʙᴇʀɪᴇs: {robberies}\n\n"
            "𝐐ᴜɪᴄᴋ 𝐂ᴏᴍᴍᴀɴᴅs: /pfp  •  /bal\n"
            "𝐒ᴇʟᴇᴄᴛ ᴀ ᴄᴀᴛᴇɢᴏʀʏ ʙᴇʟᴏᴡ.")

def submenu_keyboard(key):
    rows=[[InlineKeyboardButton(label,callback_data="ol:"+action)] for label,action in MENUS[key][1]]
    rows.append([InlineKeyboardButton("⬅️ 𝐁ᴀᴄᴋ 𝐓ᴏ 𝐌ᴇɴᴜ",callback_data="ol:home")])
    return InlineKeyboardMarkup(rows)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_message and update.effective_user:
        await update.effective_message.reply_text(dashboard(update.effective_user),reply_markup=home_keyboard())

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user=update.effective_user
    if not user or not update.effective_message: return
    name,wallet,bank,kills,robberies=player(user)
    await update.effective_message.reply_text(
        f"𓆩⚚ 𝐏ʟᴀʏᴇʀ 𝐏ʀᴏғɪʟᴇ ⚚𓆪\n\n👤 𝐍ᴀᴍᴇ: {name}\n🆔 𝐈ᴅ: {user.id}\n"
        f"💰 𝐖ᴀʟʟᴇᴛ: \u0024{wallet:,}\n🏦 𝐁ᴀɴᴋ: \u0024{bank:,}\n🔪 𝐊ɪʟʟs: {kills}\n🎯 𝐑ᴏʙʙᴇʀɪᴇs: {robberies}")

async def bal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user=update.effective_user
    if not user or not update.effective_message: return
    name,wallet,bank,_,_=player(user)
    await update.effective_message.reply_text(f"💰 𝐖ᴀʟʟᴇᴛ: \u0024{wallet:,}\n🏦 𝐁ᴀɴᴋ: \u0024{bank:,}\n👤 {name}")

async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query
    if not q or not q.data.startswith("ol:"): return
    await q.answer()
    action=q.data.split(":",1)[1]
    if action=="home":
        await q.edit_message_text(dashboard(q.from_user),reply_markup=home_keyboard()); return
    if action in MENUS:
        await q.edit_message_text(MENUS[action][0]+"\n\n𝐒ᴇʟᴇᴄᴛ ᴀɴ ᴏᴘᴛɪᴏɴ:",reply_markup=submenu_keyboard(action)); return
    if action in ("profile","balance"):
        name,wallet,bank,kills,robberies=player(q.from_user)
        if action=="profile":
            body=f"𓆩⚚ 𝐏ʟᴀʏᴇʀ 𝐏ʀᴏғɪʟᴇ ⚚𓆪\n\n👤 {name}\n💰 Wallet: \u0024{wallet:,}\n🏦 Bank: \u0024{bank:,}\n🔪 Kills: {kills}\n🎯 Robberies: {robberies}"
        else: body=f"💰 𝐖ᴀʟʟᴇᴛ: \u0024{wallet:,}\n🏦 𝐁ᴀɴᴋ: \u0024{bank:,}"
    else: body=INFO.get(action,"This section is being connected.")
    await q.edit_message_text(body,reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ 𝐁ᴀᴄᴋ 𝐓ᴏ 𝐌ᴇɴᴜ",callback_data="ol:home")]]))


def player_mention(user):
    """Return a safe Telegram HTML mention for a user object."""
    from html import escape
    name = escape(getattr(user, "first_name", None) or getattr(user, "full_name", None) or "Player")
    return f'<a href="tg://user?id={int(user.id)}">{name}</a>'


def event_notification(event, actor, target=None, *, item=None, amount=None, duration=None):
    """Build concise group announcements; callers send with ParseMode.HTML."""
    actor_tag = player_mention(actor)
    target_tag = player_mention(target) if target is not None else None
    if event == "gift" and target_tag:
        detail = escape(str(item or "a gift"))
        return f"🎁 {actor_tag} ɢɪғᴛᴇᴅ {detail} ᴛᴏ {target_tag}."
    if event == "rob" and target_tag:
        cash = f" ${int(amount):,}" if amount is not None else ""
        return f"💰 {actor_tag} ʀᴏʙʙᴇᴅ {target_tag} ᴀɴᴅ ᴡᴏɴ{cash}."
    if event == "rob_failed" and target_tag:
        return f"🚨 {actor_tag} ᴛʀɪᴇᴅ ᴛᴏ ʀᴏʙ {target_tag}, ʙᴜᴛ ᴛʜᴇ ᴀᴛᴛᴇᴍᴘᴛ ғᴀɪʟᴇᴅ."
    if event == "kill" and target_tag:
        return f"🔪 {actor_tag} ᴅᴇғᴇᴀᴛᴇᴅ {target_tag}."
    if event == "protection" and duration:
        return f"🛡️ {actor_tag} ᴀᴄᴛɪᴠᴀᴛᴇᴅ {escape(str(duration))} ᴘʀᴏᴛᴇᴄᴛɪᴏɴ."
    if event == "protection_blocked" and target_tag:
        return f"🛡️ {actor_tag} ᴄᴏᴜʟᴅ ɴᴏᴛ ᴀᴛᴛᴀᴄᴋ {target_tag}: ᴘʀᴏᴛᴇᴄᴛɪᴏɴ ɪs ᴀᴄᴛɪᴠᴇ."
    if event == "protection_expired":
        return f"⌛ {actor_tag}’s ᴘʀᴏᴛᴇᴄᴛɪᴏɴ ʜᴀs ᴇxᴘɪʀᴇᴅ."
    raise ValueError(f"Unsupported notification event: {event}")


async def announce_event(message, event, actor, target=None, **details):
    """Send an event announcement to the current chat using clickable mentions."""
    from telegram.constants import ParseMode
    text = event_notification(event, actor, target, **details)
    await message.reply_text(text, parse_mode=ParseMode.HTML)


def ensure_bank_columns(conn):
    columns = {row[1] for row in conn.execute("PRAGMA table_info(players)")}
    if "bank_open" not in columns:
        conn.execute("ALTER TABLE players ADD COLUMN bank_open INTEGER NOT NULL DEFAULT 0")


def open_bank(user):
    with connect() as conn:
        ensure_bank_columns(conn)
        conn.execute("INSERT OR IGNORE INTO players(uid,name,wallet) VALUES(?,?,1000)", (user.id, user.full_name))
        row = conn.execute("SELECT wallet,bank_open FROM players WHERE uid=?", (user.id,)).fetchone()
        if row[1]:
            return "𝐘ᴏᴜʀ ʙᴀɴᴋ ᴀᴄᴄᴏᴜɴᴛ ɪs ᴀʟʀᴇᴀᴅʏ ᴏᴘᴇɴ."
        if row[0] < 500:
            return "𝐍ᴇᴇᴅᴇᴅ: $500 ᴛᴏ ᴏᴘᴇɴ ʏᴏᴜʀ ʙᴀɴᴋ ᴀᴄᴄᴏᴜɴᴛ."
        conn.execute("UPDATE players SET wallet=wallet-500, bank_open=1 WHERE uid=?", (user.id,))
        return "🏦 𝐁ᴀɴᴋ ᴀᴄᴄᴏᴜɴᴛ ᴏᴘᴇɴᴇᴅ. $500 ʜᴀs ʙᴇᴇɴ ᴅᴇᴅᴜᴄᴛᴇᴅ."


def move_money(user, amount, deposit=True):
    if amount <= 0:
        return "𝐄ɴᴛᴇʀ ᴀ ᴠᴀʟɪᴅ ᴀᴍᴏᴜɴᴛ ɢʀᴇᴀᴛᴇʀ ᴛʜᴀɴ $0."
    with connect() as conn:
        ensure_bank_columns(conn)
        conn.execute("INSERT OR IGNORE INTO players(uid,name,wallet) VALUES(?,?,1000)", (user.id, user.full_name))
        row = conn.execute("SELECT wallet,bank,bank_open FROM players WHERE uid=?", (user.id,)).fetchone()
        wallet, bank, opened = row
        if not opened:
            return "🏦 𝐎ᴘᴇɴ ʏᴏᴜʀ ʙᴀɴᴋ ғɪʀsᴛ: /bank"
        if deposit and amount > wallet:
            return "💰 𝐈ɴsᴜғғɪᴄɪᴇɴᴛ ᴡᴀʟʟᴇᴛ ʙᴀʟᴀɴᴄᴇ."
        if not deposit and amount > bank:
            return "🏦 𝐈ɴsᴜғғɪᴄɪᴇɴᴛ ʙᴀɴᴋ ʙᴀʟᴀɴᴄᴇ."
        if deposit:
            conn.execute("UPDATE players SET wallet=wallet-?, bank=bank+? WHERE uid=?", (amount, amount, user.id))
            return f"🏦 𝐃ᴇᴘᴏsɪᴛ sᴜᴄᴄᴇssғᴜʟ: ${amount:,}"
        conn.execute("UPDATE players SET bank=bank-?, wallet=wallet+? WHERE uid=?", (amount, amount, user.id))
        return f"💰 𝐖ɪᴛʜᴅʀᴀᴡ sᴜᴄᴄᴇssғᴜʟ: ${amount:,}"


async def bank_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user and update.effective_message:
        await update.effective_message.reply_text(open_bank(user))


async def deposit_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not update.effective_message:
        return
    try:
        amount = int(context.args[0])
    except (IndexError, ValueError):
        await update.effective_message.reply_text("𝐔sᴀɢᴇ: /deposit <amount>")
        return
    await update.effective_message.reply_text(move_money(user, amount, True))


async def withdraw_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not update.effective_message:
        return
    try:
        amount = int(context.args[0])
    except (IndexError, ValueError):
        await update.effective_message.reply_text("𝐔sᴀɢᴇ: /withdraw <amount>")
        return
    await update.effective_message.reply_text(move_money(user, amount, False))
