import asyncio, re, httpx
import xml.etree.ElementTree as ET
from utils import sim, strength_key, norm, first_sentences
BASE = "https://dailymed.nlm.nih.gov/dailymed/services/v2"
NS = {"h": "urn:hl7-org:v3"}
SECTIONS = {"indications": "34067-9", "mechanism": "43679-0", "pharmacology": "34090-1", "boxed_warning": "34066-1", "warnings": "34071-1",
            "precautions": "42232-9", "adverse_reactions": "34084-4", "contraindications": "34070-3", "drug_interactions": "34073-7",
            "populations": "43684-0", "pregnancy": "42228-7", "lactation": "77290-5", "nursing": "34080-2", "pediatric": "34081-0", "geriatric": "34082-8",
            "do_not_use": "50570-1", "ask_doctor": "50569-3", "stop_use": "50566-9",
            "dosage_administration": "34068-7", "information_for_patients": "34076-0", "how_supplied": "44425-7"}
PACK = re.compile(r"(label|carton|package|pack|pdp|bottle|box|principal|blister|tube|vial)", re.I)
CHEM = re.compile(r"(struct|chem|formula|mol|graph|chart|fig|logo)", re.I)
def image_url(setid, files):
    """صورة العبوة من نفس نشرة المنتج فقط (تُفضَّل أسماء الملفات التي تدل على العبوة، وتُستبعد الصيغ الكيميائية والرسوم)"""
    ok = [f for f in files if not CHEM.search(f)]; pick = next((f for f in ok if PACK.search(f)), None) or (ok[0] if ok else None)
    return f"https://dailymed.nlm.nih.gov/dailymed/image.cfm?name={pick}&setid={setid}&type=img" if pick else ""
def source_url(setid): return f"https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid={setid}"
async def _get(client, url, **kw):
    r = await client.get(url, timeout=25, **kw); r.raise_for_status(); return r
async def fetch_spl(client, setid):
    return ET.fromstring((await _get(client, f"{BASE}/spls/{setid}.xml")).content)
def parse_spl(root, setid):
    prod = root.find(".//h:manufacturedProduct", NS)
    name = (prod.findtext("h:manufacturedMedicine/h:name", "", NS) if prod is not None else "") or \
           (root.findtext("h:title", "", NS) or "").strip()
    if prod is None: prod = root
    ings, strengths = [], []
    for i in prod.iter("{urn:hl7-org:v3}ingredient"):
        if i.get("classCode") in ("ACTIB", "ACTIM", "ACTIR"):
            n = i.findtext("h:ingredientSubstance/h:name", "", NS)
            if n and n not in ings: ings.append(n)
            q = i.find("h:quantity/h:numerator", NS)
            if q is not None and q.get("value"): strengths.append(f"{q.get('value')} {q.get('unit','')}".strip())
    forms = list({f.get("displayName") for f in root.iter("{urn:hl7-org:v3}formCode") if f.get("displayName")})
    secs = {}
    for s in root.iter("{urn:hl7-org:v3}section"):
        c = s.find("h:code", NS)
        for k, code in SECTIONS.items():
            if c is not None and c.get("code") == code and k not in secs:
                t = " ".join("".join(s.itertext()).split())
                if t: secs[k] = t
    maker = " ".join((root.findtext("h:author/h:assignedEntity/h:representedOrganization/h:name", "", NS) or "").split())
    imgs = []
    for om in root.iter("{urn:hl7-org:v3}observationMedia"):
        ref = om.find("h:value/h:reference", NS)
        if ref is not None and ref.get("value") and re.search(r"\.(jpe?g|png)$", ref.get("value"), re.I): imgs.append(ref.get("value"))
    et = (root.find("h:effectiveTime", NS).get("value", "") if root.find("h:effectiveTime", NS) is not None else "")
    date = f"{et[:4]}-{et[4:6]}-{et[6:8]}" if len(et) >= 8 else ""
    return {"setid": setid, "date": date, "name": " ".join(name.split()), "ingredients": ings, "strengths": strengths,
            "forms": forms, "sections": secs, "source_url": source_url(setid), "manufacturer": maker, "images": imgs}
def verify(d, q):
    """ confirmed فقط إذا طابقت كل الحقول المُدخلة (المواد الفعالة كلها، التركيز، الشكل) """
    checks = {}
    ings = [x.strip() for x in q.get("active_ingredient", "").split(";") if x.strip()]
    sts = [x.strip() for x in q.get("strength", "").split(";") if x.strip()]
    if q.get("name"): checks["name"] = max(sim(q["name"], d["name"]), sim(q["name"], " ".join(d["ingredients"])))
    if ings:
        v = min(max([sim(i, x) for x in d["ingredients"]] or [0]) for i in ings)
        checks["ingredient"] = v * (0.6 if len(d["ingredients"]) != len(ings) else 1)
    if sts: checks["strength"] = 1.0 if all(any(strength_key(s) == strength_key(x) for x in d["strengths"]) for s in sts) else 0.0
    if q.get("dosage_form"): checks["form"] = max([sim(q["dosage_form"], f) for f in d["forms"]] or [0])
    if not checks: return 0.0, "unverified", checks
    score = sum(checks.values()) / len(checks)
    ok = all(v >= 0.75 for v in checks.values()) and ("name" in checks or "ingredient" in checks)
    return round(score, 2), ("confirmed" if ok else "uncertain"), checks
async def dailymed_candidates(terms):
    """مرشحون من DailyMed؛ يرفع الاستثناء إذا فشلت كل الطلبات (ولا يخفي العطل)"""
    ids, ok, last = {}, False, None
    async with httpx.AsyncClient() as client:
        for t in terms:
            try:
                js = (await _get(client, f"{BASE}/spls.json", params={"drug_name": t, "pagesize": 8})).json(); ok = True
                for x in js.get("data", []): ids[x["setid"]] = x
            except httpx.HTTPError as e: last = e
        if terms and not ok: raise last
        keys = list(ids)[:12]
        res = await asyncio.gather(*[fetch_spl(client, s) for s in keys], return_exceptions=True)
    out = []
    for sid, r in zip(keys, res):
        if isinstance(r, Exception): continue
        d = parse_spl(r, sid)
        out.append({"id": "dm:" + sid, "source": "dailymed", "source_label": "DailyMed (NLM)", "trust": "official", "setid": sid,
                    "name": d["name"], "ingredients": d["ingredients"], "strengths": d["strengths"], "forms": d["forms"],
                    "market": "us", "manufacturer": d["manufacturer"], "image_url": image_url(sid, d["images"]),
                    "description": first_sentences(d["sections"].get("indications", "")), "description_level": "product" if d["sections"].get("indications") else "",
                    "source_url": d["source_url"]})
    return out
async def get_details(setid):
    async with httpx.AsyncClient() as client:
        return parse_spl(await fetch_spl(client, setid), setid)
