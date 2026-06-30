"""
pp.py
-----
الواجهة الرئيسية لمشروع Sivar Trading Hub.
تجمع: بيانات Binance + المؤشرات الفنية + قاعدة المعرفة + تحليل Hermes
ثم تعرض النتيجة وتنشرها في تيليجرام وديسكورد.
"""

import streamlit as st
from config import Config
from market_data import get_market_news, binance_client
from indicators import get_full_indicators
from agent import get_analysis
import telegram_bot
import discord_bot

st.set_page_config(page_title="Sivar Trading Hub", page_icon="🛸", layout="centered")

st.title("osama est 27 🏝️")
st.caption("تحليل عملات رقمية مدعوم بـ Hermes 3 + قاعدة معرفة فنية (RAG)")

# --- تحقق من الإعدادات ---
config_issues = Config.validate()
if config_issues:
    with st.expander("⚠️ تحذيرات الإعدادات (اضغط للتفاصيل)"):
        for issue in config_issues:
            st.warning(issue)

# --- اختيار العملة ---
symbol = st.selectbox("اختر العملة:", ["BTCUSDT", "ETHUSDT"])

col1, col2 = st.columns(2)
with col1:
    use_tg = st.checkbox("📨 تفعيل تيليجرام", value=True)
with col2:
    use_ds = st.checkbox("💬 تفعيل ديسكورد", value=True)

if st.button("🚀 تنفيذ التحليل الشامل", use_container_width=True):
    with st.spinner("جاري جلب البيانات وحساب المؤشرات..."):
        try:
            indicators = get_full_indicators(binance_client, symbol)
        except Exception as e:
            st.error(f"❌ فشل جلب بيانات Binance: {e}")
            st.stop()

        news_query = symbol.replace("USDT", "").lower()
        news = get_market_news(news_query)

    # عرض المؤشرات الخام للمستخدم (شفافية)
    with st.expander("📈 المؤشرات الفنية الخام"):
        st.json(indicators)

    with st.spinner("🧠 Hermes يحلل البيانات..."):
        analysis = get_analysis(symbol, indicators, news)

    report = (
        f"📊 **تحليل {symbol}**\n"
        f"💰 السعر: ${indicators['price']}\n"
        f"📈 RSI: {indicators['rsi']} | MACD: {indicators['macd']}\n\n"
        f"📝 {analysis}"
    )

    st.success("✅ التحليل جاهز")
    st.info(report)

    # --- النشر ---
    if use_tg:
        if telegram_bot.send_report(report):
            st.success("✅ تم النشر في تيليجرام")
        else:
            st.error("❌ فشل النشر في تيليجرام — راجع .env والسجلات")

    if use_ds:
        if discord_bot.send_report_sync(report):
            st.success("✅ تم النشر في ديسكورد")
        else:
            st.error("❌ فشل النشر في ديسكورد — راجع .env والسجلات")

st.divider()
st.caption("💡 نصيحة: شغّل `python discord_bot.py` بشكل منفصل لتفعيل أمر `/analyze` التفاعلي من داخل ديسكورد.")
