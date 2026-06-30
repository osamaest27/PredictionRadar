==================================================
     Sivar Trading Hub - دليل التشغيل الكامل
==================================================

نظام تحليل عملات رقمية (BTC/ETH) مدعوم بـ Hermes 3 محلي،
مع طبقة RAG (قاعدة معرفة فنية) تحسّن دقة التحليل، ونشر تلقائي
للتقارير في تيليجرام وديسكورد.

--------------------------------------------------
### هيكلة المشروع
--------------------------------------------------
.env.example      → نموذج الإعدادات (انسخه وسمّه .env)
.gitignore        → يحمي .env من الرفع على Git
config.py         → يقرأ كل المفاتيح من .env
market_data.py    → جلب السعر والأخبار من Binance/NewsAPI
indicators.py     → حساب RSI, MACD, MA200, الدعم/المقاومة
knowledge_base/
  technical_rules.py → قاعدة المعرفة الفنية (RAG)
agent.py          → يبني الـ prompt الاحترافي ويستدعي Hermes
telegram_bot.py   → إرسال التقارير لتيليجرام
discord_bot.py    → إرسال التقارير لديسكورد (Bot Token) + أمر /analyze تفاعلي
pp.py             → الواجهة الرئيسية (Streamlit)
Launch_Radar.bat  → تشغيل المشروع بضغطة واحدة

--------------------------------------------------
### الإعداد الأولي (مرة واحدة فقط)
--------------------------------------------------
1. تثبيت Python 3.12+ (مع تفعيل Add to PATH).
2. تثبيت Docker Desktop وتفعيله.
3. تثبيت المكتبات:
   pip install -r requirements.txt

4. إعداد ملف .env:
   - انسخ ".env.example" وسمّه ".env"
   - عبّي القيم الناقصة، أهمها:
     DISCORD_BOT_TOKEN   → من Discord Developer Portal
     DISCORD_CHANNEL_ID  → رقم القناة (Right Click → Copy ID، فعّل Developer Mode أولاً)

5. لازم بوت الديسكورد يكون مفعّل عنده صلاحية:
   - Message Content Intent (من Developer Portal → Bot → Privileged Gateway Intents)
   - صلاحية Send Messages في القناة المستهدفة

--------------------------------------------------
### التشغيل اليومي
--------------------------------------------------
1. تأكد Docker Desktop يعمل في الخلفية.
2. اضغط مرتين على "Launch_Radar.bat".
3. سيفتح المتصفح تلقائياً على http://localhost:8501

لتفعيل أمر /analyze التفاعلي داخل ديسكورد (اختياري):
   شغّل في نافذة منفصلة:
   python discord_bot.py

--------------------------------------------------
### حل المشاكل الشائعة
--------------------------------------------------
- "Ollama Engine unreachable":
  تأكد Docker يعمل، وجرب: docker logs ollama

- البوت ديسكورد ما يرد:
  تأكد فعّلت Message Content Intent من Developer Portal

- "config_issues" تظهر تحذيرات:
  معناها ناقص مفتاح في .env — راجع القائمة المعروضة

- نتائج التحليل غريبة أو عامة جداً:
  تأكد نموذج hermes3 منزّل فعلاً:
  docker exec -it ollama ollama pull hermes3

==================================================
