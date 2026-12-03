"""استيراد كتالوج أدوية (CSV بترميز UTF-8) إلى SQLite:  python import_catalog.py drugs.csv
الأعمدة: name_en,name_ar,ingredient,strength,form,manufacturer,image_url,source_url,source_label,description,description_ar
- image_url: رابط https لصورة العلبة نفسها من مصدر مرخّص لك؛ يفحصه الخادم (يجلبه ويتحقق أنه صورة صالحة) قبل أي عرض.
- description: وصف قصير من المصدر نفسه (لا تكتب من عندك). استخدم فقط بيانات مرخّص لك استخدامها (مثل قوائم هيئة الدواء المصرية المنشورة رسميًا).
أعمدة ناقصة في الملف تُترك فارغة (فتظهر \"غير متوفر\" ولا يُخترع شيء)."""
import csv, sys, database
database.init_db()
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    rows = [r for r in csv.DictReader(f) if (r.get("name_en") or r.get("name_ar"))]
database.catalog_add(rows); print(f"تم استيراد {len(rows)} صف")
