"""
knowledge_base/technical_rules.py
----------------------------------
قاعدة معرفة بالقواعد الفنية المعروفة لتداول العملات الرقمية.
هذه القواعد تُستخدم لإغناء الـ prompt قبل إرساله لـ Hermes،
بحيث التحليل يعتمد على منطق فني حقيقي بدل تخمين عام من النموذج.
"""

# كل قاعدة لها: الشرط (كدالة) + النص التفسيري + الفئة
RULES = [
    {
        "id": "rsi_overbought",
        "category": "RSI",
        "condition": lambda d: d.get("rsi", 50) > 70,
        "signal": "⚠️ منطقة تشبع شرائي (RSI > 70) — احتمال تصحيح هابط قريب أو توقف الزخم الصاعد."
    },
    {
        "id": "rsi_oversold",
        "category": "RSI",
        "condition": lambda d: d.get("rsi", 50) < 30,
        "signal": "✅ منطقة تشبع بيعي (RSI < 30) — احتمال ارتداد صاعد أو انتهاء موجة البيع."
    },
    {
        "id": "rsi_neutral",
        "category": "RSI",
        "condition": lambda d: 45 <= d.get("rsi", 50) <= 55,
        "signal": "⚪ RSI في منطقة محايدة — لا توجد إشارة تشبع، السوق متوازن."
    },
    {
        "id": "macd_bullish_cross",
        "category": "MACD",
        "condition": lambda d: d.get("macd", 0) > 0 and d.get("macd_signal", 0) is not None and d.get("macd", 0) > d.get("macd_signal", 0),
        "signal": "✅ MACD فوق خط الإشارة وإيجابي — زخم صاعد، يدعم سيناريو الشراء."
    },
    {
        "id": "macd_bearish_cross",
        "category": "MACD",
        "condition": lambda d: d.get("macd", 0) < 0,
        "signal": "⚠️ MACD سالب — زخم هابط، يدعم سيناريو البيع أو الحذر."
    },
    {
        "id": "above_ma200",
        "category": "Moving Average",
        "condition": lambda d: d.get("price", 0) and d.get("ma_200", 0) and d["price"] > d["ma_200"],
        "signal": "✅ السعر فوق المتوسط المتحرك 200 يوم — الاتجاه العام طويل المدى صاعد (Bull Market)."
    },
    {
        "id": "below_ma200",
        "category": "Moving Average",
        "condition": lambda d: d.get("price", 0) and d.get("ma_200", 0) and d["price"] < d["ma_200"],
        "signal": "⚠️ السعر تحت المتوسط المتحرك 200 يوم — الاتجاه العام طويل المدى هابط (Bear Market)."
    },
    {
        "id": "high_volume",
        "category": "Volume",
        "condition": lambda d: d.get("volume_change_pct", 0) > 50,
        "signal": "📊 ارتفاع حجم التداول بشكل ملحوظ (+50%) — تأكيد قوي للحركة الحالية (صعود أو نزول)."
    },
    {
        "id": "low_volume",
        "category": "Volume",
        "condition": lambda d: d.get("volume_change_pct", 0) < -30,
        "signal": "📉 انخفاض حجم التداول بشكل ملحوظ — الحركة الحالية ضعيفة وقد لا تكون موثوقة."
    },
    {
        "id": "near_resistance",
        "category": "Support/Resistance",
        "condition": lambda d: d.get("resistance") and d.get("price") and abs(d["price"] - d["resistance"]) / d["resistance"] < 0.01,
        "signal": "🔴 السعر قريب جداً من مستوى مقاومة قوي — احتمال ارتداد هابط أو اختراق قوي."
    },
    {
        "id": "near_support",
        "category": "Support/Resistance",
        "condition": lambda d: d.get("support") and d.get("price") and abs(d["price"] - d["support"]) / d["support"] < 0.01,
        "signal": "🟢 السعر قريب جداً من مستوى دعم قوي — احتمال ارتداد صاعد أو كسر هابط."
    },
]


def get_relevant_signals(market_data: dict) -> list[str]:
    """
    يفحص بيانات السوق الحالية مقابل كل القواعد المعروفة،
    ويرجع فقط القواعد المتحققة (ذات الصلة).
    """
    matched = []
    for rule in RULES:
        try:
            if rule["condition"](market_data):
                matched.append(rule["signal"])
        except (TypeError, ZeroDivisionError):
            # تجاهل أي قاعدة بياناتها ناقصة بدون كسر البرنامج
            continue
    return matched


def format_signals_for_prompt(signals: list[str]) -> str:
    """يحول قائمة الإشارات لنص جاهز للحقن في الـ prompt."""
    if not signals:
        return "لا توجد إشارات فنية واضحة حالياً — السوق في حالة تذبذب عادي."
    return "\n".join(f"- {s}" for s in signals)
