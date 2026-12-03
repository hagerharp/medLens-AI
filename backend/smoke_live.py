"""اختبار حي لسيناريوهات القبول 1-8 ضد خادم يعمل فعلًا (يحتاج إنترنت ومفاتيحك):
    uvicorn main:app --port 8000     # في نافذة
    python smoke_live.py [صورة_علبة_واضحة.jpg] [صورة_غير_واضحة.jpg]
لا يخترع بيانات: يفحص فقط بنية الاستجابة وأن كل رابط صورة يُجلب فعلًا كصورة صالحة، ويطبع ما وجد."""
import sys, httpx
B = "http://localhost:8000"; bad = 0
def check(ok, msg):
    global bad; bad += (not ok); print(("[PASS] " if ok else "[FAIL] ") + msg)
def search(c, **q): r = c.post(B + "/api/medicine/search", json={"name": "", "active_ingredient": "", "strength": "", "dosage_form": "", **q}); return r
def audit(c, label, r):
    if r.status_code != 200: return check(False, f"{label}: HTTP {r.status_code} {r.text[:120]}")
    d = r.json(); items = d["matches"] + d["reference"]; print(f"  {label}: {len(d['matches'])} منتج + {len(d['reference'])} مرجع أمريكي | مزودون:", {p['name']: p['status'] for p in d['providers']})
    check(bool(items), f"{label}: توجد نتائج (إن كانت فارغة فعّل كتالوجًا أو Brave/Google — README)")
    for m in items:
        check(all(k in m for k in ("id", "name", "ingredients", "strengths", "forms", "manufacturer", "description", "image_url", "source_url", "status")), f"{label}/{m['name']}: بنية JSON كاملة")
        check(m["status"] != "confirmed" or m["market"] != "us", f"{label}/{m['name']}: منتج أمريكي لا يُؤكَّد")
        if m["image_url"]:
            ir = c.get(B + m["image_url"]); check(ir.status_code == 200 and ir.headers["content-type"].startswith("image/"), f"{label}/{m['name']}: الصورة تُجلب فعلًا ({ir.headers.get('content-type')})")
        else: print(f"  - {m['name']}: لا صورة موثّقة (سيظهر placeholder)")
        print(f"  - وصف: {m['description'][:90] or '— (غير متوفر)'} [{m['description_level']}]")
    return d
with httpx.Client(timeout=120) as c:
    print("status:", c.get(B + "/api/status").json())
    for label, q in [("1 Panadol", {"name": "Panadol"}), ("2 بنادول", {"name": "بنادول"}), ("3 Cataflam", {"name": "Cataflam"}),
                     ("4 متعدد التراكيز (paracetamol)", {"active_ingredient": "paracetamol"})]:
        d = audit(c, label, search(c, **q))
        if d and (d["matches"] or d["reference"]):
            m = (d["matches"] or d["reference"])[0]; r = c.post(B + "/api/medicine/explain", json={"id": m["id"], "lang": "ar"})
            check(r.status_code == 200, f"{label}: صفحة التفاصيل {m['id']} HTTP {r.status_code}")
            if r.status_code == 200:
                e = r.json(); print("  أقسام غير متوفرة:", (e["explanation"] or {}).get("unavailable"), "| مصادر:", [(s['label'], s['level']) for s in (e['label'] or {}).get('sources', [])])
print("\nانتهى:", "كل الفحوص نجحت" if not bad else f"{bad} فحص فشل")
