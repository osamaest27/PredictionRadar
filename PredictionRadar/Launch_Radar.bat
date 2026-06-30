@echo off
chcp 65001 >nul
echo ==========================================
echo       جاري تشغيل Sivar Trading Hub
echo ==========================================

:: 1. محاولة تشغيل حاوية أولاما (إذا كانت موجودة مسبقاً)
docker start ollama >nul 2>&1

:: 2. إذا لم تكن موجودة، يقوم بإنشائها
if %errorlevel% neq 0 (
    echo [!] جارٍ إعداد حاوية Ollama...
    docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
)

:: 3. الانتقال لمجلد المشروع (عدّل المسار إذا لزم)
cd /d %~dp0

:: 4. التحقق من وجود ملف .env
if not exist ".env" (
    echo [!] تحذير: ملف .env غير موجود!
    echo [!] انسخ .env.example وسمّه .env وعبّيه بمفاتيحك.
    pause
    exit /b
)

:: 5. تشغيل واجهة Streamlit
echo [!] جارٍ تشغيل واجهة الرادار...
start python -m streamlit run pp.py

echo ==========================================
echo      تم التشغيل! المتصفح سيفتح الآن...
echo ==========================================
