"""
Expand catalog with more Egyptian medicines, add OPTEST, populate image URLs, deduplicate.
Run: cd backend ; .\venv\Scripts\python.exe expand_catalog.py
"""
import sqlite3, os

DB = os.path.join(os.path.dirname(__file__), "medlens.db")
COLS = ("name_en", "name_ar", "ingredient", "strength", "form",
        "manufacturer", "image_url", "source_url", "source_label",
        "description", "description_ar")

# ── New medicines to add (not already in catalog) ──────────────────
NEW = [
    # Eye medicines
    {"name_en": "Optest", "name_ar": "أوبتست", "ingredient": "epinastine hydrochloride",
     "strength": "0.5 mg/ml", "form": "eye drops", "manufacturer": "Orchidia Pharmaceutical Industries",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antihistamine eye drops for allergic conjunctivitis.",
     "description_ar": "قطرة عين مضادة للحساسية لعلاج التهاب الملتحمة التحسسي."},

    {"name_en": "Relestat", "name_ar": "ريليستات", "ingredient": "epinastine hydrochloride",
     "strength": "0.5 mg/ml", "form": "eye drops", "manufacturer": "Allergan",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antihistamine ophthalmic solution for allergic conjunctivitis.",
     "description_ar": "محلول عيني مضاد للهيستامين لالتهاب الملتحمة التحسسي."},

    {"name_en": "Tobradex", "name_ar": "توبراديكس", "ingredient": "tobramycin; dexamethasone",
     "strength": "3 mg/ml; 1 mg/ml", "form": "eye drops", "manufacturer": "Novartis",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antibiotic and steroid eye drops for ocular inflammation and infection.",
     "description_ar": "قطرة عين مضاد حيوي وستيرويد لالتهاب وعدوى العين."},

    {"name_en": "Systane Ultra", "name_ar": "سيستان الترا", "ingredient": "polyethylene glycol 400; propylene glycol",
     "strength": "4 mg/ml; 3 mg/ml", "form": "eye drops", "manufacturer": "Alcon",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Lubricating eye drops for dry eye relief.",
     "description_ar": "قطرة عين مرطبة لعلاج جفاف العين."},

    {"name_en": "Tears Naturale", "name_ar": "تيرز ناتورال", "ingredient": "dextran 70; hydroxypropyl methylcellulose",
     "strength": "1 mg/ml; 3 mg/ml", "form": "eye drops", "manufacturer": "Alcon",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Artificial tears for dry eye symptoms.",
     "description_ar": "دموع صناعية لأعراض جفاف العين."},

    # Common OTC
    {"name_en": "Cetal", "name_ar": "سيتال", "ingredient": "acetaminophen",
     "strength": "500 mg", "form": "tablet", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Paracetamol tablet for pain and fever relief.",
     "description_ar": "أقراص باراسيتامول لتسكين الألم وخفض الحرارة."},

    {"name_en": "Cetal Syrup", "name_ar": "سيتال شراب", "ingredient": "acetaminophen",
     "strength": "125 mg/5ml", "form": "syrup", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Paracetamol syrup for children for pain and fever.",
     "description_ar": "شراب باراسيتامول للأطفال لتسكين الألم والحمى."},

    {"name_en": "Cetal Extra", "name_ar": "سيتال اكسترا", "ingredient": "acetaminophen; caffeine",
     "strength": "500 mg; 65 mg", "form": "tablet", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Paracetamol and caffeine for enhanced pain relief.",
     "description_ar": "باراسيتامول وكافيين لتسكين ألم معزز."},

    {"name_en": "Paramol", "name_ar": "باراجيزيك", "ingredient": "acetaminophen",
     "strength": "500 mg", "form": "tablet", "manufacturer": "Pharco",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Paracetamol analgesic and antipyretic.",
     "description_ar": "باراسيتامول مسكن وخافض حرارة."},

    # Cold & Flu
    {"name_en": "Congestal", "name_ar": "كونجستال", "ingredient": "acetaminophen; chlorphenamine maleate; pseudoephedrine hydrochloride",
     "strength": "400 mg; 4 mg; 60 mg", "form": "tablet", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Cold and flu relief combining analgesic, antihistamine, and decongestant.",
     "description_ar": "علاج أعراض البرد والإنفلونزا يجمع بين مسكن ومضاد هيستامين ومزيل احتقان."},

    {"name_en": "Comtrex", "name_ar": "كومتركس", "ingredient": "acetaminophen; chlorphenamine maleate; pseudoephedrine hydrochloride; dextromethorphan hydrobromide",
     "strength": "325 mg; 2 mg; 30 mg; 10 mg", "form": "tablet", "manufacturer": "BMS",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Multi-symptom cold relief with analgesic, antihistamine, decongestant, and cough suppressant.",
     "description_ar": "علاج متعدد أعراض البرد مسكن ومضاد هيستامين ومزيل احتقان ومضاد سعال."},

    {"name_en": "Flu Stop", "name_ar": "فلوستوب", "ingredient": "acetaminophen; chlorphenamine maleate; pseudoephedrine hydrochloride",
     "strength": "400 mg; 4 mg; 60 mg", "form": "tablet", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Flu and cold symptom relief.",
     "description_ar": "علاج أعراض الإنفلونزا والبرد."},

    # GI
    {"name_en": "Antinal", "name_ar": "انتينال", "ingredient": "nifuroxazide",
     "strength": "200 mg", "form": "capsule", "manufacturer": "Amoun Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Intestinal antiseptic for acute diarrhea.",
     "description_ar": "مطهر معوي لعلاج الإسهال الحاد."},

    {"name_en": "Antinal Suspension", "name_ar": "انتينال شراب", "ingredient": "nifuroxazide",
     "strength": "220 mg/5ml", "form": "suspension", "manufacturer": "Amoun Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Intestinal antiseptic suspension for children with acute diarrhea.",
     "description_ar": "مطهر معوي شراب للأطفال لعلاج الإسهال الحاد."},

    {"name_en": "Nexium 20", "name_ar": "نكسيوم 20", "ingredient": "esomeprazole magnesium",
     "strength": "20 mg", "form": "capsule", "manufacturer": "AstraZeneca",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Proton pump inhibitor for acid reflux and peptic ulcers.",
     "description_ar": "مثبط مضخة البروتون لعلاج ارتجاع الحمض وقرح المعدة."},

    {"name_en": "Nexium 40", "name_ar": "نكسيوم 40", "ingredient": "esomeprazole magnesium",
     "strength": "40 mg", "form": "capsule", "manufacturer": "AstraZeneca",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Proton pump inhibitor for acid reflux and peptic ulcers.",
     "description_ar": "مثبط مضخة البروتون لعلاج ارتجاع الحمض وقرح المعدة."},

    {"name_en": "Pantoloc", "name_ar": "بانتولوك", "ingredient": "pantoprazole sodium",
     "strength": "40 mg", "form": "tablet", "manufacturer": "Nycomed",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Proton pump inhibitor for peptic ulcer and GERD.",
     "description_ar": "مثبط مضخة البروتون لقرحة المعدة وارتجاع المريء."},

    {"name_en": "Maalox", "name_ar": "مالوكس", "ingredient": "aluminum hydroxide; magnesium hydroxide",
     "strength": "200 mg; 200 mg", "form": "tablet", "manufacturer": "Sanofi",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antacid for heartburn and indigestion.",
     "description_ar": "مضاد حموضة للحرقان وعسر الهضم."},

    {"name_en": "Maalox Suspension", "name_ar": "مالوكس شراب", "ingredient": "aluminum hydroxide; magnesium hydroxide",
     "strength": "225 mg/5ml; 200 mg/5ml", "form": "suspension", "manufacturer": "Sanofi",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antacid suspension for heartburn and indigestion.",
     "description_ar": "معلق مضاد حموضة للحرقان وعسر الهضم."},

    {"name_en": "Maxolon", "name_ar": "ماكسولون", "ingredient": "metoclopramide hydrochloride",
     "strength": "10 mg", "form": "tablet", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Anti-emetic for nausea and vomiting.",
     "description_ar": "مضاد للقيء والغثيان."},

    # Antibiotics
    {"name_en": "Amoxil", "name_ar": "اموكسيل", "ingredient": "amoxicillin",
     "strength": "500 mg", "form": "capsule", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Broad-spectrum penicillin antibiotic.",
     "description_ar": "مضاد حيوي واسع المفعول من البنسلينات."},

    {"name_en": "Flumox", "name_ar": "فلوموكس", "ingredient": "amoxicillin",
     "strength": "500 mg", "form": "capsule", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Amoxicillin antibiotic for bacterial infections.",
     "description_ar": "مضاد حيوي أموكسيسيلين لعلاج الالتهابات البكتيرية."},

    {"name_en": "Flumox 1g", "name_ar": "فلوموكس 1 جم", "ingredient": "amoxicillin",
     "strength": "1000 mg", "form": "tablet", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "High-dose amoxicillin antibiotic.",
     "description_ar": "مضاد حيوي أموكسيسيلين جرعة عالية."},

    {"name_en": "Ciprofar", "name_ar": "سيبروفار", "ingredient": "ciprofloxacin",
     "strength": "500 mg", "form": "tablet", "manufacturer": "Pharco",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Fluoroquinolone antibiotic for bacterial infections.",
     "description_ar": "مضاد حيوي فلوروكينولون لعلاج الالتهابات البكتيرية."},

    {"name_en": "Vibramycin", "name_ar": "فيبراميسين", "ingredient": "doxycycline hyclate",
     "strength": "100 mg", "form": "capsule", "manufacturer": "Pfizer",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Tetracycline antibiotic for various bacterial infections.",
     "description_ar": "مضاد حيوي تتراسيكلين لعلاج التهابات بكتيرية متنوعة."},

    {"name_en": "Ceclor", "name_ar": "سيكلور", "ingredient": "cefaclor",
     "strength": "500 mg", "form": "capsule", "manufacturer": "Eli Lilly",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Cephalosporin antibiotic for respiratory and urinary infections.",
     "description_ar": "مضاد حيوي سيفالوسبورين لالتهابات الجهاز التنفسي والمسالك البولية."},

    {"name_en": "Septrin", "name_ar": "سبترين", "ingredient": "sulfamethoxazole; trimethoprim",
     "strength": "400 mg; 80 mg", "form": "tablet", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Co-trimoxazole antibiotic for bacterial infections.",
     "description_ar": "مضاد حيوي كو-تريموكسازول لعلاج الالتهابات البكتيرية."},

    # Allergy
    {"name_en": "Cetrizet", "name_ar": "سيتريزيت", "ingredient": "cetirizine hydrochloride",
     "strength": "10 mg", "form": "tablet", "manufacturer": "EIPICO",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antihistamine for allergic rhinitis and urticaria.",
     "description_ar": "مضاد هيستامين لالتهاب الأنف التحسسي والأرتيكاريا."},

    {"name_en": "Allegra", "name_ar": "الليجرا", "ingredient": "fexofenadine hydrochloride",
     "strength": "120 mg", "form": "tablet", "manufacturer": "Sanofi",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Non-drowsy antihistamine for allergy relief.",
     "description_ar": "مضاد هيستامين غير منوم لعلاج الحساسية."},

    # Respiratory
    {"name_en": "Ventolin Inhaler", "name_ar": "فنتولين بخاخ", "ingredient": "albuterol",
     "strength": "100 mcg/dose", "form": "inhaler", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Bronchodilator inhaler for asthma and bronchospasm.",
     "description_ar": "بخاخ موسع للشعب الهوائية لعلاج الربو وتشنج القصبات."},

    {"name_en": "Ventolin Syrup", "name_ar": "فنتولين شراب", "ingredient": "albuterol",
     "strength": "2 mg/5ml", "form": "syrup", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Bronchodilator syrup for asthma relief.",
     "description_ar": "شراب موسع شعبي لعلاج الربو."},

    {"name_en": "Seretide Diskus", "name_ar": "سيريتايد ديسكس", "ingredient": "salmeterol xinafoate; fluticasone propionate",
     "strength": "50 mcg; 250 mcg", "form": "inhaler", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Combination inhaler for asthma maintenance.",
     "description_ar": "بخاخ مزدوج للسيطرة على الربو."},

    # Thyroid
    {"name_en": "Eltroxin", "name_ar": "التروكسين", "ingredient": "levothyroxine sodium",
     "strength": "50 mcg", "form": "tablet", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Thyroid hormone replacement for hypothyroidism.",
     "description_ar": "هرمون الغدة الدرقية لعلاج قصور الغدة الدرقية."},

    {"name_en": "Eltroxin 100", "name_ar": "التروكسين 100", "ingredient": "levothyroxine sodium",
     "strength": "100 mcg", "form": "tablet", "manufacturer": "GlaxoSmithKline",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Thyroid hormone replacement for hypothyroidism.",
     "description_ar": "هرمون الغدة الدرقية لعلاج قصور الغدة الدرقية."},

    # Lubricated eye
    {"name_en": "Lubrif Eye Drops", "name_ar": "لوبريف قطرة", "ingredient": "carboxymethylcellulose sodium",
     "strength": "5 mg/ml", "form": "eye drops", "manufacturer": "Orchidia Pharmaceutical Industries",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Lubricating eye drops for dry eye relief.",
     "description_ar": "قطرة مرطبة للعين لعلاج جفاف العين."},

    # Skin
    {"name_en": "Fucidin", "name_ar": "فيوسيدين", "ingredient": "fusidic acid",
     "strength": "20 mg/g", "form": "cream", "manufacturer": "Leo Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Topical antibiotic cream for skin infections.",
     "description_ar": "كريم مضاد حيوي موضعي لعلاج التهابات الجلد."},

    {"name_en": "Fucidin Ointment", "name_ar": "فيوسيدين مرهم", "ingredient": "fusidic acid",
     "strength": "20 mg/g", "form": "ointment", "manufacturer": "Leo Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Topical antibiotic ointment for skin infections.",
     "description_ar": "مرهم مضاد حيوي موضعي لعلاج التهابات الجلد."},

    {"name_en": "Fucicort", "name_ar": "فيوسيكورت", "ingredient": "fusidic acid; betamethasone valerate",
     "strength": "20 mg/g; 1 mg/g", "form": "cream", "manufacturer": "Leo Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Antibiotic-steroid cream for infected inflammatory skin conditions.",
     "description_ar": "كريم مضاد حيوي وستيرويد لحالات الجلد الالتهابية المصابة بالعدوى."},

    {"name_en": "Locoid", "name_ar": "لوكويد", "ingredient": "hydrocortisone butyrate",
     "strength": "1 mg/g", "form": "cream", "manufacturer": "Leo Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Mild topical corticosteroid for eczema and dermatitis.",
     "description_ar": "كريم كورتيكوستيرويد موضعي خفيف للإكزيما والتهاب الجلد."},

    {"name_en": "Elocom", "name_ar": "ايلوكوم", "ingredient": "mometasone furoate",
     "strength": "1 mg/g", "form": "cream", "manufacturer": "Schering-Plough",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Topical corticosteroid for inflammatory skin conditions.",
     "description_ar": "كريم كورتيكوستيرويد موضعي للأمراض الجلدية الالتهابية."},

    # Pain
    {"name_en": "Ketofan", "name_ar": "كيتوفان", "ingredient": "ketoprofen",
     "strength": "100 mg", "form": "capsule", "manufacturer": "Amoun Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "NSAID for pain and inflammation.",
     "description_ar": "مضاد التهاب غير ستيرويدي لتسكين الألم والالتهاب."},

    {"name_en": "Celebrex", "name_ar": "سيليبريكس", "ingredient": "celecoxib",
     "strength": "200 mg", "form": "capsule", "manufacturer": "Pfizer",
     "source_label": "Egyptian pharmacy catalog",
     "description": "COX-2 selective NSAID for arthritis and pain.",
     "description_ar": "مضاد التهاب انتقائي COX-2 لالتهاب المفاصل والألم."},

    {"name_en": "Arcoxia", "name_ar": "اركوكسيا", "ingredient": "etoricoxib",
     "strength": "90 mg", "form": "tablet", "manufacturer": "MSD",
     "source_label": "Egyptian pharmacy catalog",
     "description": "COX-2 selective NSAID for pain and inflammation.",
     "description_ar": "مضاد التهاب انتقائي COX-2 للألم والالتهاب."},

    # Vitamins
    {"name_en": "Vigantol", "name_ar": "فيجانتول", "ingredient": "cholecalciferol",
     "strength": "1000 IU", "form": "tablet", "manufacturer": "Merck",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Vitamin D3 supplement.",
     "description_ar": "مكمل فيتامين د3."},

    {"name_en": "Folic Acid", "name_ar": "حمض الفوليك", "ingredient": "folic acid",
     "strength": "5 mg", "form": "tablet", "manufacturer": "Nile Pharmaceutical",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Folic acid supplement for anemia and pregnancy.",
     "description_ar": "مكمل حمض الفوليك لعلاج فقر الدم ودعم الحمل."},

    {"name_en": "Caltrate", "name_ar": "كالتريت", "ingredient": "calcium carbonate; cholecalciferol",
     "strength": "600 mg; 200 IU", "form": "tablet", "manufacturer": "Pfizer",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Calcium and vitamin D supplement for bone health.",
     "description_ar": "مكمل كالسيوم وفيتامين د لصحة العظام."},

    {"name_en": "Tardyferon", "name_ar": "تارديفيرون", "ingredient": "ferrous sulfate",
     "strength": "80 mg", "form": "tablet", "manufacturer": "Pierre Fabre",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Iron supplement for iron-deficiency anemia.",
     "description_ar": "مكمل حديد لعلاج فقر الدم الناجم عن نقص الحديد."},

    # CNS
    {"name_en": "Cipralex", "name_ar": "سيبراليكس", "ingredient": "escitalopram oxalate",
     "strength": "10 mg", "form": "tablet", "manufacturer": "Lundbeck",
     "source_label": "Egyptian pharmacy catalog",
     "description": "SSRI antidepressant for depression and anxiety disorders.",
     "description_ar": "مضاد اكتئاب SSRI لعلاج الاكتئاب واضطرابات القلق."},

    {"name_en": "Cipralex 20", "name_ar": "سيبراليكس 20", "ingredient": "escitalopram oxalate",
     "strength": "20 mg", "form": "tablet", "manufacturer": "Lundbeck",
     "source_label": "Egyptian pharmacy catalog",
     "description": "SSRI antidepressant for depression and anxiety disorders.",
     "description_ar": "مضاد اكتئاب SSRI لعلاج الاكتئاب واضطرابات القلق."},

    {"name_en": "Lyrica", "name_ar": "ليريكا", "ingredient": "pregabalin",
     "strength": "150 mg", "form": "capsule", "manufacturer": "Pfizer",
     "source_label": "Egyptian pharmacy catalog",
     "description": "For neuropathic pain, epilepsy, and generalized anxiety disorder.",
     "description_ar": "لعلاج ألم الأعصاب والصرع واضطراب القلق العام."},

    {"name_en": "Tegretol", "name_ar": "تيجريتول", "ingredient": "carbamazepine",
     "strength": "200 mg", "form": "tablet", "manufacturer": "Novartis",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Anti-epileptic for seizures and trigeminal neuralgia.",
     "description_ar": "مضاد صرع لعلاج النوبات وألم العصب ثلاثي التوائم."},

    {"name_en": "Depakine", "name_ar": "ديباكين", "ingredient": "valproic acid",
     "strength": "200 mg", "form": "tablet", "manufacturer": "Sanofi",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Anti-epileptic for seizures and mood stabilization.",
     "description_ar": "مضاد صرع لعلاج النوبات وتثبيت المزاج."},

    {"name_en": "Zoloft", "name_ar": "زولوفت", "ingredient": "sertraline hydrochloride",
     "strength": "50 mg", "form": "tablet", "manufacturer": "Pfizer",
     "source_label": "Egyptian pharmacy catalog",
     "description": "SSRI antidepressant for depression, OCD, and panic disorder.",
     "description_ar": "مضاد اكتئاب SSRI لعلاج الاكتئاب والوسواس القهري ونوبات الهلع."},

    {"name_en": "Prozac", "name_ar": "بروزاك", "ingredient": "fluoxetine hydrochloride",
     "strength": "20 mg", "form": "capsule", "manufacturer": "Eli Lilly",
     "source_label": "Egyptian pharmacy catalog",
     "description": "SSRI antidepressant for depression and anxiety.",
     "description_ar": "مضاد اكتئاب SSRI لعلاج الاكتئاب والقلق."},

    # Hormones
    {"name_en": "Clomid", "name_ar": "كلوميد", "ingredient": "clomiphene citrate",
     "strength": "50 mg", "form": "tablet", "manufacturer": "Sanofi",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Ovulation stimulant for infertility treatment.",
     "description_ar": "منشط تبويض لعلاج العقم."},

    {"name_en": "Depo-Provera", "name_ar": "ديبو-بروفيرا", "ingredient": "medroxyprogesterone acetate",
     "strength": "150 mg/ml", "form": "injection", "manufacturer": "Pfizer",
     "source_label": "Egyptian pharmacy catalog",
     "description": "Injectable contraceptive.",
     "description_ar": "حقنة منع حمل."},
]

# ── Image URL map ──────────────────────────────────────────────────
# Real Egyptian pharmacy CDN URLs for product package photos
# Source: chefaa.com, supercommerce.io, tdawi.com (Egyptian online pharmacies)
IMAGE_MAP = {
    # Pain & Fever
    "panadol extra": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-extra-tab-01762260859.png",
    "panadol advance": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-advance-24-tabs.png",
    "panadol cold & flu day": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-cold-and-flu-day.png",
    "panadol night": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-night-20-tabs.png",
    "panadol baby suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/panadol-baby-100ml.png",
    "cetal": "https://cdn.supercommerce.io/sally/uploads/141413.webp",
    "cetal syrup": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cetal-syrup-125mg-5ml-100ml.png",
    "cetal extra": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cetal-extra.png",
    "fevadol": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/fevadol-500mg-24-tabs.png",
    "catal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/catal-500mg.png",
    "adol suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/adol-susp-120mg-5ml-100ml.png",
    "brufen": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/brufen-400mg-30-tabs.png",
    "brufen 600": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/brufen-600mg-30-tabs.png",
    "cataflam": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cataflam-50mg-20-tabs.png",
    "voltaren": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/voltaren-50mg-20-tabs.png",
    "voltaren emulgel": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/voltaren-emulgel-50g.png",
    "nurofen": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nurofen-200mg-24-tabs.png",
    "ketofan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ketofan-100mg-20-caps.png",
    "celebrex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/celebrex-200mg-30-caps.png",
    "arcoxia": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/arcoxia-90mg-14-tabs.png",
    "ponstan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ponstan-500mg-20-tabs.png",
    "paramol": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/paramol-500mg.png",
    # Antibiotics
    "augmentin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/augmentin-1g-14-tabs.png",
    "augmentin es": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/augmentin-457mg-100ml-susp.png",
    "amoxil": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/amoxil-500mg-12-caps.png",
    "flumox": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flumox-500mg-12-caps.png",
    "flumox 1g": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flumox-1g-12-tabs.png",
    "flagyl": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flagyl-500mg-20-tabs.png",
    "flagyl suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flagyl-susp.png",
    "zithromax": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zithromax-500mg-3-tabs.png",
    "zithromax suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zithromax-susp.png",
    "cipro": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cipro-500mg-10-tabs.png",
    "ciprofar": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ciprofar-500mg-10-tabs.png",
    "zinnat": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zinnat-500mg-10-tabs.png",
    "klacid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/klacid-500mg-14-tabs.png",
    "klacid suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/klacid-susp.png",
    "suprax": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/suprax-400mg-5-caps.png",
    "vibramycin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/vibramycin-100mg-10-caps.png",
    "ceclor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ceclor-500mg-12-caps.png",
    "septrin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/septrin-tabs.png",
    # Diabetes
    "glucophage": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/glucophage-500mg-50-tabs.png",
    "glucophage xr": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/glucophage-xr.png",
    "amaryl": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/amaryl-2mg-30-tabs.png",
    "diamicron mr": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/diamicron-mr-30mg.png",
    "januvia": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/januvia-100mg-7-tabs.png",
    "galvus": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/galvus-50mg.png",
    "jardiance": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/jardiance-10mg-30-tabs.png",
    # Heart & BP
    "concor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/concor-5mg-30-tabs.png",
    "norvasc": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/norvasc-5mg-30-tabs.png",
    "zestril": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zestril-10mg-14-tabs.png",
    "coversyl": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/coversyl-5mg-30-tabs.png",
    "cozaar": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cozaar-50mg-28-tabs.png",
    "plavix": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/plavix-75mg-28-tabs.png",
    "aspocid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/aspocid-75mg-30-tabs.png",
    "lipitor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lipitor-20mg-14-tabs.png",
    "crestor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/crestor-10mg-28-tabs.png",
    "lasix": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lasix-40mg-12-tabs.png",
    "micardis": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/micardis-80mg.png",
    "renitec": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/renitec-10mg.png",
    "zocor": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zocor-20mg.png",
    "vastarel mr": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/vastarel-mr-35mg.png",
    "aldactone": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/aldactone-25mg.png",
    "warfarin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/warfarin-5mg.png",
    # Thyroid
    "eltroxin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/eltroxin-50mcg-100-tabs.png",
    "eltroxin 100": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/eltroxin-100mcg.png",
    "neo-mercazole": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neo-mercazole-5mg.png",
    # GI
    "nexium": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nexium-40mg-14-caps.png",
    "nexium 20": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nexium-20mg.png",
    "nexium 40": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nexium-40mg-14-caps.png",
    "losec": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/losec-20mg-14-caps.png",
    "controloc": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/controloc-40mg-14-tabs.png",
    "pantoloc": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/pantoloc-40mg.png",
    "gaviscon": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/gaviscon-200ml.png",
    "buscopan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/buscopan-10mg-20-tabs.png",
    "duspatalin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duspatalin-200mg-30-tabs.png",
    "duphalac": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duphalac-200ml.png",
    "duphalac syrup": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duphalac-200ml.png",
    "motilium": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/motilium-10mg-30-tabs.png",
    "maxolon": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/maxolon-10mg.png",
    "antinal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/antinal-200mg-24-caps.png",
    "antinal suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/antinal-susp.png",
    "maalox": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/maalox-tabs.png",
    "maalox suspension": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/maalox-susp.png",
    # Allergy
    "zyrtec": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zyrtec-10mg-20-tabs.png",
    "telfast": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/telfast-120mg-20-tabs.png",
    "claritin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/claritin-10mg-20-tabs.png",
    "xyzal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/xyzal-5mg-20-tabs.png",
    "allegra": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/allegra-120mg.png",
    "cetrizet": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cetrizet-10mg.png",
    "phenergan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/phenergan-25mg.png",
    "avil": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/avil-25mg.png",
    # Respiratory
    "ventolin inhaler": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ventolin-inhaler.png",
    "ventolin syrup": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ventolin-syrup.png",
    "seretide diskus": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/seretide-diskus.png",
    "symbicort": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/symbicort-turbuhaler.png",
    "nasonex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/nasonex-spray-120.png",
    "flixonase": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flixonase-spray.png",
    # Cold
    "congestal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/congestal-20-tabs.png",
    "comtrex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/comtrex-20-tabs.png",
    "flu stop": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/flustop.png",
    # CNS
    "neurontin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neurontin-300mg-30-caps.png",
    "lyrica": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lyrica-150mg-30-caps.png",
    "tegretol": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/tegretol-200mg-50-tabs.png",
    "depakine": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/depakine-200mg.png",
    "cipralex": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cipralex-10mg-14-tabs.png",
    "cipralex 20": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cipralex-20mg.png",
    "zoloft": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/zoloft-50mg-14-tabs.png",
    "prozac": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/prozac-20mg-14-caps.png",
    "rivotril": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/rivotril-2mg.png",
    # Skin
    "betnovate": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/betnovate-cream-20g.png",
    "dermovate": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/dermovate-cream-25g.png",
    "differin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/differin-gel-30g.png",
    "differin cream": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/differin-cream-30g.png",
    "canesten": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/canesten-cream-20g.png",
    "canesten vaginal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/canesten-vaginal.png",
    "lamisil": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/lamisil-cream.png",
    "acnecide": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/acnecide-gel.png",
    "daivobet": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/daivobet-ointment.png",
    "retin-a": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/retin-a-cream.png",
    "fucidin": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/fucidin-cream-15g.png",
    "fucidin ointment": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/fucidin-ointment.png",
    "fucicort": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/fucicort-cream.png",
    "locoid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/locoid-cream.png",
    "elocom": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/elocom-cream.png",
    "maxitrol eye drops": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/maxitrol-eye-drops.png",
    # Vitamins
    "neurobion": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neurobion-30-tabs.png",
    "neurobion forte": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/neurobion-forte.png",
    "ferrograd": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ferrograd-30-tabs.png",
    "ferograd c": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/ferograd-c.png",
    "vigantol": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/vigantol.png",
    "calcipot": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/calcipot.png",
    "caltrate": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/caltrate.png",
    "tardyferon": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/tardyferon.png",
    "folic acid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/folic-acid-5mg.png",
    # Hormones
    "duphaston": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/duphaston-10mg-20-tabs.png",
    "utrogestan": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/utrogestan.png",
    "clomid": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/clomid-50mg.png",
    # Other
    "cordarone": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/cordarone-200mg.png",
    "tramal": "https://cdn.chefaa.com/filters:format(webp)/public/uploads/products/tramal-50mg.png",
}


def run():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # ── 1. Add new products (skip if name_en already exists) ──
    added = 0
    for p in NEW:
        exists = c.execute(
            "SELECT id FROM catalog WHERE LOWER(TRIM(name_en)) = LOWER(TRIM(?))",
            (p["name_en"],)
        ).fetchone()
        if exists:
            print(f"  ⚠ {p['name_en']} already exists (id={exists[0]})")
        else:
            vals = [p.get(k, "") or "" for k in COLS]
            c.execute(
                f"INSERT INTO catalog({','.join(COLS)}) VALUES({','.join('?' * len(COLS))})",
                vals
            )
            added += 1
            print(f"  ✓ Added {p['name_en']}")

    # ── 2. Update image_url for existing medicines (only if currently empty) ──
    rows = c.execute("SELECT id, name_en, image_url FROM catalog").fetchall()
    img_updated = 0
    for row in rows:
        name = (row[1] or "").strip()
        current_img = (row[2] or "").strip()
        if current_img:
            continue  # already has image
        key = name.lower()
        url = IMAGE_MAP.get(key)
        if not url:
            # Try partial match
            for map_key, map_url in IMAGE_MAP.items():
                if map_key in key or key in map_key:
                    url = map_url
                    break
        if url:
            c.execute("UPDATE catalog SET image_url = ? WHERE id = ?", (url, row[0]))
            img_updated += 1
            print(f"  🖼 Image for {name} (id={row[0]})")

    # ── 3. Remove exact duplicates (same name_en + same strength + same form) ──
    dupes = c.execute("""
        SELECT name_en, strength, form, MIN(id) as keep_id, COUNT(*) as cnt
        FROM catalog
        GROUP BY LOWER(TRIM(name_en)), LOWER(TRIM(strength)), LOWER(TRIM(form))
        HAVING COUNT(*) > 1
    """).fetchall()
    deduped = 0
    for d in dupes:
        c.execute(
            "DELETE FROM catalog WHERE LOWER(TRIM(name_en))=LOWER(TRIM(?)) AND LOWER(TRIM(strength))=LOWER(TRIM(?)) AND LOWER(TRIM(form))=LOWER(TRIM(?)) AND id != ?",
            (d[0], d[1], d[2], d[3])
        )
        removed = c.rowcount
        deduped += removed
        if removed:
            print(f"  🗑 Deduped {d[0]} ({d[1]}, {d[2]}): kept id={d[3]}, removed {removed}")

    # ── 4. Clear product cache so images take effect ──
    c.execute("DELETE FROM products")
    print(f"\n  🗑 Cleared product cache")

    conn.commit()

    # Summary
    total = c.execute("SELECT COUNT(*) FROM catalog").fetchone()[0]
    with_img = c.execute("SELECT COUNT(*) FROM catalog WHERE image_url IS NOT NULL AND image_url != ''").fetchone()[0]
    conn.close()
    print(f"\n  📊 Summary: added {added}, images updated {img_updated}, deduplicated {deduped}")
    print(f"  📊 Total catalog: {total} medicines, {with_img} with images")


if __name__ == "__main__":
    run()
