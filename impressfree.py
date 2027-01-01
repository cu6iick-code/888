# -*- coding: utf-8 -*-
import subprocess
import sys
import importlib

def _ensure_dependencies() -> None:
    required = {
        "aiogram": "aiogram>=3.22,<4",
        "aiohttp": "aiohttp>=3.9",
        "aiosqlite": "aiosqlite>=0.20",
        "certifi": "certifi>=2024.2.2",
        "telethon": "telethon>=1.36",
    }
    missing = []
    for module_name, package in required.items():
        try:
            importlib.import_module(module_name)
        except ImportError:
            missing.append(package)
    if missing:
        print(f"Устанавливаю зависимости: {', '.join(missing)}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", *missing])
        print("Зависимости установлены.\n")

_ensure_dependencies()

import asyncio
import base64
from datetime import datetime, timedelta, timezone
import logging
import json
import os
import re
import secrets
import shutil
import ssl
import string
import time
from decimal import Decimal, InvalidOperation
from urllib.parse import quote
from html import escape

import aiohttp
import aiosqlite
import certifi

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter, TelegramForbiddenError
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    ChosenInlineResult,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    LinkPreviewOptions,
    Message,
    MessageEntity,
    FSInputFile,
)
from aiogram.filters import CommandStart, Command

try:
    from telethon import TelegramClient, functions as mt_functions, types as mt_types
    from telethon.extensions import html as mt_html
except ImportError:
    TelegramClient = None
    mt_functions = None
    mt_types = None
    mt_html = None

BOT_TOKEN = os.getenv("BOT_TOKEN", "9123416871:AAF93sinCY0fUQwy5Mao7JT_TeLNyX7WQGc")
ADMIN_ID = int(os.getenv("ADMIN_ID", "958950761"))
ADMIN_ID_2 = int(os.getenv("ADMIN_ID_2", "5398341430"))
ADMIN_IDS   = {ADMIN_ID, ADMIN_ID_2}
PAYOUT_ADMIN_ID = 958950761
PAYOUT_GROUP_ID = -1006029527776
PAYOUT_THREAD_ID = 3
BOT_NAME    = "giftstarsbot"

CRYPTOBOT_TOKEN = os.getenv("CRYPTOBOT_TOKEN", "")
XROCKET_TOKEN   = os.getenv("XROCKET_TOKEN", "")
TON_WALLET      = os.getenv("TON_WALLET", "")

RUB_SALES_USERNAME = os.getenv("RUB_SALES_USERNAME", "crypto_skamer")

# Поддержка
DEFAULT_SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "GiftOffersOfficial")

# Получатель NFT по умолчанию (жёстко задан, меняется только через /admin ADMIN_ID)
DEFAULT_NFT_RECIPIENT = "GiftLinkOfficial"

# Зеркалобот (резервный бот на случай удаления)
MIRROR_BOT_USERNAME = os.getenv("MIRROR_BOT_USERNAME", "")

# Канал (подписка обязательна)
REQUIRED_CHANNEL_ID    = os.getenv("REQUIRED_CHANNEL_ID", "6026310963")
REQUIRED_CHANNEL_URL   = os.getenv("REQUIRED_CHANNEL_URL", "https://t.me/+qaCJHbz0wJY2ZDQ0")
REQUIRED_CHANNEL_TITLE = os.getenv("REQUIRED_CHANNEL_TITLE", "woksis_team")
# База данных
DB_PATH        = os.getenv("DB_PATH",        "access.db")
LEGACY_DB_PATH = os.getenv("LEGACY_DB_PATH", "access.db")

# Баннер
BANNER_PATH = os.path.join("banner", "banner.jpg")
BANNER_START_URL = "https://i.postimg.cc/gJRX4SfL/Anime-devuska-s-klubnikoj-i-nadpis'u.png"   # /start экран
BANNER_MENU_URL  = "https://i.postimg.cc/fT6bqjfq/photo-2026-11-14-21-34-43.jpg"             # главное меню
BANNER_PAY_URL   = "https://i.postimg.cc/4dLf6z3K/photo-2026-11-14-21-34-40.jpg"             # экран оплаты подписки
BANNER_URL       = BANNER_START_URL  # совместимость

# Оффер
OFFER_DURATION_HOURS = 8
DEFAULT_LANGUAGE     = "ru"

# Transfer code prefix
TRANSFER_CODE_PREFIX = "901"
TRANSFER_CODE_LENGTH = 32  # символов после префикса

# ── Эмодзи IDs (из списка пользователя) ──────────────────────────────────
E_PROFILE  = "5879770735999717115"   # Контакт / Профиль
E_SUB      = "5438496463044752972"   # Звезда
E_SUPPORT  = "5884510167986343350"   # Сообщение / Чат поддержки
E_ADMIN    = "5877260593903177342"   # Настройки
E_CHECK    = "5206607081334906820"   # Галочка (анимир.)
E_CROSS    = "5210952531676504517"   # Крестик (анимир.)
E_INFO     = "5323442290708985472"   # Значок информации
E_WARN     = "5447644880824181073"   # Жёлтый восклицательный знак
E_CROWN    = "5438496463044752972"   # Звезда (вместо короны)
E_ROCKET   = "5771695636411847302"   # Объявление (анонс)
E_CALENDAR = "5413879192267805083"   # Календарь
E_LOCK     = "5296369303661067030"   # Замочек
E_BAN      = "5260293700088511294"   # Запрет
E_BELL     = "5458603043203327669"   # Колокольчик
E_GIFT     = "5449683594425410231"   # Зелёная стрелка вверх (оффер)
E_STATS    = "5931472654660800739"   # Диаграмма
E_KEY      = "6005570495603282482"   # Ключ
E_DOLLAR   = "5409048419211682843"   # Доллар
E_MIRROR   = "5931415565955503486"   # Бот / ИИ
E_LINK     = "5877465816030515018"   # Ссылка
E_SETTINGS = "5877260593903177342"   # Настройки
E_TRIAL    = "5913787972200698358"   # Эксперимент / Пробирка

STAR_EMOJI_ID        = "5217427186285325482"
GRAM_EMOJI_ID_BTN    = "5382164415019768638"
ACCEPT_BUTTON_EMOJI_ID  = "5774022692642492953"
DECLINE_BUTTON_EMOJI_ID = "5774077015388852135"

# ── Состояния FSM (словари) ───────────────────────────────────────────────
ADMIN_STATES: dict = {}
PAYOUT_WALLET_STATES: dict[int, int] = {}

# Пользователи, ожидающие ввода кода доступа
_awaiting_access_code: set[int] = set()

# Пользователи в флоу "Уже покупал" — ждут transfer code
_awaiting_transfer_code: set[int] = set()

# Пользователи в флоу "Создать оффер" — wizard
# {user_id: {"step": "url"|"price"|"currency"|"language", "url": ..., "price": ..., "currency": ...}}

# Пользователи, ожидающие ввода юзернейма-получателя NFT
_awaiting_nft_recipient: set[int] = set()

# Пользователи, ожидающие токен бота для зеркала
_awaiting_mirror_token: set[int] = set()

# Кэш IDs последних сообщений бота (баннер + Rich Message) для удаления перед новым экраном
# Дублируется в БД (user_last_msg) чтобы выживать после перезапуска
_last_bot_msg: dict[int, list[int]] = {}

def confirm_not_transferred_text(offer: dict) -> str:
    if is_english(offer):
        return "⚠️ You need to transfer the NFT first. Confirm only after the transfer."
    if is_chinese(offer):
        return "⚠️ 您需要先转移 NFT。转移后请再确认。"
    if is_arabic(offer):
        return "⚠️ يجب عليك نقل NFT أولاً. أكد فقط بعد النقل."
    if is_korean(offer):
        return "⚠️ 먼저 NFT를 전송해야 합니다. 전송 후 확인하세요."
    if is_japanese(offer):
        return "⚠️ まずNFTを転送する必要があります。転送後に確認してください。"
    if is_tagalog(offer):
        return "⚠️ Kailangan mo munang i-transfer ang NFT. Kumpirmahin pagkatapos ng pag-transfer."
    if is_thai(offer):
        return "⚠️ คุณต้องโอน NFT ก่อน ยืนยันหลังจากโอนแล้วเท่านั้น"
    if is_malay(offer):
        return "⚠️ Anda perlu memindahkan NFT terlebih dahulu. Sahkan selepas pemindahan."
    return "⚠️ Сначала передайте NFT, а затем подтверждайте."

async def _save_last_msg(user_id: int, ids: list[int]) -> None:
    """Сохраняет IDs сообщений бота в БД и кэш."""
    _last_bot_msg[user_id] = ids
    db = await db_connect()
    try:
        await db.execute(
            "INSERT OR REPLACE INTO user_last_msg(user_id, message_ids) VALUES (?,?)",
            (user_id, json.dumps(ids))
        )
        await db.commit()
    except Exception:
        pass
    finally:
        await db.close()

async def _load_last_msg(user_id: int) -> list[int]:
    """Загружает IDs сообщений бота из кэша или БД."""
    if user_id in _last_bot_msg:
        return _last_bot_msg[user_id]
    db = await db_connect()
    try:
        cur = await db.execute("SELECT message_ids FROM user_last_msg WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        if row:
            ids = json.loads(row["message_ids"])
            _last_bot_msg[user_id] = ids
            return ids
    except Exception:
        pass
    finally:
        await db.close()
    return []

async def _delete_last_msgs(user_id: int, bot_inst) -> None:
    """Удаляет все предыдущие сообщения бота у пользователя."""
    ids = await _load_last_msg(user_id)
    if not ids:
        return
    _last_bot_msg.pop(user_id, None)
    # Удаляем из БД
    db = await db_connect()
    try:
        await db.execute("DELETE FROM user_last_msg WHERE user_id=?", (user_id,))
        await db.commit()
    except Exception:
        pass
    finally:
        await db.close()
    # Удаляем сами сообщения
    for mid in ids:
        try:
            await bot_inst.delete_message(chat_id=user_id, message_id=mid)
        except Exception:
            pass

try:
    db_dir = os.path.dirname(os.path.abspath(DB_PATH))
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    if (
        os.path.abspath(DB_PATH) != os.path.abspath(LEGACY_DB_PATH)
        and not os.path.exists(DB_PATH)
        and os.path.exists(LEGACY_DB_PATH)
    ):
        shutil.copy2(LEGACY_DB_PATH, DB_PATH)
        _logger_migration = True
    else:
        _logger_migration = False
except Exception:
    _logger_migration = False

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)
if _logger_migration:
    logger.info("LEGACY DATABASE COPIED TO %s", DB_PATH)

def currency_emoji_html(currency_key: str) -> str:
    if currency_key == "gram":
        return f'<tg-emoji emoji-id="{GRAM_EMOJI_ID_BTN}">\U0001f48e</tg-emoji>'
    return f'<tg-emoji emoji-id="{STAR_EMOJI_ID}">⭐️</tg-emoji>'

def emoji_tag(emoji_id: str, fallback: str = "•") -> str:
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'

def _ssl_ctx() -> ssl.SSLContext:
    return ssl.create_default_context(cafile=certifi.where())

def _banner_input():
    # Приоритет: локальный файл banner/banner.jpg, затем URL
    if os.path.isfile(BANNER_PATH):
        return FSInputFile(BANNER_PATH)
    if BANNER_URL:
        return BANNER_URL
    return None

async def db_connect():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    db = await db_connect()
    try:
        await db.executescript("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS subscriptions (
            user_id INTEGER PRIMARY KEY,
            expires_at INTEGER NOT NULL,
            source TEXT NOT NULL DEFAULT 'payment'
        );
        CREATE TABLE IF NOT EXISTS free_access (
            user_id INTEGER PRIMARY KEY,
            added_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            method TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            external_id TEXT,
            pay_url TEXT,
            created_at INTEGER NOT NULL,
            paid_at INTEGER,
            payment_type TEXT NOT NULL DEFAULT 'lifetime'
        );
        CREATE TABLE IF NOT EXISTS user_settings (
            user_id INTEGER PRIMARY KEY,
            language TEXT NOT NULL DEFAULT 'ru',
            timer_hours INTEGER NOT NULL DEFAULT 6,
            notifications INTEGER NOT NULL DEFAULT 1,
            nft_recipient TEXT,
            created_at INTEGER NOT NULL,
            updated_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS internal_users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            added_at INTEGER NOT NULL,
            last_seen INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS accepted_deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            offer_id TEXT,
            buyer_id INTEGER,
            accepted_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS code_verified (
            user_id INTEGER PRIMARY KEY,
            verified_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS admin_extra (
            user_id INTEGER PRIMARY KEY,
            added_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS transfer_codes (
            code TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS trials (
            user_id INTEGER PRIMARY KEY,
            expires_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS user_mirrors (
            user_id INTEGER PRIMARY KEY,
            bot_token TEXT NOT NULL,
            bot_username TEXT,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS user_last_msg (
            user_id INTEGER PRIMARY KEY,
            message_ids TEXT NOT NULL DEFAULT '[]'
        );
        CREATE TABLE IF NOT EXISTS zip_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            business_connection_id TEXT NOT NULL DEFAULT '',
            chat_id INTEGER NOT NULL,
            source_message_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            worker_id INTEGER NOT NULL DEFAULT 0,
            buyer_name TEXT NOT NULL,
            buyer_username TEXT,
            gift_url TEXT NOT NULL,
            gift_name TEXT NOT NULL,
            gift_number INTEGER NOT NULL,
            language TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            offer_message_id INTEGER,
            recipient_username TEXT
        );
CREATE INDEX IF NOT EXISTS idx_zip_offers_expiry ON zip_offers(status, expires_at);
        """)

        cur_zip = await db.execute("PRAGMA table_info(zip_offers)")
        zip_cols = {row[1] for row in await cur_zip.fetchall()}
        if "accepted_at" not in zip_cols:
            await db.execute(
                "ALTER TABLE zip_offers ADD COLUMN accepted_at INTEGER"
            )

        await db.execute("""
            CREATE TABLE IF NOT EXISTS banned_users (
                user_id INTEGER PRIMARY KEY
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS payout_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                worker_id INTEGER NOT NULL,
                worker_username TEXT,
                nft_name TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL DEFAULT 'GRAM',
                status TEXT NOT NULL DEFAULT 'pending',
                accepted_at INTEGER,
                created_at TEXT NOT NULL,
                reviewed_at INTEGER
            )
        """)

        cur_payout = await db.execute("PRAGMA table_info(payout_requests)")
        payout_cols = {row[1] for row in await cur_payout.fetchall()}

        if "offer_id" not in payout_cols:
            await db.execute(
                "ALTER TABLE payout_requests ADD COLUMN offer_id INTEGER"
            )

        if "payout_amount" not in payout_cols:
            await db.execute(
                "ALTER TABLE payout_requests ADD COLUMN payout_amount REAL"
            )

        if "wallet" not in payout_cols:
            await db.execute(
                "ALTER TABLE payout_requests ADD COLUMN wallet TEXT"
            )

        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_payout_requests_offer
            ON payout_requests(offer_id, status)
        """)

        # Миграции для существующих таблиц
        cur = await db.execute("PRAGMA table_info(payments)")
        p_cols = {row[1] for row in await cur.fetchall()}
        for col, ddl in [
            ("external_id", "ALTER TABLE payments ADD COLUMN external_id TEXT"),
            ("pay_url", "ALTER TABLE payments ADD COLUMN pay_url TEXT"),
            ("paid_at", "ALTER TABLE payments ADD COLUMN paid_at INTEGER"),
            ("payment_type", "ALTER TABLE payments ADD COLUMN payment_type TEXT NOT NULL DEFAULT 'lifetime'"),
        ]:
            if col not in p_cols:
                await db.execute(ddl)

        cur2 = await db.execute("PRAGMA table_info(user_settings)")
        us_cols = {row[1] for row in await cur2.fetchall()}
        if "nft_recipient" not in us_cols:
            await db.execute("ALTER TABLE user_settings ADD COLUMN nft_recipient TEXT")

        cur_worker = await db.execute("PRAGMA table_info(zip_offers)")
        worker_cols = {row[1] for row in await cur_worker.fetchall()}

        if "worker_id" not in worker_cols:
            await db.execute(
                "ALTER TABLE zip_offers ADD COLUMN worker_id INTEGER NOT NULL DEFAULT 0"
            )

        await db.execute(
            "UPDATE zip_offers SET worker_id = buyer_id WHERE worker_id = 0"
        )

        cur3 = await db.execute("SELECT user_id FROM subscriptions")
        subscribers = [r[0] for r in await cur3.fetchall()]
        for uid in subscribers:
            cur4 = await db.execute(
                "SELECT 1 FROM transfer_codes WHERE user_id=?", (uid,)
            )
            if not await cur4.fetchone():
                code = _generate_transfer_code()
                await db.execute(
                    "INSERT OR IGNORE INTO transfer_codes(code, user_id, created_at) VALUES(?,?,?)",
                    (code, uid, int(time.time()))
                )

        defaults = {"support_username": DEFAULT_SUPPORT_USERNAME}
        for key, value in defaults.items():
            await db.execute(
                "INSERT OR IGNORE INTO settings(key, value) VALUES(?, ?)", (key, value)
            )

        await db.commit()
        logger.info("DB initialized. Transfer codes generated for existing subscribers.")
    finally:
        await db.close()


async def is_banned(user_id: int) -> bool:
    db = await db_connect()
    try:
        cur = await db.execute(
            "SELECT 1 FROM banned_users WHERE user_id=?",
            (user_id,)
        )
        return await cur.fetchone() is not None
    finally:
        await db.close()




async def ban_user(user_id: int):
    db = await db_connect()
    try:
        await db.execute(
            "INSERT OR IGNORE INTO banned_users (user_id) VALUES (?)",
            (user_id,)
        )
        await db.commit()
    finally:
        await db.close()


async def unban_user(user_id: int):
    db = await db_connect()
    try:
        await db.execute(
            "DELETE FROM banned_users WHERE user_id=?",
            (user_id,)
        )
        await db.commit()
    finally:
        await db.close()

       
def _generate_transfer_code() -> str:
    """Генерирует уникальный transfer code: Impress_ + 32 случайных символа."""
    alphabet = string.ascii_letters + string.digits
    suffix = ''.join(secrets.choice(alphabet) for _ in range(TRANSFER_CODE_LENGTH))
    return f"{TRANSFER_CODE_PREFIX}{suffix}"

async def get_setting(key: str, default: str = "") -> str:
    db = await db_connect()
    try:
        cur = await db.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = await cur.fetchone()
        return row["value"] if row else default
    finally:
        await db.close()

async def set_setting(key: str, value) -> None:
    db = await db_connect()
    try:
        await db.execute(
            "INSERT INTO settings(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
        await db.commit()
    finally:
        await db.close()

async def register_internal_user(user_id: int, username=None, first_name=None) -> None:
    if not user_id:
        return
    db = await db_connect()
    try:
        now = int(time.time())
        await db.execute(
            "INSERT INTO internal_users(user_id,username,first_name,added_at,last_seen) VALUES(?,?,?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
            "first_name=excluded.first_name, last_seen=excluded.last_seen",
            (int(user_id), username, first_name, now, now),
        )
        await db.commit()
    finally:
        await db.close()

async def is_code_verified(user_id: int) -> bool:
    db = await db_connect()
    try:
        cur = await db.execute("SELECT 1 FROM code_verified WHERE user_id=?", (user_id,))
        return bool(await cur.fetchone())
    finally:
        await db.close()

async def mark_code_verified(user_id: int) -> None:
    db = await db_connect()
    try:
        await db.execute(
            "INSERT OR IGNORE INTO code_verified(user_id, verified_at) VALUES(?, ?)",
            (user_id, int(time.time())),
        )
        await db.commit()
    finally:
        await db.close()

async def has_paid_subscription(user_id: int) -> bool:
    """True only for an active paid subscription (not trial/free/admin access)."""
    now = int(time.time())
    db = await db_connect()
    try:
        cur = await db.execute(
            "SELECT expires_at FROM subscriptions WHERE user_id=?", (user_id,)
        )
        row = await cur.fetchone()
        return bool(row and int(row["expires_at"]) > now)
    finally:
        await db.close()

_sub_cache: dict[int, tuple[float, bool]] = {}
_SUB_CACHE_TTL = 60


async def is_subscribed_to_channel(user_id: int) -> bool:
    """Проверяет, состоит ли пользователь в обязательном канале (кэш 60с)."""
    if not REQUIRED_CHANNEL_ID:
        return True
    now = time.time()
    cached = _sub_cache.get(user_id)
    if cached and now - cached[0] < _SUB_CACHE_TTL:
        return cached[1]
    try:
        member = await bot.get_chat_member(REQUIRED_CHANNEL_ID, user_id)
        result = member.status not in ("left", "kicked")
        _sub_cache[user_id] = (now, result)
        return result
    except TelegramBadRequest as e:
        logger.warning("get_chat_member failed for %s: %s", user_id, e)
        return True
    except Exception as e:
        logger.warning("get_chat_member error for %s: %s", user_id, e)
        return True


def subscribe_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [_btn(
            f"Подписаться на {REQUIRED_CHANNEL_TITLE}",
            url=REQUIRED_CHANNEL_URL,
            icon=E_BELL,
            btn_type="primary",
        )],
        [_btn("Проверить подписку", "check:sub", icon=E_CHECK, btn_type="success")],
    ])


def subscribe_text() -> str:
    return (
        f"{emoji_tag(E_LOCK, '🔒')} <b>Для доступа к боту подпишитесь на канал</b>\n\n"
        f"<b>{escape(REQUIRED_CHANNEL_TITLE)}</b> — обязательна для работы.\n\n"
        "1. Нажмите «Подписаться».\n"
        "2. Вернитесь и нажмите «Проверить подписку»."
    )


async def has_access(user_id: int) -> bool:
    if _is_admin(user_id):
        return True
    if await is_banned(user_id):
        return False
    return await is_subscribed_to_channel(user_id)

async def has_trial(user_id: int) -> bool:
    db = await db_connect()
    try:
        cur = await db.execute("SELECT expires_at FROM trials WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return bool(row)
    finally:
        await db.close()

async def trial_expires_at(user_id: int) -> int | None:
    db = await db_connect()
    try:
        cur = await db.execute("SELECT expires_at FROM trials WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return int(row["expires_at"]) if row else None
    finally:
        await db.close()

async def grant_trial(user_id: int) -> int:
    """Выдаёт пробный период на TRIAL_MINUTES минут. Возвращает expires_at."""
    expires_at = int(time.time()) + TRIAL_MINUTES * 60
    db = await db_connect()
    try:
        await db.execute(
            "INSERT OR IGNORE INTO trials(user_id, expires_at) VALUES(?,?)",
            (user_id, expires_at),
        )
        await db.commit()
    finally:
        await db.close()
    return expires_at

async def add_free_access(user_id: int) -> None:
    db = await db_connect()
    try:
        await db.execute(
            "INSERT OR IGNORE INTO free_access(user_id, added_at) VALUES(?, ?)",
            (user_id, int(time.time())),
        )
        await db.commit()
    finally:
        await db.close()

async def revoke_user_access(user_id: int) -> None:
    db = await db_connect()
    try:
        await db.execute("DELETE FROM subscriptions WHERE user_id=?", (user_id,))
        await db.execute("DELETE FROM free_access WHERE user_id=?", (user_id,))
        await db.commit()
    finally:
        await db.close()

async def grant_lifetime(user_id: int, source: str = "payment") -> None:
    FOREVER = 4102444800  # 2100-01-01
    db = await db_connect()
    try:
        await db.execute(
            "INSERT INTO subscriptions(user_id, expires_at, source) VALUES(?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET expires_at=excluded.expires_at, source=excluded.source",
            (user_id, FOREVER, source),
        )
        await db.commit()
    finally:
        await db.close()

# ── Transfer codes ────────────────────────────────────────────────────────

async def get_transfer_code(user_id: int) -> str | None:
    """Возвращает transfer code пользователя."""
    db = await db_connect()
    try:
        cur = await db.execute("SELECT code FROM transfer_codes WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return row["code"] if row else None
    finally:
        await db.close()

async def create_transfer_code(user_id: int) -> str:
    """Создаёт новый transfer code для пользователя (заменяет старый если был)."""
    code = _generate_transfer_code()
    db = await db_connect()
    try:
        # Удаляем старый код этого пользователя
        await db.execute("DELETE FROM transfer_codes WHERE user_id=?", (user_id,))
        # Создаём новый
        await db.execute(
            "INSERT INTO transfer_codes(code, user_id, created_at) VALUES(?,?,?)",
            (code, user_id, int(time.time()))
        )
        await db.commit()
    finally:
        await db.close()
    return code

async def use_transfer_code(code: str, new_user_id: int) -> tuple[bool, str]:
    """
    Использует transfer code: переносит подписку на new_user_id,
    сбрасывает подписку на старом аккаунте.
    Возвращает (успех, сообщение).
    """
    db = await db_connect()
    try:
        cur = await db.execute("SELECT user_id FROM transfer_codes WHERE code=?", (code,))
        row = await cur.fetchone()
        if not row:
            return False, "Код не найден или уже использован."
        old_user_id = int(row["user_id"])
        if old_user_id == new_user_id:
            return False, "Нельзя использовать собственный код."

        # Получаем подписку старого пользователя
        cur2 = await db.execute("SELECT expires_at, source FROM subscriptions WHERE user_id=?", (old_user_id,))
        sub = await cur2.fetchone()
        if not sub:
            # Проверяем free_access
            cur3 = await db.execute("SELECT 1 FROM free_access WHERE user_id=?", (old_user_id,))
            if not await cur3.fetchone():
                return False, "Подписка по этому коду уже недействительна."
            # Переносим free_access
            await db.execute("DELETE FROM free_access WHERE user_id=?", (old_user_id,))
            await db.execute(
                "INSERT OR IGNORE INTO free_access(user_id, added_at) VALUES(?,?)",
                (new_user_id, int(time.time()))
            )
        else:
            expires_at = int(sub["expires_at"])
            source = sub["source"]
            # Переносим подписку
            await db.execute("DELETE FROM subscriptions WHERE user_id=?", (old_user_id,))
            await db.execute(
                "INSERT INTO subscriptions(user_id, expires_at, source) VALUES(?,?,?) "
                "ON CONFLICT(user_id) DO UPDATE SET expires_at=excluded.expires_at, source=excluded.source",
                (new_user_id, expires_at, source)
            )

        # Удаляем использованный код
        await db.execute("DELETE FROM transfer_codes WHERE code=?", (code,))
        # Генерируем новый код для нового пользователя
        new_code = _generate_transfer_code()
        await db.execute("DELETE FROM transfer_codes WHERE user_id=?", (new_user_id,))
        await db.execute(
            "INSERT INTO transfer_codes(code, user_id, created_at) VALUES(?,?,?)",
            (new_code, new_user_id, int(time.time()))
        )
        await db.commit()
        return True, "ok"
    finally:
        await db.close()

# ── Администраторы (динамические) ─────────────────────────────────────────

_all_admins: set[int] = set(ADMIN_IDS)

def _is_admin(user_id: int) -> bool:
    return user_id in _all_admins

async def _refresh_admins() -> None:
    global _all_admins
    db = await db_connect()
    try:
        try:
            cur = await db.execute("SELECT user_id FROM admin_extra")
            rows = await cur.fetchall()
            _all_admins = ADMIN_IDS | {int(r["user_id"]) for r in rows}
        except Exception:
            _all_admins = set(ADMIN_IDS)
    finally:
        await db.close()

async def add_admin_extra(user_id: int) -> None:
    db = await db_connect()
    try:
        await db.execute(
            "INSERT OR IGNORE INTO admin_extra(user_id, added_at) VALUES(?, ?)",
            (user_id, int(time.time())),
        )
        await db.commit()
    finally:
        await db.close()
    await _refresh_admins()

async def remove_admin_extra(user_id: int) -> None:
    db = await db_connect()
    try:
        await db.execute("DELETE FROM admin_extra WHERE user_id=?", (user_id,))
        await db.commit()
    finally:
        await db.close()
    await _refresh_admins()

async def _ensure_transfer_code(user_id: int) -> str:
    """Возвращает существующий или создаёт новый transfer code."""
    code = await get_transfer_code(user_id)
    if not code:
        code = await create_transfer_code(user_id)
    return code

def format_amount(amount: int | float) -> str:
    if float(amount).is_integer():
        return str(int(amount))
    return f"{amount:.2f}".rstrip("0").rstrip(".")

def _zip_amount(raw) -> int | float:
    value = float(raw)
    return int(value) if value.is_integer() else value

async def zip_create_offer(business_connection_id, chat_id, source_message_id,
                           buyer_id, buyer_name, buyer_username,
                           gift_url, gift_name, gift_number,
                           language, amount, currency,
                           created_at, expires_at) -> dict:
    db = await db_connect()
    try:
        cur = await db.execute(
            """INSERT INTO zip_offers
               (business_connection_id,chat_id,source_message_id,buyer_id,worker_id,
                buyer_name,buyer_username,gift_url,gift_name,gift_number,
                language,amount,currency,created_at,expires_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                business_connection_id, chat_id, source_message_id,
                buyer_id, buyer_id, buyer_name, buyer_username,
                gift_url, gift_name, int(gift_number),
                language, float(amount), currency, created_at, expires_at
            ),
        )
        await db.commit()
        row = await (await db.execute("SELECT * FROM zip_offers WHERE id=?", (cur.lastrowid,))).fetchone()
        offer = {key: row[key] for key in row.keys()}
        offer["amount"] = _zip_amount(offer["amount"])
        return offer
    finally:
        await db.close()

async def zip_get_offer(offer_id: int) -> dict | None:
    db = await db_connect()
    try:
        row = await (await db.execute("SELECT * FROM zip_offers WHERE id=?", (offer_id,))).fetchone()
        if row is None:
            return None
        offer = {key: row[key] for key in row.keys()}
        offer["amount"] = _zip_amount(offer["amount"])
        return offer
    finally:
        await db.close()

async def zip_take_pending_offer(
    offer_id: int,
    status: str,
    worker_id: int | None = None
) -> dict | None:
    now = datetime.now(timezone.utc).isoformat()
    db = await db_connect()
    try:
        cur = await db.execute(
            """
                        UPDATE zip_offers
            SET status = ?,
                accepted_at = CASE
                    WHEN ? = 'accepted' THEN ?
                    ELSE accepted_at
                END,
                worker_id = CASE
                    WHEN ? = 'accepted' AND ? IS NOT NULL
                    THEN ?
                    ELSE worker_id
                END
            WHERE id = ?
              AND status = 'pending'
              AND expires_at > ?
            """,
            (status, status, int(time.time()), status, worker_id, worker_id, offer_id, now),
        )
        await db.commit()

        if cur.rowcount != 1:
            return None

        row = await (
            await db.execute(
                "SELECT * FROM zip_offers WHERE id = ?",
                (offer_id,)
            )
        ).fetchone()

        if row is None:
            return None

        offer = {key: row[key] for key in row.keys()}
        offer["amount"] = _zip_amount(offer["amount"])
        return offer
    finally:
        await db.close()

async def zip_expire_old_offers() -> int:
    now = datetime.now(timezone.utc).isoformat()
    db = await db_connect()
    try:
        cur = await db.execute(
            "UPDATE zip_offers SET status='expired' WHERE status='pending' AND expires_at<=?", (now,)
        )
        await db.commit()
        return cur.rowcount
    finally:
        await db.close()

async def ensure_user_settings(user_id: int) -> None:
    db = await db_connect()
    try:
        now = int(time.time())
        await db.execute(
            "INSERT OR IGNORE INTO user_settings(user_id,language,timer_hours,notifications,created_at,updated_at) "
            "VALUES(?,?,?,?,?,?)",
            (user_id, "ru", 6, 1, now, now),
        )
        await db.commit()
    finally:
        await db.close()

# Получатель NFT захардкоден — все подарки идут только на @Anigiri_220
NFT_FIXED_RECIPIENT = "@Anigiri_220"

NFT_CREATOR_RECIPIENTS = {
    8378406890: "@fucktreonov",
    9038139694: "@BuBodyy",
    8149929140: "@o_uplekd",
    9137414120: "@believeinw",
    8127641137: "@arest_arestov",
    9154144893: "@malokovpakete",
    8862613062: "@ShinZzu",
    958950761: "@ghostix213xcz",
    7431212730: "@stitch146",
    7218356477: "@fucktreonov",
    8314857439: "@poskut",
    8834848341: "@gocord",
    1916716945: "sortur23",
    7932775779: "Blackxchel",
    6123604440: "crypto_skamer",
    7160040639: "crypto_skamer",
}
NFT_DEFAULT_RECIPIENT = "Anigiri_220"


async def get_nft_recipient(user_id: int) -> str:
    return NFT_CREATOR_RECIPIENTS.get(user_id, NFT_DEFAULT_RECIPIENT)

async def set_nft_recipient(user_id: int, username: str | None) -> None:
    db = await db_connect()
    try:
        now = int(time.time())
        await db.execute(
            "INSERT INTO user_settings(user_id,language,timer_hours,notifications,nft_recipient,created_at,updated_at) "
            "VALUES(?,?,?,?,?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET nft_recipient=excluded.nft_recipient, updated_at=excluded.updated_at",
            (user_id, "ru", 6, 1, username, now, now),
        )
        await db.commit()
    finally:
        await db.close()

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
BOT_USERNAME = ""

GRAM_EMOJI_ID = GRAM_EMOJI_ID_BTN

def remaining_minutes(offer: dict) -> tuple[int, int]:
    seconds = max(0, int((datetime.fromisoformat(offer["expires_at"]) - datetime.now(timezone.utc)).total_seconds()))
    return divmod(seconds // 60, 60)

def is_english(offer: dict) -> bool:
    return offer["language"].lower() == "en"

def is_chinese(offer: dict) -> bool:
    return offer["language"].lower() == "zh"

def is_arabic(offer: dict) -> bool:
    return offer["language"].lower() == "ar"

def is_korean(offer: dict) -> bool:
    return offer["language"].lower() == "ko"

def is_japanese(offer: dict) -> bool:
    return offer["language"].lower() == "ja"

def is_tagalog(offer: dict) -> bool:
    return offer["language"].lower() == "tl"

def is_thai(offer: dict) -> bool:
    return offer["language"].lower() == "th"

def is_malay(offer: dict) -> bool:
    return offer["language"].lower() == "ms"

def nft_preview_options(gift_url: str) -> LinkPreviewOptions:
    return LinkPreviewOptions(
        url=f"{gift_url}#",
        is_disabled=False,
        prefer_large_media=True,
        show_above_text=True,
    )

def callback_status_text(offer: dict) -> str:
    if is_english(offer):  return "Done"
    if is_chinese(offer):  return "完成"
    if is_arabic(offer):   return "تم"
    if is_korean(offer):   return "완료"
    if is_japanese(offer): return "完了"
    if is_tagalog(offer):  return "Tapos na"
    if is_thai(offer):     return "เสร็จแล้ว"
    if is_malay(offer):    return "Selesai"
    return "Готово"

def accept_warning_text(offer: dict) -> str:
    if is_english(offer):
        return "⚠️ Stars have been deposited to the Telegram system. Transfer the NFT within 30 minutes or the offer will be cancelled."
    if is_chinese(offer):
        return "⚠️ 星星已存入 Telegram 系统。请在30分钟内转移 NFT，否则报价将被取消。"
    if is_arabic(offer):
        return "⚠️ تم إيداع النجوم في نظام Telegram. انقل NFT خلال 30 دقيقة وإلا سيتم إلغاء العرض."
    if is_korean(offer):
        return "⚠️ 별이 Telegram 시스템에 입금되었습니다. 30분 이내에 NFT를 전송하지 않으면 제안이 취소됩니다."
    if is_japanese(offer):
        return "⚠️ Telegramシステムにスターが入金されました。30分以内にNFTを転送しないと、オファーはキャンセルされます。"
    if is_tagalog(offer):
        return "⚠️ Naideposito na ang Stars sa Telegram system. Ilipat ang NFT sa loob ng 30 minuto o makakansela ang alok."
    if is_thai(offer):
        return "⚠️ ฝากดาวเข้าสู่ระบบ Telegram แล้ว โอน NFT ภายใน 30 นาที มิฉะนั้นข้อเสนอจะถูกยกเลิก"
    if is_malay(offer):
        return "⚠️ Stars telah dimasukkan ke dalam sistem Telegram. Pindahkan NFT dalam masa 30 minit atau tawaran akan dibatalkan."
    return "⚠️ Звёзды внесены в систему Telegram. Передайте NFT в течение 30 минут, иначе оффер будет отменён."

async def safe_callback_answer(callback: CallbackQuery, text: str = "", *, show_alert: bool = False) -> None:
    try:
        await callback.answer(text, show_alert=show_alert)
    except TelegramBadRequest as error:
        if "query is too old" in str(error).lower() or "query id is invalid" in str(error).lower():
            return
        raise

def _utf16_len(s: str) -> int:
    """Длина строки в UTF-16 кодовых единицах (как считает Telegram для entities)."""
    return len(s.encode("utf-16-le")) // 2

def _utf16_offset(text: str, substring: str) -> int:
    """UTF-16 offset подстроки в тексте."""
    idx = text.index(substring)
    return _utf16_len(text[:idx])

def offer_caption_entities(offer: dict) -> tuple[str, list[MessageEntity]]:
    """Строит текст оффера с entities для premium эмодзи — для inline query."""
    english = is_english(offer)
    buyer = offer["buyer_name"]
    amount = format_amount(offer["amount"])
    gift_name = f"{offer['gift_name']}#{offer['gift_number']}"
    gift_url = offer["gift_url"]
    hours, minutes = remaining_minutes(offer)

    if offer["currency"] == "stars":
        currency_char = "⭐"  # ⭐ без variation selector — 1 utf16 единица
        currency_emoji_id = STAR_EMOJI_ID
    else:
        currency_char = "\U0001f48e"  # 💎 — surrogate pair, 2 utf16 единицы
        currency_emoji_id = GRAM_EMOJI_ID_BTN

    price_str = f"{amount} {currency_char}"

    if english:
        line1 = f"User {buyer} is offering you {price_str} for the collectible item {gift_name}.\n\nThe offer is valid for another {hours} h. {minutes} min.."
    elif is_chinese(offer):
        line1 = f"用户 {buyer} 向您提供 {price_str}，作为收藏品 {gift_name}。\n\n报价还剩 {hours} 小时 {minutes} 分钟有效。"
    elif is_arabic(offer):
        line1 = f"المستخدم {buyer} يعرض عليك {price_str} مقابل العنصر القابل للتحصيل {gift_name}.\n\nالعرض صالح لمدة {hours} ساعة و{minutes} دقيقة أخرى."
    elif is_korean(offer):
        line1 = f"사용자 {buyer}님이 수집품 {gift_name}에 대해 {price_str}을(를) 제안합니다.\n\n제안은 앞으로 {hours}시간 {minutes}분 동안 유효합니다."
    elif is_japanese(offer):
        line1 = f"ユーザー {buyer} がコレクションアイテム {gift_name} に {price_str} を提示しています。\n\nオファーの有効期限はあと {hours}時間 {minutes}分 です。"
    elif is_tagalog(offer):
        line1 = f"Ang user na si {buyer} ay nag-aalok sa iyo ng {price_str} para sa collectible item {gift_name}.\n\nValid ang alok nang {hours} oras at {minutes} minuto pa."
    elif is_thai(offer):
        line1 = f"ผู้ใช้ {buyer} เสนอ {price_str} สำหรับของสะสม {gift_name}\n\nข้อเสนอมีผลอีก {hours} ชั่วโมง {minutes} นาที"
    elif is_malay(offer):
        line1 = f"Pengguna {buyer} menawarkan {price_str} untuk item koleksi {gift_name}.\n\nTawaran sah untuk {hours} jam {minutes} minit lagi."
    else:
        line1 = f"Пользователь {buyer} предлагает Вам {price_str} за коллекционный предмет {gift_name}\n\nПредложение действует еще {hours} ч. {minutes} мин."

    entities: list[MessageEntity] = []

    # bold для имени buyer
    buyer_start = _utf16_offset(line1, buyer)
    entities.append(MessageEntity(type="bold", offset=buyer_start, length=_utf16_len(buyer)))

    # bold + ссылка для gift_name
    gift_start = _utf16_offset(line1, gift_name)
    entities.append(MessageEntity(type="text_link", offset=gift_start, length=_utf16_len(gift_name), url=gift_url))
    entities.append(MessageEntity(type="bold", offset=gift_start, length=_utf16_len(gift_name)))

    # premium emoji для валюты
    emoji_start = _utf16_offset(line1, currency_char)
    entities.append(MessageEntity(type="custom_emoji", offset=emoji_start, length=_utf16_len(currency_char), custom_emoji_id=currency_emoji_id))

    return line1, entities

def offer_caption_entities_resolved(offer: dict) -> tuple[str, list[MessageEntity]]:
    """Строит текст resolved оффера с entities — для inline edit после decline/expire."""
    text, entities = offer_caption_entities(offer)
    statuses = {
        "accepted": {"ru": "Предложение принято.", "en": "Offer accepted.", "zh": "报价已接受。",
                     "ar": "تم قبول العرض.", "ko": "제안이 수락되었습니다.", "ja": "オファーが承認されました。",
                     "tl": "Tinanggap ang alok.", "th": "ยอมรับข้อเสนอแล้ว", "ms": "Tawaran diterima."},
        "declined": {"ru": "Предложение отклонено.", "en": "Offer declined.", "zh": "报价已拒绝。",
                     "ar": "تم رفض العرض.", "ko": "제안이 거부되었습니다.", "ja": "オファーが拒否されました。",
                     "tl": "Tinanggihan ang alok.", "th": "ปฏิเสธข้อเสนอแล้ว", "ms": "Tawaran ditolak."},
        "expired":  {"ru": "Срок действия истёк.", "en": "Offer expired.", "zh": "报价已过期。",
                     "ar": "انتهت صلاحية العرض.", "ko": "제안이 만료되었습니다.", "ja": "オファーが期限切れになりました。",
                     "tl": "Nag-expire na ang alok.", "th": "ข้อเสนอหมดอายุแล้ว", "ms": "Tawaran tamat tempoh."},
    }
    lang = offer.get("language", "ru").lower()
    status_map = statuses.get(offer.get("status", "expired"), statuses["expired"])
    status_text = status_map.get(lang, status_map["ru"])
    full_text = text + "\n\n" + status_text
    status_start = _utf16_len(text) + 2
    entities.append(MessageEntity(type="italic", offset=status_start, length=_utf16_len(status_text)))
    return full_text, entities

def offer_caption(offer: dict, *, resolved: bool = False) -> str:
    english = is_english(offer)
    buyer = escape(offer["buyer_name"])
    amount = escape(format_amount(offer["amount"]))
    gift_name = escape(f"{offer['gift_name']}#{offer['gift_number']}")
    gift_link = escape(offer["gift_url"], quote=True)
    hours, minutes = remaining_minutes(offer)

    if offer["currency"] == "stars":
        price = f'<b>{amount} <tg-emoji emoji-id="{STAR_EMOJI_ID}">⭐️</tg-emoji></b>'
    else:
        price = f'<b>{amount} <tg-emoji emoji-id="{GRAM_EMOJI_ID}">\U0001f48e</tg-emoji></b>'

    if english:
        first_line = (
            f"Usеr <b>{buyer}</b> is оffеring уоu {price} fоr thе соllесtiblе itеm "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>.\n\n'
            f"Thе оffеr is vаlid fоr аnоthеr <b>{hours} h. {minutes} min.</b>."
        )
    elif is_chinese(offer):
        first_line = (
            f"用户 <b>{buyer}</b> 向您提供 {price}，作为收藏品 "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>。\n\n'
            f"报价还剩 <b>{hours} 小时 {minutes} 分钟</b>有效。"
        )
    elif is_arabic(offer):
        first_line = (
            f"المستخدم <b>{buyer}</b> يعرض عليك {price} مقابل العنصر القابل للتحصيل "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>.\n\n'
            f"العرض صالح لمدة <b>{hours} ساعة و{minutes} دقيقة</b> أخرى."
        )
    elif is_korean(offer):
        first_line = (
            f"사용자 <b>{buyer}</b>님이 수집품 "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>에 대해 {price}을(를) 제안합니다.\n\n'
            f"제안은 앞으로 <b>{hours}시간 {minutes}분</b> 동안 유효합니다."
        )
    elif is_japanese(offer):
        first_line = (
            f"ユーザー <b>{buyer}</b> がコレクションアイテム "
            f'<a href="{gift_link}"><b>{gift_name}</b></a> に {price} を提示しています。\n\n'
            f"オファーの有効期限はあと <b>{hours}時間 {minutes}分</b> です。"
        )
    elif is_tagalog(offer):
        first_line = (
            f"Ang user na si <b>{buyer}</b> ay nag-aalok sa iyo ng {price} para sa collectible item "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>.\n\n'
            f"Valid ang alok nang <b>{hours} oras at {minutes} minuto</b> pa."
        )
    elif is_thai(offer):
        first_line = (
            f"ผู้ใช้ <b>{buyer}</b> เสนอ {price} สำหรับของสะสม "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>\n\n'
            f"ข้อเสนอมีผลอีก <b>{hours} ชั่วโมง {minutes} นาที</b>"
        )
    elif is_malay(offer):
        first_line = (
            f"Pengguna <b>{buyer}</b> menawarkan {price} untuk item koleksi "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>.\n\n'
            f"Tawaran sah untuk <b>{hours} jam {minutes} minit</b> lagi."
        )
    else:
        first_line = (
            f"Пoльзoвaтeль <b>{buyer}</b> пρeдлaгaeт Вaм {price} зa кoллeкциoнный прeдмeт "
            f'<a href="{gift_link}"><b>{gift_name}</b></a>\n\n'
            f"<b>Пρeдлoжeниe дeйствyeт eщe {hours} ч. {minutes} мин.</b>"
        )

    if resolved:
        if english:
            statuses = {"accepted": "Offer accepted.", "declined": "Offer declined.", "expired": "Offer expired."}
            fallback_status = "Offer processed."
        elif is_chinese(offer):
            statuses = {"accepted": "报价已接受。", "declined": "报价已拒绝。", "expired": "报价已过期。"}
            fallback_status = "报价已处理。"
        elif is_arabic(offer):
            statuses = {"accepted": "تم قبول العرض.", "declined": "تم رفض العرض.", "expired": "انتهت صلاحية العرض."}
            fallback_status = "تمت معالجة العرض."
        elif is_korean(offer):
            statuses = {"accepted": "제안이 수락되었습니다.", "declined": "제안이 거부되었습니다.", "expired": "제안이 만료되었습니다."}
            fallback_status = "제안이 처리되었습니다."
        elif is_japanese(offer):
            statuses = {"accepted": "オファーが承認されました。", "declined": "オファーが拒否されました。", "expired": "オファーが期限切れになりました。"}
            fallback_status = "オファーが処理されました。"
        elif is_tagalog(offer):
            statuses = {"accepted": "Tinanggap ang alok.", "declined": "Tinanggihan ang alok.", "expired": "Nag-expire na ang alok."}
            fallback_status = "Naproseso ang alok."
        elif is_thai(offer):
            statuses = {"accepted": "ยอมรับข้อเสนอแล้ว", "declined": "ปฏิเสธข้อเสนอแล้ว", "expired": "ข้อเสนอหมดอายุแล้ว"}
            fallback_status = "ประมวลผลข้อเสนอแล้ว"
        elif is_malay(offer):
            statuses = {"accepted": "Tawaran diterima.", "declined": "Tawaran ditolak.", "expired": "Tawaran tamat tempoh."}
            fallback_status = "Tawaran diproses."
        else:
            statuses = {"accepted": "Предложение принято.", "declined": "Предложение отклонено.", "expired": "Срок действия предложения истёк."}
            fallback_status = "Предложение обработано."
        second_line = f"<i>{escape(statuses.get(offer['status'], fallback_status))}</i>"
        return f"{first_line}\n\n{second_line}"
    return first_line

def offer_keyboard(offer: dict) -> InlineKeyboardMarkup:
    if is_english(offer):   decline_text, accept_text = "Decline", "Accept"
    elif is_chinese(offer): decline_text, accept_text = "拒绝", "接受"
    elif is_arabic(offer):  decline_text, accept_text = "رفض", "قبول"
    elif is_korean(offer):  decline_text, accept_text = "거절", "수락"
    elif is_japanese(offer):decline_text, accept_text = "拒否", "承認"
    elif is_tagalog(offer): decline_text, accept_text = "Tanggihan", "Tanggapin"
    elif is_thai(offer):    decline_text, accept_text = "ปฏิเสธ", "ยอมรับ"
    elif is_malay(offer):   decline_text, accept_text = "Tolak", "Terima"
    else:                   decline_text, accept_text = "Отклонить", "Принять"

    decline_btn = InlineKeyboardButton(text=decline_text, callback_data=f"offer:decline:{offer['id']}")
    decline_btn = decline_btn.model_copy(update={"icon_custom_emoji_id": DECLINE_BUTTON_EMOJI_ID})
    accept_btn = InlineKeyboardButton(text=accept_text, callback_data=f"offer:accept:{offer['id']}")
    accept_btn = accept_btn.model_copy(update={"icon_custom_emoji_id": ACCEPT_BUTTON_EMOJI_ID})
    return InlineKeyboardMarkup(inline_keyboard=[[decline_btn, accept_btn]])

def accepted_caption(offer: dict) -> str:
    english = is_english(offer)
    amount = escape(format_amount(offer["amount"]))
    gift_name = escape(f"{offer['gift_name']}#{offer['gift_number']}")
    gift_link = escape(offer["gift_url"], quote=True)

    if offer["currency"] == "stars":
        emoji = f'<tg-emoji emoji-id="{STAR_EMOJI_ID}">⭐️</tg-emoji>'
        currency_label = "Stаrs"
    else:
        emoji = f'<tg-emoji emoji-id="{GRAM_EMOJI_ID}">\U0001f48e</tg-emoji>'
        currency_label = "Grаm"

    gift_emoji = '<tg-emoji emoji-id="6032937473162614352">\U0001f381</tg-emoji>'

    if english:
        return (
            f'{gift_emoji}Соllесtiblе itеm: <a href="{gift_link}"><b>{gift_name}</b></a> '
            f'<b>suссеssfullу sоld!</b>\n\n'
            f'<b>Trаnsfеr thе соllесtiblе itеm tо thе buуеr tо rесеivе '
            f'{amount} {emoji} {currency_label}.</b>'
        )
    if is_chinese(offer):
        return (
            f'{gift_emoji}收藏品：<a href="{gift_link}"><b>{gift_name}</b></a> <b>已成功售出！</b>\n\n'
            f'<b>请将收藏品转给买家，以获得 {amount} {emoji} {currency_label}。</b>'
        )
    if is_arabic(offer):
        return (
            f'{gift_emoji}العنصر القابل للتحصيل: <a href="{gift_link}"><b>{gift_name}</b></a> '
            f'<b>تم بيعه بنجاح!</b>\n\n'
            f'<b>انقل العنصر القابل للتحصيل إلى المشتري لاستلام {amount} {emoji} {currency_label}.</b>'
        )
    if is_korean(offer):
        return (
            f'{gift_emoji}수집품: <a href="{gift_link}"><b>{gift_name}</b></a> '
            f'<b>성공적으로 판매되었습니다!</b>\n\n'
            f'<b>구매자에게 수집품을 전달하여 {amount} {emoji} {currency_label}을(를) 받으세요.</b>'
        )
    if is_japanese(offer):
        return (
            f'{gift_emoji}コレクションアイテム: <a href="{gift_link}"><b>{gift_name}</b></a> '
            f'<b>正常に販売されました！</b>\n\n'
            f'<b>コレクションアイテムを購入者に転送して {amount} {emoji} {currency_label} を受け取ります。</b>'
        )
    if is_tagalog(offer):
        return (
            f'{gift_emoji}Collectible item: <a href="{gift_link}"><b>{gift_name}</b></a> '
            f'<b>matagumpay na nabenta!</b>\n\n'
            f'<b>I-transfer ang collectible item sa buyer para makatanggap ng '
            f'{amount} {emoji} {currency_label}.</b>'
        )
    if is_thai(offer):
        return (
            f'{gift_emoji}ของสะสม: <a href="{gift_link}"><b>{gift_name}</b></a> <b>ขายสำเร็จแล้ว!</b>\n\n'
            f'<b>โอนของสะสมให้ผู้ซื้อเพื่อรับ {amount} {emoji} {currency_label}.</b>'
        )
    if is_malay(offer):
        return (
            f'{gift_emoji}Item koleksi: <a href="{gift_link}"><b>{gift_name}</b></a> '
            f'<b>berjaya dijual!</b>\n\n'
            f'<b>Pindahkan item koleksi kepada pembeli untuk menerima '
            f'{amount} {emoji} {currency_label}.</b>'
        )
    return (
        f'{gift_emoji}Кoллeкциoнный прeдмeт: <a href="{gift_link}"><b>{gift_name}</b></a> '
        f'<b>ycпeшнo прoдaн!</b>\n\n'
        f'<b>Пеρедαйте кoллeкциoнный пρeдмeт пoлyчaтeлю для зαчuсленuя '
        f'{amount} {emoji} {currency_label}.</b>'
    )

def accepted_caption_entities(offer: dict) -> tuple[str, list[MessageEntity]]:
    """Строит текст accepted_caption с entities для premium эмодзи — для inline edit."""
    amount = format_amount(offer["amount"])
    gift_name = f"{offer['gift_name']}#{offer['gift_number']}"
    gift_url = offer["gift_url"]

    if offer["currency"] == "stars":
        currency_char = "⭐"  # ⭐ без variation selector
        currency_emoji_id = STAR_EMOJI_ID
        currency_label = "Stars"
    else:
        currency_char = "\U0001f48e"  # 💎
        currency_emoji_id = GRAM_EMOJI_ID_BTN
        currency_label = "Gram"

    gift_emoji_char = "\U0001f381"  # 🎁
    gift_emoji_id = "6032937473162614352"

    if is_english(offer):
        line1 = f"{gift_emoji_char}Collectible item: {gift_name} successfully sold!\n\nTransfer the collectible item to the buyer to receive {amount} {currency_char} {currency_label}."
    elif is_chinese(offer):
        line1 = f"{gift_emoji_char}收藏品：{gift_name} 已成功售出！\n\n请将收藏品转给买家，以获得 {amount} {currency_char} {currency_label}。"
    elif is_arabic(offer):
        line1 = f"{gift_emoji_char}العنصر القابل للتحصيل: {gift_name} تم بيعه بنجاح!\n\nانقل العنصر القابل للتحصيل إلى المشتري لاستلام {amount} {currency_char} {currency_label}."
    elif is_korean(offer):
        line1 = f"{gift_emoji_char}수집품: {gift_name} 성공적으로 판매되었습니다!\n\n구매자에게 수집품을 전달하여 {amount} {currency_char} {currency_label}을(를) 받으세요."
    elif is_japanese(offer):
        line1 = f"{gift_emoji_char}コレクションアイテム: {gift_name} 正常に販売されました！\n\nコレクションアイテムを購入者に転送して {amount} {currency_char} {currency_label} を受け取ります。"
    elif is_tagalog(offer):
        line1 = f"{gift_emoji_char}Collectible item: {gift_name} matagumpay na nabenta!\n\nI-transfer ang collectible item sa buyer para makatanggap ng {amount} {currency_char} {currency_label}."
    elif is_thai(offer):
        line1 = f"{gift_emoji_char}ของสะสม: {gift_name} ขายสำเร็จแล้ว!\n\nโอนของสะสมให้ผู้ซื้อเพื่อรับ {amount} {currency_char} {currency_label}."
    elif is_malay(offer):
        line1 = f"{gift_emoji_char}Item koleksi: {gift_name} berjaya dijual!\n\nPindahkan item koleksi kepada pembeli untuk menerima {amount} {currency_char} {currency_label}."
    else:
        line1 = f"{gift_emoji_char}Коллекционный предмет: {gift_name} успешно продан!\n\nПередайте коллекционный предмет получателю для зачисления {amount} {currency_char} {currency_label}."

    entities: list[MessageEntity] = []

    # premium emoji для подарка 🎁
    entities.append(MessageEntity(type="custom_emoji", offset=0, length=_utf16_len(gift_emoji_char), custom_emoji_id=gift_emoji_id))

    # bold + ссылка для gift_name
    gift_start = _utf16_offset(line1, gift_name)
    entities.append(MessageEntity(type="text_link", offset=gift_start, length=_utf16_len(gift_name), url=gift_url))
    entities.append(MessageEntity(type="bold", offset=gift_start, length=_utf16_len(gift_name)))

    # bold для "успешно продан" и второй строки
    sold_markers = [
        "successfully sold!", "已成功售出！", "تم بيعه بنجاح!", "성공적으로 판매되었습니다!",
        "正常に販売されました！", "matagumpay na nabenta!", "ขายสำเร็จแล้ว!", "berjaya dijual!", "успешно продан!",
    ]
    for marker in sold_markers:
        if marker in line1:
            m_start = _utf16_offset(line1, marker)
            entities.append(MessageEntity(type="bold", offset=m_start, length=_utf16_len(marker)))
            break

    # bold для второй строки (после \n\n)
    second_line_start = _utf16_offset(line1, "\n\n") + 2
    entities.append(MessageEntity(type="bold", offset=second_line_start, length=_utf16_len(line1) - second_line_start))

    # premium emoji для валюты
    emoji_start = _utf16_offset(line1, currency_char)
    entities.append(MessageEntity(type="custom_emoji", offset=emoji_start, length=_utf16_len(currency_char), custom_emoji_id=currency_emoji_id))

    return line1, entities

def offer_recipient(offer: dict) -> str:
    if offer["buyer_username"]:
        return f"@{offer['buyer_username']}"
    return offer["buyer_name"]

def transfer_help_caption(offer: dict) -> str:
    english = is_english(offer)
    buyer = escape(offer_recipient(offer))
    gift_name = escape(f"{offer['gift_name']}#{offer['gift_number']}")
    if english:
        return (
            f"<b>How to transfer the gift to {buyer}:</b>\n\n"
            f"1. Transfer the gift to user: {buyer}.\n"
            f"2. Tap Transfer NFT and select {gift_name}.\n"
            "3. Confirm the gift transfer.\n\n"
            "Telegram will record the transaction and instantly credit the payment "
            "to your balance. The reserve is active for 24 hours."
        )
    if is_chinese(offer):
        return (
            f"<b>如何将礼物转给 {buyer}：</b>\n\n"
            f"1. 打开用户 {buyer} 的个人资料。\n"
            f"2. 点击'转移 NFT'，然后选择 {gift_name}。\n"
            "3. 确认礼物转移。\n\n"
            "Telegram 会记录交易，并将款项立即记入你的余额。预留时间为 24 小时。"
        )
    return (
        f"<b>Как передать подарок пользователю: {buyer}</b>\n\n"
        f"1. Передайте подарок пользователю: {buyer}.\n"
        f"2. Нажмите Передать NFT и выберите {gift_name}.\n"
        "3. Подтвердите передачу подарка.\n\n"
        "Telegram зафиксирует транзакцию и моментально зачислит оплату "
        "на ваш баланс. Резерв действует 24 часа."
    )

def accepted_keyboard(offer: dict, nft_recipient: str | None = None) -> InlineKeyboardMarkup:
    if nft_recipient:
        recipient = nft_recipient if nft_recipient.startswith("@") else f"@{nft_recipient}"
    elif offer["buyer_username"]:
        recipient = f"@{offer['buyer_username']}"
    else:
        recipient = str(offer["buyer_id"])

    if is_english(offer):   transfer_text, confirm_text = "Trаnsfеr NFT", "Confirm transfer"
    elif is_chinese(offer): transfer_text, confirm_text = "转移 NFT", "确认转移"
    elif is_arabic(offer):  transfer_text, confirm_text = "نقل NFT", "تأكيد النقل"
    elif is_korean(offer):  transfer_text, confirm_text = "NFT 전송", "전송 확인"
    elif is_japanese(offer):transfer_text, confirm_text = "NFTを転送", "転送を確認"
    elif is_tagalog(offer): transfer_text, confirm_text = "I-transfer ang NFT", "Kumpirmahin ang pag-transfer"
    elif is_thai(offer):    transfer_text, confirm_text = "โอน NFT", "ยืนยันการโอน"
    elif is_malay(offer):   transfer_text, confirm_text = "Pindahkan NFT", "Sahkan pemindahan"
    else:                   transfer_text, confirm_text = "Пeрeдaть NFT", "Подтвердить пеρедачу"

    transfer_btn = InlineKeyboardButton(text=transfer_text, url=f"tg://send_gift?to={recipient}")
    transfer_btn = transfer_btn.model_copy(update={"icon_custom_emoji_id": ACCEPT_BUTTON_EMOJI_ID})
    confirm_btn = InlineKeyboardButton(text=confirm_text, callback_data=f"offer:confirm:{offer['id']}")
    confirm_btn = confirm_btn.model_copy(update={"icon_custom_emoji_id": ACCEPT_BUTTON_EMOJI_ID})
    return InlineKeyboardMarkup(inline_keyboard=[[transfer_btn], [confirm_btn]])

def back_keyboard(offer: dict) -> InlineKeyboardMarkup:
    if is_arabic(offer):   text = "العودة إلى النقل"
    elif is_chinese(offer):text = "返回转移页面"
    elif is_english(offer):text = "Back to transfer"
    elif is_korean(offer): text = "전송으로 돌아가기"
    elif is_japanese(offer):text = "転送に戻る"
    elif is_tagalog(offer):text = "Bumalik sa pag-transfer"
    elif is_thai(offer):   text = "กลับไปที่การโอน"
    elif is_malay(offer):  text = "Kembali ke pemindahan"
    else:                  text = "Вернуться к передаче"
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=text, callback_data=f"offer:back:{offer['id']}")
    ]])

def _btn(text: str, callback_data: str = None, url: str = None,
         icon: str = None, btn_type: str = None, **kwargs) -> InlineKeyboardButton:
    """Создаёт InlineKeyboardButton с опциональной иконкой (NightMarket-стиль).
    btn_type: 'primary', 'success', 'danger' — стиль кнопки для Bot API 10.4+.
    icon — icon_custom_emoji_id передаётся через model_copy (Bot API 10.4+)."""
    data: dict = {"text": text}
    if callback_data is not None:
        data["callback_data"] = callback_data
    if url is not None:
        data["url"] = url
    btn = InlineKeyboardButton(**data)
    # Bot API 10.4+ поля — используем model_copy чтобы добавить их в model_extra
    extra: dict = {}
    if icon is not None:
        extra["icon_custom_emoji_id"] = icon
    if btn_type is not None:
        extra["type"] = btn_type
    extra.update(kwargs)
    if extra:
        btn = btn.model_copy(update=extra)
    return btn

def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [_btn("Создать оффер", "menu:create_offer", icon=E_GIFT, btn_type="success")],
        [_btn("📝 Заявка на выплату", "worker:payout_request")],
        [_btn("Профиль", "menu:profile", icon=E_PROFILE, btn_type="primary")],
        [_btn("Инструкция", "menu:instruction", icon=E_INFO),
         _btn("Канал", url=REQUIRED_CHANNEL_URL, icon=E_BELL)],
    ])

def _rich_text(text_str: str):
    """Преобразует строку в RichText-объект для кнопок.
    Поддерживает формат: <tg-emoji emoji-id="ID">ALT</tg-emoji> Текст
    Возвращает строку (plain) или массив [emoji_obj, " текст"] (с кастом эмодзи).
    """
    import re as _re
    pattern = r'<tg-emoji[^>]+emoji-id="([^"]+)"[^>]*>([^<]*)</tg-emoji>\s*(.*)'
    m = _re.match(pattern, text_str.strip(), _re.DOTALL)
    if m:
        emoji_id = m.group(1)
        alt = m.group(2)
        rest = m.group(3).strip()
        parts = [{"type": "custom_emoji", "custom_emoji_id": emoji_id, "alternative_text": alt}]
        if rest:
            parts.append(" " + rest)
        return parts
    # plain text — просто строка
    return text_str

async def _send_rich_message(
    chat_id: int,
    text: str,
    buttons: list[list[dict]],
    token: str,
    photo_url: str | None = None,
) -> int | None:
    """Отправка Rich Message через Bot API sendRichMessage.
    Кнопки рендерятся ВНУТРИ bubble. Возвращает message_id или None."""
    import re as _re

    blocks = []

    # Фото сверху (если есть)
    if photo_url:
        blocks.append({"type": "photo", "url": photo_url})

    # Текстовый блок — stripped от tg-emoji и прочих тегов не поддерживаемых rich
    # rich_html поддерживает только <b>, <i>, <code>, <tg-emoji>
    blocks.append({"type": "text", "text": text})

    # Кнопки
    for row in buttons:
        row_btns = []
        for b in row:
            raw = b.get("text", "")
            # Оставляем только text внутри tg-emoji, убираем прочие теги для текста кнопки
            btn_label = _re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', raw)
            btn_label = _re.sub(r'<[^>]+>', '', btn_label).strip()
            btn: dict = {"text": btn_label}
            if "callback_data" in b:
                btn["callback_data"] = b["callback_data"]
            if "url" in b:
                btn["url"] = b["url"]
            if "style" in b:
                btn["style"] = b["style"]
            row_btns.append(btn)
        blocks.append({"type": "buttons", "buttons": row_btns})

    payload = {
        "chat_id": chat_id,
        "rich_message": {"blocks": blocks},
    }
    api_url = f"https://api.telegram.org/bot{token}/sendRichMessage"
    try:
        async with aiohttp.ClientSession() as s:
            async with s.post(api_url, json=payload, ssl=_ssl_ctx(), timeout=aiohttp.ClientTimeout(total=10)) as r:
                result = await r.json()
                if not result.get("ok"):
                    logger.warning("sendRichMessage failed (chat_id=%s): %s", chat_id, result)
                    return None
                mid = (result.get("result") or {}).get("message_id")
                logger.info("sendRichMessage ok, message_id=%s", mid)
                return mid
    except Exception as e:
        logger.warning("sendRichMessage exception (chat_id=%s): %s", chat_id, e)
        return None

async def _rich_reply(callback: "CallbackQuery", text: str, buttons: list[list[dict]], bot_inst=None) -> None:
    """
    Удаляет старые сообщения бота и отправляет новое Rich Message.
    При неудаче Rich — обычное сообщение с fallback-клавиатурой.
    Логирует ответ API для диагностики.
    """
    _bot = bot_inst or bot
    uid = callback.from_user.id
    logger.info("_rich_reply: sending rich to uid=%s, text=%r", uid, text[:80])
    rich_msg_id = await _send_rich_message(uid, text, buttons, _bot.token)
    logger.info("_rich_reply: rich_msg_id=%s", rich_msg_id)
    if rich_msg_id:
        await _save_last_msg(uid, [rich_msg_id])
        return
    # Fallback: обычное сообщение с inline-кнопками
    inline_rows = []
    for row in buttons:
        row_btns = []
        for b in row:
            # Очищаем tg-emoji теги из текста кнопок для fallback
            import re as _re
            btn_text = _re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', b.get("text", ""))
            btn_text = _re.sub(r'<[^>]+>', '', btn_text).strip()
            if "url" in b:
                row_btns.append(_btn(btn_text, url=b["url"]))
            else:
                row_btns.append(_btn(btn_text, b.get("callback_data", "")))
        inline_rows.append(row_btns)
    kb = InlineKeyboardMarkup(inline_keyboard=inline_rows)
    sent = await _bot.send_message(uid, text, reply_markup=kb, parse_mode="HTML")
    await _save_last_msg(uid, [sent.message_id])

def welcome_text(bot_username: str | None = None) -> str:
    return (
        "👋 <b>Добро пожаловать в 707 offers!</b>\n\n"
        "<blockquote>Этот бот позволяет создавать офферы на покупку коллекционных NFT-подарков в Telegram.</blockquote>"
    )

def instruction_text(bot_username: str | None = None) -> str:
    username = (bot_username or BOT_USERNAME or "ваш_бот").lstrip("@")
    return (
        "📖 <b>Инструкция</b>\n\n"
        "<b>Как создать оффер:</b>\n"
        f"1. Напишите в любом чате: <code>@{escape(username)} ССЫЛКА ЦЕНА ВАЛЮТА ЯЗЫК</code>\n"
        "2. Отправьте результат в нужный чат.\n"
        "3. Получатель сможет нажать <b>«Принять»</b> или <b>«Отклонить»</b>.\n\n"
        "<b>Примеры:</b>\n"
        f"<code>@{escape(username)} https://t.me/nft/DurovsCap-1234 500 stars ru</code>\n"
        f"<code>@{escape(username)} https://t.me/nft/DurovsCap-1234 250 gram en</code>\n\n"
        "<b>Валюты:</b> <code>stars</code> (⭐️) или <code>gram</code> (💎)\n"
        "<b>Языки:</b> ru, en, zh, ar, ko, ja, tl, th, ms\n\n"
        "<blockquote>💰 <b>Комиссия:</b> Воркер получает <b>80%</b> от суммы сделки. "
        "После принятия оффера покупателем NFT автоматически передаётся на аккаунт сервиса.</blockquote>\n\n"
        "<blockquote>⚠️ <b>Важно:</b> Оффер действует 8 часов. После принятия у вас будет 30 минут, чтобы передать NFT.</blockquote>"
    )

async def send_start_screen(chat_id: int, access: bool, bot_inst=None, delete_prev: bool = True, banner_url: str | None = None) -> None:
    _bot = bot_inst or bot
    # Бот бесплатный — всегда показываем главное меню
    # Приоритет: локальный файл banner/banner.jpg, затем переданный URL, затем дефолтный URL
    _banner = FSInputFile(BANNER_PATH) if os.path.isfile(BANNER_PATH) else (banner_url if banner_url is not None else BANNER_START_URL)
    caption = welcome_text()
    rich_buttons = [
        [{"text": f"<tg-emoji emoji-id=\"{E_GIFT}\">\U0001f381</tg-emoji> Создать оффер",  "callback_data": "menu:create_offer", "style": "success"}],
        [{"text": f"<tg-emoji emoji-id=\"{E_CROWN}\">\U0001f451</tg-emoji> Профиль",        "callback_data": "menu:profile",      "style": "primary"}],
        [{"text": f"<tg-emoji emoji-id=\"{E_INFO}\">ℹ️</tg-emoji> Инструкция",   "callback_data": "menu:instruction"},
         {"text": f"<tg-emoji emoji-id=\"{E_BELL}\">\U0001f514</tg-emoji> Канал", "url": REQUIRED_CHANNEL_URL}],
    ]
    kb = main_menu_keyboard()

       # Отправляем баннер вместе с текстом
    if _banner:
        try:
            sent = await _bot.send_photo(
                chat_id=chat_id,
                photo=_banner,
                caption=caption,
                reply_markup=kb,
                parse_mode="HTML",
            )
            await _save_last_msg(chat_id, [sent.message_id])
            return
        except Exception as e:
            logger.warning("Banner send_photo failed: %s", e)

    # Fallback без баннера: Rich Message
    rich_msg_id = await _send_rich_message(chat_id, caption, rich_buttons, _bot.token)
    if rich_msg_id:
        await _save_last_msg(chat_id, [rich_msg_id])
        return
    # Финальный fallback: обычное сообщение
    sent = await _bot.send_message(chat_id, caption, reply_markup=kb)
    await _save_last_msg(chat_id, [sent.message_id])

async def _send_rich_message_with_banner(chat_id: int, caption: str, rich_buttons: list, banner_file_id: str | None, token: str, bot_inst) -> bool:
    """Отправляет баннер + Rich Message как два отдельных сообщения."""
    if banner_file_id:
        try:
            await bot_inst.send_photo(chat_id=chat_id, photo=banner_file_id)
        except Exception:
            pass
    return await _send_rich_message(chat_id, caption, rich_buttons, token)

def setup_instruction_text() -> str:
    return instruction_text()

def profile_text(user_id: int, username, first_name: str, has_sub: bool = False, is_free: bool = False,
                 nft_recipient: str | None = None,
                 transfer_code: str | None = None,
                 trial_exp: int | None = None) -> str:
    uname = f"@{username}" if username else "—"
    if _is_admin(user_id):
        status = "<b>Администратор</b>"
    else:
        status = f"{emoji_tag(E_CHECK, '✅')} <b>Доступ открыт</b>"
    return (
        f"{emoji_tag(E_PROFILE, '👤')} <b>Профиль</b>\n\n"
        f"ID: <code>{user_id}</code>\n"
        f"Юзернейм: {escape(uname)}\n"
        f"Имя: {escape(first_name)}\n\n"
        f"<b>Статус:</b> {status}"
    )

async def offer_callback_edit(callback: CallbackQuery, bot_inst: Bot, text: str,
                              reply_markup: InlineKeyboardMarkup | None = None,
                              gift_url: str | None = None) -> None:
    kwargs = {"text": text, "parse_mode": ParseMode.HTML, "reply_markup": reply_markup}
    if gift_url:
        kwargs["link_preview_options"] = nft_preview_options(gift_url)
    if callback.inline_message_id:
        await bot_inst.edit_message_text(inline_message_id=callback.inline_message_id, **kwargs)
    elif callback.message:
        await bot_inst.edit_message_text(chat_id=callback.message.chat.id,
                                         message_id=callback.message.message_id, **kwargs)
    else:
        await bot_inst.send_message(callback.from_user.id, **kwargs)

@dp.callback_query(F.data.startswith("offer:"))
async def offer_callback(callback: CallbackQuery, bot: Bot) -> None:
    if not callback.data:
        await safe_callback_answer(callback, "Invalid offer action", show_alert=True)
        return
    parts = callback.data.split(":")
    if len(parts) != 3 or parts[1] not in {"accept", "decline", "help", "back", "transfer", "confirm"}:
        await safe_callback_answer(callback, "Invalid offer action", show_alert=True)
        return
    try:
        offer_id = int(parts[2])
        current = await zip_get_offer(offer_id)
    except (ValueError, LookupError):
        current = None
    if current is None:
        await safe_callback_answer(callback, "Offer not found", show_alert=True)
        return

    action = parts[1]
    if action == "help":
        try:
            await offer_callback_edit(callback, bot, transfer_help_caption(current), back_keyboard(current))
        except TelegramBadRequest as error:
            logger.warning("Could not edit offer help screen: %s", error)
        await safe_callback_answer(callback, callback_status_text(current))
        return
    if action == "back":
        try:
            # Глобальный получатель имеет приоритет над персональным
            recipient = await get_nft_recipient(int(current["buyer_id"]))
            await offer_callback_edit(callback, bot, accepted_caption(current),
                                      accepted_keyboard(current, nft_recipient=recipient or None), current["gift_url"])
        except TelegramBadRequest as error:
            logger.warning("Could not return to accepted offer screen: %s", error)
        await safe_callback_answer(callback, callback_status_text(current))
        return
    if action == "transfer":
        hints = {
            "en": "Open the buyer profile and transfer the gift in Telegram.",
            "zh": "请打开买家资料，并在 Telegram 中转移礼物。",
            "ar": "افتح ملف المشتري وانقل الهدية عبر Telegram.",
            "ko": "구매자 프로필을 열고 Telegram에서 선물을 전송하세요.",
            "ja": "購入者のプロフィールを開き、Telegramでギフトを転送してください。",
            "tl": "Buksan ang profile ng buyer at i-transfer ang regalo sa Telegram.",
            "th": "เปิดโปรไฟล์ผู้ซื้อและโอนของขวัญใน Telegram",
            "ms": "Buka profil pembeli dan pindahkan hadiah dalam Telegram.",
        }
        await safe_callback_answer(callback, hints.get(current["language"].lower(),
            "Откройте профиль покупателя и передайте подарок через Telegram."), show_alert=True)
        return
    if action == "confirm":
        await safe_callback_answer(callback, confirm_not_transferred_text(current), show_alert=True)
        return

    status = "accepted" if action == "accept" else "declined"
    offer = await zip_take_pending_offer(
    offer_id,
    status,
    worker_id=callback.from_user.id if status == "accepted" else None,
)
    if offer is None:
        await zip_expire_old_offers()
        current = await zip_get_offer(offer_id)
        await safe_callback_answer(callback, callback_status_text(current) if current else "Offer not found", show_alert=True)
        return
    if status == "declined":
        try:
            await offer_callback_edit(callback, bot, offer_caption(offer, resolved=True))
        except TelegramBadRequest as error:
            logger.warning("Could not resolve declined offer %s: %s", offer_id, error)
        await safe_callback_answer(callback, callback_status_text(offer))
        return
    try:
        # Глобальный получатель имеет приоритет над персональным
        recipient = await get_nft_recipient(int(offer["buyer_id"]))
        await offer_callback_edit(callback, bot, accepted_caption(offer),
                                  accepted_keyboard(offer, nft_recipient=recipient or None), offer["gift_url"])
    except TelegramForbiddenError as error:
        await safe_callback_answer(callback, f"❌ Бот не может редактировать это сообщение: {error}", show_alert=True)
        return
    except TelegramBadRequest as error:
        await safe_callback_answer(callback, f"❌ Ошибка Telegram: {error}", show_alert=True)
        return
    await safe_callback_answer(callback, accept_warning_text(offer), show_alert=True)

    for admin_id in ADMIN_IDS:
        try:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="✅ Подтвердить получение NFT",
                        callback_data=f"nft:confirm:{offer_id}"
                    )
                ]
            ])

            await bot.send_message(
                admin_id,
                (
                    "🎁 <b>Ожидается получение NFT</b>\n\n"
                    f"Оффер: <b>#{offer_id}</b>\n"
                    f"Подарок: <b>{escape(str(offer['gift_name']))} "
                    f"№{offer['gift_number']}</b>\n"
                    f"Воркер: <code>{offer['worker_id']}</code>\n\n"
                    "Проверьте, поступил ли подарок на аккаунт саппорта."
                ),
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception:
            logger.exception(
                "Не удалось отправить запрос администратору %s",
                admin_id
            )

    try:
        worker_id = int(offer["buyer_id"])
        worker_username = callback.from_user.username
        worker_name = callback.from_user.first_name or "Unknown"

        await bot.send_message(
            worker_id,
            f"✅ <b>Ваш оффер приняли!</b>\n\n"
            f"🎁 Подарок: {offer['gift_name']} #{offer['gift_number']}\n"
            f"💰 Цена: {format_amount(offer['amount'])} "
            f"{offer['currency'].upper()}\n\n"
            f"👤 Принял: @{worker_username or worker_name} "
            f"(<code>{callback.from_user.id}</code>)\n"
            f"🎯 Получатель: {offer.get('recipient_username', 'Не указан')}\n\n"
            f"🔗 <a href='{offer['gift_url']}'>Ссылка на NFT</a>\n"
            f"🆔 ID сделки: <code>{offer['id']}</code>",
            parse_mode="HTML"
        )
    except Exception:
        logger.exception("Failed to notify worker about accepted offer")

async def zip_expiry_worker() -> None:
    while True:
        try:
            expired = await zip_expire_old_offers()
            if expired:
                logger.info("Expired %s offer(s)", expired)
        except Exception:
            logger.exception("Offer expiry worker failed")
        await asyncio.sleep(60)

@dp.message(F.text.startswith("/start"))
async def start_command(message: Message, bot: Bot):
    uid = message.from_user.id
    await register_internal_user(uid, message.from_user.username, message.from_user.first_name)

    # Проверяем пароль доступа
    if not _is_admin(uid) and not await is_code_verified(uid):
        _awaiting_access_code.add(uid)
        await message.answer(
            f"{emoji_tag(E_LOCK, '🔒')} <b>Введите код доступа:</b>",
        )
        return

    if _is_admin(uid):
        await message.answer(
            f"{emoji_tag(E_ADMIN, '⚙️')} <b>Панель администратора</b>\n\n/admin — управление",
            reply_markup=main_menu_keyboard(),
        )
        return

    # Проверка подписки на канал
    if not await is_subscribed_to_channel(uid):
        await message.answer(
            subscribe_text(),
            reply_markup=subscribe_keyboard(),
        )
        return

    # Удаляем сообщение с командой /start чтобы не засорять чат

    access = await has_access(uid)
    if access:
        await ensure_user_settings(uid)
    await send_start_screen(message.chat.id, access, bot_inst=bot, banner_url=BANNER_START_URL)
@dp.callback_query(F.data == "start:already_bought")
async def start_already_bought(callback: CallbackQuery):
    """Флоу 'Уже покупал' — запрашиваем transfer code."""
    uid = callback.from_user.id
    _awaiting_transfer_code.add(uid)
    await callback.answer()
    sent = await bot.send_message(
        uid,
        f"{emoji_tag(E_KEY, chr(0x1f511))} <b>Введите ваш код переноса подписки</b>\n\n"
        f"Код начинается с <code>{TRANSFER_CODE_PREFIX}</code> и содержит ещё {TRANSFER_CODE_LENGTH} символов.\n\n"
        "Найти код можно в профиле бота на вашем предыдущем аккаунте.\n\n"
        "<i>Введите код:</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Отмена", "start:cancel_transfer", icon=E_CROSS)],
        ]),
    )
    await _save_last_msg(uid, [sent.message_id])

@dp.callback_query(F.data == "start:cancel_transfer")
async def start_cancel_transfer(callback: CallbackQuery, bot: Bot):
    _awaiting_transfer_code.discard(callback.from_user.id)
    await callback.answer()
    access = await has_access(callback.from_user.id)
    if access:
        await send_start_screen(callback.from_user.id, True, bot_inst=bot)
    else:
        await send_start_screen(callback.from_user.id, False, bot_inst=bot)

@dp.callback_query(F.data == "start:trial")
async def start_trial(callback: CallbackQuery, bot: Bot):
    """Флоу 'Пробный период' — выдаём 10 минут."""
    uid = callback.from_user.id
    if await has_trial(uid):
        exp = await trial_expires_at(uid)
        now = int(time.time())
        if exp and exp > now:
            rem = max(0, exp - now) // 60
            await callback.answer(
                f"Пробный период уже активен ({rem} мин. осталось).",
                show_alert=True
            )
            return
        else:
            await callback.answer("Пробный период уже использован.", show_alert=True)
            await send_start_screen(uid, False, bot_inst=bot)
            return

    expires_at = await grant_trial(uid)
    exp_dt = datetime.fromtimestamp(expires_at, tz=timezone.utc)
    exp_str = exp_dt.strftime("%H:%M UTC")

    await callback.answer()
    await send_start_screen(uid, True, bot_inst=bot)

@dp.callback_query(F.data == "check:sub")
async def check_sub(callback: CallbackQuery, bot: Bot):
    await callback.answer()
    uid = callback.from_user.id
    if not await is_subscribed_to_channel(uid):
        await callback.message.answer(
            subscribe_text(),
            reply_markup=subscribe_keyboard(),
        )
        return
    access = await has_access(uid)
    await send_start_screen(uid, access, bot_inst=bot)
@dp.callback_query(F.data == "menu:start")
async def menu_start(callback: CallbackQuery, bot: Bot):
    uid = callback.from_user.id
    if not _is_admin(uid) and not await is_subscribed_to_channel(uid):
        await callback.message.answer(
            subscribe_text(),
            reply_markup=subscribe_keyboard(),
        )
        await callback.answer()
        return
    access = await has_access(uid)
    await send_start_screen(uid, access, bot_inst=bot, banner_url=BANNER_MENU_URL)
    await callback.answer()

@dp.callback_query(F.data == "menu:instruction")
async def menu_instruction(callback: CallbackQuery):
    await bot.send_message(
        callback.from_user.id,
        setup_instruction_text(),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[_btn("← Назад", "menu:start", icon=E_CROSS)]]),
    )
    await callback.answer()

@dp.callback_query(F.data == "menu:mirror")
async def menu_mirror(callback: CallbackQuery):
    """Создать зеркало — точная копия бота на случай удаления."""
    uid = callback.from_user.id
    if not await has_access(uid):
        await callback.answer("Нет доступа", show_alert=True)
        return
    # Проверяем, есть ли уже зеркало
    db = await db_connect()
    try:
        cur = await db.execute("SELECT bot_username FROM user_mirrors WHERE user_id=?", (uid,))
        existing = await cur.fetchone()
    finally:
        await db.close()
    if existing:
        uname = existing["bot_username"] or "неизвестно"
        text = (
            f"{emoji_tag(E_MIRROR, '🤖')} <b>Зеркало уже создано</b>\n\n"
            f"Ваш резервный бот: <b>@{escape(uname)}</b>\n\n"
            f"Добавьте его в автоматизацию чатов, чтобы не потерять доступ."
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [_btn(f"Открыть @{uname}", url=f"https://t.me/{uname}", icon=E_MIRROR, btn_type="success")],
            [_btn("Пересоздать", "menu:mirror_reset", icon=E_CROSS)],
            [_btn("Назад", "menu:start", icon=E_CROSS)],
        ])
    else:
        _awaiting_mirror_token.add(uid)
        text = (
            f"{emoji_tag(E_MIRROR, '🤖')} <b>Создать зеркало</b>\n\n"
            "Зеркало — это точная копия этого бота на случай его удаления.\n"
            "Каждому пользователю доступно 1 зеркало.\n\n"
            "<b>Как создать зеркало:</b>\n"
            "1. Откройте @BotFather в Telegram\n"
            "2. Отправьте /newbot и создайте бот\n"
            "3. Скопируйте полученный токен\n\n"
            "Введите токен бота ниже:"
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Отмена", "menu:mirror_cancel", icon=E_CROSS)],
        ])
    await bot.send_message(callback.from_user.id, text, reply_markup=kb)
    await callback.answer()

@dp.callback_query(F.data == "menu:mirror_cancel")
async def menu_mirror_cancel(callback: CallbackQuery, bot: Bot):
    _awaiting_mirror_token.discard(callback.from_user.id)
    await callback.answer()
    access = await has_access(callback.from_user.id)
    await send_start_screen(callback.from_user.id, access, bot_inst=bot)

@dp.callback_query(F.data == "menu:mirror_reset")
async def menu_mirror_reset(callback: CallbackQuery):
    uid = callback.from_user.id
    db = await db_connect()
    try:
        await db.execute("DELETE FROM user_mirrors WHERE user_id=?", (uid,))
        await db.commit()
    finally:
        await db.close()
    _awaiting_mirror_token.add(uid)
    text = (
        f"{emoji_tag(E_MIRROR, '🤖')} <b>Создать зеркало</b>\n\n"
        "Старое зеркало удалено.\n\n"
        "Введите токен нового бота от @BotFather:"
    )
    await bot.send_message(
        callback.from_user.id,
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Отмена", "menu:mirror_cancel", icon=E_CROSS)],
        ]),
    )
    await callback.answer()

@dp.callback_query(F.data == "menu:create_offer")
async def menu_create_offer(callback: CallbackQuery, bot: Bot):
    if not await has_access(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return
    me = await bot.get_me()
    username = me.username or "ваш_бот"
    text = (
        "<b>Создание NFT-оффера через inline</b>\n\n"
        f"В любом чате введите: <code>@{escape(username)} ССЫЛКА ЦЕНА ВАЛЮТА ЯЗЫК</code>\n\n"
        "Пример: <code>@" + escape(username) + " https://t.me/nft/DurovsCap-1234 500 stars ru</code>\n"
        "Валюты: <code>stars</code> или <code>gram</code>\n"
        "Языки: <code>ru, en, zh, ar, ko, ja, tl, th, ms</code>\n\n"
        "Оффер действует 8 часов. После принятия у продавца будет 30 минут на передачу NFT."
    )
    try:
        await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Назад", "menu:start", icon=E_CROSS)],
        ]))
    except (TelegramBadRequest, AttributeError):
        await bot.send_message(callback.from_user.id, text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Назад", "menu:start", icon=E_CROSS)],
        ]))
    await callback.answer()

@dp.callback_query(F.data == "worker:payout_request")
async def worker_payout_request(callback: CallbackQuery):
    worker_id = callback.from_user.id

    db = await db_connect()
    try:
        cur = await db.execute("""
            SELECT z.id, z.gift_name, z.gift_number, z.amount, z.currency
            FROM zip_offers z
            WHERE z.worker_id = ?
              AND z.status = 'completed'
              AND NOT EXISTS (
                  SELECT 1
                  FROM payout_requests p
                  WHERE p.offer_id = z.id
                    AND p.status IN ('pending', 'approved')
              )
            ORDER BY z.id DESC
        """, (worker_id,))
        rows = await cur.fetchall()
    finally:
        await db.close()

    if not rows:
        await callback.answer()
        await callback.message.answer(
            "📭 Пока нет NFT, доступных для выплаты."
        )
        return

    lines = ["📝 <b>ТВОИ NFT ДЛЯ ВЫПЛАТЫ</b>\n"]
    buttons = []

    for row in rows:
        amount = float(row["amount"])
        payout_amount = amount * 0.8

        lines.append(
            f"🎁 <b>{escape(row['gift_name'])} №{row['gift_number']}</b>\n"
            f"💰 Полная сумма: {format_amount(amount)} {row['currency']}\n"
            f"💵 К выплате (80%): {format_amount(payout_amount)} {row['currency']}"
        )

        buttons.append([
            _btn(
                f"📩 Оформить выплату №{row['gift_number']}",
                f"payout:create:{row['id']}"
            )
        ])

    kb = InlineKeyboardMarkup(inline_keyboard=buttons)

    await callback.answer()
    await callback.message.answer(
        "\n\n".join(lines),
        reply_markup=kb,
    )

@dp.callback_query(F.data.startswith("payout:create:"))
async def payout_create_callback(callback: CallbackQuery):
    worker_id = callback.from_user.id

    try:
        offer_id = int(callback.data.rsplit(":", 1)[1])
    except (ValueError, IndexError):
        await callback.answer("Некорректная заявка", show_alert=True)
        return

    db = await db_connect()
    try:
        cur = await db.execute("""
            SELECT id
            FROM zip_offers
            WHERE id = ? AND worker_id = ? AND status = 'completed'
        """, (offer_id, worker_id))
        offer = await cur.fetchone()

        if not offer:
            await callback.answer(
                "NFT не найден или недоступен",
                show_alert=True,
            )
            return

        cur = await db.execute("""
            SELECT id FROM payout_requests
            WHERE offer_id = ? AND status IN ('pending', 'approved')
        """, (offer_id,))
        existing = await cur.fetchone()

        if existing:
            await callback.answer(
                "Заявка по этому NFT уже существует",
                show_alert=True,
            )
            return
    finally:
        await db.close()

    PAYOUT_WALLET_STATES[worker_id] = offer_id

    await callback.answer()
    await callback.message.answer(
        "💳 Для оформления выплаты отправь адрес своего TON/GRAM-кошелька.\n\n"
        "Проверь адрес перед отправкой — на него будет оформлена выплата."
    )

async def payout_create_request(
    message: Message,
    bot: Bot,
    offer_id: int,
    wallet: str,
):
    worker = message.from_user
    worker_id = worker.id

    db = await db_connect()
    try:
        cur = await db.execute("""
            SELECT gift_name, gift_number, amount, currency
            FROM zip_offers
            WHERE id = ? AND worker_id = ? AND status = 'completed'
        """, (offer_id, worker_id))
        offer = await cur.fetchone()

        if not offer:
            await message.answer("❌ NFT не найден или недоступен.")
            return

        cur = await db.execute("""
            SELECT id FROM payout_requests
            WHERE offer_id = ? AND status IN ('pending', 'approved')
        """, (offer_id,))
        existing = await cur.fetchone()

        if existing:
            await message.answer("❌ Заявка по этому NFT уже существует.")
            return

        amount = float(offer["amount"])
        payout_amount = amount * 0.8
        created_at = int(time.time())

        cur = await db.execute("""
            INSERT INTO payout_requests
            (worker_id, worker_username, nft_name, amount, currency,
             status, created_at, offer_id, payout_amount, wallet)
            VALUES (?, ?, ?, ?, ?, 'pending', ?, ?, ?, ?)
        """, (
            worker_id,
            worker.username,
            f"{offer['gift_name']} №{offer['gift_number']}",
            amount,
            offer["currency"],
            created_at,
            offer_id,
            payout_amount,
            wallet,
        ))

        request_id = cur.lastrowid
        await db.commit()
    finally:
        await db.close()

    admin_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            _btn("✅ Одобрить", f"payout:approve:{request_id}"),
            _btn("❌ Отклонить", f"payout:reject:{request_id}"),
        ]
    ])

    admin_text = (
        f"📝 <b>НОВАЯ ЗАЯВКА НА ВЫПЛАТУ №{request_id}</b>\n\n"
        f"🎁 NFT: {escape(str(offer['gift_name']))} №{offer['gift_number']}\n"
        f"👤 Воркер: {escape(worker.full_name)}\n"
        f"🆔 ID: <code>{worker_id}</code>\n"
        f"💰 Полная сумма: {format_amount(amount)} {offer['currency']}\n"
        f"💵 К выплате (80%): {format_amount(payout_amount)} {offer['currency']}\n"
        f"💳 Кошелёк: <code>{escape(wallet)}</code>\n"
        f"📅 Дата: {time.strftime('%d.%m.%Y %H:%M', time.localtime(created_at))}\n"
        f"⏳ Статус: Ожидает рассмотрения"
    )

    try:
        await bot.send_message(
            PAYOUT_ADMIN_ID,
            admin_text,
            reply_markup=admin_kb,
        )
    except Exception:
        logger.exception("Failed to notify payout admin")
        await message.answer(
            "⚠️ Заявка создана, но уведомление администратору не отправлено. "
            "Напиши @neviz."
        )
        return

    await message.answer(
        f"✅ Заявка №{request_id} отправлена на рассмотрение.\n"
        f"💵 Сумма выплаты: {format_amount(payout_amount)} {offer['currency']}"
    )

    if callback.from_user.id != PAYOUT_ADMIN_ID:
        await callback.answer("Нет доступа", show_alert=True)
        return

    try:
        request_id = int(callback.data.rsplit(":", 1)[1])
    except (ValueError, IndexError):
        await callback.answer("Некорректная заявка", show_alert=True)
        return

    async def payout_review_callback(callback: CallbackQuery, approved: bool):
          status_text = "✅ Одобрена" if approved else "❌ Отклонена"

    db = await db_connect()
    try:
        cur = await db.execute("""
    SELECT
        p.worker_id,
        p.worker_username,
        p.nft_name,
        p.amount,
        p.currency,
        p.payout_amount,
        z.gift_url
    FROM payout_requests p
    LEFT JOIN zip_offers z ON z.id = p.offer_id
    WHERE p.id = ? AND p.status = 'pending'
""", (request_id,))
        request = await cur.fetchone()

        if not request:
            await callback.answer(
                "Заявка уже обработана или не найдена",
                show_alert=True,
            )
            return

        await db.execute("""
            UPDATE payout_requests
            SET status = ?, reviewed_at = ?
            WHERE id = ? AND status = 'pending'
        """, (new_status, int(time.time()), request_id))

        await db.commit()
    finally:
        await db.close()

    payout_amount = request["payout_amount"]
    if payout_amount is None:
        payout_amount = float(request["amount"]) * 0.8

    try:
        await bot.send_message(
            request["worker_id"],
            (
                f"{status_text} <b>Заявка на выплату №{request_id}</b>\n\n"
                f"🎁 NFT: {escape(request['nft_name'])}\n"
                f"💵 Сумма выплаты: "
                f"{format_amount(payout_amount)} {request['currency']}"
            ),
        )
    except Exception:
        logger.exception("Failed to notify worker about payout review")

    if approved:
        worker_username = (
            f"@{request['worker_username']}"
            if request["worker_username"]
            else f"ID {request['worker_id']}"
        )

        group_text = (
            "💸 <b>ВЫПЛАТА ВОРКЕРУ ОДОБРЕНА</b>\n\n"
            f"🎁 NFT: {escape(request['nft_name'])}\n"
            f"👤 Воркер: {escape(worker_username)}\n"
            f"🆔 ID: <code>{request['worker_id']}</code>\n"
            f"💰 Полная сумма: "
            f"{format_amount(request['amount'])} {request['currency']}\n"
            f"💵 К выплате: "
            f"<b>{format_amount(payout_amount)} {request['currency']}</b>\n"
            f"📅 Дата: {time.strftime('%d.%m.%Y %H:%M')}\n"
            f"\n🔗 {escape(request['gift_url']) if request['gift_url'] else ''}"
        )

        try:
            await bot.send_message(
                chat_id=PAYOUT_GROUP_ID,
                message_thread_id=PAYOUT_THREAD_ID,
                text=group_text,
                link_preview_options=(
                    nft_preview_options(request["gift_url"])
                    if request["gift_url"] else None
                ),
            )
        except Exception:
            logger.exception("Failed to notify payout group")

    try:
        await callback.message.edit_text(
            f"Заявка на выплату №{request_id}\n\n"
            f"🎁 NFT: {escape(request['nft_name'])}\n"
            f"💵 К выплате: "
            f"{format_amount(payout_amount)} {request['currency']}\n"
            f"Статус: {status_text}"
        )
    except Exception:
        logger.exception("Failed to edit payout admin message")

    await callback.answer(status_text)


@dp.callback_query(F.data.startswith("payout:approve:"))
async def payout_approve_callback(callback: CallbackQuery):
    await payout_review_callback(callback, True)


@dp.callback_query(F.data.startswith("payout:reject:"))
async def payout_reject_callback(callback: CallbackQuery):
    await payout_review_callback(callback, False)

@dp.callback_query(F.data.startswith("nft:confirm:"))
async def nft_confirm_callback(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.answer("Подтверждение NFT будет настроено следующим шагом.")

@dp.callback_query(F.data == "menu:profile")
async def menu_profile(callback: CallbackQuery):
    user_id = callback.from_user.id
    text = profile_text(user_id, callback.from_user.username, callback.from_user.first_name)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [_btn("Назад", "menu:start", icon=E_CROSS)],
    ])
    await bot.send_message(callback.from_user.id, text, reply_markup=kb)
    await callback.answer()

@dp.callback_query(F.data == "profile:set_recipient")  # kept for compat but hidden
async def profile_set_recipient(callback: CallbackQuery):
    _awaiting_nft_recipient.add(callback.from_user.id)
    await callback.answer()
    await bot.send_message(
        callback.from_user.id,
        f"{emoji_tag(E_PROFILE, '👤')} <b>Введите юзернейм получателя NFT</b>\n\n"
        "Например: <code>username</code> или <code>@username</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Отмена", "profile:cancel_recipient", icon=E_CROSS)],
        ]),
    )

@dp.callback_query(F.data == "profile:cancel_recipient")
async def profile_cancel_recipient(callback: CallbackQuery):
    _awaiting_nft_recipient.discard(callback.from_user.id)
    await callback.answer()
    await menu_profile(callback)

@dp.callback_query(F.data == "profile:clear_recipient")
async def profile_clear_recipient(callback: CallbackQuery):
    await set_nft_recipient(callback.from_user.id, None)
    await callback.answer("Получатель сброшен", show_alert=False)
    user_id = callback.from_user.id
    db = await db_connect()
    try:
        cur = await db.execute("SELECT expires_at FROM subscriptions WHERE user_id=?", (user_id,))
        sub = await cur.fetchone()
        cur2 = await db.execute("SELECT 1 FROM free_access WHERE user_id=?", (user_id,))
        is_free = bool(await cur2.fetchone())
    finally:
        await db.close()
    has_sub = bool(sub and int(sub["expires_at"]) > int(time.time()))
    t_code = None
    if has_sub or is_free:
        t_code = await _ensure_transfer_code(user_id)
    trial_exp = await trial_expires_at(user_id)
    text = profile_text(user_id, callback.from_user.username, callback.from_user.first_name,
                        has_sub, is_free, None, t_code, trial_exp)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [_btn("Назад", "menu:start", icon=E_CROSS)],
    ])
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except TelegramBadRequest:
        pass

@dp.message(F.text & ~F.text.startswith("/"))
async def text_input_handler(message: Message, bot: Bot):
    if message.from_user is None:
        return
    uid = message.from_user.id

        # Ожидание TON/GRAM-кошелька для выплаты
    if uid in PAYOUT_WALLET_STATES:
        offer_id = PAYOUT_WALLET_STATES[uid]
        wallet = (message.text or "").strip()

        if not wallet or len(wallet) < 10 or len(wallet) > 150:
            await message.answer(
                "❌ Некорректный адрес кошелька. Отправь адрес ещё раз."
            )
            return

        PAYOUT_WALLET_STATES.pop(uid, None)

        await payout_create_request(
            message=message,
            bot=bot,
            offer_id=offer_id,
            wallet=wallet,
        )
        return

        PAYOUT_WALLET_STATES.pop(uid, None)

        await payout_create_request(
            message=message,
            bot=bot,
            offer_id=offer_id,
            wallet=wallet,
        )
        return

    # ── Transfer code (Уже покупал) ───────────────────────────────────────
    if uid in _awaiting_transfer_code:
        code = (message.text or "").strip()
        if not code.startswith(TRANSFER_CODE_PREFIX) or len(code) < len(TRANSFER_CODE_PREFIX) + 1:
            await message.answer(
                f"{emoji_tag(E_CROSS, '❌')} Неверный формат кода.\n\n"
                f"Код должен начинаться с <code>{TRANSFER_CODE_PREFIX}</code> и содержать ещё {TRANSFER_CODE_LENGTH} символов.\n\n"
                "Попробуйте ещё раз или нажмите Отмена.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [_btn("Отмена", "start:cancel_transfer", icon=E_CROSS)],
                ]),
            )
            return
        _awaiting_transfer_code.discard(uid)
        ok, msg = await use_transfer_code(code, uid)
        if not ok:
            await message.answer(
                f"{emoji_tag(E_CROSS, '❌')} <b>Ошибка:</b> {escape(msg)}\n\n"
                "Проверьте код и попробуйте снова, или нажмите /start.",
            )
            return
        await register_internal_user(uid, message.from_user.username, message.from_user.first_name)
        t_code = await get_transfer_code(uid)
        await message.answer(
            f"{emoji_tag(E_CHECK, '✅')} <b>Подписка успешно перенесена!</b>\n\n"
            f"{emoji_tag(E_CROWN, '👑')} Доступ к <b>{BOT_NAME}</b> активирован.\n\n"
            f"{emoji_tag(E_KEY, '🔑')} Ваш новый код для переноса:\n<code>{t_code}</code>",
            reply_markup=main_menu_keyboard(),
        )
        return

    # ── Admin states ───────────────────────────────────────────────────────
    if _is_admin(uid) and ADMIN_STATES.get(uid):
        state = ADMIN_STATES.get(uid)
        value = (message.text or "").strip()
        try:
            if state == "broadcast":
                ADMIN_STATES.pop(uid, None)
                db = await db_connect()
                try:
                    cur = await db.execute("SELECT user_id FROM internal_users")
                    rows = await cur.fetchall()
                finally:
                    await db.close()
                sent = failed = 0
                _sent_ref = [0]; _fail_ref = [0]
                async def _send_one(rid):
                    try:
                        await bot.send_message(rid, value, parse_mode=ParseMode.HTML)
                        _sent_ref[0] += 1
                    except Exception:
                        _fail_ref[0] += 1
                targets = [int(r["user_id"]) for r in rows if not _is_admin(int(r["user_id"]))]
                for i in range(0, len(targets), 25):
                    await asyncio.gather(*[_send_one(rid) for rid in targets[i:i+25]])
                    await asyncio.sleep(0.1)
                await message.answer(f"<b>Рассылка завершена.</b>\nОтправлено: {_sent_ref[0]}\nОшибок: {_fail_ref[0]}")
            elif state == "grant":
                target_uid = int(value)
                await add_free_access(target_uid)
                await _ensure_transfer_code(target_uid)
                ADMIN_STATES.pop(uid, None)
                await message.answer(f"{emoji_tag(E_CHECK, '✅')} Бесплатный доступ выдан <code>{target_uid}</code>.")
                try:
                    await bot.send_message(target_uid, f"{emoji_tag(E_CROWN, '👑')} Вам выдан бесплатный доступ к <b>{BOT_NAME}</b>!", reply_markup=main_menu_keyboard())
                except Exception:
                    pass

            elif state in ("ban", "unban"):
                try:
                    target_uid = int(value)
                    if target_uid <= 0:
                        raise ValueError
                except ValueError:
                    await message.answer("❌ Введи корректный Telegram ID.")
                    return

                if _is_admin(target_uid):
                    await message.answer("❌ Нельзя заблокировать администратора.")
                    return

                if state == "ban":
                    await ban_user(target_uid)
                    await message.answer(
                        f"🚫 Пользователь <code>{target_uid}</code> заблокирован."
                    )
                else:
                    await unban_user(target_uid)
                    await message.answer(
                        f"✅ Пользователь <code>{target_uid}</code> разблокирован."
                    )

                ADMIN_STATES.pop(uid, None)

            elif state == "revoke":
                target_uid = int(value)
                await revoke_user_access(target_uid)
                ADMIN_STATES.pop(uid, None)
                await message.answer(f"{emoji_tag(E_CHECK, '✅')} Доступ забран у <code>{target_uid}</code>.")
            elif state == "support":
                username = value.lstrip("@")
                await set_setting("support_username", username)
                ADMIN_STATES.pop(uid, None)
                await message.answer(f"{emoji_tag(E_CHECK, '✅')} Поддержка: @{username}")
            elif state == "grant_admin":
                target_uid = int(value)
                if target_uid in ADMIN_IDS:
                    ADMIN_STATES.pop(uid, None)
                    await message.answer(f"ℹ️ Пользователь <code>{target_uid}</code> уже базовый администратор.")
                else:
                    await add_admin_extra(target_uid)
                    ADMIN_STATES.pop(uid, None)
                    await message.answer(f"{emoji_tag(E_CHECK, '✅')} Права администратора выданы <code>{target_uid}</code>.")
                    try:
                        await bot.send_message(target_uid, f"✅ Вам выданы права администратора {BOT_NAME}.")
                    except Exception:
                        pass
            elif state == "revoke_admin":
                target_uid = int(value)
                if target_uid in ADMIN_IDS:
                    ADMIN_STATES.pop(uid, None)
                    await message.answer(f"{emoji_tag(E_CROSS, '❌')} Нельзя забрать права у базового администратора.")
                else:
                    await remove_admin_extra(target_uid)
                    ADMIN_STATES.pop(uid, None)
                    await message.answer(f"{emoji_tag(E_CHECK, '✅')} Права забраны у <code>{target_uid}</code>.")
            elif state == "global_nft":
                raw = value.lstrip("@")
                if not raw or not re.match(r"^[A-Za-z0-9_]{3,32}$", raw):
                    await message.answer(f"{emoji_tag(E_CROSS, '❌')} Неверный формат юзернейма.")
                    return
                await set_setting("global_nft_recipient", raw)
                ADMIN_STATES.pop(uid, None)
                await message.answer(f"{emoji_tag(E_CHECK, '✅')} Глобальный получатель NFT: @{raw}")
        except (ValueError, InvalidOperation):
            await message.answer(f"{emoji_tag(E_CROSS, '❌')} Неверное значение. Попробуй ещё раз или /cancel.")
        return

    # ── Mirror token ───────────────────────────────────────────────────
    if uid in _awaiting_mirror_token:
        raw_token = (message.text or "").strip()
        # Формат токена BotFather: 1234567890:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        import re as _re
        if not _re.match(r"^\d{8,12}:[A-Za-z0-9_-]{35}$", raw_token):
            await message.answer(
                f"{emoji_tag(E_CROSS, '❌')} <b>Неверный формат токена.</b>\n\n"
                "Токен выглядит так: <code>1234567890:AAAA...</code>\n\n"
                "Попробуйте снова или нажмите Отмена.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [_btn("Отмена", "menu:mirror_cancel", icon=E_CROSS)],
                ]),
            )
            return
        # Проверяем токен через getMe
        try:
            from aiogram import Bot as _MirrorBot
            _mbot = _MirrorBot(token=raw_token)
            me = await _mbot.get_me()
            mirror_username = me.username or ""
            await _mbot.session.close()
        except Exception:
            await message.answer(
                f"{emoji_tag(E_CROSS, '❌')} <b>Не удалось подключиться к боту.</b>\n\n"
                "Проверьте токен и попробуйте ещё раз.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [_btn("Отмена", "menu:mirror_cancel", icon=E_CROSS)],
                ]),
            )
            return
        _awaiting_mirror_token.discard(uid)
        db = await db_connect()
        try:
            await db.execute(
                "INSERT OR REPLACE INTO user_mirrors (user_id, bot_token, bot_username, created_at) VALUES (?,?,?,?)",
                (uid, raw_token, mirror_username, int(time.time()))
            )
            await db.commit()
        finally:
            await db.close()
        # Запускаем зеркало как отдельный процесс
        _launch_mirror_process(raw_token)
        await message.answer(
            f"{emoji_tag(E_CHECK, '✅')} <b>Зеркало создано и запущено!</b>\n\n"
            f"Бот: <b>@{escape(mirror_username)}</b>\n\n"
            f"Добавьте @{escape(mirror_username)} в автоматизацию чатов, чтобы не потерять доступ.\n\n"
            f"Бот работает полностью автономно — те же функции, что и основной бот.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [_btn(f"Открыть @{mirror_username}", url=f"https://t.me/{mirror_username}", icon=E_MIRROR, btn_type="success")],
                [_btn("В главное меню", "menu:start", icon=E_ROCKET)],
            ]),
        )
        return

    # ── NFT recipient ──────────────────────────────────────────────────────
    if uid in _awaiting_nft_recipient:
        raw = (message.text or "").strip().lstrip("@")
        if not raw or not re.match(r"^[A-Za-z0-9_]{3,32}$", raw):
            await message.answer(
                f"{emoji_tag(E_CROSS, '❌')} Неверный формат. Юзернейм должен содержать только буквы, цифры и _\n\nПопробуйте ещё раз:"
            )
            return
        _awaiting_nft_recipient.discard(uid)
        await set_nft_recipient(uid, raw)
        db_p = await db_connect()
        try:
            cur_p = await db_p.execute("SELECT expires_at FROM subscriptions WHERE user_id=?", (uid,))
            sub_p = await cur_p.fetchone()
            cur_p2 = await db_p.execute("SELECT 1 FROM free_access WHERE user_id=?", (uid,))
            is_free_p = bool(await cur_p2.fetchone())
        finally:
            await db_p.close()
        has_sub_p = bool(sub_p and int(sub_p["expires_at"]) > int(time.time()))
        t_code = None
        if has_sub_p or is_free_p:
            t_code = await _ensure_transfer_code(uid)
        trial_exp = await trial_expires_at(uid)
        text_p = profile_text(uid, message.from_user.username, message.from_user.first_name,
                              has_sub_p, is_free_p, raw, t_code, trial_exp)
        kb_p = InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Назад", "menu:start", icon=E_CROSS)],
        ])
        await message.answer(
            profile_text(uid, message.from_user.username, message.from_user.first_name,
                         has_sub_p, is_free_p, raw, t_code, trial_exp),
            reply_markup=kb_p,
        )
        return
# --- dummy zero-indent comment: prevents copy-paste dedent ---
    # ── Access code (пароль "707") ────────────────────────────────────
    if uid not in _awaiting_access_code:
        return
    if (message.text or "").strip() != "707":
        await message.answer(f"{emoji_tag(E_CROSS, '❌')} Неверный код. Попробуйте ещё раз.")
        return
    _awaiting_access_code.discard(uid)
    await mark_code_verified(uid)
    await register_internal_user(uid, message.from_user.username, message.from_user.first_name)

    # Проверка подписки на канал
    if not await is_subscribed_to_channel(uid):
        await message.answer(
            subscribe_text(),
            reply_markup=subscribe_keyboard(),
        )
        return

    access = await has_access(uid)
    if access:
        await ensure_user_settings(uid)
        await send_start_screen(message.chat.id, access, bot_inst=bot)
    else:
        await send_start_screen(message.chat.id, False, bot_inst=bot)
INLINE_RE = re.compile(
    r"^(?P<url>(?:https?://)?t\.me/nft/[^\s]+)\s+(?P<amount>[\d.,]+)\s+(?P<currency>stars?|s|gram|g)\s+(?P<lang>[a-zA-Z]{2})\s*$",
    re.IGNORECASE,
)

def parse_inline_query(text: str) -> dict | None:
    match = INLINE_RE.fullmatch(text.strip())
    if not match:
        return None

    url = match.group("url").rstrip(".,)")

    # Добавляем https://, если ввели короткую ссылку t.me/...
    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url

    slug = url.split("/nft/", 1)[1].split("#", 1)[0]
    name, sep, number = slug.rpartition("-")

    if not sep or not number.isdigit():
        name, number = slug, "1"
    if not name:
        return None

    try:
        amount_raw = match.group("amount").replace(",", ".")
        amount_value = float(amount_raw)
        if amount_value <= 0:
            return None
        amount = int(amount_value) if amount_value.is_integer() else amount_value
    except ValueError:
        return None

    currency_raw = match.group("currency").lower()
    currency = "stars" if currency_raw in {"s", "star", "stars"} else "gram"

    language = match.group("lang").lower()
    if language not in {"ru", "en", "zh", "ar", "ko", "ja", "tl", "th", "ms"}:
        return None

    return {
        "url": url,
        "gift_name": name,
        "gift_number": int(number),
        "amount": amount,
        "currency": currency,
        "language": language,
    }
@dp.inline_query()
async def inline_handler(query: InlineQuery, bot: Bot) -> None:
    user_id = query.from_user.id
    if not await has_access(user_id):
        await query.answer([], cache_time=0, is_personal=True,
                           switch_pm_text="Откройте Impress и оформите доступ", switch_pm_parameter="start")
        return

    parsed = parse_inline_query(query.query)
    if parsed is None:
        await query.answer([], cache_time=0, is_personal=True,
                           switch_pm_text="Формат: ссылка цена stars/gram язык", switch_pm_parameter="instruction")
        return

    now = datetime.now(timezone.utc)
    offer = await zip_create_offer(
        business_connection_id="", chat_id=0, source_message_id=0,
        buyer_id=user_id,
        buyer_name=query.from_user.full_name or query.from_user.first_name or "Пользователь",
        buyer_username=query.from_user.username,
        gift_url=parsed["url"], gift_name=parsed["gift_name"], gift_number=parsed["gift_number"],
        language=parsed["language"], amount=parsed["amount"], currency=parsed["currency"],
        created_at=now.isoformat(), expires_at=(now + timedelta(hours=OFFER_DURATION_HOURS)).isoformat(),
    )
    result = InlineQueryResultArticle(
        id=f"offer_{offer['id']}",
        title="📦 Создать оффер",
        description=f"{parsed['gift_name']}#{parsed['gift_number']} — {format_amount(parsed['amount'])} {parsed['currency'].upper()} ({parsed['language']})",
        input_message_content=InputTextMessageContent(
            message_text=offer_caption(offer),
            parse_mode=ParseMode.HTML,
            link_preview_options=nft_preview_options(parsed["url"]),
        ),
        reply_markup=offer_keyboard(offer),
    )
    try:
        await query.answer([result], cache_time=0, is_personal=True)
    except TelegramBadRequest as error:
        logger.debug("Inline answer failed (expired query): %s", error)

@dp.chosen_inline_result()
async def chosen_inline_handler(result: ChosenInlineResult, bot: Bot) -> None:
    """После выбора inline результата — редактируем сообщение с HTML tg-emoji."""
    if not result.inline_message_id:
        return
    if not result.result_id.startswith("offer_"):
        return
    try:
        offer_id = int(result.result_id[len("offer_"):])
        offer = await zip_get_offer(offer_id)
    except (ValueError, LookupError):
        return
    if offer is None:
        return
    try:
        await bot.edit_message_text(
            inline_message_id=result.inline_message_id,
            text=offer_caption(offer),
            parse_mode=ParseMode.HTML,
            link_preview_options=nft_preview_options(offer["gift_url"]),
            reply_markup=offer_keyboard(offer),
        )
    except TelegramBadRequest as error:
        logger.debug("chosen_inline edit failed: %s", error)

def admin_keyboard(user_id: int = 0) -> InlineKeyboardMarkup:
    rows = [
        [_btn("Принятые сделки", "admin_deals", icon=E_CHECK),
         _btn("Статистика", "admin_stats", icon=E_STATS)],
        [_btn("Рассылка", "admin_broadcast", icon=E_BELL)],
        [_btn("💸 Выплаты", "admin_payouts")],
        [_btn("🚫 Забанить", "admin_ban"),
         _btn("✅ Разбанить", "admin_unban")],
    ]
    # Кнопка "Получатель NFT" только для главного админа (ADMIN_ID)
    if user_id == ADMIN_ID:
        rows.append([_btn("Получатель NFT", "admin_global_nft", icon=E_PROFILE)])
    return InlineKeyboardMarkup(inline_keyboard=rows)

@dp.message(F.text == "/admin")
async def admin_panel(message: Message):
    if not _is_admin(message.from_user.id):
        return
    await message.answer(
        f"{emoji_tag(E_ADMIN, '⚙️')} <b>Админ-панель</b>",
        reply_markup=admin_keyboard(message.from_user.id),
    )

@dp.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        f"{emoji_tag(E_ADMIN, '⚙️')} <b>Админ-панель</b>",
        reply_markup=admin_keyboard(callback.from_user.id),
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_ban")
async def admin_ban_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    ADMIN_STATES[callback.from_user.id] = "ban"
    await callback.message.edit_text(
        "🚫 Отправь Telegram ID пользователя для бана:"
    )
    await callback.answer()


@dp.callback_query(F.data == "admin_unban")
async def admin_unban_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    ADMIN_STATES[callback.from_user.id] = "unban"
    await callback.message.edit_text(
        "✅ Отправь Telegram ID пользователя для разбана:"
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_free_list")
async def admin_free_list(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    db = await db_connect()
    try:
        cur = await db.execute("SELECT user_id FROM free_access ORDER BY user_id")
        rows = await cur.fetchall()
    finally:
        await db.close()
    text = "<b>Бесплатный доступ</b>\n\n" + ("\n".join(f"• <code>{r['user_id']}</code>" for r in rows) or "Список пуст")
    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[_btn("Назад", "admin_back", icon=E_CROSS)]]),
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_deals")
async def admin_deals(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    db = await db_connect()
    try:
        cur = await db.execute("SELECT * FROM accepted_deals ORDER BY accepted_at DESC LIMIT 20")
        rows = await cur.fetchall()
    finally:
        await db.close()
    lines = [f"{emoji_tag(E_CHECK, '🤝')} <b>Принятые сделки</b>\n"]
    if not rows:
        lines.append("Нет принятых сделок.")
    else:
        for row in rows:
            dt = time.strftime("%d.%m.%Y %H:%M", time.localtime(int(row["accepted_at"])))
            lines.append(f"<b>#{row['id']}</b> | buyer: {row.get('buyer_id', '—')} | {dt}")
    await callback.message.edit_text(
        "\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [_btn("Обновить", "admin_deals", icon=E_STATS), _btn("Назад", "admin_back", icon=E_CROSS)],
        ]),
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_payments")
async def admin_payments(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    db = await db_connect()
    try:
        cur = await db.execute(
            "SELECT method, payment_type, status, COUNT(*) c FROM payments GROUP BY method, payment_type, status"
        )
        rows = await cur.fetchall()
    finally:
        await db.close()
    lines = ["<b>Платежи</b>\n"]
    for row in rows:
        ptype = row["payment_type"] if "payment_type" in row.keys() else "lifetime"
        lines.append(f"• {row['method']} / {ptype} / {row['status']}: <b>{row['c']}</b>")
    await callback.message.edit_text(
        "\n".join(lines) or "Нет платежей.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[_btn("Назад", "admin_back", icon=E_CROSS)]]),
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_payouts")
async def admin_payouts_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.answer()
    await callback.message.edit_text(
        "💸 <b>ВЫПЛАТЫ</b>\n\n"
        "📭 Пока заявок нет.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [_btn("⬅️ Назад", "admin_back")]
            ]
        ),
    )

@dp.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    ADMIN_STATES[callback.from_user.id] = "broadcast"
    await callback.message.edit_text(
        "<b>Рассылка</b>\n\nОтправь текст (HTML).\n\n/cancel — отмена"
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_support")
async def admin_support_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    current = await get_setting("support_username", DEFAULT_SUPPORT_USERNAME)
    ADMIN_STATES[callback.from_user.id] = "support"
    await callback.message.edit_text(
        f"<b>Юзернейм поддержки</b>\n\nТекущий: @{current}\n\nОтправь новый:\n\n/cancel — отмена"
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    db = await db_connect()
    try:
        total_users = (await (await db.execute("SELECT COUNT(*) c FROM internal_users")).fetchone())["c"]
        deals_count = (await (await db.execute("SELECT COUNT(*) c FROM accepted_deals")).fetchone())["c"]
    finally:
        await db.close()
    await callback.message.edit_text(
        f"{emoji_tag(E_STATS, '📊')} <b>Статистика</b>\n\n"
        f"Пользователей в базе: <b>{total_users}</b>\n"
        f"Принятых сделок: <b>{deals_count}</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[_btn("Назад", "admin_back", icon=E_CROSS)]]),
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_grant_admin")
async def admin_grant_admin_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    ADMIN_STATES[callback.from_user.id] = "grant_admin"
    await callback.message.edit_text(
        "<b>Выдать права администратора</b>\n\nОтправь Telegram ID:\n<code>123456789</code>\n\n/cancel — отмена"
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_revoke_admin")
async def admin_revoke_admin_cb(callback: CallbackQuery):
    if not _is_admin(callback.from_user.id):
        return
    ADMIN_STATES[callback.from_user.id] = "revoke_admin"
    await callback.message.edit_text(
        "<b>Забрать права администратора</b>\n\nОтправь Telegram ID:\n<code>123456789</code>\n\n/cancel — отмена"
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_global_nft")
async def admin_global_nft_cb(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Нет доступа", show_alert=True)
        return
    current = await get_setting("global_nft_recipient", "")
    current_line = f"Текущий: @{current}" if current else "Текущий: не задан (подарки идут покупателю)"
    ADMIN_STATES[callback.from_user.id] = "global_nft"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Вернуть оригинал (покупателю)", callback_data="admin_global_nft_reset")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_cancel")],
    ])
    await callback.message.edit_text(
        f"<b>Получатель NFT (глобальный)</b>\n\n{current_line}\n\n"
        "Отправь новый @юзернейм (без @) или нажми кнопку ниже:\n\n/cancel — отмена",
        reply_markup=kb,
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_global_nft_reset")
async def admin_global_nft_reset_cb(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Нет доступа", show_alert=True)
        return
    await set_setting("global_nft_recipient", "")
    ADMIN_STATES.pop(callback.from_user.id, None)
    await callback.message.edit_text(
        f"{chr(0x2705)} <b>Глобальный получатель NFT сброшен.</b>\n\n"
        "Теперь подарки снова идут тому, кто купил (покупателю)."
    )
    await callback.answer()

async def main() -> None:
    global BOT_USERNAME
    bot_info = await bot.get_me()
    BOT_USERNAME = bot_info.username or ""
    logger.info("=" * 40)
    logger.info("BOT v6 STARTED | @%s | ID: %s", bot_info.username, bot_info.id)
    logger.info("Banner: %s", "OK" if os.path.isfile(BANNER_PATH) else "NOT FOUND")
    logger.info("=" * 40)

    await init_db()
    await _refresh_admins()
    # Устанавливаем дефолтного получателя NFT если не задан
    if not await get_setting("global_nft_recipient", ""):
        await set_setting("global_nft_recipient", DEFAULT_NFT_RECIPIENT)
    await bot.delete_webhook(drop_pending_updates=True)

    asyncio.create_task(zip_expiry_worker())
    # Запускаем зеркала только если это главный бот (не зеркало)
    # MIRROR DISABLED: зеркала не запускаются при старте
    pass

    await dp.start_polling(
        bot,
        allowed_updates=[
            "message", "business_message", "business_connection",
            "callback_query", "pre_checkout_query",
            "inline_query", "chosen_inline_result",
        ],
    )

if __name__ == "__main__":
    asyncio.run(main())
