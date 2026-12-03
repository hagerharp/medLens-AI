"""استرجاع المعلومات الطبية من عدة مصادر نشرات ودمجها. للإضافة: عرّف async fn(ings) وسجّلها في SRC و LABEL_SOURCES."""
import asyncio, logging, os
import drug_api, openfda
from utils import canon
async def _dailymed(ings, setid=None):
    if not setid:
        best = None
        for c in await drug_api.dailymed_candidates(ings) if ings else []:
            score, st, _ = drug_api.verify(c, {"active_ingredient": "; ".join(ings)})
            if st == "confirmed" and (not best or score > best[0]): best = (score, c["setid"])
        if not best: return None
        setid = best[1]
    d = await drug_api.get_details(setid)
    return {"source": "dailymed", "label": "DailyMed (NLM)", "url": d["source_url"], "date": d["date"], "name": d["name"],
            "ingredients": d["ingredients"], "strengths": d["strengths"], "forms": d["forms"], "sections": d["sections"],
            "setid": setid, "manufacturer": d["manufacturer"], "images": d["images"]}
SRC = {"dailymed": _dailymed, "openfda": openfda.fetch}
NAMES = {"dailymed": "DailyMed (NLM)", "openfda": "openFDA (FDA)"}
async def get_label(ings, setid=None):
    """يعيد (label|None, مصادر فشلت). النشرة الأساسية أول مصدر ناجح، والأقسام الناقصة تُكمَّل من المصادر التالية"""
    order = [k for k in os.getenv("LABEL_SOURCES", "dailymed,openfda").split(",") if k in SRC]
    first = None
    if setid:
        first = await _dailymed([], setid); ings = [canon(i) for i in first["ingredients"]]
    async def one(k):
        try: return k, await SRC[k](ings)
        except Exception as e: logging.warning("label source %s failed: %s", k, e); return k, "ERR"
    got, failed = [], []
    for k, r in await asyncio.gather(*[one(k) for k in order if not (setid and k == "dailymed")]):
        if r == "ERR": failed.append(NAMES[k])
        elif r: got.append(r)
    results = ([first] if first else []) + got
    if not results: return None, failed
    secs, used = dict(results[0]["sections"]), [results[0]]
    for r in results[1:]:
        add = {k: v for k, v in r["sections"].items() if k not in secs}
        if add: secs.update(add); used.append(r)
    dm = next((r for r in results if r["source"] == "dailymed"), None)
    # المستوى: "product" فقط لنشرة DailyMed نفسها حين يكون المنتج المطلوب هو منتج DailyMed؛ كل ما عداه معلومات مادة فعالة
    return {"sections": secs, "dm": dm, "sources": [{"label": r["label"], "url": r["url"], "date": r["date"], "level": "product" if (first is not None and r is first) else "ingredient"} for r in used]}, failed
