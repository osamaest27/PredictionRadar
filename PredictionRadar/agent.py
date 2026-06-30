"""
agent.py
--------
العقل المركزي للمشروع. يجمع بين:
1. المؤشرات الفنية المحسوبة (indicators.py)
2. قاعدة المعرفة الفنية (knowledge_base/technical_rules.py)
3. الأخبار الحية
ثم يبني prompt احترافي ويرسله لـ Hermes عبر Ollama.
"""

import requests
import logging
from config import Config
from knowledge_base.technical_rules import get_relevant_signals, format_signals_for_prompt

logging.basicConfig(
    filename="logs/agent.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

SYSTEM_PROMPT = """أنت محلل تداول عملات رقمية محترف بخبرة 10 سنوات في الأسواق المالية.
أسلوبك: مباشر، دقيق، تعتمد على البيانات الفنية المُعطاة لك فقط، وليس على التخمين.

عند التحليل، اتبع هذا الهيكل دائماً:
1. الإشارة (Signal): اشتري / بيع / انتظر
2. نسبة الثقة: (0-100%)
3. السعر المستهدف (Target)
4. التبرير: جملتين كحد أقصى، تستند فقط للمؤشرات الفنية والأخبار المُعطاة

كن حذراً: لا تعطي توصية "اشتري" أو "بيع" قوية إلا إذا كانت الإشارات الفنية متوافقة فعلاً.
إذا كانت الإشارات متناقضة، التوصية الصحيحة هي "انتظر"."""


def build_prompt(symbol: str, indicators: dict, news: str) -> str:
    """يبني الـ prompt الكامل بدمج المؤشرات + قاعدة المعرفة + الأخبار."""
    signals = get_relevant_signals(indicators)
    signals_text = format_signals_for_prompt(signals)

    prompt = f"""{SYSTEM_PROMPT}

=== بيانات السوق الحالية ===
الرمز: {symbol}
السعر الحالي: ${indicators.get('price', 'N/A')}
RSI (14): {indicators.get('rsi', 'N/A')}
MACD: {indicators.get('macd', 'N/A')} | خط الإشارة: {indicators.get('macd_signal', 'N/A')}
المتوسط المتحرك 200: {indicators.get('ma_200', 'N/A')}
الدعم: {indicators.get('support', 'N/A')} | المقاومة: {indicators.get('resistance', 'N/A')}
تغير حجم التداول: {indicators.get('volume_change_pct', 'N/A')}%

=== الإشارات الفنية المرصودة (من قاعدة المعرفة) ===
{signals_text}

=== الأخبار الحالية ===
{news}

=== المطلوب ===
حلل الوضع بناءً على كل ما سبق وأعطني التوصية بالهيكل المطلوب بالأعلى."""

    return prompt


def get_analysis(symbol: str, indicators: dict, news: str) -> str:
    """يرسل الـ prompt المبني لـ Hermes عبر Ollama ويرجع التحليل."""
    prompt = build_prompt(symbol, indicators, news)

    payload = {
        "model": Config.HERMES_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.25  # دقة أعلى، عشوائية أقل
        }
    }

    try:
        response = requests.post(Config.OLLAMA_URL, json=payload, timeout=90)
        response.raise_for_status()
        result = response.json().get("response", "Hermes لم يرجع رداً.")
        logging.info(f"تحليل ناجح لـ {symbol}")
        return result
    except requests.exceptions.Timeout:
        logging.error(f"Timeout عند تحليل {symbol}")
        return "⏱️ انتهى الوقت — هيرمس ياخذ وقت أطول من المتوقع. تحقق من Ollama."
    except requests.exceptions.ConnectionError:
        logging.error("Ollama غير متاح")
        return "❌ لا يمكن الوصول لـ Ollama. تأكد إنه يعمل (docker start ollama)."
    except Exception as e:
        logging.error(f"خطأ غير متوقع: {e}")
        return f"❌ خطأ: {e}"
