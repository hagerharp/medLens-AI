import os, re
from difflib import SequenceMatcher
SYN = {"paracetamol": "acetaminophen", "salbutamol": "albuterol", "adrenaline": "epinephrine",
       "glibenclamide": "glyburide", "frusemide": "furosemide", "amoxycillin": "amoxicillin",
       "باراسيتامول": "acetaminophen", "ايبوبروفين": "ibuprofen", "ديكلوفيناك": "diclofenac", "اموكسيسيلين": "amoxicillin",
       "ميتفورمين": "metformin hydrochloride", "اوميبرازول": "omeprazole", "سيتريزين": "cetirizine hydrochloride", "لوراتادين": "loratadine",
       "ازيثروميسين": "azithromycin", "ميترونيدازول": "metronidazole", "سيبروفلوكساسين": "ciprofloxacin", "كافيين": "caffeine"}
FORMS = {"tablet": ["tablet", "tablets", "قرص", "اقراص"], "capsule": ["capsule", "capsules", "كبسول", "كبسولات"],
         "syrup": ["syrup", "شراب"], "suspension": ["suspension", "معلق"], "cream": ["cream", "كريم"],
         "ointment": ["ointment", "مرهم"], "gel": ["gel", "جل"], "injection": ["injection", "ampoule", "vial", "حقن", "امبول"],
         "drops": ["drops", "نقط", "قطره"], "spray": ["spray", "بخاخ"], "sachet": ["sachet", "اكياس"], "suppository": ["suppository", "suppositories", "لبوس"]}
def norm(s: str) -> str:
    s = re.sub("[\u064B-\u0652\u0640]", "", (s or "").lower())
    s = re.sub("[أإآ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return " ".join(re.sub(r"[^a-z0-9\u0600-\u06FF ]", " ", s).split())
_AR = dict(zip("بتثجحخدذرزسشصضطظفقكلمنهغ", "btsjhkdsrssssdtsfkklmnhj"))
def skeleton(s: str) -> str:
    """هيكل صوتي تقريبي يوحّد الحروف العربية واللاتينية (بنادول ~ Panadol، كتافلام ~ Cataflam) لتجاوز اختلاف الإملاء/النقل الحرفي"""
    s = re.sub(r"ph", "f", norm(s)); s = re.sub(r"th|kh|sh|ch", lambda m: {"th": "t", "kh": "k", "sh": "s", "ch": "s"}[m.group()], s)
    out = []
    for ch in s:
        ch = {"p": "b", "v": "f", "c": "k", "q": "k", "g": "j", "z": "s", "x": "k"}.get(_AR.get(ch, ch), _AR.get(ch, ch))
        if ch in "aeiouyw" or ch in "اويع " or ch.isdigit() or (out and out[-1] == ch): continue
        out.append(ch)
    return "".join(out)
def sim(a: str, b: str) -> float:
    na, nb = norm(a), norm(b)
    if not na or not nb: return 0.0
    if na in nb or nb in na: return 1.0
    plain = SequenceMatcher(None, na, nb).ratio(); sa, sb = skeleton(a), skeleton(b)
    if len(sa) >= 3 and len(sb) >= 3 and SequenceMatcher(None, sa, sb).ratio() >= 0.85: plain = max(plain, 0.8)
    return plain
def canon(i: str) -> str:
    return " ".join(SYN.get(norm(w), w) for w in (i or "").lower().split())
def detect_form(text: str) -> str:
    t = f" {norm(text)} "
    for form, kws in FORMS.items():
        if any(f" {norm(k)} " in t for k in kws): return form
    return ""
def parse_strength(text: str) -> str:
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(mg|mcg|g|ml|iu|%)", text, re.I)
    return f"{m.group(1).replace(',', '.')} {m.group(2).lower()}" if m else ""
def strength_key(s: str) -> str: return re.sub(r"\s+", "", (s or "").lower())

def env(k: str, d: str = "") -> str:
    """قراءة متغير بيئة مع إزالة المسافات وعلامات الاقتباس التي تُلصق خطأً مع المفتاح"""
    return os.getenv(k, d).strip().strip("\"'")

def parse_strengths(text: str) -> list:
    """كل التراكيز الظاهرة (500 mg + 65 mg => ['500 mg','65 mg'])"""
    out = []
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(mg|mcg|µg|g|ml|iu|%)", text or "", re.I):
        s = f"{m.group(1).replace(',', '.')} {m.group(2).lower().replace('µg', 'mcg')}"
        if s not in out: out.append(s)
    return out

def first_sentences(text: str, limit: int = 260) -> str:
    """اقتباس حرفي من بداية نص المصدر (بدون توليد): يقطع عند نهاية جملة قبل الحد، ويحذف عنوان القسم الشائع"""
    t = " ".join((text or "").split())
    t = re.sub(r"^(indications?( and usage| & usage)?|uses?|purpose)\s*[:\-–]?\s*", "", t, flags=re.I)
    if len(t) <= limit: return t
    cut = t[:limit]; i = max(cut.rfind(". "), cut.rfind("؛ "), cut.rfind("۔ "))
    return (cut[:i + 1] if i > 80 else cut.rsplit(" ", 1)[0] + "…").strip()

def clean_snippet(s: str, limit: int = 300) -> str:
    s = re.sub(r"<[^>]+>", "", s or ""); s = re.sub(r"&[a-z]+;", " ", s)
    return first_sentences(s, limit)
