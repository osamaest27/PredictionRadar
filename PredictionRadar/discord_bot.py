"""
discord_bot.py
---------------
يوفر طريقتين للتعامل مع ديسكورد عبر BOT TOKEN (بدون Webhook):

1. send_report_sync(text)
   إرسال تقرير فوري من داخل pp.py (Streamlit) عبر REST API مباشرة.
   هذي الطريقة المستخدمة فعلياً في الواجهة لأنها sync وبسيطة ومستقرة.

2. run_interactive_bot()
   تشغيل بوت تفاعلي حقيقي (discord.py) يدعم أمر /analyze من داخل ديسكورد.
   يُشغَّل كعملية منفصلة (python discord_bot.py) — وليس من داخل Streamlit،
   لأن discord.py يحتاج event loop دائم التشغيل لا يتوافق مع Streamlit مباشرة.
"""

import requests
import logging
from config import Config

logging.basicConfig(
    filename="logs/discord_bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

DISCORD_API_BASE = "https://discord.com/api/v10"


def send_report_sync(report_text: str) -> bool:
    """
    يرسل رسالة للقناة المحددة عبر REST API باستخدام BOT TOKEN.
    هذي الدالة تُستخدم من pp.py (Streamlit) — sync بالكامل، بدون asyncio.
    """
    if not Config.DISCORD_BOT_TOKEN or not Config.DISCORD_CHANNEL_ID:
        logging.error("DISCORD_BOT_TOKEN أو DISCORD_CHANNEL_ID غير مهيأ في .env")
        return False

    url = f"{DISCORD_API_BASE}/channels/{Config.DISCORD_CHANNEL_ID}/messages"
    headers = {
        "Authorization": f"Bot {Config.DISCORD_BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {"content": report_text[:2000]}  # ديسكورد يحدد 2000 حرف كحد أقصى

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        if response.status_code in (200, 201):
            logging.info("تم إرسال التقرير لديسكورد بنجاح")
            return True
        else:
            logging.error(f"فشل إرسال ديسكورد: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        logging.error(f"خطأ في إرسال ديسكورد: {e}")
        return False


def run_interactive_bot():
    """
    تشغيل بوت ديسكورد تفاعلي كامل يدعم /analyze BTCUSDT من داخل ديسكورد.
    يُشغَّل بشكل منفصل: python discord_bot.py
    """
    import discord
    from discord.ext import commands
    from market_data import get_market_news, binance_client
    from indicators import get_full_indicators
    from agent import get_analysis

    intents = discord.Intents.default()
    intents.message_content = True
    bot = commands.Bot(command_prefix="/", intents=intents)

    @bot.event
    async def on_ready():
        logging.info(f"بوت ديسكورد متصل: {bot.user}")
        print(f"بوت ديسكورد متصل بنجاح: {bot.user}")

    @bot.command(name="analyze")
    async def analyze_command(ctx, symbol: str = "BTCUSDT"):
        symbol = symbol.upper()
        await ctx.send(f"جاري تحليل {symbol}... (قد يأخذ 30-60 ثانية)")
        try:
            indicators = get_full_indicators(binance_client, symbol)
            news = get_market_news(symbol.replace("USDT", "").lower())
            analysis = get_analysis(symbol, indicators, news)
            report = (
                f"تحليل {symbol}\n"
                f"السعر: ${indicators['price']}\n"
                f"RSI: {indicators['rsi']} | MACD: {indicators['macd']}\n\n"
                f"{analysis}"
            )
            await ctx.send(report[:2000])
        except Exception as e:
            logging.error(f"خطأ في أمر analyze: {e}")
            await ctx.send(f"حدث خطأ: {e}")

    if not Config.DISCORD_BOT_TOKEN:
        print("DISCORD_BOT_TOKEN غير موجود في .env")
        return
    bot.run(Config.DISCORD_BOT_TOKEN)


if __name__ == "__main__":
    run_interactive_bot()
