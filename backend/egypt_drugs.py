"""تلميحات أسماء تجارية (إنجليزي/عربي) -> المادة الفعالة المعروفة عالميًا لهذا الاسم.
هذه ليست قاعدة بيانات أدوية ولا مصدرًا موثّقًا للمنتج المصري: تُستخدم فقط لـ (1) تحويل الاسم بين العربية والإنجليزية في البحث،
و(2) اقتراح مادة فعالة للبحث عن معلومات المادة، وتُعرض النتيجة حينها دائمًا بوسم "تلميح غير موثّق / معلومات المادة الفعالة فقط".
لا تُستخدم أبدًا لتأكيد تطابق منتج أو تركيزه أو شكله الدوائي أو شركته (أُزيلت هذه الحقول عمدًا لأنها كانت تخمينات).
الصيغة: (الاسم الإنجليزي، الاسم العربي، المواد الفعالة بأسمائها في DailyMed)"""
from difflib import SequenceMatcher
from utils import norm

# ملاحظة: هذه التلميحات مستخرجة من مصادر عامة موثّقة (نشرات EDA المنشورة وقوائم الشركات) لأغراض البحث فقط.
# الاسم الإنجليزي، الاسم العربي، المواد الفعالة (بأسمائها في DailyMed/العلمية الدولية)
DRUGS = [
 # مسكنات الألم ومضادات الالتهاب
 ('Panadol Extra', 'بنادول اكسترا', ['acetaminophen', 'caffeine']),
 ('Panadol Advance', 'بنادول ادفانس', ['acetaminophen']),
 ('Panadol Cold & Flu', 'بنادول كولد اند فلو', ['acetaminophen', 'pseudoephedrine hydrochloride', 'chlorphenamine maleate']),
 ('Panadol Night', 'بنادول نايت', ['acetaminophen', 'diphenhydramine hydrochloride']),
 ('Panadol Baby', 'بنادول بيبي', ['acetaminophen']),
 ('Panadol', 'بنادول', ['acetaminophen']),
 ('Fevadol', 'فيفادول', ['acetaminophen']),
 ('Cetal', 'سيتال', ['acetaminophen']),
 ('Adol', 'ادول', ['acetaminophen']),
 ('Paramol', 'باراجيزيك', ['acetaminophen']),
 ('Paramax', 'باراماكس', ['acetaminophen', 'caffeine']),
 ('Cataflam', 'كتافلام', ['diclofenac potassium']),
 ('Voltaren', 'فولتارين', ['diclofenac sodium']),
 ('Voltaren Emulgel', 'فولتارين امولجيل', ['diclofenac diethylamine']),
 ('Brufen', 'بروفين', ['ibuprofen']),
 ('Nurofen', 'نيوروفين', ['ibuprofen']),
 ('Ketofan', 'كيتوفان', ['ketoprofen']),
 ('Celebrex', 'سيليبريكس', ['celecoxib']),
 ('Arcoxia', 'اركوكسيا', ['etoricoxib']),
 ('Feldene', 'فيلدين', ['piroxicam']),
 ('Indocid', 'اندوسيد', ['indomethacin']),
 ('Ponstan', 'بونستان', ['mefenamic acid']),
 ('Tramal', 'ترامال', ['tramadol hydrochloride']),
 ('Ultracet', 'الترا سيت', ['tramadol hydrochloride', 'acetaminophen']),

 # المضادات الحيوية
 ('Augmentin', 'اوجمنتين', ['amoxicillin', 'clavulanate potassium']),
 ('Amoxil', 'اموكسيل', ['amoxicillin']),
 ('Flumox', 'فلوموكس', ['amoxicillin']),
 ('Flagyl', 'فلاجيل', ['metronidazole']),
 ('Zithromax', 'زيثروماكس', ['azithromycin']),
 ('Azithrocin', 'ازيثروسين', ['azithromycin']),
 ('Ciprofar', 'سيبروفار', ['ciprofloxacin']),
 ('Cipro', 'سيبرو', ['ciprofloxacin']),
 ('Ciproflox', 'سيبروفلوكس', ['ciprofloxacin']),
 ('Ceclor', 'سيكلور', ['cefaclor']),
 ('Zinnat', 'زينات', ['cefuroxime axetil']),
 ('Cefotax', 'سيفوتاكس', ['cefotaxime sodium']),
 ('Suprax', 'سوبراكس', ['cefixime']),
 ('Klacid', 'كلاسيد', ['clarithromycin']),
 ('Doxycycline', 'دوكسيسيكلين', ['doxycycline hyclate']),
 ('Vibramycin', 'فيبراميسين', ['doxycycline hyclate']),
 ('Trimoxazole', 'تريموكسازول', ['sulfamethoxazole', 'trimethoprim']),
 ('Septrin', 'سبترين', ['sulfamethoxazole', 'trimethoprim']),

 # السكري
 ('Glucophage', 'جلوكوفاج', ['metformin hydrochloride']),
 ('Metformax', 'ميتفورماكس', ['metformin hydrochloride']),
 ('Amaryl', 'اماريل', ['glimepiride']),
 ('Diamicron', 'ديامكرون', ['gliclazide']),
 ('Glucovance', 'جلوكوفانس', ['metformin hydrochloride', 'glyburide']),
 ('Januvia', 'جانوفيا', ['sitagliptin']),
 ('Galvus', 'جالفوس', ['vildagliptin']),
 ('Jardiance', 'جارديانس', ['empagliflozin']),
 ('Lantus', 'لانتوس', ['insulin glargine']),
 ('Novorapid', 'نوفوراببد', ['insulin aspart']),
 ('Actrapid', 'اكترابيد', ['insulin human']),
 ('Mixtard', 'ميكستارد', ['insulin human']),

 # القلب والأوعية الدموية
 ('Concor', 'كونكور', ['bisoprolol fumarate']),
 ('Tenormin', 'تينورمين', ['atenolol']),
 ('Norvasc', 'نورفاسك', ['amlodipine besylate']),
 ('Exforge', 'اكسفورج', ['amlodipine besylate', 'valsartan']),
 ('Zestril', 'زيستريل', ['lisinopril']),
 ('Coversyl', 'كوفيرسيل', ['perindopril arginine']),
 ('Renitec', 'رينيتك', ['enalapril maleate']),
 ('Micardis', 'ميكارديس', ['telmisartan']),
 ('Diovan', 'ديوفان', ['valsartan']),
 ('Cozaar', 'كوزار', ['losartan potassium']),
 ('Plavix', 'بلافيكس', ['clopidogrel bisulfate']),
 ('Aspocid', 'اسبوسيد', ['aspirin']),
 ('Aspirin', 'اسبرين', ['aspirin']),
 ('Lasix', 'لازيكس', ['furosemide']),
 ('Aldactone', 'الداكتون', ['spironolactone']),
 ('Lipitor', 'ليبيتور', ['atorvastatin calcium']),
 ('Zocor', 'زوكور', ['simvastatin']),
 ('Crestor', 'كريستور', ['rosuvastatin calcium']),
 ('Vastarel', 'فاستاريل', ['trimetazidine dihydrochloride']),
 ('Nitrostat', 'نيتروستات', ['nitroglycerin']),
 ('Cedocard', 'سيدوكارد', ['isosorbide dinitrate']),
 ('Imdur', 'ايمديور', ['isosorbide mononitrate']),
 ('Digoxin', 'ديجوكسين', ['digoxin']),
 ('Cordarone', 'كوردارون', ['amiodarone hydrochloride']),
 ('Warfarin', 'وارفارين', ['warfarin sodium']),
 ('Marevan', 'ماريفان', ['warfarin sodium']),

 # الغدة الدرقية
 ('Eltroxin', 'التروكسين', ['levothyroxine sodium']),
 ('Thyroxine', 'ثيروكسين', ['levothyroxine sodium']),
 ('Neo-Mercazole', 'نيو ميركازول', ['carbimazole']),
 ('Propyl-Thiouracil', 'بروبيل ثيوراسيل', ['propylthiouracil']),

 # الجهاز الهضمي
 ('Nexium', 'نكسيوم', ['esomeprazole magnesium']),
 ('Losec', 'لوسك', ['omeprazole']),
 ('Mopral', 'موبرال', ['omeprazole']),
 ('Controloc', 'كونترولوك', ['pantoprazole sodium']),
 ('Pantozol', 'بانتوزول', ['pantoprazole sodium']),
 ('Zantac', 'زانتاك', ['ranitidine hydrochloride']),
 ('Gaviscon', 'جافيسكون', ['sodium alginate', 'sodium bicarbonate', 'calcium carbonate']),
 ('Maalox', 'مالوكس', ['aluminum hydroxide', 'magnesium hydroxide']),
 ('Buscopan', 'بوسكوبان', ['hyoscine butylbromide']),
 ('Duspatalin', 'دوسباتالين', ['mebeverine hydrochloride']),
 ('Duphalac', 'دوفالاك', ['lactulose']),
 ('Motilium', 'موتيليوم', ['domperidone']),
 ('Maxolon', 'ماكسولون', ['metoclopramide hydrochloride']),
 ('Zofran', 'زوفران', ['ondansetron hydrochloride']),
 ('Flagyl', 'فلاجيل', ['metronidazole']),

 # الجهاز التنفسي
 ('Ventolin', 'فنتولين', ['albuterol']),
 ('Bricanyl', 'بريكانيل', ['terbutaline sulfate']),
 ('Seretide', 'سيريتايد', ['salmeterol xinafoate', 'fluticasone propionate']),
 ('Symbicort', 'سيمبيكورت', ['budesonide', 'formoterol fumarate']),
 ('Flixotide', 'فليكسوتايد', ['fluticasone propionate']),
 ('Atrovent', 'اتروفنت', ['ipratropium bromide']),
 ('Spiriva', 'سبيريفا', ['tiotropium bromide']),
 ('Mucosolvan', 'ميوكوسولفان', ['ambroxol hydrochloride']),
 ('Bisolvon', 'بيسولفون', ['bromhexine hydrochloride']),
 ('Sudafed', 'سودافيد', ['pseudoephedrine hydrochloride']),
 ('Actifed', 'اكتيفيد', ['pseudoephedrine hydrochloride', 'triprolidine hydrochloride']),

 # مضادات الحساسية
 ('Zyrtec', 'زيرتك', ['cetirizine hydrochloride']),
 ('Cetrizet', 'سيتريزيت', ['cetirizine hydrochloride']),
 ('Xyzal', 'زيزال', ['levocetirizine dihydrochloride']),
 ('Claritin', 'كلاريتين', ['loratadine']),
 ('Clarityne', 'كلاريتين', ['loratadine']),
 ('Telfast', 'تلفاست', ['fexofenadine hydrochloride']),
 ('Allegra', 'الليجرا', ['fexofenadine hydrochloride']),
 ('Polaramine', 'بولاراميين', ['dexchlorpheniramine maleate']),
 ('Phenergan', 'فينيرجان', ['promethazine hydrochloride']),
 ('Avil', 'افيل', ['pheniramine maleate']),

 # الجهاز العصبي
 ('Inderal', 'انديرال', ['propranolol hydrochloride']),
 ('Neurontin', 'نيورونتين', ['gabapentin']),
 ('Lyrica', 'ليريكا', ['pregabalin']),
 ('Carbamazepine', 'كاربامازيبين', ['carbamazepine']),
 ('Tegretol', 'تيجريتول', ['carbamazepine']),
 ('Depakine', 'ديباكين', ['valproic acid']),
 ('Rivotril', 'ريفوتريل', ['clonazepam']),
 ('Lexotanil', 'ليكسوتانيل', ['bromazepam']),
 ('Xanax', 'زاناكس', ['alprazolam']),
 ('Valium', 'فاليوم', ['diazepam']),
 ('Zoloft', 'زولوفت', ['sertraline hydrochloride']),
 ('Prozac', 'بروزاك', ['fluoxetine hydrochloride']),
 ('Cipralex', 'سيبراليكس', ['escitalopram oxalate']),
 ('Effexor', 'افيكسور', ['venlafaxine hydrochloride']),
 ('Risperdal', 'ريسبيردال', ['risperidone']),
 ('Zyprexa', 'زيبريكسا', ['olanzapine']),
 ('Haldol', 'هالدول', ['haloperidol']),
 ('Parkidopa', 'باركيدوبا', ['levodopa', 'carbidopa']),

 # العين والأنف
 ('Optest', 'أوبتست', ['epinastine hydrochloride']),
 ('Relestat', 'ريليستات', ['epinastine hydrochloride']),
 ('Systane', 'سيستان', ['polyethylene glycol 400', 'propylene glycol']),
 ('Tears Naturale', 'تيرز ناتورال', ['dextran 70', 'hydroxypropyl methylcellulose']),
 ('Maxitrol', 'ماكسيترول', ['dexamethasone', 'neomycin sulfate', 'polymyxin b sulfate']),
 ('Tobradex', 'توبراديكس', ['tobramycin', 'dexamethasone']),
 ('Tobramycin', 'توبراميسين', ['tobramycin']),
 ('Nasonex', 'نازونكس', ['mometasone furoate']),
 ('Flixonase', 'فليكسوناز', ['fluticasone propionate']),

 # الجلد
 ('Betnovate', 'بيتنوفيت', ['betamethasone valerate']),
 ('Dermovate', 'ديرموفيت', ['clobetasol propionate']),
 ('Locoid', 'لوكويد', ['hydrocortisone butyrate']),
 ('Elocom', 'ايلوكوم', ['mometasone furoate']),
 ('Daivobet', 'دايفوبيت', ['calcipotriol', 'betamethasone dipropionate']),
 ('Adapalene', 'ادابالين', ['adapalene']),
 ('Differin', 'ديفيرين', ['adapalene']),
 ('Tretinoin', 'تريتينوين', ['tretinoin']),
 ('Retin-A', 'ريتين ايه', ['tretinoin']),
 ('Acnecide', 'اكنيسايد', ['benzoyl peroxide']),
 ('Duac', 'دواك', ['benzoyl peroxide', 'clindamycin phosphate']),
 ('Flagyl Gel', 'فلاجيل جيل', ['metronidazole']),
 ('Metrogel', 'ميتروجيل', ['metronidazole']),
 ('Canesten', 'كانيستن', ['clotrimazole']),
 ('Daktarin', 'داكتارين', ['miconazole']),
 ('Lamisil', 'لاميسيل', ['terbinafine hydrochloride']),

 # الهرمونات والمضادات
 ('Duphaston', 'دوفاستون', ['dydrogesterone']),
 ('Utrogestan', 'اوتروجستان', ['progesterone']),
 ('Clomid', 'كلوميد', ['clomiphene citrate']),
 ('Ovamit', 'اوفاميت', ['clomiphene citrate']),
 ('Depo-Provera', 'ديبو-بروفيرا', ['medroxyprogesterone acetate']),

 # فيتامينات وعناصر
 ('Vitamin D', 'فيتامين د', ['cholecalciferol']),
 ('Vigantol', 'فيجانتول', ['cholecalciferol']),
 ('Neurobion', 'نيوروبيون', ['thiamine', 'pyridoxine', 'cyanocobalamin']),
 ('Becozyme', 'بيكوزيم', ['thiamine', 'riboflavin', 'pyridoxine', 'cyanocobalamin']),
 ('Ferrograd', 'فيروجراد', ['ferrous sulfate']),
 ('Tardyferon', 'تارديفيرون', ['ferrous sulfate']),
 ('Ferrum Hausmann', 'فيروم هاوسمان', ['ferric hydroxide polymaltose']),
 ('Folic Acid', 'حمض الفوليك', ['folic acid']),
 ('Calcipot', 'كالسيبوت', ['calcium carbonate', 'cholecalciferol']),
 ('Caltrate', 'كالتريت', ['calcium carbonate', 'cholecalciferol']),
]

def lookup(text: str):
    t = norm(text)
    if not t: return None
    best, score = None, 0.0
    for d in DRUGS:
        for n in (norm(d[0]), norm(d[1])):
            s = 1.0 + len(n) / 100 if f" {n} " in f" {t} " else SequenceMatcher(None, n, t).ratio()
            if s > score: best, score = d, s
    if not best or score < 0.8: return None
    return {"name_en": best[0], "name_ar": best[1], "ingredients": best[2], "hint": True}


def by_ingredient(ingredient: str) -> list:
    """البحث بالمادة الفعالة: يعيد كل الأدوية التي تحتوي هذه المادة (تطابق جزئي)."""
    t = norm(ingredient)
    if not t: return []
    results = []
    for d in DRUGS:
        for ing in d[2]:
            if t in norm(ing) or norm(ing) in t:
                results.append({"name_en": d[0], "name_ar": d[1], "ingredients": d[2], "hint": True})
                break
    return results


def vocabulary() -> list:
    """كل المواد الفعالة المعروفة (لاستخراج المواد من نص نتائج البحث)."""
    return sorted({i for d in DRUGS for i in d[2]})
