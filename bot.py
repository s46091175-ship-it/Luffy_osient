import logging
import asyncio
import aiohttp
import sqlite3
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8011526491:AAHWVhM8YH8ICR-DAgiJ1HB7Z36pnthZTI0"
ADMIN_ID = 8501176328
FORCE_CHANNEL = "@LUFFY_HACKER"
UPI_ID = "UPI ID/SCANNER KE LIYE DM KARO @LUFFY_49"
API_CONFIG = {
    "phone": "https://luffy-number-info-api.onrender.com/num?q=",
    "aadhar": "https://ansh-apis.is-dev.org/api/free?aadhar=",
    "tg": "https://luffy-tg-to-num-api-v4.onrender.com/tg?key=free-hai&q=",
}
PHOTO_URL = "https://t.me/photo_for_bot09/7"

LINE = "═" * 20

# ══════════════════════════════════════
#   PREMIUM CUSTOM EMOJI
# ══════════════════════════════════════
E_STAR   = '⭐'
E_SEARCH = '🌟'
E_MONEY  = '💰'
E_GIFT   = '🎁'
E_CHECK  = '✅'
E_CROSS  = '❌'
E_WARN   = '⚠️'
E_PHONE  = '📱'
E_FAMILY = '👨‍👩‍👧‍👦'
E_ARROW  = '➡️'
E_ADMIN  = '⚙️'
E_USERS  = '👥'
E_BROAD  = '📢'
E_CROWN  = '👑'
E_BELL   = '🔔'
E_TG     = '✈️'

# Blockquote wrapper function
def BQ(text):
    """Wrap text in blockquote style"""
    return f"<blockquote>{text}</blockquote>"

FONT_MAP = {
    'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ',
    'i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ',
    'q':'ǫ','r':'ʀ','s':'s','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x',
    'y':'ʏ','z':'ᴢ',
    'A':'ᴀ','B':'ʙ','C':'ᴄ','D':'ᴅ','E':'ᴇ','F':'ꜰ','G':'ɢ','H':'ʜ',
    'I':'ɪ','J':'ᴊ','K':'ᴋ','L':'ʟ','M':'ᴍ','N':'ɴ','O':'ᴏ','P':'ᴘ',
    'Q':'ǫ','R':'ʀ','S':'s','T':'ᴛ','U':'ᴜ','V':'ᴠ','W':'ᴡ','X':'x',
    'Y':'ʏ','Z':'ᴢ',
}
def m(text):
    return ''.join(FONT_MAP.get(c, c) for c in str(text))

# ══════════════════════════════════════
#   STYLED KEYBOARD BUTTONS
# ══════════════════════════════════════
class StyledKeyboardButton(KeyboardButton):
    def __init__(self, text, style=None, icon_custom_emoji_id=None, **kwargs):
        # Try native Bot API 9.4 params first (python-telegram-bot v21.6+)
        try:
            super().__init__(
                text,
                style=style,
                icon_custom_emoji_id=icon_custom_emoji_id,
                **kwargs,
            )
            self._style = None
            self._icon_custom_emoji_id = None
            return
        except TypeError:
            pass
        # Fallback for older library versions
        super().__init__(text, **kwargs)
        self._style = style
        self._icon_custom_emoji_id = icon_custom_emoji_id

    def to_dict(self, *args, **kwargs):
        try:
            d = super().to_dict(*args, **kwargs)
        except TypeError:
            d = super().to_dict()
        if getattr(self, "_style", None):
            d["style"] = self._style
        if getattr(self, "_icon_custom_emoji_id", None):
            d["icon_custom_emoji_id"] = self._icon_custom_emoji_id
        return d

def KB(text, style=None, icon_custom_emoji_id=None, **kwargs):
    """style= 'primary'(blue) | 'success'(green) | 'danger'(red)
    icon_custom_emoji_id = premium custom emoji ID for button icon
    """
    try:
        return StyledKeyboardButton(
            text, style=style, icon_custom_emoji_id=icon_custom_emoji_id, **kwargs
        )
    except Exception:
        return KeyboardButton(text, **kwargs)

class StyledInlineKeyboardButton(InlineKeyboardButton):
    def __init__(self, text, style=None, icon_custom_emoji_id=None, **kwargs):
        if style == "active":
            style = "success"
        try:
            super().__init__(
                text,
                style=style,
                icon_custom_emoji_id=icon_custom_emoji_id,
                **kwargs,
            )
            self._style = None
            self._icon_custom_emoji_id = None
            return
        except TypeError:
            pass
        super().__init__(text, **kwargs)
        self._style = style
        self._icon_custom_emoji_id = icon_custom_emoji_id

    def to_dict(self, *args, **kwargs):
        try:
            d = super().to_dict(*args, **kwargs)
        except TypeError:
            d = super().to_dict()
        if getattr(self, "_style", None):
            d["style"] = self._style
        if getattr(self, "_icon_custom_emoji_id", None):
            d["icon_custom_emoji_id"] = self._icon_custom_emoji_id
        return d

def IKB(text, style=None, icon_custom_emoji_id=None, **kwargs):
    """InlineKeyboardButton factory — style= 'primary'(blue) | 'success'(green) | 'danger'(red)
    icon_custom_emoji_id = premium custom emoji ID for button icon
    """
    try:
        return StyledInlineKeyboardButton(
            text, style=style, icon_custom_emoji_id=icon_custom_emoji_id, **kwargs
        )
    except Exception:
        try:
            return InlineKeyboardButton(text, **kwargs)
        except Exception:
            if "url" in kwargs:
                return InlineKeyboardButton(text, url=kwargs["url"])
            return InlineKeyboardButton(text, callback_data=kwargs.get("callback_data", "noop"))

ADMINS = {ADMIN_ID}
FORCE_CHANNELS = [FORCE_CHANNEL]

WAITING_NUMBER       = "WAITING_NUMBER"
WAITING_GIFT_CODE    = "WAITING_GIFT_CODE"
WAITING_BROADCAST    = "WAITING_BROADCAST"
WAITING_ADD_BAL_ID   = "WAITING_ADD_BAL_ID"
WAITING_ADD_BAL_AMT  = "WAITING_ADD_BAL_AMT"
WAITING_REM_BAL_ID   = "WAITING_REM_BAL_ID"
WAITING_REM_BAL_AMT  = "WAITING_REM_BAL_AMT"
WAITING_GIFT_CODE_C  = "WAITING_GIFT_CODE_C"
WAITING_GIFT_AMT     = "WAITING_GIFT_AMT"
WAITING_SECURE_NUM   = "WAITING_SECURE_NUM"
WAITING_UNSECURE_NUM = "WAITING_UNSECURE_NUM"
WAITING_ADD_ADMIN    = "WAITING_ADD_ADMIN"
WAITING_ADD_CHANNEL  = "WAITING_ADD_CHANNEL"
WAITING_REM_CHANNEL  = "WAITING_REM_CHANNEL"
WAITING_REM_ADMIN    = "WAITING_REM_ADMIN"
WAITING_ADD_PHONE_API   = "WAITING_ADD_PHONE_API"
WAITING_ADD_FAMILY_API  = "WAITING_ADD_FAMILY_API"
WAITING_ADD_TG_API      = "WAITING_ADD_TG_API"
WAITING_AADHAR_NUMBER   = "WAITING_AADHAR_NUMBER"
WAITING_PAY_UTR      = "WAITING_PAY_UTR"
WAITING_SCREENSHOT   = "WAITING_SCREENSHOT"
WAITING_PLAN_SELECT  = "WAITING_PLAN_SELECT"
WAITING_TG_INPUT     = "WAITING_TG_INPUT"

# ── DATABASE ──────────────────────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY, username TEXT,
        balance REAL DEFAULT 0, premium_until TEXT,
        referred_by INTEGER, last_bonus TEXT, join_date TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS gift_codes (
        code TEXT PRIMARY KEY, per_amount REAL, max_users INTEGER,
        created_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS gift_claims (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT, user_id INTEGER, claimed_at TEXT,
        UNIQUE(code, user_id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        plan TEXT, utr TEXT, screenshot_file_id TEXT,
        status TEXT DEFAULT 'pending', created_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS protected_numbers (
        number TEXT PRIMARY KEY)""")
    try:
        c.execute("ALTER TABLE users ADD COLUMN notified INTEGER DEFAULT 0")
    except Exception:
        pass
    conn.commit(); conn.close()

def get_user(uid):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id=?", (uid,))
    row = c.fetchone(); conn.close(); return row

def ensure_user(uid, username):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (user_id,username,join_date) VALUES (?,?,?)",
              (uid, username, datetime.now().isoformat()))
    conn.commit(); conn.close()

def is_notified(uid):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT notified FROM users WHERE user_id=?", (uid,))
    row = c.fetchone(); conn.close()
    return bool(row and row[0])

def mark_notified(uid):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("UPDATE users SET notified=1 WHERE user_id=?", (uid,))
    conn.commit(); conn.close()

def update_balance(uid, amt):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (amt, uid))
    conn.commit(); conn.close()

def set_premium(uid, days):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT premium_until FROM users WHERE user_id=?", (uid,))
    row = c.fetchone(); now = datetime.now(); base = now
    if row and row[0]:
        try:
            cur = datetime.fromisoformat(row[0])
            if cur > now: base = cur
        except: pass
    new_until = base + timedelta(days=days)
    c.execute("UPDATE users SET premium_until=? WHERE user_id=?", (new_until.isoformat(), uid))
    conn.commit(); conn.close()

def is_premium(uid):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT premium_until FROM users WHERE user_id=?", (uid,))
    row = c.fetchone(); conn.close()
    if row and row[0]:
        try: return datetime.fromisoformat(row[0]) > datetime.now()
        except: return False
    return False

def premium_days_left(uid):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT premium_until FROM users WHERE user_id=?", (uid,))
    row = c.fetchone(); conn.close()
    if row and row[0]:
        try:
            delta = datetime.fromisoformat(row[0]) - datetime.now()
            return max(0, delta.days)
        except: return 0
    return 0

def get_total_users():
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    count = c.fetchone()[0]; conn.close(); return count

def get_all_user_ids():
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT user_id FROM users")
    ids = [r[0] for r in c.fetchall()]; conn.close(); return ids

def load_protected():
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT number FROM protected_numbers")
    rows = c.fetchall(); conn.close()
    return set(r[0] for r in rows)

def add_protected(number):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO protected_numbers (number) VALUES (?)", (number,))
    conn.commit(); conn.close()

def remove_protected(number):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("DELETE FROM protected_numbers WHERE number=?", (number,))
    conn.commit(); conn.close()

# ── KEYBOARDS ─────────────────────────────────────────────────────────────────
def main_keyboard(uid):
    buttons = [
        [
            KB(m('Number Info'), style="primary", icon_custom_emoji_id="5465169893580086142"),
            KB(m('Adhar To Fam'), style="primary", icon_custom_emoji_id="5386435923204382258"),
        ],
        [
            KB(m('Telegram to Num'), style="primary", icon_custom_emoji_id="6244678063775289843"),
            KB(m('Refer & Earn'), style="primary"),
        ],
        [
            KB(m('Daily Bonus'), style="primary", icon_custom_emoji_id="5276224944970173011"),
            KB(m('Check Balance'), style="primary", icon_custom_emoji_id="6010080507616826629"),
        ],
        [
            KB(m('Redeem Code'), style="primary", icon_custom_emoji_id="5938413566624272793"),
            KB(m('Premium Access'), style="success", icon_custom_emoji_id="6323399149249109357"),
        ],
    ]
    if uid in ADMINS:
        buttons.append([KB(m('Admin Panel'), style="danger")])
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True, one_time_keyboard=False)

def search_keyboard():
    return ReplyKeyboardMarkup([
        [KB(f"{E_PHONE} {m('Search Number')}", style="primary"), KB(f"{E_FAMILY} {m('Family')}", style="primary")],
        [KB(f"{E_TG} {m('Telegram to Num')}", style="primary")],
        [KB(f"🏡 {m('Home')}", style="success")],
    ], resize_keyboard=True)

def cancel_keyboard():
    return ReplyKeyboardMarkup(
        [[KB(f"🏡 {m('Home')}", style="danger")]],
        resize_keyboard=True
    )

def plan_keyboard():
    return ReplyKeyboardMarkup([
        [KB(f"🎄 {m('1 Day')} — Rs.5", style="primary")],
        [KB(f"😎 {m('1 Week')} — Rs.19", style="success")],
        [KB(f"🗓 {m('2 Weeks')} — Rs.35", style="success")],
        [KB(f"👑 {m('permanet unlimited')} — Rs.299", style="danger")],
        [KB(f"🏡 {m('Home')}", style="danger")],
    ], resize_keyboard=True)

def admin_keyboard():
    return ReplyKeyboardMarkup([
        [KB(f"{E_BROAD} {m('Broadcast')}", style="success"),      KB(f"{E_USERS} {m('Total Users')}", style="primary")],
        [KB(f"➕ {m('Add Balance')}", style="success"),            KB(f"➖ {m('Remove Balance')}", style="primary")],
        [KB(f"🔒 {m('Secure Number')}", style="success"),          KB(f"🔓 {m('Unsecure Number')}", style="primary")],
        [KB(f"👉 {m('Add Admin')}", style="success"),              KB(f"🗑 {m('Remove Admin')}", style="primary")],
        [KB(f"📡 {m('Add Channel')}", style="success"),            KB(f"❌ {m('Remove Channel')}", style="primary")],
        [KB(f"📞 {m('Add Phone Api')}", style="success"),          KB(f"🗑️ {m('Remove Phone Api')}", style="primary")],
        [KB(f"{E_FAMILY} {m('Add Family Api')}", style="success"), KB(f"🗑️ {m('Remove Family Api')}", style="primary")],
        [KB(f"{E_TG} {m('Add Tg Api')}", style="success"),         KB(f"🗑️ {m('Remove Tg Api')}", style="primary")],
        [KB(f"{E_GIFT} {m('Create Gift Code')}", style="danger")],
        [KB(f"🏡 {m('Home')}", style="danger")],
    ], resize_keyboard=True)

# ── FORMATTING HELPERS ─────────────────────────────────────────────────────
def format_number_response(data_json, query_number):
    """Format the number API response into the requested stylish template."""
    result = data_json.get("result", {})
    data_list = result.get("data", [])
    total_records = result.get("total_records", len(data_list))
    dev = data_json.get("developer", "@LUFFY_497 ⚡")
    
    if not data_list:
        return BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>")
    
    # Build header
    header = BQ(
        f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n"
        f"📱 {m('NUMBER INFO')}\n"
        f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n\n"
        f"├<tg-emoji emoji-id='6239790794719370356'>🔍</tg-emoji> {m('Query')}   : {query_number}\n"
        f"└<tg-emoji emoji-id='6138914494111291882'>🤩</tg-emoji> {m('Records')} : {total_records} {m('Found')} | {m('Page')} 1/1\n"
    )
    
    # Build each record
    pages = []
    current_page = header
    page_num = 1
    record_count = 0
    for idx, record in enumerate(data_list, start=1):
        name = record.get("NAME", "N/A")
        mobile = record.get("MOBILE", "N/A")
        circle = record.get("circle", "N/A")
        aadhar = record.get("id", "N/A")
        address = record.get("ADDRESS", "N/A")
        
        record_block = BQ(
            f"\n━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<tg-emoji emoji-id='6138914494111291882'>🤩</tg-emoji> {m('Record')} {idx}/{total_records} \n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"├<tg-emoji emoji-id='6122805733936342496'>👤</tg-emoji> {m('Name')}       : {name}\n"
            f"├<tg-emoji emoji-id='5406809207947142040'>📲</tg-emoji> {m('Mobile')}     : {mobile}\n"
            f"├<tg-emoji emoji-id='6311945429248382834'>🛜</tg-emoji> {m('Operator')}   : {circle}\n"
            f"├<tg-emoji emoji-id='6323399149249109357'>💎</tg-emoji> {m('Aadhar')}     : {aadhar}\n"
            f"├<tg-emoji emoji-id='5416041192905265756'>🏡</tg-emoji> {m('Address')}    : {address}\n"
        )
        
        # Check length
        if len(current_page) + len(record_block) > 3900:
            # add footer to current page and start new
            footer = BQ(
                f"\n<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n├ {m('Developer')} : {dev}\n<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>"
            )
            pages.append(current_page + footer)
            page_num += 1
            current_page = BQ(
                f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n"
                f"📱 {m('NUMBER INFO')} ({m('Page')} {page_num})\n"
                f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n\n"
                f"├<tg-emoji emoji-id='6239790794719370356'>🔍</tg-emoji> {m('Query')}   : {query_number}\n"
                f"└<tg-emoji emoji-id='6138914494111291882'>🤩</tg-emoji> {m('Records')} : {total_records} {m('Found')} | {m('Page')} {page_num}/1\n"
            )
            # add record_block to new page
            current_page += record_block
        else:
            current_page += record_block
    
    # Add final footer
    footer = BQ(
        f"\n<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n├ {m('Developer')} : {dev}\n<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>"
    )
    pages.append(current_page + footer)
    
    return pages  # list of strings for each page

def format_tg_response(data_json, query):
    """Format TG to Number API response."""
    result = data_json.get("result", {})
    if not result.get("success", False):
        return BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>")
    dev = data_json.get("developer", "@LUFFY_497 ⚡")
    number = result.get("number", "N/A")
    tg_id = result.get("tg_id", "N/A")
    username = result.get("username", query)
    country = result.get("country", "N/A")
    country_code = result.get("country_code", "N/A")
    
    output = BQ(
        f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n"
        f"✈️ {m('TELEGRAM TO NUMBER')}\n"
        f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>\n\n"
        f"├<tg-emoji emoji-id='6239790794719370356'>🔍</tg-emoji> {m('Query')}   : {query}\n"
        f"└<tg-emoji emoji-id='6138914494111291882'>🤩</tg-emoji> {m('Record')}  : {m('Found')}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"├🆔 {m('Telegram ID')} : {tg_id}\n"
        f"├<tg-emoji emoji-id='6122805733936342496'>👤</tg-emoji> {m('Username')}    : {username}\n"
        f"├📱 {m('Phone')}       : {number}\n"
        f"├🌐 {m('Country')}     : {country} ({country_code})\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"├ {m('Developer')} : {dev}\n"
        f"<tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji><tg-emoji emoji-id='6316321369562814897'>➖</tg-emoji>"
    )
    return output

# ── FORCE JOIN ────────────────────────────────────────────────────────────────
async def is_member(bot, uid, channel):
    try:
        member = await bot.get_chat_member(channel, uid)
        return member.status not in ["left", "kicked"]
    except: return False

async def check_force_join(update, context):
    uid = update.effective_user.id
    not_joined = []
    for ch in FORCE_CHANNELS:
        if not await is_member(context.bot, uid, ch):
            not_joined.append(ch)
    return not_joined

async def send_force_join(update, context, not_joined):
    buttons = [[IKB(
        f"join",
        style="primary",
        url=f"https://t.me/{ch.lstrip('@')}")] for ch in not_joined]
    buttons.append([IKB(f" verify ✔️", style="success", callback_data="check_join")])
    
    # Updated force join message as per screenshot format
    txt = BQ(
        f"<tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji>\n"
        f"<tg-emoji emoji-id='6158873829906063765'>🕞</tg-emoji> ᴊᴏɪɴ ʀᴇǫᴜɪʀᴇᴅ! <tg-emoji emoji-id='6158690786989844701'>👤</tg-emoji>\n"
        f"<tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji>\n\n"
        f"<tg-emoji emoji-id='6133910874391322379'>👉</tg-emoji> ʙᴏᴛ ᴜꜱᴇ ᴋᴀʀɴᴇ ᴋᴇ ʟɪʏᴇ\n\n"
        f"<tg-emoji emoji-id='6158903873202297860'>🤖</tg-emoji> ɴᴇᴇᴄʜᴇ ᴅɪʏᴇ ɢᴀʏᴇ ꜱᴀᴀʀᴇ ᴄʜᴀɴɴᴇʟꜱ ᴊᴏɪɴ ᴋᴀʀɴᴀ ᴢᴀʀᴏᴏʀɪ ʜᴀɪ.\n\n"
        + "\n".join(f"<tg-emoji emoji-id='6133910874391322379'>👉</tg-emoji> {ch}" for ch in not_joined) +
        f"\n\n<tg-emoji emoji-id='6071022434234930063'>✅</tg-emoji> ᴊᴏɪɴ ᴋᴀʀɴᴇ ᴋᴇ ʙᴀᴀᴅ ᴠᴇʀɪꜰʏ ᴅᴀʙᴀᴏ.\n\n"
        f"<tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji><tg-emoji emoji-id='6307665627481903641'>➖</tg-emoji>\n"
        f"<tg-emoji emoji-id='4958900559139570572'>👨‍💻</tg-emoji> ᴏᴡɴᴇʀ : @LUFFY_497"
    )
    kb = InlineKeyboardMarkup(buttons)
    try:
        await update.effective_message.reply_video(
            video="https://t.me/photo_for_bot09/5",
            caption=txt, reply_markup=kb, parse_mode="HTML")
    except:
        await update.effective_message.reply_text(txt, reply_markup=kb, parse_mode="HTML")

# ── SEND MAIN MENU ────────────────────────────────────────────────────────────
async def send_menu(update, context):
    user = update.effective_user
    if update.effective_chat.type != "private":
        return
    ensure_user(user.id, user.username or user.first_name)
    not_joined = await check_force_join(update, context)
    if not_joined:
        await send_force_join(update, context, not_joined); return

    context.user_data.clear()
    kb = main_keyboard(user.id)
    E_BAR = "<tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji>" * 12
    msg = BQ(
        f"{E_BAR}\n"
        f"<tg-emoji emoji-id='6122954593207853337'>✨</tg-emoji> <b>{m('Welcome To Our Information Bot')}</b>\n"
        f"{E_BAR}\n\n"
        f"<tg-emoji emoji-id='5773659712071409251'>🤩</tg-emoji> {m('Hey')} {m(user.first_name)}\n\n"
        f"<tg-emoji emoji-id='6321227390445951566'>😀</tg-emoji> {m('Your Dashboard')} !!\n"
        f"━━━━━━━━━━━━━━━\n"
        f"│ <tg-emoji emoji-id='5938413566624272793'>🎮</tg-emoji> {m('Daily Spin')}  » +2 {m('Free')}\n"
        f"│ <tg-emoji emoji-id='5359335770488340137'>🧸</tg-emoji> {m('Status')}     » <tg-emoji emoji-id='6147464060305676048'>😎</tg-emoji> {m('Free User')}\n"
        f"━━━━━━━━━━━━━━━\n\n"
        f"{m('Use button for info.')}\n"
        f"{E_BAR}\n"
        f"<tg-emoji emoji-id='6010253654928397236'>🔥</tg-emoji> {m('Dev')} » @LUFFY_497 <tg-emoji emoji-id='6242081133274600789'>✅</tg-emoji>\n"
        f"{E_BAR}"
    )
    try:
        await update.effective_message.reply_photo(
            photo=PHOTO_URL, caption=msg, reply_markup=kb, parse_mode="HTML")
    except Exception as e:
        logger.error(f"send_menu photo failed: {e}")
        try:
            await update.effective_message.reply_text(msg, reply_markup=kb, parse_mode="HTML")
        except Exception as e2:
            logger.error(f"send_menu text fallback failed: {e2}")

    # ── NEW USER: WELCOME BONUS + ADMIN NOTIFICATION (once, after force join completes) ──
    # Runs AFTER the user's menu reply so a notify/DB error never blocks the user's reply.
    try:
        if not is_notified(user.id):
            mark_notified(user.id)
            update_balance(user.id, 5)
            uname = f"@{user.username}" if user.username else m("No Username")
            for admin_id in ADMINS:
                try:
                    await context.bot.send_message(
                        admin_id,
                        BQ(
                            f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> <b>{m('New User Joined!')}</b>\n\n"
                            f"{LINE}\n"
                            f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Name')}: {user.full_name}\n"
                            f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Username')}: {uname}\n"
                            f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('User ID')}: <code>{user.id}</code>\n"
                            f"{LINE}"
                        ),
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"admin notify failed for {admin_id}: {e}")
    except Exception as e:
        logger.error(f"welcome bonus/notify block failed: {e}")

# ── /START ────────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat

    if chat.type in ("group", "supergroup"):
        await update.effective_message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6156937559864778682'>👋</tg-emoji> <b>{m('Luffy Osient Bot')}</b>\n\n"
                f"{LINE}\n"
                f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('Bot added to group successfully!')}\n"
                f"<tg-emoji emoji-id='6159208403563454586'>💬</tg-emoji> {m('Start me in private to use all features')}:\n"
                f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> @{(await context.bot.get_me()).username}\n"
                f"{LINE}"
            ),
            parse_mode="HTML"
        )
        return

    ensure_user(user.id, user.username or user.first_name)
    if context.args:
        ref = context.args[0]
        if ref.isdigit() and int(ref) != user.id:
            conn = sqlite3.connect("bot.db")
            c = conn.cursor()
            c.execute("SELECT referred_by FROM users WHERE user_id=?", (user.id,))
            row = c.fetchone()
            if row and row[0] is None:
                c.execute("UPDATE users SET referred_by=? WHERE user_id=?", (int(ref), user.id))
                conn.commit()
                update_balance(int(ref), 3)
                try:
                    await context.bot.send_message(int(ref),
                        BQ(
                            f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> <b>{m('New Referral!')}</b>\n\n"
                            f"{LINE}\n"
                            f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('Someone joined via your link!')}\n"
                            f"🤑 {m('+3 Points Added!')}\n"
                            f"{LINE}"
                        ), parse_mode="HTML")
                except: pass
            conn.close()
    await send_menu(update, context)

# ── GROUP ADDED HANDLER ───────────────────────────────────────────────────────
async def group_added(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot_user = await context.bot.get_me()
    if update.message.new_chat_members:
        for member in update.message.new_chat_members:
            if member.id == bot_user.id:
                await update.message.reply_text(
                    BQ(
                        f"╔══════════════════════╗\n"
                        f"║  🤖 <b>LUFFY OSIENT BOT</b>  ║\n"
                        f"╚══════════════════════╝\n\n"
                        f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>Bot Group mein Add Ho Gaya!</b>\n\n"
                        f"━━━━━━━━━━━━━━━━━━━━━\n"
                        f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>GROUP COMMANDS</b>\n"
                        f"━━━━━━━━━━━━━━━━━━━━━\n"
                        f"\n"
                        f"<tg-emoji emoji-id='6159161068728885766'>📱</tg-emoji> <b>Number Search:</b>\n"
                        f"┗━ <code>/search 9876543210</code>\n\n"
                        f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> <b>Family Search:</b>\n"
                        f"┗━ <code>/family 123456789012</code>\n\n"
                        f"━━━━━━━━━━━━━━━━━━━━━\n"
                        f"<tg-emoji emoji-id='6159208403563454586'>💬</tg-emoji> <b>Private Chat (Full Features):</b>\n"
                        f"┗━ 👉 @{bot_user.username}\n"
                        f"━━━━━━━━━━━━━━━━━━━━━\n"
                        f"\n⚡ <i>Powered by Luffy Bot</i>"
                    ),
                    parse_mode="HTML"
                )

# ── INLINE APPROVE/REJECT (for admin payment buttons) ─────────────────────────
async def inline_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = update.effective_user
    data = query.data

    if data == "check_join":
        not_joined = await check_force_join(update, context)
        if not_joined:
            await query.answer(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Please join first!')}", show_alert=True); return
        try: await query.message.delete()
        except: pass
        await send_menu(update, context); return

    if data.startswith("approve_"):
        if user.id not in ADMINS: return
        pay_id = int(data.split("_")[1])
        conn = sqlite3.connect("bot.db")
        c = conn.cursor()
        c.execute("SELECT user_id, plan FROM payments WHERE id=?", (pay_id,))
        row = c.fetchone()
        if row:
            uid, plan_name = row
            plan_days = {"1 Day": 1, "1 Week": 7, "2 Weeks": 14, "permanet unlimited": 3650}
            days = plan_days.get(plan_name, 1)
            set_premium(uid, days)
            c.execute("UPDATE payments SET status='approved' WHERE id=?", (pay_id,))
            conn.commit()
            try:
                await context.bot.send_message(uid,
                    BQ(
                        f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Payment Approved!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6156660766402421161'>⭐</tg-emoji> {m('Premium Activated!')}\n"
                        f"📦 {m('Plan')}: <b>{m(plan_name)}</b>\n"
                        f"🔥 {m('Enjoy Unlimited Search!')}\n"
                        f"{LINE}"
                    ), parse_mode="HTML")
            except: pass
            try:
                old = query.message.caption or query.message.text or ""
                new_text = old + f"\n\n{LINE}\n✅ <b>APPROVED by Admin</b>"
                if query.message.caption:
                    await query.message.edit_caption(new_text, parse_mode="HTML")
                else:
                    await query.message.edit_text(new_text, parse_mode="HTML")
            except: pass
        conn.close()

    elif data.startswith("reject_"):
        if user.id not in ADMINS: return
        pay_id = int(data.split("_")[1])
        conn = sqlite3.connect("bot.db")
        c = conn.cursor()
        c.execute("SELECT user_id FROM payments WHERE id=?", (pay_id,))
        row = c.fetchone()
        if row:
            uid = row[0]
            c.execute("UPDATE payments SET status='rejected' WHERE id=?", (pay_id,))
            conn.commit()
            try:
                await context.bot.send_message(uid,
                    BQ(
                        f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Payment Rejected!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('Payment not verified.')}\n"
                        f"<tg-emoji emoji-id='6159208403563454586'>💬</tg-emoji> {m('Contact admin for help.')}\n"
                        f"{LINE}"
                    ), parse_mode="HTML")
            except: pass
            try:
                old = query.message.caption or query.message.text or ""
                new_text = old + f"\n\n{LINE}\n❌ <b>REJECTED by Admin</b>"
                if query.message.caption:
                    await query.message.edit_caption(new_text, parse_mode="HTML")
                else:
                    await query.message.edit_text(new_text, parse_mode="HTML")
            except: pass
        conn.close()

# ── MESSAGE HANDLER ───────────────────────────────────────────────────────────
async def msg_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat
    text = (update.message.text or "").strip()

    # Group: search support
    if chat.type in ("group", "supergroup"):
        bot_user = await context.bot.get_me()
        if text in ["/start", f"/start@{bot_user.username}"]:
            await update.message.reply_text(
                BQ(
                    f"╔══════════════════════╗\n"
                    f"║  🤖 <b>LUFFY OSIENT BOT</b>  ║\n"
                    f"╚══════════════════════╝\n\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>GROUP COMMANDS</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"\n"
                    f"<tg-emoji emoji-id='6159161068728885766'>📱</tg-emoji> <b>Number Search:</b>\n"
                    f"┗━ <code>/search 9876543210</code>\n\n"
                    f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> <b>Family Search:</b>\n"
                    f"┗━ <code>/family 123456789012</code>\n\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"<tg-emoji emoji-id='6159208403563454586'>💬</tg-emoji> <b>Private Chat (Full Features):</b>\n"
                    f"┗━ 👉 @{bot_user.username}\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"\n⚡ <i>Powered by Luffy Bot</i>"
                ), parse_mode="HTML")
        return

    # Private chat only below
    ensure_user(user.id, user.username or user.first_name)
    not_joined = await check_force_join(update, context)
    if not_joined:
        await send_force_join(update, context, not_joined); return

    state = context.user_data.get("state")

    # ── HOME ──────────────────────────────────────────────────────────────────
    if text == f"🏡 {m('Home')}":
        await send_menu(update, context); return

    # ── MAIN MENU BUTTONS ─────────────────────────────────────────────────────
    if not state:
        if text == f"🔍 {m('Search')}":
            msg = BQ(
                f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>{m('Search Menu')}</b>\n\n"
                f"{LINE}\n"
                f"<tg-emoji emoji-id='6159161068728885766'>📱</tg-emoji> {m('Search Number')} — {m('Single number info')}\n"
                f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> {m('Search Family')} — {m('Full family details')}\n"
                f"<tg-emoji emoji-id='6156937559864778682'>✈️</tg-emoji> {m('Telegram to Num')} — {m('Get phone from TG ID/username')}\n"
                f"{LINE}\n\n"
                f"👇 {m('Choose an option below')}"
            )
            try:
                await update.message.reply_photo(
                    photo=PHOTO_URL, caption=msg,
                    reply_markup=search_keyboard(), parse_mode="HTML")
            except:
                await update.message.reply_text(msg, reply_markup=search_keyboard(), parse_mode="HTML")

        elif text == m('Number Info'):
            context.user_data["state"] = WAITING_NUMBER
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji>\n"
                    f"<tg-emoji emoji-id='5465169893580086142'>📞</tg-emoji> <b>𝗡𝗨𝗠𝗕𝗘𝗥 𝗜𝗡𝗙𝗢</b>\n"
                    f"<tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji>\n\n"
                    f"<tg-emoji emoji-id='5258362837411045098'>👤</tg-emoji> {m('Send 10-digit mobile number')}\n"
                    f"{m('Example')}: 9876543210\n\n"
                    f"<tg-emoji emoji-id='5472146462362048818'>💡</tg-emoji> {m('Tip')}: {m('With or without +91')}\n\n"
                    f"<tg-emoji emoji-id='5224257782013769471'>💰</tg-emoji> {m('Total Point')} :- 2 {m('Point')}\n"
                    f"<tg-emoji emoji-id='6255767342916045646'>🔌</tg-emoji> {m('Search Cost')} :- 1 {m('Point')}\n\n"
                    f"<tg-emoji emoji-id='6204263190319081111'>💀</tg-emoji> {m('bot made by')} : @LUFFY_49 <tg-emoji emoji-id='6147565374289220368'>😎</tg-emoji>"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == m('Adhar To Fam'):
            context.user_data["state"] = WAITING_AADHAR_NUMBER
            context.user_data["family_search"] = True
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji>\n"
                    f"<tg-emoji emoji-id='4976699023873278786'>🪪</tg-emoji> <b>𝗔𝗔𝗗𝗛𝗔𝗥 𝗧𝗢 𝗙𝗔𝗠</b>\n"
                    f"<tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➿</tg-emoji>\n\n"
                    f"<tg-emoji emoji-id='5258362837411045098'>📩</tg-emoji> {m('12-digit Aadhar number bhejo')}\n"
                    f"{m('Example')}: 123456789012\n\n"
                    f"<tg-emoji emoji-id='5224257782013769471'>🌟</tg-emoji> {m('Total Point')} :- 0 {m('Point')}\n"
                    f"<tg-emoji emoji-id='6255767342916045646'>💰</tg-emoji> {m('Search Cost')} :- 1 {m('Point')}\n\n"
                    f"<tg-emoji emoji-id='6204263190319081111'>🤖</tg-emoji> {m('bot made by')} : @LUFFY_49 <tg-emoji emoji-id='6147565374289220368'>✅</tg-emoji>"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == m('Telegram to Num'):
            context.user_data["state"] = WAITING_TG_INPUT
            row = get_user(user.id)
            bal = row[2] if row else 0
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji>\n"
                    f"<tg-emoji emoji-id='5188217332748527444'>⭐</tg-emoji> <b>𝗧𝗚 𝗨𝗦𝗘𝗥 𝗧𝗢 𝗡𝗨𝗠𝗕𝗘𝗥</b>\n"
                    f"<tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji><tg-emoji emoji-id='6329854094252970694'>➖</tg-emoji>\n\n"
                    f"<tg-emoji emoji-id='5258362837411045098'>👤</tg-emoji> {m('Send @username ya TG ID')}\n"
                    f"{m('Example')}: @durov {m('ya')} 123456789\n\n"
                    f"<tg-emoji emoji-id='5472146462362048818'>💡</tg-emoji> {m('Tip')}: {m('You can find anyones user id using')} @userinfobot\n\n"
                    f"<tg-emoji emoji-id='5224257782013769471'>💰</tg-emoji>{m('Total Point')} :- {bal} {m('Point')}\n"
                    f"<tg-emoji emoji-id='6255767342916045646'>🔌</tg-emoji> {m('Search Cost')} :- 1 {m('Point')}\n\n"
                    f"<tg-emoji emoji-id='6204263190319081111'>💀</tg-emoji> {m('bot made by')} : @LUFFY_49 <tg-emoji emoji-id='6147565374289220368'>😎</tg-emoji>"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == m('Check Balance'):
            row = get_user(user.id)
            bal = row[2] if row else 0
            days = premium_days_left(user.id)
            prem = f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m(str(days) + ' Days Left')}" if days > 0 else f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Not Premium')}"
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> <b>{m('Your Balance')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('User ID')}: {user.id}\n"
                    f"💵 {m('Balance')}: <b>{bal} {m('Points')}</b>\n"
                    f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> {m('Premium')}: {prem}\n"
                    f"{LINE}"
                ),
                reply_markup=main_keyboard(user.id), parse_mode="HTML")

        elif text == m('Refer & Earn'):
            me = await context.bot.get_me()
            ref_link = f"https://t.me/{me.username}?start={user.id}"
            row = get_user(user.id)
            bal = row[2] if row else 0
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> <b>{m('Refer & Earn')}</b>\n\n"
                    f"{LINE}\n"
                    f"🤑 {m('Earn')} <b>3 {m('Points')}</b> {m('per referral!')}\n\n"
                    f"🔗 {m('Your Referral Link')}:\n"
                    f"{ref_link}\n\n"
                    f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Total Balance')}: <b>{bal} {m('Points')}</b>\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159169740267855509'>🔔</tg-emoji> {m('Share & Earn!')}"
                ),
                reply_markup=main_keyboard(user.id), parse_mode="HTML")

        elif text == f"❓ {m('Help')}":
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6158951427080199970'>❓</tg-emoji> <b>{m('How To Use Bot')}</b>\n\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>{m('Search Number')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Send 10 digit number')}\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('No +91 | No Spaces')}\n\n"
                    f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> <b>{m('Family Search')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Send 12 digit Aadhar number')}\n\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>✈️</tg-emoji> <b>{m('Telegram to Num')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Send @username or numeric ID')}\n\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> <b>{m('Balance')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Check points & premium status')}\n\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> <b>{m('Refer & Earn')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Share link = +3 points per join')}\n\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6159121997411395585'>🎉</tg-emoji> <b>{m('Daily Bonus')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Claim 2 points every 24 hours')}\n\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6159155528221072436'>🎁</tg-emoji> <b>{m('Claim Gift')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Enter gift code from admin')}\n\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6156660766402421161'>⭐</tg-emoji> <b>{m('Buy Premium')}</b>\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Unlimited search access')}\n\n"
                    f"{LINE}"
                ),
                reply_markup=main_keyboard(user.id), parse_mode="HTML")

        elif text == m('Daily Bonus'):
            row = get_user(user.id)
            last_bonus = row[5] if row else None
            now = datetime.now()
            can_claim = True; hrs = 0; mins = 0
            if last_bonus:
                try:
                    last_dt = datetime.fromisoformat(last_bonus)
                    diff = (now - last_dt).total_seconds()
                    if diff < 86400:
                        can_claim = False
                        rem = 86400 - diff
                        hrs = int(rem // 3600); mins = int((rem % 3600) // 60)
                except: pass
            if can_claim:
                conn = sqlite3.connect("bot.db")
                c = conn.cursor()
                c.execute("UPDATE users SET balance=balance+2, last_bonus=? WHERE user_id=?",
                          (now.isoformat(), user.id))
                conn.commit(); conn.close()
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6159121997411395585'>🎉</tg-emoji> <b>{m('Daily Bonus Claimed!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('+2 Points Added!')}\n"
                        f"<tg-emoji emoji-id='6159169740267855509'>🔔</tg-emoji> {m('Come back in 24 hours!')}\n"
                        f"{LINE}"
                    ),
                    reply_markup=main_keyboard(user.id), parse_mode="HTML")
            else:
                await update.message.reply_text(
                    BQ(
                        f"⏳ <b>{m('Already Claimed!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('Next bonus in')}: <b>{m(str(hrs))}h {m(str(mins))}m</b>\n"
                        f"{LINE}"
                    ),
                    reply_markup=main_keyboard(user.id), parse_mode="HTML")

        elif text == m('Redeem Code'):
            context.user_data["state"] = WAITING_GIFT_CODE
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159155528221072436'>🎁</tg-emoji> <b>{m('Claim Gift Code')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> {m('Enter your gift code')}:\n"
                    f"{LINE}"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == m('Premium Access'):
            context.user_data["state"] = WAITING_PLAN_SELECT
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156660766402421161'>⭐</tg-emoji> <b>{m('Buy Premium')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159223405884219526'>✨</tg-emoji> <b>{m('Premium Benefits')}:</b>\n\n"
                    f"⚡ {m('UNLIMITED SEARCH')}\n"
                    f"🔥 {m('INSTANT RESULTS')}\n"
                    f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('NO DELAY')}\n"
                    f"🌐 {m('24/7 WORKING ON BOT')}\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> <b>{m('Choose Your Plan Dear')}:</b>"
                ),
                reply_markup=plan_keyboard(), parse_mode="HTML")

        elif text == m('Admin Panel'):
            if user.id not in ADMINS:
                await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Access Denied!')}")); return
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159118767595986018'>⚙️</tg-emoji> <b>{m('Admin Panel')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6138914494111291882'>🤩</tg-emoji> {m('Welcome Admin!')} 👑\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")

        # ── ADMIN BUTTONS ──────────────────────────────────────────────────
        elif text == f"📢 {m('Broadcast')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_BROADCAST
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6159069693299662043'>📢</tg-emoji> {m('Send broadcast message')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"👥 {m('Total Users')}" and user.id in ADMINS:
            total = get_total_users()
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6159105792499785038'>👥</tg-emoji> <b>{m('Total Users')}: {total}</b>"),
                reply_markup=admin_keyboard(), parse_mode="HTML")

        elif text == f"➕ {m('Add Balance')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_ADD_BAL_ID
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6287149066925121984'>➕</tg-emoji> {m('Send User ID')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"➖ {m('Remove Balance')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_REM_BAL_ID
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6287149066925121984'>➖</tg-emoji> {m('Send User ID')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"{E_GIFT} {m('Create Gift Code')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_GIFT_CODE_C
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> {m('Send gift code text')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"🔒 {m('Secure Number')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_SECURE_NUM
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6158957891005980158'>🔒</tg-emoji> {m('Send number to protect')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"🔓 {m('Unsecure Number')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_UNSECURE_NUM
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6158957891005980158'>🔓</tg-emoji> {m('Send number to unprotect')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"👉 {m('Add Admin')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_ADD_ADMIN
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('Send User ID to add as admin')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"📡 {m('Add Channel')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_ADD_CHANNEL
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6158774792255184370'>📡</tg-emoji> {m('Send channel username e.g. @channel')}:"),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"❌ {m('Remove Channel')}" and user.id in ADMINS:
            if len(FORCE_CHANNELS) == 0:
                await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('No channels added!')}"), reply_markup=admin_keyboard(), parse_mode="HTML")
            else:
                ch_list = "\n".join(f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {ch}" for ch in FORCE_CHANNELS)
                context.user_data["state"] = WAITING_REM_CHANNEL
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Remove Channel')}</b>\n\n{LINE}\n{m('Current Channels')}:\n{ch_list}\n\n{LINE}\n{m('Send channel username to remove')}:"
                    ),
                    reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"🗑 {m('Remove Admin')}" and user.id in ADMINS:
            admin_list = "\n".join(f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {a}" for a in ADMINS if a != ADMIN_ID)
            if not admin_list:
                await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('No extra admins added!')}"), reply_markup=admin_keyboard(), parse_mode="HTML")
            else:
                context.user_data["state"] = WAITING_REM_ADMIN
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6159076625376876979'>🗑</tg-emoji> <b>{m('Remove Admin')}</b>\n\n{LINE}\n{m('Current Admins')}:\n{admin_list}\n\n{LINE}\n{m('Send User ID to remove')}:"
                    ),
                    reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"📞 {m('Add Phone Api')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_ADD_PHONE_API
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159161068728885766'>📞</tg-emoji> <b>{m('Add Phone API')}</b>\n\n"
                    f"{LINE}\n"
                    f"🔗 {m('Current API')}:\n{API_CONFIG['phone']}\n\n"
                    f"{LINE}\n"
                    f"✏️ {m('Send new Phone API URL')}:"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"🗑️ {m('Remove Phone Api')}" and user.id in ADMINS:
            API_CONFIG["phone"] = "https://luffy-number-info-api.onrender.com/num?q="
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Phone API Reset!')}</b>\n\n"
                    f"{LINE}\n"
                    f"🔗 {m('Reset to default API')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")

        elif text == f"👨‍👩‍👧‍👦 {m('Add Family Api')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_ADD_FAMILY_API
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> <b>{m('Add Family API')}</b>\n\n"
                    f"{LINE}\n"
                    f"🔗 {m('Current API')}:\n{API_CONFIG['aadhar']}\n\n"
                    f"{LINE}\n"
                    f"✏️ {m('Send new Family API URL')}:"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"🗑️ {m('Remove Family Api')}" and user.id in ADMINS:
            API_CONFIG["aadhar"] = "https://ansh-apis.is-dev.org/api/free?aadhar="
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Family API Reset!')}</b>\n\n"
                    f"{LINE}\n"
                    f"🔗 {m('Reset to default API')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")

        elif text == f"✈️ {m('Add Tg Api')}" and user.id in ADMINS:
            context.user_data["state"] = WAITING_ADD_TG_API
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156937559864778682'>✈️</tg-emoji> <b>{m('Add TG API')}</b>\n\n"
                    f"{LINE}\n"
                    f"🔗 {m('Current API')}:\n{API_CONFIG['tg']}\n\n"
                    f"{LINE}\n"
                    f"✏️ {m('Send new TG API URL')}:"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")

        elif text == f"🗑️ {m('Remove Tg Api')}" and user.id in ADMINS:
            API_CONFIG["tg"] = "https://osint.invalidayushh.workers.dev/tg?key=free-hai&q="
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('TG API Reset!')}</b>\n\n"
                    f"{LINE}\n"
                    f"🔗 {m('Reset to default API')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")
        return

    # ── STATES ────────────────────────────────────────────────────────────────

    if state == WAITING_PLAN_SELECT:
        plans = {
            f"🎄 {m('1 Day')} — Rs.5":               ("1 Day",               1,    "Rs.5"),
            f"😎 {m('1 Week')} — Rs.19":             ("1 Week",              7,    "Rs.19"),
            f"🗓 {m('2 Weeks')} — Rs.35":            ("2 Weeks",             14,   "Rs.35"),
            f"👑 {m('permanet unlimited')} — Rs.299": ("permanet unlimited", 3650, "Rs.299"),
        }
        plan = plans.get(text)
        if plan:
            context.user_data["plan"] = plan
            context.user_data["state"] = WAITING_PAY_UTR
            await update.message.reply_text(
                BQ(
                    f"💳 <b>{m('Payment Details')}</b>\n\n"
                    f"{LINE}\n"
                    f"📦 {m('Plan')}: <b>{m(plan[0])}</b>\n"
                    f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Amount')}: <b>{plan[2]}</b>\n"
                    f"{LINE}\n\n"
                    f"<tg-emoji emoji-id='6159105792499785038'>🇮🇳</tg-emoji> {m('UPI ID')}:\n"
                    f"{UPI_ID}\n\n"
                    f"{LINE}\n"
                    f"📸 {m('After payment send Screenshot + UTR')}\n\n"
                    f"❗ {m('Send UTR number first')}:"
                ),
                reply_markup=cancel_keyboard(), parse_mode="HTML")
        elif text == f"🏡 {m('Home')}":
            await send_menu(update, context)
        return

    if state == WAITING_TG_INPUT:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        query = text.strip()
        prem = is_premium(user.id)
        if not prem:
            row = get_user(user.id)
            bal = row[2] if row else 0
            if bal < 1:
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('No Access!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('No balance & No premium')}\n"
                        f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Each search costs 1 point')}\n"
                        f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> {m('Or buy Premium for unlimited!')}\n"
                        f"{LINE}"
                    ),
                    reply_markup=main_keyboard(user.id), parse_mode="HTML"); return
            update_balance(user.id, -1)

        msg = await update.message.reply_text(BQ(f"✈️ {m('Searching TG data')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        await msg.edit_text(BQ(f"⚡ {m('Fetching details')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        await msg.edit_text(BQ(f"🌐 {m('Connecting to server')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{API_CONFIG['tg']}{query}", timeout=aiohttp.ClientTimeout(total=15)) as resp:
                    if resp.status == 200:
                        data_json = await resp.json()
                        await msg.delete()
                        if data_json.get("success", False):
                            formatted = format_tg_response(data_json, query)
                            await update.message.reply_text(formatted, reply_markup=main_keyboard(user.id), parse_mode="HTML")
                        else:
                            await update.message.reply_text(
                                BQ(
                                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('TG ID/username not found.')}\n{LINE}"
                                ),
                                reply_markup=main_keyboard(user.id), parse_mode="HTML")
                    else:
                        await msg.edit_text(
                            BQ(
                                f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('TG ID/username not found.')}\n{LINE}"
                            ),
                            parse_mode="HTML")
        except Exception as e:
            logger.error(f"TG API error: {e}")
            await msg.edit_text(
                BQ(
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('Server Error!')}</b>\n\n{LINE}\n{m('Try again later.')}\n{LINE}"
                ),
                parse_mode="HTML")
        return

    if state == WAITING_AADHAR_NUMBER:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        aadhar = text.strip().replace(" ", "").replace("-", "")
        if not aadhar.isdigit() or len(aadhar) != 12:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid Aadhar!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('Send exactly 12 digits')}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('No spaces | No letters')}\n"
                    f"{LINE}"
                ),
                reply_markup=main_keyboard(user.id), parse_mode="HTML"); return

        prem = is_premium(user.id)
        if prem:
            pass
        else:
            row = get_user(user.id)
            bal = row[2] if row else 0
            if bal < 1:
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('No Access!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('No balance & No premium')}\n"
                        f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Each search costs 1 point')}\n"
                        f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> {m('Or buy Premium for unlimited!')}\n"
                        f"{LINE}"
                    ),
                    reply_markup=main_keyboard(user.id), parse_mode="HTML"); return
            update_balance(user.id, -1)

        is_family = context.user_data.pop("family_search", False)
        msg = await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> {m('Searching Family Data')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        await msg.edit_text(BQ(f"⚡ {m('Fetching family details')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        await msg.edit_text(BQ(f"🌐 {m('Connecting to server')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{API_CONFIG['aadhar']}{aadhar}", timeout=aiohttp.ClientTimeout(total=15)) as resp:
                    if resp.status == 200:
                        data_json = await resp.json()
                        await msg.delete()
                        
                        if data_json.get("success"):
                            if is_family:
                                aadhar_num = aadhar
                                
                                result = BQ(
                                    f"╔═══════════════════════════╗\n"
                                    f"║  🇮🇳 <b>AADHAR CARD</b>        ║\n"
                                    f"╚═══════════════════════════╝\n\n"
                                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                                )
                                
                                for key, val in data_json.items():
                                    if key.lower() != 'success':
                                        display_key = key.replace('_', ' ').title()
                                        result += f"<tg-emoji emoji-id='6159198250260766065'>✉️</tg-emoji> <b>{display_key}:</b>\n<code>{val}</code>\n\n"
                                
                                result += f"━━━━━━━━━━━━━━━━━━━━━━━━━━"
                                await update.message.reply_text(result, reply_markup=main_keyboard(user.id), parse_mode="HTML")
                                
                            else:
                                pages = []
                                page_num = 1
                                current_page = BQ(
                                    f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>{m('Number Details')}</b> {m('(Page')} {page_num})\n\n"
                                    f"{LINE}\n"
                                )
                                
                                main_info = BQ(
                                    f"{m('Name')}: N/A\n"
                                    f"{m('Number')}: {aadhar}\n"
                                    f"{m('Alternative Number')}: N/A\n"
                                    f"{m('Father Name')}: N/A\n"
                                    f"{m('ID')}: {card.get('Ration Card ID', 'N/A')}\n"
                                    f"{m('Full Address')}: {card.get('Address', 'N/A')}\n\n"
                                    f"{LINE}\n\n"
                                    f"<b>{m('Family Members')}:</b>\n\n"
                                )
                                
                                current_page += main_info
                                
                                for idx, member in enumerate(members, 1):
                                    member_text = BQ(
                                        f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> <b>#{idx}</b> {member.get('member_name', 'N/A')}\n"
                                        f"   {m('Relation')}: {member.get('relationship', 'N/A')}\n"
                                        f"   {m('Gender')}: {member.get('gender', 'N/A')}\n"
                                        f"   {m('Aadhar')}: {member.get('uid_masked', 'N/A').replace('XXXX-XXXX-', '')}\n"
                                        f"   {m('eKYC')}: {member.get('ekyc_status', 'N/A')}\n\n"
                                    )
                                    
                                    if len(current_page) + len(member_text) > 3500:
                                        pages.append(current_page + f"{LINE}")
                                        page_num += 1
                                        current_page = BQ(
                                            f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>{m('Number Details')}</b> {m('(Page')} {page_num})\n\n"
                                            f"{LINE}\n"
                                            + member_text
                                        )
                                    else:
                                        current_page += member_text
                                
                                if current_page.strip():
                                    pages.append(current_page + f"{LINE}")
                                
                                for page in pages:
                                    await update.message.reply_text(page, reply_markup=main_keyboard(user.id), parse_mode="HTML")
                        else:
                            await msg.edit_text(
                                BQ(
                                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n"
                                    f"{LINE}\n"
                                    f"{m('Aadhar number not in database.')}\n"
                                    f"{LINE}"
                                ),
                                parse_mode="HTML")
                    else:
                        await msg.edit_text(
                            BQ(
                                f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('Aadhar number not in database.')}\n{LINE}"
                            ),
                            parse_mode="HTML")
        except Exception as e:
            logger.error(f"Aadhar API error: {e}")
            await msg.edit_text(
                BQ(
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('Server Error!')}</b>\n\n"
                    f"{LINE}\n{m('Try again later.')}\n{LINE}"
                ),
                parse_mode="HTML")
        return

    if state == WAITING_NUMBER:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        number = text.replace(" ", "").replace("+91", "").replace("-", "")
        if not number.isdigit() or len(number) != 10:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid Number!')}</b>\n\n"
                    f"{LINE}\n⚠️ {m('Send exactly 10 digits | No +91')}\n{LINE}"
                ),
                reply_markup=main_keyboard(user.id), parse_mode="HTML"); return

        protected = load_protected()
        if number in protected or f"+91{number}" in protected:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6158957891005980158'>🔒</tg-emoji> <b>{m('Protected Number!')}</b>\n\n"
                    f"{LINE}\n🛡️ {m('This number is protected by Owner')}\n{LINE}"
                ),
                reply_markup=main_keyboard(user.id), parse_mode="HTML"); return

        prem = is_premium(user.id)
        if not prem:
            row = get_user(user.id)
            bal = row[2] if row else 0
            if bal < 1:
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('No Access!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('No balance & No premium')}\n"
                        f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Each search costs 1 point')}\n"
                        f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> {m('Or buy Premium for unlimited!')}\n"
                        f"{LINE}"
                    ),
                    reply_markup=main_keyboard(user.id), parse_mode="HTML"); return
            update_balance(user.id, -1)

        msg = await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6239790794719370356'>🔍</tg-emoji> {m('Searching Number')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        await msg.edit_text(BQ(f"⚡ {m('Fetching data')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        await msg.edit_text(BQ(f"🌐 {m('Connecting to server')}..."), parse_mode="HTML")
        await asyncio.sleep(0.4)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{API_CONFIG['phone']}{number}", timeout=aiohttp.ClientTimeout(total=15)) as resp:
                    if resp.status == 200:
                        data_json = await resp.json()
                        await msg.delete()
                        if data_json.get("success", False):
                            pages = format_number_response(data_json, number)
                            if isinstance(pages, str):
                                await update.message.reply_text(pages, reply_markup=main_keyboard(user.id), parse_mode="HTML")
                            else:
                                for page in pages:
                                    await update.message.reply_text(page, reply_markup=main_keyboard(user.id), parse_mode="HTML")
                        else:
                            await update.message.reply_text(
                                BQ(
                                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('Number not in database.')}\n{LINE}"
                                ),
                                reply_markup=main_keyboard(user.id), parse_mode="HTML")
                    else:
                        await msg.edit_text(
                            BQ(
                                f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('Number not in database.')}\n{LINE}"
                            ),
                            parse_mode="HTML")
        except Exception as e:
            logger.error(f"Number API error: {e}")
            await msg.edit_text(
                BQ(
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('Server Error!')}</b>\n\n{LINE}\n{m('Try again later.')}\n{LINE}"
                ),
                parse_mode="HTML")

    elif state == WAITING_GIFT_CODE:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        code = text.upper()
        conn = sqlite3.connect("bot.db")
        c = conn.cursor()
        c.execute("SELECT per_amount, max_users FROM gift_codes WHERE code=?", (code,))
        row = c.fetchone()
        if not row:
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid Gift Code!')}</b>"),
                reply_markup=main_keyboard(user.id), parse_mode="HTML")
        else:
            per_amount, max_users = row
            c.execute("SELECT id FROM gift_claims WHERE code=? AND user_id=?", (code, user.id))
            already = c.fetchone()
            if already:
                await update.message.reply_text(
                    BQ(
                        f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Already Claimed!')}</b>\n\n{LINE}\n{m('You already used this code.')}\n{LINE}"
                    ),
                    reply_markup=main_keyboard(user.id), parse_mode="HTML")
            else:
                c.execute("SELECT COUNT(*) FROM gift_claims WHERE code=?", (code,))
                claimed_count = c.fetchone()[0]
                if claimed_count >= max_users:
                    await update.message.reply_text(
                        BQ(
                            f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Code Expired!')}</b>\n\n{LINE}\n{m('Max users limit reached.')}\n{LINE}"
                        ),
                        reply_markup=main_keyboard(user.id), parse_mode="HTML")
                else:
                    c.execute("INSERT INTO gift_claims (code, user_id, claimed_at) VALUES (?,?,?)",
                              (code, user.id, datetime.now().isoformat()))
                    conn.commit()
                    update_balance(user.id, per_amount)
                    remaining = max_users - claimed_count - 1
                    await update.message.reply_text(
                        BQ(
                            f"🎉 <b>{m('Gift Code Claimed!')}</b>\n\n"
                            f"{LINE}\n"
                            f"🤑 {m('+' + str(int(per_amount)) + ' Points Added!')}\n"
                            f"<tg-emoji emoji-id='6159105792499785038'>👥</tg-emoji> {m('Remaining slots')}: <b>{remaining}</b>\n"
                            f"{LINE}"
                        ),
                        reply_markup=main_keyboard(user.id), parse_mode="HTML")
        conn.close()

    elif state == WAITING_PAY_UTR:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data["utr"] = text
        context.user_data["state"] = WAITING_SCREENSHOT
        await update.message.reply_text(
            BQ(f"📸 <b>{m('Now send payment screenshot')}:</b>"),
            reply_markup=cancel_keyboard(), parse_mode="HTML")

    elif state == WAITING_BROADCAST and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        all_ids = get_all_user_ids()
        sent = 0
        for uid in all_ids:
            try:
                await context.bot.send_message(uid,
                    BQ(
                        f"<tg-emoji emoji-id='6159069693299662043'>📢</tg-emoji> <b>{m('Broadcast')}</b>\n\n{LINE}\n{text}\n{LINE}"
                    ), parse_mode="HTML")
                sent += 1
            except: pass
        await update.message.reply_text(
            BQ(f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('Sent to')} <b>{sent}</b> {m('users!')}"),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_ADD_BAL_ID and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data["tid"] = text
        context.user_data["state"] = WAITING_ADD_BAL_AMT
        await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6287149066925121984'>➕</tg-emoji> {m('Send amount to add')}:"), parse_mode="HTML")

    elif state == WAITING_ADD_BAL_AMT and user.id in ADMINS:
        context.user_data.pop("state", None)
        try:
            tid = int(context.user_data.pop("tid"))
            amt = float(text)
            update_balance(tid, amt)
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('Added')} <b>{amt}</b> {m('to')} {tid}"),
                reply_markup=admin_keyboard(), parse_mode="HTML")
        except:
            await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Error!')}"), parse_mode="HTML")

    elif state == WAITING_REM_BAL_ID and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data["tid"] = text
        context.user_data["state"] = WAITING_REM_BAL_AMT
        await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6287149066925121984'>➖</tg-emoji> {m('Send amount to remove')}:"), parse_mode="HTML")

    elif state == WAITING_REM_BAL_AMT and user.id in ADMINS:
        context.user_data.pop("state", None)
        try:
            tid = int(context.user_data.pop("tid"))
            amt = float(text)
            update_balance(tid, -amt)
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {m('Removed')} <b>{amt}</b> {m('from')} {tid}"),
                reply_markup=admin_keyboard(), parse_mode="HTML")
        except:
            await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Error!')}"), parse_mode="HTML")

    elif state == WAITING_GIFT_CODE_C and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        try:
            parts = text.strip().upper().split("--")
            if len(parts) != 2:
                raise ValueError
            max_users = int(parts[1].strip())
            left = parts[0].strip().split("-")
            if len(left) < 2:
                raise ValueError
            per_amount = float(left[-1])
            code = "-".join(left[:-1])
            conn = sqlite3.connect("bot.db")
            c = conn.cursor()
            c.execute("INSERT OR REPLACE INTO gift_codes (code, per_amount, max_users, created_at) VALUES (?,?,?,?)",
                      (code, per_amount, max_users, datetime.now().isoformat()))
            conn.commit(); conn.close()
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Gift Code Created!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6158989888512334518'>🎁</tg-emoji> {m('Code')}: {code}\n"
                    f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Per User Amount')}: <b>{int(per_amount)} {m('Points')}</b>\n"
                    f"<tg-emoji emoji-id='6159105792499785038'>👥</tg-emoji> {m('Max Users')}: <b>{max_users}</b>\n"
                    f"{LINE}\n\n"
                    f"📤 {m('Share this code with users')}!"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")
        except:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Wrong Format!')}</b>\n\n"
                    f"{LINE}\n"
                    f"✏️ {m('Correct format')}:\n"
                    f"GIFTNAME-AMOUNT--MAXUSERS\n\n"
                    f"📌 {m('Example')}:\n"
                    f"LUFFY-2--10\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_SECURE_NUM and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        num = text.strip().replace("+91", "").replace(" ", "")
        if not num.isdigit() or len(num) != 10:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid Number!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('Only 10 digits allowed')}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('No letters | No +91 | No spaces')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML"); return
        protected = load_protected()
        if num in protected:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('Already Secured!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6158957891005980158'>🔒</tg-emoji> {num}\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('This number is already in secured list')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML"); return
        add_protected(num)
        await update.message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6158957891005980158'>🔒</tg-emoji> <b>{m('Number Secured!')}</b>\n\n"
                f"{LINE}\n"
                f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {num} {m('added to protected list!')}\n"
                f"{LINE}"
            ),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_UNSECURE_NUM and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        remove_protected(text)
        await update.message.reply_text(
            BQ(f"<tg-emoji emoji-id='6158957891005980158'>🔓</tg-emoji> {text} {m('unprotected!')}"),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_ADD_ADMIN and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        num_only = text.strip()
        if not num_only.isdigit():
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid ID!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('Only numbers allowed')}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> {m('No letters | No spaces | No symbols')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML"); return
        new_admin = int(num_only)
        if new_admin in ADMINS:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('Already Admin!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {new_admin} {m('is already an admin')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML"); return
        ADMINS.add(new_admin)
        await update.message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Admin Added!')}</b>\n\n"
                f"{LINE}\n"
                f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {new_admin} {m('added as Admin!')}\n"
                f"{LINE}"
            ),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_ADD_CHANNEL and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        ch = text if text.startswith("@") else "@" + text
        FORCE_CHANNELS.append(ch)
        await update.message.reply_text(
            BQ(f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {ch} {m('added!')}"),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_REM_CHANNEL and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        ch = text if text.startswith("@") else "@" + text
        if ch.lower() == FORCE_CHANNEL.lower():
            await update.message.reply_text(
                BQ(
                    f"🛡️ <b>{m('Cannot Remove!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6156660766402421161'>⭐</tg-emoji> {ch}\n"
                    f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> {m('This is Master Channel')}\n"
                    f"{LINE}"
                ),
                reply_markup=admin_keyboard(), parse_mode="HTML")
        elif ch in FORCE_CHANNELS:
            FORCE_CHANNELS.remove(ch)
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {ch} {m('removed from force join!')}"),
                reply_markup=admin_keyboard(), parse_mode="HTML")
        else:
            await update.message.reply_text(
                BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Channel not found')}: {ch}"),
                reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_REM_ADMIN and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        try:
            rem_id = int(text.strip())
            if rem_id == ADMIN_ID:
                await update.message.reply_text(
                    BQ(
                        f"🛡️ <b>{m('Cannot Remove!')}</b>\n\n"
                        f"{LINE}\n"
                        f"<tg-emoji emoji-id='6156660766402421161'>⭐</tg-emoji> {rem_id}\n"
                        f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> {m('This is Master Owner')}\n"
                        f"{LINE}"
                    ),
                    reply_markup=admin_keyboard(), parse_mode="HTML")
            elif rem_id in ADMINS:
                ADMINS.remove(rem_id)
                await update.message.reply_text(
                    BQ(f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> {rem_id} {m('removed from admins!')}"),
                    reply_markup=admin_keyboard(), parse_mode="HTML")
            else:
                await update.message.reply_text(
                    BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('User not in admin list!')}"),
                    reply_markup=admin_keyboard(), parse_mode="HTML")
        except:
            await update.message.reply_text(BQ(f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> {m('Invalid ID!')}"), parse_mode="HTML")

    elif state == WAITING_ADD_PHONE_API and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        API_CONFIG["phone"] = text.strip()
        await update.message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Phone API Updated!')}</b>\n\n"
                f"{LINE}\n"
                f"🔗 {m('New API')}:\n{API_CONFIG['phone']}\n"
                f"{LINE}"
            ),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_ADD_FAMILY_API and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        API_CONFIG["aadhar"] = text.strip()
        await update.message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Family API Updated!')}</b>\n\n"
                f"{LINE}\n"
                f"🔗 {m('New API')}:\n{API_CONFIG['aadhar']}\n"
                f"{LINE}"
            ),
            reply_markup=admin_keyboard(), parse_mode="HTML")

    elif state == WAITING_ADD_TG_API and user.id in ADMINS:
        if text == f"🏡 {m('Home')}":
            await send_menu(update, context); return
        context.user_data.pop("state", None)
        API_CONFIG["tg"] = text.strip()
        await update.message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('TG API Updated!')}</b>\n\n"
                f"{LINE}\n"
                f"🔗 {m('New API')}:\n{API_CONFIG['tg']}\n"
                f"{LINE}"
            ),
            reply_markup=admin_keyboard(), parse_mode="HTML")

# ── PHOTO HANDLER ─────────────────────────────────────────────────────────────
async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if update.effective_chat.type != "private": return
    if context.user_data.get("state") != WAITING_SCREENSHOT: return
    context.user_data.pop("state", None)
    utr = context.user_data.pop("utr", "N/A")
    plan = context.user_data.get("plan", ("Unknown", 1, "?"))
    photo_fid = update.message.photo[-1].file_id

    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("INSERT INTO payments (user_id,plan,utr,screenshot_file_id,created_at) VALUES (?,?,?,?,?)",
              (user.id, plan[0], utr, photo_fid, datetime.now().isoformat()))
    pay_id = c.lastrowid
    conn.commit(); conn.close()

    caption = BQ(
        f"💳 <b>{m('New Payment Request')}</b>\n\n"
        f"{LINE}\n"
        f"<tg-emoji emoji-id='6156937559864778682'>👉</tg-emoji> {m('User')}: <a href='tg://user?id={user.id}'>{m(user.first_name)}</a>\n"
        f"🆔 {m('ID')}: {user.id}\n"
        f"📦 {m('Plan')}: <b>{m(plan[0])}</b>\n"
        f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> {m('Amount')}: <b>{plan[2]}</b>\n"
        f"🧾 {m('UTR')}: {utr}\n"
        f"{LINE}"
    )
    kb = InlineKeyboardMarkup([[
        IKB(f"✅ {m('Approve')}", style="success", callback_data=f"approve_{pay_id}"),
        IKB(f"❌ {m('Reject')}", style="danger", callback_data=f"reject_{pay_id}")
    ]])
    for admin_id in ADMINS:
        try:
            await context.bot.send_photo(admin_id, photo=photo_fid, caption=caption, reply_markup=kb, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Admin notify error: {e}")

    await update.message.reply_text(
        BQ(
            f"<tg-emoji emoji-id='6159223405884219526'>✅</tg-emoji> <b>{m('Payment Submitted!')}</b>\n\n"
            f"{LINE}\n"
            f"<tg-emoji emoji-id='6159169740267855509'>🔔</tg-emoji> {m('Admin will verify shortly.')}\n"
            f"⏳ {m('Please wait...')}\n"
            f"{LINE}"
        ),
        reply_markup=main_keyboard(user.id), parse_mode="HTML")


# ── GROUP SEARCH COMMANDS ────────────────────────────────────────────────────

async def _do_group_search(update, context, number, is_family=False):
    """Shared search logic for group /search and /family commands."""
    user = update.effective_user
    ensure_user(user.id, user.username or user.first_name)

    number = number.replace(" ", "").replace("+91", "").replace("-", "")
    expected_len = 12 if is_family else 10
    if not number.isdigit() or len(number) != expected_len:
        if is_family:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid Aadhar Number!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> 12 digit Aadhar bhejo | No spaces\n"
                    f"{LINE}"
                ), parse_mode="HTML")
        else:
            await update.message.reply_text(
                BQ(
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('Invalid Number!')}</b>\n\n"
                    f"{LINE}\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> 10 digit number bhejo | No +91 | No spaces\n"
                    f"{LINE}"
                ), parse_mode="HTML")
        return

    protected = load_protected()
    if number in protected or f"+91{number}" in protected:
        await update.message.reply_text(
            BQ(
                f"<tg-emoji emoji-id='6158957891005980158'>🔒</tg-emoji> <b>{m('Protected Number!')}</b>\n\n"
                f"{LINE}\n"
                f"🛡️ {m('This number is protected by Owner')}\n"
                f"{LINE}"
            ), parse_mode="HTML")
        return

    prem = is_premium(user.id)
    if not prem:
        row = get_user(user.id)
        bal = row[2] if row else 0
        if bal < 1:
            bot_user = await context.bot.get_me()
            await update.message.reply_text(
                BQ(
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>ACCESS DENIED</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>Balance ya Premium nahi hai!</b>\n\n"
                    f"<tg-emoji emoji-id='6158943747678674305'>💰</tg-emoji> Har search = <b>1 Point</b>\n"
                    f"<tg-emoji emoji-id='6287034086355639532'>👑</tg-emoji> Premium = <b>Unlimited Search</b>\n\n"
                    f"<tg-emoji emoji-id='6159161068728885766'>📱</tg-emoji> <b>Balance Add / Premium Lo:</b>\n"
                    f"┗━ 👉 @{bot_user.username}\n"
                    f"━━━━━━━━━━━━━━━━━━━━━"
                ), parse_mode="HTML")
            return
        update_balance(user.id, -1)

    icon = "👨‍👩‍👧‍👦" if is_family else "<tg-emoji emoji-id='6239790794719370356'>🔍</tg-emoji>"
    label = m("Family Search") if is_family else m("Number Search")
    api_url = API_CONFIG["aadhar"] if is_family else API_CONFIG["phone"]

    msg = await update.message.reply_text(BQ(f"{icon} {m('Searching')}..."), parse_mode="HTML")
    await asyncio.sleep(0.4)
    await msg.edit_text(BQ(f"⚡ {m('Fetching data')}..."), parse_mode="HTML")
    await asyncio.sleep(0.4)
    await msg.edit_text(BQ(f"🌐 {m('Connecting to server')}..."), parse_mode="HTML")
    await asyncio.sleep(0.4)

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{api_url}{number}", timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status == 200:
                    data_json = await resp.json()
                    await msg.delete()
                    
                    if is_family:
                        if not data_json.get("success"):
                            await update.message.reply_text(
                                BQ(
                                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('Aadhar number not in database.')}\n{LINE}"
                                ),
                                parse_mode="HTML")
                            return
                        
                        aadhar_num = number
                        
                        result = BQ(
                            f"╔═══════════════════════════╗\n"
                            f"║  🇮🇳 <b>AADHAR CARD</b>        ║\n"
                            f"╚═══════════════════════════╝\n\n"
                            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        )
                        
                        for key, val in data_json.items():
                            if key.lower() != 'success':
                                display_key = key.replace('_', ' ').title()
                                result += f"<tg-emoji emoji-id='6159198250260766065'>✉️</tg-emoji> <b>{display_key}:</b>\n<code>{val}</code>\n\n"
                        
                        result += (
                            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                            f"⚡ <i>Searched by: <a href='tg://user?id={user.id}'>{user.first_name}</a></i>"
                        )
                        await update.message.reply_text(result, parse_mode="HTML")

                    else:
                        if data_json.get("success", False):
                            pages = format_number_response(data_json, number)
                            if isinstance(pages, str):
                                await update.message.reply_text(pages, parse_mode="HTML")
                            else:
                                for page in pages:
                                    await update.message.reply_text(page, parse_mode="HTML")
                        else:
                            await update.message.reply_text(
                                BQ(
                                    f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('Number not in database.')}\n{LINE}"
                                ),
                                parse_mode="HTML")
                else:
                    await msg.edit_text(
                        BQ(
                            f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>{m('No Data Found!')}</b>\n\n{LINE}\n{m('Number not in database.')}\n{LINE}"
                        ),
                        parse_mode="HTML")
    except Exception as e:
        logger.error(f"Group search error: {e}")
        await msg.edit_text(
            BQ(
                f"<tg-emoji emoji-id='6159118767595986018'>⚠️</tg-emoji> <b>{m('Server Error!')}</b>\n\n{LINE}\n{m('Try again later.')}\n{LINE}"
            ),
            parse_mode="HTML")


async def group_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/search 9876543210 — group mein number search"""
    if update.effective_chat.type not in ("group", "supergroup"):
        return
    if not context.args:
        await update.message.reply_text(
            BQ(
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"<tg-emoji emoji-id='6156660766402421161'>🔍</tg-emoji> <b>NUMBER SEARCH</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>Number nahi diya!</b>\n\n"
                f"<tg-emoji emoji-id='6159161068728885766'>📱</tg-emoji> <b>Sahi format:</b>\n"
                f"┗━ <code>/search 9876543210</code>\n"
                f"━━━━━━━━━━━━━━━━━━━━━"
            ), parse_mode="HTML")
        return
    await _do_group_search(update, context, context.args[0], is_family=False)


async def group_family(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/family 123456789012 — group mein family search"""
    if update.effective_chat.type not in ("group", "supergroup"):
        return
    if not context.args:
        await update.message.reply_text(
            BQ(
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"<tg-emoji emoji-id='6158862259264167557'>👨‍👩‍👧‍👦</tg-emoji> <b>FAMILY SEARCH</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"<tg-emoji emoji-id='6156942524846973028'>❌</tg-emoji> <b>Number nahi diya!</b>\n\n"
                f"<tg-emoji emoji-id='6159161068728885766'>📱</tg-emoji> <b>Sahi format:</b>\n"
                f"┗━ <code>/family 123456789012</code>\n"
                f"━━━━━━━━━━━━━━━━━━━━━"
            ), parse_mode="HTML")
        return
    await _do_group_search(update, context, context.args[0], is_family=True)


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("search", group_search))
    app.add_handler(CommandHandler("family", group_family))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, group_added))
    app.add_handler(CallbackQueryHandler(inline_btn))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, msg_handler))
    print("🤖 Bot is running...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()