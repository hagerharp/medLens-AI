"""توسيع اسم الدواء (عربي/إنجليزي) بأسماء إنجليزية من Wikidata (API رسمي بلا مفتاح).
النتائج تُستخدم لتوسيع البحث فقط؛ التحقق من المطابقة يبقى على بيانات المصادر نفسها."""
import re, httpx
from utils import env
API = "https://www.wikidata.org/w/api.php"
MED = re.compile(r"drug|medic|pharma|brand|analges|antibiotic|compound|antihist|nsaid|inhibitor|antipyretic", re.I)
async def expand(name: str) -> list:
    lang = "ar" if re.search(r"[\u0600-\u06FF]", name) else "en"
    async with httpx.AsyncClient(timeout=20,headers={
    "User-Agent": f"MedLensAI/1.0 (mailto:{env('CONTACT_EMAIL')}) httpx"
})as c:
        r = await c.get(API, params={"action": "wbsearchentities", "search": name, "language": lang, "limit": 5, "format": "json"})
        r.raise_for_status(); ids = [x["id"] for x in r.json().get("search", [])]
        if not ids: return []
        r = await c.get(API, params={"action": "wbgetentities", "ids": "|".join(ids), "props": "labels|descriptions", "languages": "en", "format": "json"})
        r.raise_for_status()
    out = []
    for e in r.json().get("entities", {}).values():
        lab, desc = e.get("labels", {}).get("en", {}).get("value", ""), e.get("descriptions", {}).get("en", {}).get("value", "")
        if lab and MED.search(desc) and lab.lower() not in out: out.append(lab.lower())
    return out[:3]
