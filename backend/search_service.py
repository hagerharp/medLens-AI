"""مسار البحث: أسماء -> مزودون (منتج مصري) + مرجع أمريكي منفصل -> تحقق/ترتيب -> فحص الصور -> وصف تمهيدي -> حفظ -> JSON موحّد."""
import asyncio, logging, os, re
import httpx
import egypt_drugs, providers, drug_api, normalizer, imaging, database, medical
from utils import canon, sim, norm, first_sentences
RANK = {"confirmed": 0, "ingredient": 1, "uncertain": 2, "reference": 3}; TRUST = {"catalog": 0, "web": 1, "official": 2}
_ING_DESC = {}   # وصف مستوى المادة الفعالة (مخزّن مؤقتًا)
def _split(s): return [x.strip() for x in (s or "").split(";") if x.strip()]
def image_path(p):
    f = p.get("image_file"); return imaging.CACHE_DIR / f if f else None
def public(p):
    """ما يراه الـ frontend: بلا حقول داخلية"""
    return {k: v for k, v in p.items() if k not in ("image_file", "image_candidate", "_phash", "setid")}

OG = re.compile(r'<meta[^>]+(?:property|name)=["\']og:image(?::secure_url)?["\'][^>]*content=["\']([^"\']+)["\']|<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']', re.I)
OGT = re.compile(r'<meta[^>]+property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']|<title[^>]*>([^<]+)</title>', re.I)
async def page_image(client, p):
    """صورة المشاركة (og:image) من صفحة المنتج نفسها، بشرط أن يطابق عنوان الصفحة اسم المنتج"""
    if os.getenv("IMAGE_FROM_PAGE", "on") != "on" or not imaging.safe_url(p["source_url"]): return ""
    try:
        r = await client.get(p["source_url"], timeout=8, follow_redirects=False, headers={"User-Agent": "MedLensAI/1.0 (+image-check)"})
        if r.status_code != 200 or "html" not in r.headers.get("content-type", ""): return ""
        html = r.text[:200_000]; t = OGT.search(html); title = next((g for g in (t.groups() if t else ()) if g), "")
        if sim(p["name"], title) < 0.6: return ""
        m = OG.search(html); u = next((g for g in (m.groups() if m else ()) if g), "")
        return u if u.startswith("https://") else ""
    except Exception: return ""

async def attach_image(client, p):
    cand = p.get("image_url") or (await page_image(client, p) if p["source"] in ("web",) else "")
    info = await imaging.fetch_and_vet(client, cand) if cand else None
    p["image_candidate"] = cand
    if info: p["image_file"] = f"{info['sha1']}.{imaging.EXT[info['content_type']]}"; p["_phash"] = info["phash"]; p["image_source_url"] = info["source_url"]
    p["image_url"] = ""; p["image_status"] = "ok" if info else "unavailable"

def drop_generic_images(items):
    """نفس الصورة (أو شبيهتها جدًا) لمنتجات بأسماء مختلفة = شعار/صورة عامة، لا صورة منتج"""
    for a in items:
        if not a.get("_phash"): continue
        bad = [b for b in items if b is not a and b.get("_phash") and imaging.hamming(a["_phash"], b["_phash"]) <= 3 and norm(a["name"]) != norm(b["name"])]
        if bad:
            for x in [a] + bad: x["image_file"] = None; x["_phash"] = None; x["image_status"] = "unavailable"

async def ingredient_description(ings):
    """وصف مستوى المادة الفعالة (من نشرة DailyMed/openFDA، اقتباس من قسم الاستطباب) عند غياب وصف للمنتج نفسه"""
    key = tuple(sorted(ings))
    if key not in _ING_DESC:
        try: label, _ = await medical.get_label(list(key)); _ING_DESC[key] = first_sentences((label or {}).get("sections", {}).get("indications", ""))
        except Exception as e: logging.info("ingredient description failed: %r", e); return ""
    return _ING_DESC[key]

async def search(q):
    name = q["name"].strip(); brand = egypt_drugs.lookup(name) if name else None
    # للبحث بالمادة الفعالة فقط: نبحث أيضًا في مرادفاتها
    search_type = q.get("search_type", "auto")
    names = list(dict.fromkeys(n for n in [name] + ([brand["name_en"], brand["name_ar"]] if brand else [])
                               + [re.sub(r"\d+\s*(mg|mcg|g|ml)?", "", name, flags=re.I).strip()] if n))
    wd = {"name": "wikidata", "label": "Wikidata (name normalization)", "status": "skipped", "count": 0}
    if name and os.getenv("NORMALIZER", "on") == "on":
        try: ex = await normalizer.expand(name); wd.update(status="ok", count=len(ex))
        except Exception as e: ex = []; wd["status"] = "error"; logging.warning("Wikidata normalizer failed: %r", e)
        names = list(dict.fromkeys([names[0]] + ex + [canon(e) for e in ex] + names[1:]))[:6]
    own = dict(q, active_ingredient="; ".join(canon(i) for i in _split(q["active_ingredient"])))
    ings_in = [canon(i) for i in _split(q["active_ingredient"])]

    # للبحث بالمادة الفعالة: نضيف أيضًا تلميحات الأسماء التجارية التي تحتوي هذه المادة
    if ings_in and not name:
        for hint_drug in egypt_drugs.by_ingredient(ings_in[0]):
            for hint_name in [hint_drug["name_en"], hint_drug["name_ar"]]:
                if hint_name and hint_name not in names:
                    names.append(hint_name)
        names = names[:8]

    runs = await providers.run_all(names, ings_in)
    status = [{"name": r["name"], "label": r["label"], "status": r["status"], "count": len(r["items"])} for r in runs]
    primary_ok = any(r["status"] == "ok" for r in runs)

    out, seen = [], set()
    for r in runs:
        for c in r["items"]:
            best = max(names or [""], key=lambda n: sim(n, c["name"])); vq = dict(own, name=best if names else "")
            if c.get("name_ar"): vq["name"] = max([best, name], key=lambda n: max(sim(n, c["name"]), sim(n, c["name_ar"]))) if name else best
            score, st, _ = drug_api.verify(c, vq)
            key = (norm(c["name"]), tuple(c["strengths"]), c["source"])
            if score < 0.5 or key in seen: continue
            seen.add(key); out.append(c | {"score": score, "status": st})
    groups = {}  # مصادر تذكر المنتج نفسه بمواد فعالة مختلفة = تعارض، فلا يُعتبر أي منها مؤكدًا
    for c in out: groups.setdefault(norm(c["name"]), []).append(c)
    for g in groups.values():
        if len({tuple(sorted(canon(i) for i in c["ingredients"])) for c in g if c["ingredients"]}) > 1:
            for c in g: c["conflict"] = True; c["status"] = "uncertain"
    out.sort(key=lambda x: (RANK[x["status"]], TRUST[x["trust"]], -x["score"])); out = out[:12]

    # المرجع الأمريكي: منفصل دائمًا، لا يُؤكَّد أبدًا كمنتج مصري
    ref, ref_status = [], None
    if os.getenv("REFERENCE_SOURCES", "dailymed") == "dailymed":
        hint_ings = [] if ings_in else (brand["ingredients"] if brand else [])
        rr = (await providers.run_all(names, ings_in or hint_ings, ["dailymed"]))[0]
        ref_status = {"name": "dailymed", "label": rr["label"], "status": rr["status"], "count": len(rr["items"])}
        for c in rr["items"]:
            ing_ok = bool(ings_in or hint_ings)
            name_ok = max([sim(n, c["name"]) for n in names] or [0]) >= 0.75
            if not name_ok and not ing_ok: continue
            sc, _, _ = drug_api.verify(c, dict(own, name=name if name_ok else "", active_ingredient="; ".join(ings_in or [canon(i) for i in hint_ings])))
            if sc < 0.5: continue
            ref.append(c | {"score": sc, "status": "reference", "ingredient_hint": bool(hint_ings and not name_ok)})
        ref.sort(key=lambda x: -x["score"]); ref = ref[:6]
        status.append(ref_status)
    # لا نرفع خطأ Unavailable إلا إذا لم ينجح أي مزود أصلاً (حتى لو بدون نتائج).
    # الكتالوج المحلي "ok" دائمًا ولو بدون نتائج — هذا ليس عطلاً.
    any_ran = any(r["status"] in ("ok", "timeout") for r in runs) or (ref_status and ref_status["status"] in ("ok", "timeout"))
    if not any_ran:
        raise providers.Unavailable(status)
    if wd["status"] != "skipped": status.append(wd)

    # الصور + الوصف التمهيدي بالتوازي، ثم الحفظ
    async with httpx.AsyncClient() as client:
        await asyncio.gather(*[attach_image(client, p) for p in out + ref])
    drop_generic_images(out + ref)
    async def desc(p):
        if p.get("description") or p.get("description_ar"): return
        if p["status"] != "reference" and p["ingredients"] and p["status"] in ("confirmed", "ingredient"):
            d = await ingredient_description([canon(i) for i in p["ingredients"]])
            if d: p["description"] = d; p["description_level"] = "ingredient"
    await asyncio.gather(*[desc(p) for p in (out + ref)[:8]])
    for p in out + ref:
        p.setdefault("description", ""); p.setdefault("description_ar", ""); p.setdefault("description_level", ""); p.setdefault("name_ar", "")
        database.product_put(p)
        p["image_url"] = f"/api/medicine/{p['id']}/image" if p.get("image_file") else ""
    return {"matches": [public(p) for p in out], "reference": [public(p) for p in ref], "brand": brand, "providers": status}

def decide(res):
    """نتيجة التعرّف من الصورة: single (منتج واحد مؤكد) | multiple (يختار المستخدم) | unverified | reference_only | none"""
    m, conf = res["matches"], [x for x in res["matches"] if x["status"] == "confirmed"]
    if not m: return "reference_only" if res["reference"] else "none"
    if len(m) == 1: return "single" if conf else "unverified"
    if len(conf) == 1 and all(x["score"] < 0.75 for x in m if x is not conf[0]): return "single"
    return "multiple"
