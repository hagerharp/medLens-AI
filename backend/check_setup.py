"""تشخيص الإعداد:  python check_setup.py   (شغّله من مجلد backend وبعد تفعيل venv)"""
import sys, importlib
from pathlib import Path
from dotenv import load_dotenv
import httpx
from utils import env
envf = Path(__file__).parent / ".env"; load_dotenv(envf, override=True)
ok = lambda c, m: print(("[OK]   " if c else "[فشل] ") + m)
print("Python", sys.version.split()[0], "- المُوصى به 3.10 إلى 3.12")
ok(envf.exists(), f"ملف .env موجود ({envf})" if envf.exists() else "ملف .env غير موجود: انسخ .env.example إلى .env")
for mod in ["fastapi", "uvicorn", "httpx", "PIL", "dotenv"]:
    try: importlib.import_module(mod); ok(True, f"حزمة {mod}")
    except Exception as e: ok(False, f"حزمة {mod} غير مثبتة ({e.__class__.__name__}): pip install -r requirements.txt")
key = env("GROQ_API_KEY"); ok(bool(key), "GROQ_API_KEY مضبوط" if key else "GROQ_API_KEY فارغ في .env (بدون مسافات أو علامات اقتباس: GROQ_API_KEY=gsk_...)")
if key:
    try:
        r = httpx.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {key}"}, timeout=15)
        if r.status_code == 200:
            ids = [m["id"] for m in r.json().get("data", [])]; model = env("GROQ_MODEL", "llama-3.3-70b-versatile")
            ok(True, "مفتاح Groq صالح"); ok(model in ids, f"النموذج {model} متاح" if model in ids else f"النموذج {model} غير متاح. غيّر GROQ_MODEL إلى واحد من: {', '.join(ids[:8])}")
        else: ok(False, f"Groq رفض المفتاح (HTTP {r.status_code}). أنشئ مفتاحًا جديدًا من console.groq.com/keys")
    except httpx.HTTPError as e: ok(False, f"تعذّر الاتصال بـ Groq: {e}")
try: ok(httpx.get("https://www.wikidata.org/w/api.php", params={"action": "wbsearchentities", "search": "aspirin", "language": "en", "format": "json"}, headers={"User-Agent": "MedLensAI/1.0 (educational)"}, timeout=15).status_code == 200, "Wikidata متاح (اختياري)")
except httpx.HTTPError as e: ok(False, f"تعذّر الاتصال بـ Wikidata (اختياري، يمكن إيقافه بـ NORMALIZER=off): {e}")
try: ok(httpx.get("https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json", params={"drug_name": "acetaminophen", "pagesize": 1}, timeout=15).status_code == 200, "DailyMed متاح")
except httpx.HTTPError as e: ok(False, f"تعذّر الاتصال بـ DailyMed: {e}")
