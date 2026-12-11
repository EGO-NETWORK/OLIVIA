from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
import sqlite3
from pathlib import Path
DB=Path('data/olivia_game.sqlite3'); DB.parent.mkdir(parents=True,exist_ok=True)
def player(u):
 c=sqlite3.connect(DB); c.execute('CREATE TABLE IF NOT EXISTS players(uid INTEGER PRIMARY KEY,name TEXT,wallet INTEGER DEFAULT 300,bank INTEGER DEFAULT 0,kills INTEGER DEFAULT 0,robberies INTEGER DEFAULT 0)'); c.execute('INSERT OR IGNORE INTO players(uid,name) VALUES(?,?)',(u.id,u.full_name)); c.commit(); row=c.execute('SELECT name,wallet,bank,kills,robberies FROM players WHERE uid=?',(u.id,)).fetchone(); c.close(); return row
def home():
 return InlineKeyboardMarkup([[InlineKeyboardButton('𝐏ʀᴏғɪʟᴇ & 𝐖ᴀʟʟᴇᴛ',callback_data='ol:profile'),InlineKeyboardButton('𝐁ᴀɴᴋ & 𝐏ʀᴏᴛᴇᴄᴛ',callback_data='ol:bank')],[InlineKeyboardButton('𝐂ʀɪᴍᴇ & 𝐁ᴏᴜɴᴛʏ',callback_data='ol:crime'),InlineKeyboardButton('𝐕ᴇʜɪᴄʟᴇs',callback_data='ol:vehicles')],[InlineKeyboardButton('𝐕ᴀᴜʟᴛ & 𝐆ɪғᴛs',callback_data='ol:vault'),InlineKeyboardButton('𝐌ɪɴɪ 𝐆ᴀᴍᴇs',callback_data='ol:games')]])
async def start(update:Update,context:ContextTypes.DEFAULT_TYPE):
 n,w,b,k,r=player(update.effective_user); msg='💙 𝐇ɪ '+n+'! 𝐖ᴇʟᴄᴏᴍᴇ ᴛᴏ 𝐎ʟɪᴠɪᴀ.\n\n📊 𝐘ᴏᴜʀ sᴛᴀᴛs\n💰 Balance: $'+str(w)+'\n🏦 Bank: $'+str(b)+'\n🔪 Kills: '+str(k)+'\n🎯 Robberies: '+str(r)+'\n\n🕹️ /bal • /pfp • /daily\n🛡️ /protect 1d • /protect 2d\n⚔️ /kill • /rob\n\n👇 𝐂ʜᴏᴏsᴇ ᴀ ᴄᴀᴛᴇɢᴏʀʏ'; await update.message.reply_text(msg,reply_markup=home())
async def callback(update:Update,context:ContextTypes.DEFAULT_TYPE):
 q=update.callback_query; await q.answer(); s=q.data.split(':')[1]; n,w,b,k,r=player(q.from_user)
 texts={'profile':'👤 𝐏ʀᴏғɪʟᴇ\n'+n+'\n💰 Wallet: $'+str(w)+'\n🏦 Bank: $'+str(b)+'\n🔪 Kills: '+str(k)+'\n💥 Robberies: '+str(r),'bank':'🏦 𝐁ᴀɴᴋ\n/bank - open account ($500)\n/deposit 500\n/withdraw 200\n/protect 1d\n/protect 2d','crime':'⚔️ 𝐂ʀɪᴍᴇ\n/rob\n/kill\n/bounty','vehicles':'🚘 𝐕ᴇʜɪᴄʟᴇs\n/vehicles\n/garage\n/sellvehicle','vault':'🎁 𝐕ᴀᴜʟᴛ & 𝐆ɪғᴛs\n/vault\n/gifts\n/top','games':'🕹️ 𝐌ɪɴɪ 𝐆ᴀᴍᴇs\n/dice • /dart\n/basketball • /bowling\n/slot • /riddle • /gk • /anime'}; await q.edit_message_text(texts.get(s,'Choose a category'),reply_markup=home())
