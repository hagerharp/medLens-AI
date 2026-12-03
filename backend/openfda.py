"""مصدر نشرات ثانٍ مستقل: openFDA (FDA الأمريكية، بدون مفتاح، له حدود استخدام)"""
import re, httpx
from utils import canon, sim
BASE = "https://api.fda.gov/drug/label.json"
MAP = {"indications": "indications_and_usage", "mechanism": "mechanism_of_action", "pharmacology": "clinical_pharmacology",
       "boxed_warning": "boxed_warning", "warnings": "warnings", "warnings_cautions": "warnings_and_cautions", "precautions": "precautions",
       "adverse_reactions": "adverse_reactions", "contraindications": "contraindications", "drug_interactions": "drug_interactions",
       "pregnancy": "pregnancy", "lactation": "lactation", "nursing": "nursing_mothers", "pediatric": "pediatric_use", "geriatric": "geriatric_use", "populations": "use_in_specific_populations",
       "do_not_use": "do_not_use", "ask_doctor": "ask_doctor", "stop_use": "stop_use"}
def _sections(res):
    out = {}
    for k, f in MAP.items():
        v = res.get(f); t = " ".join(" ".join(v).split()) if isinstance(v, list) else ""
        if t: out[k] = t
    return out
async def fetch(ings, setid=None):
    if not ings: return None
    q = " AND ".join(f'openfda.substance_name:"{i}"' for i in ings)
    async with httpx.AsyncClient(timeout=20) as c:
        r = await c.get(BASE, params={"search": q, "limit": 5})
    if r.status_code == 404: return None
    r.raise_for_status(); best = None
    for res in r.json().get("results", []):
        subs = [canon(s) for s in res.get("openfda", {}).get("substance_name", [])]
        if len(subs) != len(ings) or not all(max([sim(i, s) for s in subs] or [0]) >= 0.75 for i in ings): continue
        secs = _sections(res)
        if secs and (not best or len(secs) > len(best[0])): best = (secs, res)
    if not best: return None
    secs, res = best; et = res.get("effective_time", ""); o = res.get("openfda", {})
    return {"source": "openfda", "label": "openFDA (FDA)", "url": f'https://api.fda.gov/drug/label.json?search=set_id:"{res.get("set_id", "")}"',
            "date": f"{et[:4]}-{et[4:6]}-{et[6:8]}" if len(et) == 8 else "", "name": (o.get("brand_name") or [""])[0], "sections": secs}
