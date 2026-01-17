import requests
import os
from datetime import datetime
import sys
import logging

# =========================
# 📋 إعداد Logging
# =========================
log_file = os.path.join(os.path.dirname(__file__), "audio_log.txt")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# =========================
# 🔑 ElevenLabs API Key
# =========================
API_KEY = os.getenv("sk_1b329d56c7871cf7933cfa05bcf2b5e3091840deac0e4942")
if not API_KEY:
    logging.error("❌ متغير البيئة ELEVENLABS_API_KEY لم يتم تعيينه")
    sys.exit(1)

# =========================
# 🎙️ Voice ID و Model
# =========================
VOICE_ID = "9SPZl4Mlgwj7QT4gVprb"
MODEL_ID = "eleven_multilingual_v2"
API_URL = "https://api.elevenlabs.io/v1/text-to-speech"

# =========================
# 📁 مسارات الملفات
# =========================
BASE_DIR = r"H:\My Drive\Project"
TEXT_FILE = os.path.join(BASE_DIR, "text.txt")
OUTPUT_DIR = os.path.join(BASE_DIR, "audio")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# 📖 قراءة النص من ملف
# =========================
try:
    if not os.path.exists(TEXT_FILE):
        logging.error(f"❌ ملف النص غير موجود: {TEXT_FILE}")
        sys.exit(1)
    
    with open(TEXT_FILE, "r", encoding="utf-8") as f:
        text_content = f.read().strip()
    
    if not text_content:
        logging.error("❌ ملف النص فارغ!")
        sys.exit(1)
    
    if len(text_content) > 5000:
        logging.warning(f"⚠️ النص طويل جداً ({len(text_content)} حرف)")
        
    logging.info(f"✅ تم قراءة النص: {len(text_content)} حرف")
    
except Exception as e:
    logging.error(f"❌ خطأ في قراءة الملف: {e}")
    sys.exit(1)

# =========================
# 🌐 إرسال الطلب للـ API
# =========================
headers = {
    "xi-api-key": API_KEY,
    "Content-Type": "application/json"
}

payload = {
    "text": text_content,
    "model_id": MODEL_ID,
    "voice_settings": {
        "stability": 0.5,
        "similarity_boost": 0.7
    }
}

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
output_file = os.path.join(OUTPUT_DIR, f"output_{timestamp}.mp3")

try:
    logging.info("⏳ جاري إرسال الطلب للـ API...")
    
    response = requests.post(
        f"{API_URL}/{VOICE_ID}",
        json=payload,
        headers=headers,
        timeout=60
    )
    
    # معالجة الأخطاء المختلفة
    if response.status_code == 200:
        # التحقق من أن الملف ليس فارغاً
        if len(response.content) < 100:
            logging.error("❌ الملف المرجع فارغ أو تالف")
            sys.exit(1)
        
        # حفظ الملف
        with open(output_file, "wb") as f:
            f.write(response.content)
        
        file_size_kb = os.path.getsize(output_file) / 1024
        logging.info(f"✅ تم إنشاء الملف بنجاح")
        logging.info(f"📂 المسار: {output_file}")
        logging.info(f"📊 الحجم: {file_size_kb:.2f} KB")
        print("\n" + "="*50)
        print(f"✅ الملف جاهز للتنزيل من:\n{output_file}")
        print("="*50)
        
    elif response.status_code == 401:
        logging.error("❌ API Key غير صحيح أو منتهي الصلاحية")
        sys.exit(1)
        
    elif response.status_code == 403:
        logging.error("❌ لا توجد صلاحيات كافية")
        sys.exit(1)
        
    elif response.status_code == 429:
        logging.error("❌ تجاوزت حد الطلبات - حاول لاحقاً")
        sys.exit(1)
        
    elif response.status_code == 422:
        logging.error(f"❌ بيانات غير صحيحة: {response.json()}")
        sys.exit(1)
        
    elif response.status_code == 500:
        logging.error("❌ خطأ في سيرفر ElevenLabs")
        sys.exit(1)
        
    else:
        logging.error(f"❌ خطأ ({response.status_code}): {response.text[:200]}")
        sys.exit(1)
        
except requests.exceptions.Timeout:
    logging.error("❌ انتهت مهلة الانتظار - الاتصال بطيء جداً")
    sys.exit(1)
    
except requests.exceptions.ConnectionError:
    logging.error("❌ لا توجد اتصالية انترنت")
    sys.exit(1)
    
except Exception as e:
    logging.error(f"❌ خطأ غير متوقع: {type(e).__name__} - {e}")
    sys.exit(1)
