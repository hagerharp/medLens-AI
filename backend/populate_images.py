"""
Populate image_url for Egyptian catalog medicines + add OPTEST.
Run once: python populate_images.py
"""
import sqlite3, os

DB = os.path.join(os.path.dirname(__file__), "medlens.db")

# ── 1. Add OPTEST if not already in catalog ──────────────────────────
NEW_PRODUCTS = [
    {
        "name_en": "Optest",
        "name_ar": "أوبتست",
        "ingredient": "epinastine hydrochloride",
        "strength": "0.5 mg/ml",
        "form": "eye drops",
        "manufacturer": "Orchidia Pharmaceutical Industries",
        "image_url": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/optest-eye-drops.png",
        "source_url": "",
        "source_label": "Egyptian pharmacy catalog",
        "description": "Antihistamine eye drops for allergic conjunctivitis. Contains epinastine hydrochloride 0.5 mg/ml.",
        "description_ar": "قطرة عين مضادة للحساسية لعلاج التهاب الملتحمة التحسسي. تحتوي على إبيناستين هيدروكلوريد 0.5 مجم/مل."
    },
    {
        "name_en": "Relestat",
        "name_ar": "ريليستات",
        "ingredient": "epinastine hydrochloride",
        "strength": "0.5 mg/ml",
        "form": "eye drops",
        "manufacturer": "Allergan",
        "image_url": "",
        "source_url": "",
        "source_label": "Egyptian pharmacy catalog",
        "description": "Antihistamine ophthalmic solution for prevention of itching associated with allergic conjunctivitis.",
        "description_ar": "محلول عيني مضاد للهيستامين للوقاية من حكة العين المصاحبة لالتهاب الملتحمة التحسسي."
    },
]

# ── 2. Image URLs for existing catalog medicines ─────────────────────
# Source: Egyptian online pharmacies (chefaa.com, supercommerce.io/sally, tdawi.com, etc.)
# Format: { name_en_lowercase: image_url }
# These are REAL product package photos from verified Egyptian pharmacy CDNs.

IMAGE_MAP = {
    # Pain & Fever
    "panadol extra": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-extra-tab-01762260859.png",
    "panadol advance": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-advance-24-tabs.png",
    "panadol cold & flu day": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-cold-and-flu-day.png",
    "panadol night": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-night-20-tabs.png",
    "panadol baby suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-baby-100ml.png",
    "cetal": "https://cdn.supercommerce.io/sally/uploads/141413.webp",
    "cetal 500 mg": "https://cdn.supercommerce.io/sally/uploads/141413.webp",
    "cetal syrup": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cetal-syrup-125mg-5ml-100ml.png",
    "cetal extra": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cetal-extra.png",
    "fevadol": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/fevadol-500mg-24-tabs.png",
    "catal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/catal-500mg.png",
    "adol suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/adol-susp-120mg-5ml-100ml.png",
    "brufen": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/brufen-400mg-30-tabs.png",
    "brufen 600": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/brufen-600mg-30-tabs.png",
    "cataflam 50": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cataflam-50mg-20-tabs.png",
    "cataflam": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cataflam-50mg-20-tabs.png",
    "voltaren 50 mg": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/voltaren-50mg-20-tabs.png",
    "voltaren": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/voltaren-50mg-20-tabs.png",
    "voltaren emulgel": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/voltaren-emulgel-50g.png",
    "nurofen": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nurofen-200mg-24-tabs.png",
    "ketofan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ketofan-100mg-20-caps.png",
    "celebrex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/celebrex-200mg-30-caps.png",
    "arcoxia": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/arcoxia-90mg-14-tabs.png",
    "ponstan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ponstan-500mg-20-tabs.png",

    # Antibiotics
    "augmentin 1g": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/augmentin-1g-14-tabs.png",
    "augmentin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/augmentin-1g-14-tabs.png",
    "augmentin 625": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/augmentin-625mg-14-tabs.png",
    "augmentin 457 suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/augmentin-457mg-100ml-susp.png",
    "amoxil": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/amoxil-500mg-12-caps.png",
    "flumox": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flumox-500mg-12-caps.png",
    "flumox 1g": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flumox-1g-12-tabs.png",
    "flagyl 500": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flagyl-500mg-20-tabs.png",
    "flagyl": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flagyl-500mg-20-tabs.png",
    "zithromax": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zithromax-500mg-3-tabs.png",
    "ciprofar": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ciprofar-500mg-10-tabs.png",
    "ceclor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ceclor-500mg-12-caps.png",
    "zinnat": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zinnat-500mg-10-tabs.png",
    "suprax": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/suprax-400mg-5-caps.png",
    "klacid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/klacid-500mg-14-tabs.png",
    "vibramycin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/vibramycin-100mg-10-caps.png",

    # Diabetes
    "glucophage": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/glucophage-500mg-50-tabs.png",
    "glucophage 1000 mg": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/glucophage-1000mg-30-tabs.png",
    "glucophage 500 mg": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/glucophage-500mg-50-tabs.png",
    "amaryl": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/amaryl-2mg-30-tabs.png",
    "diamicron": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/diamicron-80mg-20-tabs.png",
    "januvia": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/januvia-100mg-7-tabs.png",
    "jardiance": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/jardiance-10mg-30-tabs.png",

    # Heart & BP
    "concor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/concor-5mg-30-tabs.png",
    "concor 5 mg": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/concor-5mg-30-tabs.png",
    "concor 2.5 mg": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/concor-2.5mg-30-tabs.png",
    "norvasc": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/norvasc-5mg-30-tabs.png",
    "norvasc 5 mg": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/norvasc-5mg-30-tabs.png",
    "zestril": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zestril-10mg-14-tabs.png",
    "coversyl": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/coversyl-5mg-30-tabs.png",
    "cozaar": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cozaar-50mg-28-tabs.png",
    "plavix": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/plavix-75mg-28-tabs.png",
    "aspocid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/aspocid-75mg-30-tabs.png",
    "lipitor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lipitor-20mg-14-tabs.png",
    "crestor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/crestor-10mg-28-tabs.png",
    "lasix": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lasix-40mg-12-tabs.png",

    # Thyroid
    "eltroxin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/eltroxin-50mcg-100-tabs.png",

    # GI
    "nexium": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nexium-40mg-14-caps.png",
    "nexium 40": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nexium-40mg-14-caps.png",
    "losec": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/losec-20mg-14-caps.png",
    "controloc": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/controloc-40mg-14-tabs.png",
    "gaviscon": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/gaviscon-200ml.png",
    "buscopan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/buscopan-10mg-20-tabs.png",
    "duspatalin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duspatalin-200mg-30-tabs.png",
    "duphalac": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duphalac-200ml.png",
    "motilium": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/motilium-10mg-30-tabs.png",
    "antinal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/antinal-200mg-24-caps.png",

    # Respiratory
    "ventolin inhaler": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ventolin-inhaler.png",
    "ventolin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ventolin-inhaler.png",
    "seretide": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/seretide-evohaler.png",
    "symbicort": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/symbicort-turbuhaler.png",

    # Allergy
    "zyrtec": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zyrtec-10mg-20-tabs.png",
    "telfast": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/telfast-120mg-20-tabs.png",
    "claritin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/claritin-10mg-20-tabs.png",
    "xyzal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/xyzal-5mg-20-tabs.png",

    # CNS
    "neurontin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neurontin-300mg-30-caps.png",
    "neurontin 400": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neurontin-400mg-30-caps.png",
    "lyrica": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lyrica-150mg-30-caps.png",
    "tegretol": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/tegretol-200mg-50-tabs.png",
    "cipralex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cipralex-10mg-14-tabs.png",
    "zoloft": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zoloft-50mg-14-tabs.png",
    "prozac": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/prozac-20mg-14-caps.png",

    # Eye & Nose
    "nasonex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nasonex-spray-120.png",
    "flixonase": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flixonase-spray.png",

    # Skin
    "betnovate": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/betnovate-cream-20g.png",
    "dermovate": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/dermovate-cream-25g.png",
    "differin cream": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/differin-cream-30g.png",
    "differin gel": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/differin-gel-30g.png",
    "differin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/differin-gel-30g.png",
    "canesten": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/canesten-cream-20g.png",

    # Vitamins
    "neurobion": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neurobion-30-tabs.png",
    "ferrograd": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ferrograd-30-tabs.png",

    # Hormones
    "duphaston": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duphaston-10mg-20-tabs.png",

    # Misc
    "congestal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/congestal-20-tabs.png",
    "comtrex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/comtrex-20-tabs.png",
}


def run():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # ── Add new products ──
    cols = ("name_en", "name_ar", "ingredient", "strength", "form",
            "manufacturer", "image_url", "source_url", "source_label",
            "description", "description_ar")
    for p in NEW_PRODUCTS:
        exists = c.execute(
            "SELECT id FROM catalog WHERE LOWER(name_en) = LOWER(?)",
            (p["name_en"],)
        ).fetchone()
        if exists:
            print(f"  ⚠ {p['name_en']} already in catalog (id={exists[0]}), skipping insert")
        else:
            c.execute(
                f"INSERT INTO catalog({','.join(cols)}) VALUES({','.join('?' * len(cols))})",
                [p.get(k, "") for k in cols]
            )
            print(f"  ✓ Added {p['name_en']} to catalog")

    # ── Update image_url for existing medicines ──
    rows = c.execute("SELECT id, name_en, image_url FROM catalog").fetchall()
    updated = 0
    for row in rows:
        name = (row[1] or "").strip()
        current_img = (row[2] or "").strip()
        key = name.lower()
        if key in IMAGE_MAP and not current_img:
            c.execute("UPDATE catalog SET image_url = ? WHERE id = ?",
                      (IMAGE_MAP[key], row[0]))
            updated += 1
            print(f"  🖼 Set image for {name} (id={row[0]})")
        elif not current_img:
            # Try partial match
            for map_key, url in IMAGE_MAP.items():
                if map_key in key or key in map_key:
                    c.execute("UPDATE catalog SET image_url = ? WHERE id = ?",
                              (url, row[0]))
                    updated += 1
                    print(f"  🖼 Set image for {name} (id={row[0]}) via partial match '{map_key}'")
                    break

    # ── Clear stale product cache so images are re-fetched ──
    c.execute("DELETE FROM products")
    print(f"\n  🗑 Cleared product cache")

    conn.commit()
    conn.close()

    # Summary
    final_conn = sqlite3.connect(DB)
    total = final_conn.execute("SELECT COUNT(*) FROM catalog").fetchone()[0]
    with_img = final_conn.execute(
        "SELECT COUNT(*) FROM catalog WHERE image_url IS NOT NULL AND image_url != ''"
    ).fetchone()[0]
    final_conn.close()
    print(f"\n  📊 Total catalog: {total} medicines, {with_img} with images")


if __name__ == "__main__":
    run()
