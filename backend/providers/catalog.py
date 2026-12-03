"""الكتالوج المحلي (SQLite): المصدر المفضّل للمنتج المصري بصورته وشركته. يُملأ ببيانات مرخّصة عبر import_catalog.py"""
import database
from utils import sim, norm

LABEL = "Local catalog (Egyptian medicines)"

def configured():
    return database.catalog_count() > 0

def _split(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]

def _ingredient_match(query_ings: list, product_ings: list) -> float:
    """
    مطابقة دقيقة للمواد الفعالة.
    - تطابق كامل لكل المواد المطلوبة: درجة عالية.
    - يسمح بمنتجات تحتوي مواد إضافية (مركّبة) مع اشتراط وجود كل المواد المطلوبة.
    - يرفض المنتجات التي تفتقر لأي مادة مطلوبة.
    """
    if not query_ings or not product_ings:
        return 0.0
    have = [norm(i) for i in product_ings]
    scores = []
    for qi in query_ings:
        qn = norm(qi)
        # بحث بالتضمين: المادة المطلوبة موجودة في اسم مادة المنتج أو العكس
        best = max(
            (1.0 if (qn in h or h in qn or qn == h) else sim(qi, hi))
            for h, hi in zip(have, product_ings)
        )
        scores.append(best)
    if not scores:
        return 0.0
    # يجب أن تكون كل المواد المطلوبة موجودة (أفضل تطابق >= 0.75)
    if any(s < 0.75 for s in scores):
        return 0.0
    # درجة أساسية من جودة التطابق، مع تخفيف بسيط إذا كان المنتج يحتوي مواد إضافية
    base = sum(scores) / len(scores)
    extra = len(product_ings) - len(query_ings)
    penalty = 0.05 * max(0, extra)   # خصم بسيط لكل مادة إضافية
    return max(0.72, base - penalty)


async def search(names: list, ings: list) -> list:
    scored = []
    for r in database.catalog_rows():
        prod_ings = _split(r["ingredient"])
        name_score = max(
            [sim(n, r["name_en"]) for n in names] +
            [sim(n, r["name_ar"]) for n in names]
        ) if names else 0.0

        ing_score = 0.0
        if ings:
            ing_score = _ingredient_match(ings, prod_ings)

        # حساب النتيجة المدمجة
        if names and ings:
            # كلاهما متوفر: نأخذ الأعلى (البحث بالاسم والمادة معًا)
            combined = max(name_score, ing_score)
        elif names:
            combined = name_score
        else:
            combined = ing_score

        if combined >= 0.70:
            scored.append((combined, r))

    out = []
    for s, r in sorted(scored, key=lambda x: -x[0])[:15]:
        out.append({
            "id": f"cat:{r['id']}",
            "source": "catalog",
            "trust": "catalog",
            "market": "eg",
            "source_label": r["source_label"] or LABEL,
            "name": r["name_en"] or r["name_ar"],
            "name_ar": r["name_ar"] or "",
            "ingredients": _split(r["ingredient"]),
            "strengths": _split(r["strength"]),
            "forms": [r["form"]] if r["form"] else [],
            "manufacturer": r["manufacturer"] or "",
            "image_url": r["image_url"] or "",
            "source_url": r["source_url"] or "",
            "description": r["description"] or "",
            "description_ar": r["description_ar"] or "",
            "description_level": "product" if (r["description"] or r["description_ar"]) else "",
        })
    return out
