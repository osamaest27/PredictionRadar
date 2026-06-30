"""
config.py
---------
ملف الإعدادات المركزي. يقرأ كل المفاتيح والتوكنات من .env
ولا يخزن أي بيانات حساسة مباشرة في الكود.
"""

import os
from dotenv import load_dotenv

# تحميل ملف .env من نفس مجلد المشروع
load_dotenv()


class Config:
    # --- تيليجرام ---
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

    # --- ديسكورد (بوت) ---
    DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
    DISCORD_CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID", "")

    # --- NewsAPI ---
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

    # --- Binance ---
    BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "")
    BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "")

    # --- Ollama / Hermes ---
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
    HERMES_MODEL = os.getenv("HERMES_MODEL", "hermes3")

    @classmethod
    def validate(cls):
        """يتحقق من وجود المفاتيح الأساسية ويطبع تحذير لو ناقصة."""
        warnings = []

        if not cls.TELEGRAM_TOKEN:
            warnings.append("⚠️ TELEGRAM_TOKEN مش موجود في .env")
        if not cls.TELEGRAM_CHAT_ID:
            warnings.append("⚠️ TELEGRAM_CHAT_ID مش موجود في .env")
        if not cls.DISCORD_BOT_TOKEN:
            warnings.append("⚠️ DISCORD_BOT_TOKEN مش موجود في .env (بوت ديسكورد ما يقدر يشتغل)")
        if not cls.DISCORD_CHANNEL_ID:
            warnings.append("⚠️ DISCORD_CHANNEL_ID مش موجود في .env")
        if not cls.NEWS_API_KEY:
            warnings.append("⚠️ NEWS_API_KEY مش موجود في .env")

        return warnings


if __name__ == "__main__":
    # تشغيل مباشر للتحقق من الإعدادات
    issues = Config.validate()
    if issues:
        print("\n".join(issues))
    else:
        print("✅ كل الإعدادات موجودة وجاهزة.")
