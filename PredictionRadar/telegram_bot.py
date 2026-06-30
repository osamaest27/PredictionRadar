"""
telegram_bot.py
----------------
8837334852:AAH64liLUz8fiTT83OXtEWrP5R4Ll6LMQGY.
"""

import telebot
import logging 
from config import Config

logging.basicConfig(
    filename="logs/telegram_bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

_bot = None
if Config.TELEGRAM_TOKEN:
    _bot = telebot.TeleBot(Config.TELEGRAM_TOKEN)


def send_report(report_text: str) -> bool:
    """يرسل التقرير لتيليجرام بصيغة Markdown."""
    if not _bot or not Config.TELEGRAM_CHAT_ID:
        logging.error("TELEGRAM_TOKEN أو TELEGRAM_CHAT_ID غير مهيأ في .env")
        return False

    try:
        _bot.send_message(Config.TELEGRAM_CHAT_ID, report_text, parse_mode="Markdown")
        logging.info("تم إرسال التقرير لتيليجرام بنجاح")
        return True
    except Exception as e:
        logging.error(f"فشل إرسال تيليجرام: {e}")
        return False
