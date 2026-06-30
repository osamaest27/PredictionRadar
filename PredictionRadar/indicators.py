"""
indicators.py
-------------
يجلب بيانات الشموع (candlesticks) من Binance ويحسب المؤشرات الفنية:
RSI, MACD, المتوسط المتحرك 200, الدعم والمقاومة, وتغير حجم التداول.

النتيجة عبارة عن dict جاهز للحقن مباشرة في knowledge_base.technical_rules
"""

import pandas as pd
import numpy as np


def calculate_rsi(closes: pd.Series, period: int = 14) -> float:
    delta = closes.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else 50.0


def calculate_macd(closes: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ema_fast = closes.ewm(span=fast, adjust=False).mean()
    ema_slow = closes.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    return float(macd_line.iloc[-1]), float(signal_line.iloc[-1])


def calculate_ma(closes: pd.Series, period: int = 200) -> float:
    if len(closes) < period:
        return float(closes.mean())  # fallback إذا البيانات أقل من المطلوب
    return float(closes.rolling(window=period).mean().iloc[-1])


def calculate_support_resistance(highs: pd.Series, lows: pd.Series, window: int = 20):
    resistance = float(highs.tail(window).max())
    support = float(lows.tail(window).min())
    return support, resistance


def calculate_volume_change(volumes: pd.Series, window: int = 5) -> float:
    if len(volumes) < window * 2:
        return 0.0
    recent_avg = volumes.tail(window).mean()
    previous_avg = volumes.tail(window * 2).head(window).mean()
    if previous_avg == 0:
        return 0.0
    return float((recent_avg - previous_avg) / previous_avg * 100)


def get_full_indicators(client, symbol: str, interval: str = "1h", limit: int = 250) -> dict:
    """
    يجلب الشموع من Binance ويحسب كل المؤشرات دفعة واحدة.
    client: كائن binance.client.Client
    symbol: مثل "BTCUSDT"
    """
    klines = client.get_klines(symbol=symbol, interval=interval, limit=limit)

    df = pd.DataFrame(klines, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "trades",
        "taker_buy_base", "taker_buy_quote", "ignore"
    ])

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)

    current_price = float(df["close"].iloc[-1])
    rsi = calculate_rsi(df["close"])
    macd, macd_signal = calculate_macd(df["close"])
    ma_200 = calculate_ma(df["close"], period=200)
    support, resistance = calculate_support_resistance(df["high"], df["low"])
    volume_change_pct = calculate_volume_change(df["volume"])

    return {
        "price": current_price,
        "rsi": round(rsi, 2),
        "macd": round(macd, 4),
        "macd_signal": round(macd_signal, 4),
        "ma_200": round(ma_200, 2),
        "support": round(support, 2),
        "resistance": round(resistance, 2),
        "volume_change_pct": round(volume_change_pct, 2),
    }
