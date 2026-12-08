import html
import logging
import threading
import time

import requests

from portfolio.models import Message, MessageSendTelegramUser, TelegramBot

logger = logging.getLogger(__name__)

API_URL = "https://api.telegram.org/bot{token}/{method}"
TIMEOUT = 10


# ---------------------------------------------------------------- helpers
def get_bot_token():
    """Active botlarning eng birinchisining tokenini qaytaradi."""
    bot = TelegramBot.objects.filter(is_active=True).order_by("id").first()
    return bot.key.strip() if bot else None


def _api(token, method, http_timeout=TIMEOUT, **payload):
    """Telegram Bot API ga so'rov. Xatolikda None qaytaradi."""
    try:
        resp = requests.post(
            API_URL.format(token=token, method=method),
            json=payload,
            timeout=http_timeout,
        )
        data = resp.json()
        if not data.get("ok"):
            logger.warning("Telegram API xatosi (%s): %s", method, data)
            return None
        return data["result"]
    except (requests.RequestException, ValueError) as e:
        logger.error("Telegram so'rovida xatolik (%s): %s", method, e)
        return None


def _normalize_username(username):
    return (username or "").strip().lstrip("@")


# ------------------------------------------------- xabar yuborish (view uchun)
def format_message(message: Message) -> str:
    e = html.escape
    return (
        "📩 <b>Yangi xabar</b>\n\n"
        f"👤 <b>Ism:</b> {e(message.name)}\n"
        f"📧 <b>Email:</b> {e(message.email)}\n"
        f"📧 <b>Telegram:</b> {e(message.telegram)}\n"
        f"📝 <b>Mavzu:</b> {e(message.subject or '—')}\n\n"
        f"💬 <b>Xabar:</b>\n{e(message.msg)}"
    )


def send_message_to_telegram(message: Message) -> dict:
    """Message obyektini barcha active userlarga yuboradi."""
    result = {"sent": 0, "failed": 0, "no_chat_id": 0}

    token = get_bot_token()
    if not token:
        logger.error("Active Telegram bot topilmadi.")
        return result

    text = format_message(message)
    users = MessageSendTelegramUser.objects.filter(is_active=True)

    for user in users:
        if not user.chat_id:
            # user hali botga /start yozmagan
            result["no_chat_id"] += 1
            logger.warning("@%s botga /start yozmagan, yuborilmadi.", user.username)
            continue

        res = _api(
            token,
            "sendMessage",
            chat_id=user.chat_id,
            text=text[:4096],  # Telegram limiti
            parse_mode="HTML",
        )
        result["sent" if res else "failed"] += 1

    return result


def send_message_async(message: Message):
    """View'ni sekinlashtirmaslik uchun alohida thread'da yuboradi."""
    threading.Thread(
        target=send_message_to_telegram, args=(message,), daemon=True
    ).start()


# ------------------------------------------------- botni boshqarish (/start)
def process_update(token, update: dict):
    """Bitta update'ni qayta ishlaydi (polling ham, webhook ham ishlatadi)."""
    msg = update.get("message")
    if not msg:
        return

    text = (msg.get("text") or "").strip()
    chat_id = msg["chat"]["id"]
    username = _normalize_username(msg["from"].get("username"))

    if not text.startswith("/start"):
        return

    if not username:
        _api(token, "sendMessage", chat_id=chat_id,
             text="Telegram profilingizda username yo'q. Avval username o'rnating.")
        return

    user = MessageSendTelegramUser.objects.filter(username__iexact=username).first()
    # DB da "@" bilan saqlangan bo'lishi ham mumkin
    if not user:
        user = MessageSendTelegramUser.objects.filter(username__iexact=f"@{username}").first()

    if not user:
        return

    user.chat_id = chat_id
    user.save(update_fields=["chat_id"])

    status = "faol" if user.is_active else "hozircha nofaol"
    _api(token, "sendMessage", chat_id=chat_id,
         text=f"✅ Ulandingiz! Holatingiz: {status}.")


def run_polling():
    """Long polling. Management command orqali ishga tushiriladi."""
    offset = None
    current_token = None
    warned_no_token = False
    fails = 0
    logger.info("Bot polling boshlandi...")

    while True:
        token = get_bot_token()  # token o'zgarsa ham avtomatik yangilanadi

        if not token:
            if not warned_no_token:  # logga faqat bir marta yozamiz
                logger.warning(
                    "Active bot topilmadi. Admin panelda TelegramBot qo'shing "
                    "(is_active=True). Kutilmoqda..."
                )
                warned_no_token = True
            current_token = None
            time.sleep(10)
            continue
        warned_no_token = False

        # Token o'zgargan bo'lsa, offset ni nolga tushiramiz
        if token != current_token:
            if current_token is not None:
                logger.info("Bot tokeni o'zgardi, yangi bot bilan davom etilmoqda.")
            current_token = token
            offset = None
            fails = 0

        payload = {"timeout": 30, "allowed_updates": ["message"]}
        if offset:
            payload["offset"] = offset

        updates = _api(token, "getUpdates", http_timeout=40, **payload)
        if updates is None:
            fails += 1
            # Ketma-ket xatoda kutish vaqti oshadi: 5, 10, 15 ... maksimum 60 soniya
            time.sleep(min(60, 5 * fails))
            continue
        fails = 0

        for upd in updates:
            offset = upd["update_id"] + 1
            try:
                process_update(token, upd)
            except Exception:
                logger.exception("Update'ni qayta ishlashda xatolik")