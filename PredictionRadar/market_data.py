"""
market_data.py
---------------
يجلب بيانات السوق (Binance) والأخبار (NewsAPI).
كل المفاتيح تُقرأ من config.py (وليست مكتوبة هنا مباشرة).
"""

import requests
import logging
from binance.client import Client
from config import Config

logging.basicConfig(
    filename="logs/market_data.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# عميل Binance — بدون مفاتيح يعمل فقط للبيانات العامة (Public Endpoints)
binance_client = Client(Config.BINANCE_API_KEY or None, Config.BINANCE_API_SECRET or None)


def get_market_news(query: str = "bitcoin crypto", page_size: int = 3) -> str:
    """يجلب آخر الأخبار المرتبطة بالعملة المطلوبة."""
    if not Config.NEWS_API_KEY:
        return "NewsAPI key غير مهيأ — تحقق من .env"

    url = (
        f"https://newsapi.org/v2/everything"
        f"?q={query}&language=en&sortBy=publishedAt"
        f"&pageSize={page_size}&apiKey={Config.NEWS_API_KEY}"
    )

    try:
        response = requests.get(url, timeout=10).json()
        if response.get("status") == "ok":
            titles = [post["title"] for post in response.get("articles", [])]
            return " | ".join(titles) if titles else "لا توجد أخبار حديثة."
        else:
            logging.warning(f"NewsAPI رجع status غير ok: {response}")
            return "السوق مستقر — لا أخبار مؤثرة حالياً."
    except Exception as e:
        logging.error(f"خطأ في جلب الأخبار: {e}")
        return "السوق مستقر — لا أخبار مؤثرة حالياً."


def get_current_price(symbol: str) -> float:
    """يجلب السعر الحالي للرمز من Binance (مثل BTCUSDT)."""
    try:
        ticker = binance_client.get_symbol_ticker(symbol=symbol)
        return float(ticker["price"])
    except Exception as e:
        logging.error(f"خطأ في جلب سعر {symbol}: {e}")
        return 0.0
