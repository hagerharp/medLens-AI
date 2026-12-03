import { createContext, useContext, useEffect, useState } from "react";
const D = {
  ar: {
    nav_login: "تسجيل الدخول", nav_logout: "خروج", nav_history: "سجل البحث",
    a_login_t: "تسجيل الدخول", a_login_s: "سجّل دخولك لاستخدام الموقع وحفظ سجل بحثك.", a_reg_t: "إنشاء حساب", a_reg_s: "حساب مجاني يحفظ لك سجل عمليات البحث.",
    a_name: "الاسم (اختياري)", a_pass: "كلمة المرور", a_pass_hint: "٨ أحرف على الأقل.", a_show: "إظهار كلمة المرور", a_hide: "إخفاء كلمة المرور", a_wait: "لحظة...", a_login_btn: "تسجيل الدخول", a_reg_btn: "إنشاء حساب",
    a_have: "عندك حساب؟", a_nohave: "ما عندكش حساب؟",
    h_t: "سجل البحث", h_s: "آخر عمليات البحث والأدوية التي فتحتها. اضغط على أي منها للرجوع إليه.", h_empty: "لا توجد عمليات بحث محفوظة بعد.", h_again: "إعادة البحث",
    h_tab_s: "عمليات البحث", h_tab_v: "أدوية فتحتها", h_empty_v: "لم تفتح أي دواء بعد.", h_open: "فتح الدواء",
    h_results: "{n} نتيجة", h_del: "حذف", h_clear: "مسح السجل كله", h_confirm: "هل تريد مسح سجل البحث بالكامل؟",
    greet: "أهلًا، {name}", h_today: "اليوم", h_yesterday: "أمس", h_earlier: "أقدم", h_kind_s: "بحث", h_kind_v: "عرض دواء", h_count: "{n} عنصر",
    err_unauthorized: "انتهت جلستك. سجّل الدخول من جديد.", err_bad_credentials: "البريد الإلكتروني أو كلمة المرور غير صحيحة.", err_email_taken: "هذا البريد مسجّل بالفعل. جرّب تسجيل الدخول.",
    err_too_many_attempts: "محاولات كثيرة. حاول بعد عدة دقائق.",
    tg_us: "نشرة أمريكية", tg_hint: "تلميح غير موثّق", tg_reference: "مرجع أمريكي", tg_ingredient: "معلومات المادة الفعالة فقط",
    desc_none: "وصف المنتج غير متوفر في المصدر.", desc_ing: "وصف المادة الفعالة وليس المنتج", view_details: "عرض التفاصيل الكاملة",
    
    
    
    
    u_noprod: "لا يوجد منتج مصري مطابق في المصادر المفعّلة.", u_ref_h: "نشرات أمريكية (مرجع فقط)",
    u_ref_p: "هذه ليست المنتج المصري نفسه؛ قد يختلف التركيز والتركيبة والشركة.",
    r_ref: "نشرة أمريكية (مرجع)", r_usnote: "هذه بيانات منتج أمريكي من DailyMed وليست بيانات المنتج المصري، وقد تختلف التركيبة والعبوة.",
    r_mixnote: "بعض الأقسام من نشرة المنتج نفسه وبعضها من نشرة المادة الفعالة (مبيّن بجانب كل مصدر).",
    r_preg: "الحمل والرضاعة", lv_product: "نشرة المنتج نفسه", lv_ing: "معلومات المادة الفعالة فقط",
    nav_home: "الرئيسية", nav_search: "بحث عن دواء", nav_about: "عن المشروع", nav_contact: "اتصل بنا", nav_start: "ابدأ الآن",
    th_dark: "الوضع الداكن", th_light: "الوضع الفاتح", lang_btn: "English",
    home_t: "افهم دواءك بوضوح", home_s: "ابحث عن دوائك باسمه أو بمادته الفعالة، وسنعرض بياناته من مصادر موثقة مع شرح مبسط.", home_cta: "ابدأ البحث", top_l: "معلومة طبية موثوقة .. لقرار أكثر أمانًا", top_r: "للاستفسارات تواصل معنا", tag: "افهم دواءك .. بكل ثقة", nav_faq: "الأسئلة الشائعة",
    home_t2: "معرفتك الآمنة عن الأدوية", home_s2: "ابحث عن أي دواء بالاسم أو بالمادة الفعالة، واحصل على معلومات دقيقة وموثّقة.",
    tab_name: "البحث بالاسم", tab_ingredient: "البحث بالمادة الفعالة", u_adv: "خيارات متقدمة (المادة الفعالة، التركيز، الشكل)", u_namehint: "اكتب اسم الدواء بالعربية أو الإنجليزية، حتى لو الإملاء تقريبي", u_inghint: "ابحث بالمادة الفعالة بالعربية أو الإنجليزية (مثال: أدابالين أو Adapalene)",
    ft1t: "معلومات موثّقة", ft1d: "من مصادر معتمدة", ft2t: "نتائج سريعة", ft2d: "ودقيقة", ft3t: "شرح مبسّط", ft3d: "للدواء ومخاطره", ft4t: "خصوصيتك تهمنا", ft4d: "بحث بسيط دون رفع ملفات",
    why_t: "لماذا MedLens AI؟", why_p: "لأن صحتك تهمنا .. نقدّم لك أداة تساعدك على معرفة تفاصيل الدواء واستخداماته ومخاطره وآثاره الجانبية بطريقة سهلة وآمنة.", why_more: "اكتشف المزيد",
    faq_t: "الأسئلة الشائعة", q1: "ما مدى دقة النتائج؟", a1: "نعرض معلومات من مصادر طبية فقط. إذا لم نتأكد من التطابق نعرض احتمالات لتختار منها ولا نعتبرها مؤكدة.",
    q2: "هل تغطّون الأدوية المصرية؟", a2: "بقدر ما تتوفر في المصادر المتصلة (كتالوج الأدوية وبحث الويب). إذا لم نجد الدواء نخبرك بذلك ولا نخمّن.",
    q3: "هل أحتاج لرفع صورة العلبة؟", a3: "لا. ابحث باسم الدواء أو مادته الفعالة مباشرة؛ الموقع لا يستقبل صورًا ولا يحفظ ملفات منك.", q4: "كيف أكتب اسم الدواء بشكل صحيح؟", a4: "اكتب الاسم كما هو مطبوع على العلبة بالعربية أو الإنجليزية؛ الإملاء التقريبي مقبول، ويمكنك البحث بالمادة الفعالة أيضًا.",
    q5: "هل يغني الموقع عن الطبيب؟", a5: "لا. المعلومات للتوعية فقط. استشر الطبيب أو الصيدلي دائمًا.",
    ask_t: "اسأل MedLens AI", ask_hint: "اسأل عن هذا الدواء. الإجابة من المصادر المسترجعة فقط، ولا نجيب عن الجرعات الشخصية.", ask_ph: "مثال: هل يسبب النعاس؟", ask_go: "إرسال", ask_going: "جارٍ البحث في المصادر...",
    ask_none: "لا توجد إجابة عن سؤالك في المصادر المتاحة. اسأل الصيدلي أو الطبيب.", err_no_sources: "لا توجد نشرة طبية متاحة للإجابة عن الأسئلة.",
    home_h: "كيف تعمل الخدمة", hs1t: "تحديد الدواء", hs1d: "البحث باسم الدواء أو مادته الفعالة في الكتالوج والمصادر الموثقة.",
    hs2t: "مطابقة المصادر", hs2d: "البحث في كتالوج الأدوية المصرية والمصادر الرسمية، وعرض أقرب التطابقات لتختار منها.",
    hs3t: "شرح مبسط", hs3d: "تبسيط نشرة المصدر فقط، دون إضافة معلومات من خارجها.",
    home_note: "قد لا تتوفر كل الأدوية المصرية في المصادر المتاحة. عند عدم التأكد نعرض تطابقات محتملة ولا نعتبرها مؤكدة.",
    a_t: "عن MedLens AI", a_p1: "MedLens AI يساعدك على فهم معلومات الدواء بلغة بسيطة. يبحث في مصادر الأدوية عن الاسم الذي تكتبه، ثم يبسّط نص النشرة المسترجع فقط.",
    a_p2: "الذكاء الاصطناعي لا يضيف معلومات من خارج المصدر ولا يقدّم تشخيصًا أو جرعات شخصية.", a_flow: "مراحل العمل",
    s1: "كتابة اسم الدواء أو مادته الفعالة", s2: "مطابقة الاسم مع الكتالوج ومصادر النشرات", s3: "مراجعة النتائج واختيار الأنسب",
    s4: "البحث في المصادر ومطابقة النتائج", s5: "اختيار الدواء الصحيح وعرض شرح مبسط مع المصادر",
    c_t: "اتصل بنا", c_s: "لأي استفسار أو اقتراح", c_name: "الاسم الكامل", c_email: "البريد الإلكتروني", c_msg: "رسالتك",
    c_send: "إرسال", c_sending: "جارٍ الإرسال...", c_ok: "تم إرسال رسالتك. شكرًا لك.",
    u_t: "ابحث عن دوائك", u_s: "اكتب اسم الدواء أو مادته الفعالة.", 
    
    
    
    
    u_manual: "أو ابحث بالاسم", f_name: "اسم الدواء (عربي أو إنجليزي)", f_ing: "المادة الفعالة", f_str: "التركيز (مثل 500 mg)", f_form: "الشكل الدوائي (مثل tablet)",
    u_go: "بحث", u_going: "جارٍ البحث...", u_choose: "اختر الدواء الصحيح", u_brand: "تعرّفنا على {a} ({e}) كاسم تجاري معروف، والمادة الفعالة المعروفة لهذا الاسم: {i} (تلميح غير موثّق للمنتج المصري).",
    p_error: "تعذّر الاتصال بأحد مصادر البحث.", p_not_configured: "أحد مصادر البحث غير مُفعّل.", p_nc_all: "بعض مصادر البحث غير مُفعّلة. النتائج من المصادر المتاحة.",
    m_ing: "المادة الفعالة", m_str: "التركيز", m_form: "الشكل الدوائي", m_maker: "الشركة المصنعة", m_src: "المصدر", unavailable: "غير متوفر", no_image: "لا توجد صورة موثقة",
    tg_confirmed: "تطابق مؤكد", tg_uncertain: "تطابق غير مؤكد", pick: "اختيار",
    r_ok: "تم العثور على الدواء", r_ing: "معلومات المادة الفعالة", r_unc: "تطابق غير مؤكد", r_warn: "لم نتمكن من تأكيد التطابق. تحقق من العلبة قبل الاعتماد على المعلومات.",
    r_ingnote: "المعلومات الطبية أدناه عن المادة الفعالة (نشرة أمريكية) وليست من نشرة هذا المنتج تحديدًا؛ قد يختلف التركيز أو التركيبة.",
    r_sum: "ملخص مبسط", r_how: "كيف يعمل الدواء؟", r_admin_food: "طريقة التناول والطعام", r_similar: "أدوية مشابهة (نفس المادة الفعالة)", r_similar_note: "منتجات مصرية موثّقة تحتوي نفس المادة الفعالة — راجع التركيز والشكل قبل أي تغيير.", r_common: "الآثار الجانبية الشائعة", r_serious: "تحذيرات ومخاطر خطيرة (اطلب مساعدة طبية)", r_contra: "موانع الاستخدام",
    r_inter: "التداخلات الدوائية", r_caution: "من يجب أن يتوخى الحذر؟", r_prec: "احتياطات مهمة", r_date: "تاريخ النشرة: {d}",
    conflict_note: "المصادر متعارضة حول هذا المنتج (المواد الفعالة غير متطابقة). راجع العلبة.", r_dropped: "حُذفت {n} عبارة لأنه لا يمكن التحقق منها من نص المصدر.", r_uses: "الاستخدامات", r_warnings: "التحذيرات والاحتياطات", r_side: "الآثار الجانبية", r_info: "معلومات مهمة",
    r_none: "المعلومات غير متوفرة", r_nolabel: "لا تتوفر نشرة طبية موثقة مطابقة لهذا الدواء في المصادر المتاحة، لذلك لا نعرض شرحًا طبيًا.",
    r_unavail: "أقسام غير متوفرة في المصدر: {s}", r_sources: "المصادر", r_prod: "بيانات المنتج", r_label: "النشرة الطبية (DailyMed)", r_loading: "جارٍ جلب البيانات...",
    r_disc: "تنبيه طبي: هذا الشرح للتوعية فقط وليس تشخيصًا أو وصفة أو توصية بجرعة. استشر الطبيب أو الصيدلي دائمًا.",
    n_t: "لم نتمكن من العثور على الدواء", n_b: "لم نتمكن من العثور على الدواء. تأكد من الاسم أو جرّب البحث بالمادة الفعالة.",
    e_t: "الصفحة غير موجودة", e_b: "الصفحة المطلوبة غير موجودة.", home_back: "العودة للرئيسية", retry: "حاول مرة أخرى",
    foot: "© 2025 MedLens AI — للتوعية فقط ولا يغني عن استشارة الطبيب أو الصيدلي.",
    
    
    err_no_input: "أدخل اسم الدواء أو المادة الفعالة.", err_providers_unavailable: "تعذّر الوصول إلى مصادر البحث الآن. حاول لاحقًا.",
    err_expired: "انتهت صلاحية النتيجة. أعد البحث.", err_dailymed: "تعذّر جلب بيانات الدواء من المصدر.", err_network: "تعذّر الاتصال بالخادم. تأكد من تشغيله.",
    err_invalid: "تحقق من البيانات المُدخلة.", err_generic: "حدث خطأ غير متوقع.", err_groq_key: "مفتاح Groq غير مضبوط. ضعه في backend/.env ثم أعد تشغيل الخادم.", err_groq_key_invalid: "مفتاح Groq مرفوض. تأكد من المفتاح في backend/.env (بدون مسافات أو علامات اقتباس).", err_groq_rate: "تجاوزت حد استخدام Groq مؤقتًا. حاول بعد دقيقة.", err_groq_model: "نموذج Groq غير متاح. غيّر GROQ_MODEL في backend/.env.", err_groq_fail: "تعذّر توليد الشرح الآن."
  },
  en: {
    nav_login: "Log in", nav_logout: "Log out", nav_history: "Search history",
    a_login_t: "Log in", a_login_s: "Log in to use the site and keep your search history.", a_reg_t: "Create account", a_reg_s: "A free account that saves your search history.",
    a_name: "Name (optional)", a_pass: "Password", a_pass_hint: "At least 8 characters.", a_show: "Show password", a_hide: "Hide password", a_wait: "One moment...", a_login_btn: "Log in", a_reg_btn: "Create account",
    a_have: "Already have an account?", a_nohave: "No account yet?",
    h_t: "Search history", h_s: "Your recent searches and the medicines you opened. Click any to go back to it.", h_empty: "No saved searches yet.", h_again: "Search again",
    h_tab_s: "Searches", h_tab_v: "Opened medicines", h_empty_v: "You have not opened any medicine yet.", h_open: "Open medicine",
    h_results: "{n} result(s)", h_del: "Delete", h_clear: "Clear all history", h_confirm: "Clear your entire search history?",
    greet: "Hi, {name}", h_today: "Today", h_yesterday: "Yesterday", h_earlier: "Earlier", h_kind_s: "Search", h_kind_v: "Viewed", h_count: "{n} item(s)",
    err_unauthorized: "Your session expired. Please log in again.", err_bad_credentials: "Incorrect email or password.", err_email_taken: "This email is already registered. Try logging in.",
    err_too_many_attempts: "Too many attempts. Try again in a few minutes.",
    tg_us: "US label", tg_hint: "Unverified hint", tg_reference: "US reference", tg_ingredient: "Active-ingredient info only",
    desc_none: "No product description available from the source.", desc_ing: "describes the active ingredient, not this product", view_details: "View full details",
    
    
    
    
    u_noprod: "No matching Egyptian product in the enabled sources.", u_ref_h: "US labels (reference only)",
    u_ref_p: "These are not the Egyptian product itself; strength, formulation and manufacturer may differ.",
    r_ref: "US label (reference)", r_usnote: "This is a US product from DailyMed, not the Egyptian product; formulation and packaging may differ.",
    r_mixnote: "Some sections come from the product's own label and some from the active ingredient's label (shown next to each source).",
    r_preg: "Pregnancy and breastfeeding", lv_product: "Product's own label", lv_ing: "Active-ingredient info only",
    nav_home: "Home", nav_search: "Find a medicine", nav_about: "About", nav_contact: "Contact", nav_start: "Get started",
    th_dark: "Dark mode", th_light: "Light mode", lang_btn: "العربية",
    home_t: "Understand your medicine clearly", home_s: "Search for your medicine by name or active ingredient. We show verified product data with a plain-language explanation.", home_cta: "Start searching", top_l: "Trusted medical information for safer decisions", top_r: "Questions? Contact us", tag: "Understand your medicine with confidence", nav_faq: "FAQ",
    home_t2: "Your safe guide to medicines", home_s2: "Search any medicine by name or active ingredient and get accurate, sourced information.",
    tab_name: "Search by name", tab_ingredient: "Search by ingredient", u_adv: "Advanced (active ingredient, strength, form)", u_namehint: "Type the medicine name in Arabic or English; approximate spelling is fine", u_inghint: "Search by active ingredient in Arabic or English (e.g. Adapalene or أدابالين)",
    ft1t: "Sourced information", ft1d: "from recognized sources", ft2t: "Fast results", ft2d: "and careful matching", ft3t: "Simple explanation", ft3d: "of uses and risks", ft4t: "Your privacy matters", ft4d: "simple search, no file uploads",
    why_t: "Why MedLens AI?", why_p: "Because your health matters. A tool that helps you learn what a medicine is used for, its risks and side effects, in a simple and safe way.", why_more: "Learn more",
    faq_t: "Frequently asked questions", q1: "How accurate are the results?", a1: "We show information from medical sources only. If we cannot verify a match we list possible matches to choose from and never call them confirmed.",
    q2: "Do you cover Egyptian medicines?", a2: "As far as the connected sources include them (medicine catalog and web search). If we cannot find a medicine we say so instead of guessing.",
    q3: "Do I need to upload a photo of the box?", a3: "No. Search by the medicine name or active ingredient directly; the site does not accept photos or store files from you.", q4: "How do I type the medicine name correctly?", a4: "Type the name as printed on the box, in Arabic or English; approximate spelling is fine, and you can also search by active ingredient.",
    q5: "Does this replace a doctor?", a5: "No. The information is educational only. Always consult a doctor or pharmacist.",
    ask_t: "Ask MedLens AI", ask_hint: "Ask about this medicine. Answers come only from the retrieved sources, and we do not answer personal dosing questions.", ask_ph: "e.g. Does it cause drowsiness?", ask_go: "Send", ask_going: "Searching the sources...",
    ask_none: "Your question is not answered in the available sources. Please ask a pharmacist or doctor.", err_no_sources: "No medical label is available to answer questions.",
    home_h: "How it works", hs1t: "Identify the medicine", hs1d: "Search by medicine name or active ingredient across the catalog and sourced references.",
    hs2t: "Match against sources", hs2d: "We search an Egyptian medicine catalog and official sources, then show the closest matches to choose from.",
    hs3t: "Plain-language summary", hs3d: "Only the retrieved label is simplified. Nothing is added from outside it.",
    home_note: "Not every Egyptian medicine is available in the connected sources. When unsure, we show possible matches and never label them as confirmed.",
    a_t: "About MedLens AI", a_p1: "MedLens AI helps you understand medicine information in simple language. It searches medicine sources for the name you type, then simplifies only the retrieved label text.",
    a_p2: "The AI adds nothing from outside the source and gives no diagnosis or personal dosing.", a_flow: "Workflow",
    s1: "Type the medicine name or active ingredient", s2: "Match the name against the catalog and label sources", s3: "Review the results and pick the best match",
    s4: "Search sources and match results", s5: "Pick the right medicine and read a simple explanation with sources",
    c_t: "Contact us", c_s: "For questions or suggestions", c_name: "Full name", c_email: "Email", c_msg: "Your message",
    c_send: "Send", c_sending: "Sending...", c_ok: "Your message was sent. Thank you.",
    u_t: "Find your medicine", u_s: "Type the medicine name or active ingredient.", 
    
    
    
    
    u_manual: "Or search by name", f_name: "Medicine name (Arabic or English)", f_ing: "Active ingredient", f_str: "Strength (e.g. 500 mg)", f_form: "Dosage form (e.g. tablet)",
    u_go: "Search", u_going: "Searching...", u_choose: "Select the correct medicine", u_brand: "Recognized {e} ({a}) as a known brand name; the active ingredient usually associated with it: {i} (unverified hint, not confirmed for the Egyptian product).",
    p_error: "Could not reach source: {n}", p_not_configured: "Source not enabled: {n}", p_nc_all: "Sources not enabled (optional): {n}. See the README to enable them and improve Egyptian medicine coverage.",
    m_ing: "Active ingredient", m_str: "Strength", m_form: "Dosage form", m_maker: "Manufacturer", m_src: "Source", unavailable: "Not available", no_image: "No verified image",
    tg_confirmed: "Confirmed match", tg_uncertain: "Unconfirmed match", pick: "Select",
    r_ok: "Medicine found", r_ing: "Active ingredient information", r_unc: "Unconfirmed match", r_warn: "We could not confirm this match. Check the box before relying on this information.",
    r_ingnote: "The medical information below is about the active ingredient (US label), not this specific product's leaflet; strength or formulation may differ.",
    r_sum: "Simple summary", r_how: "How does it work?", r_admin_food: "How and when to take it", r_similar: "Similar medicines (same active ingredient)", r_similar_note: "Verified Egyptian products with the same active ingredient — check strength and form before switching.", r_common: "Common side effects", r_serious: "Serious warnings and risks (seek medical help)", r_contra: "Contraindications",
    r_inter: "Drug interactions", r_caution: "Who should be cautious?", r_prec: "Important precautions", r_date: "Label date: {d}",
    conflict_note: "Sources conflict about this product (active ingredients differ). Check the box.", r_dropped: "{n} statement(s) were removed because they could not be verified against the source text.", r_uses: "Uses", r_warnings: "Warnings and precautions", r_side: "Side effects", r_info: "Important information",
    r_none: "Information unavailable", r_nolabel: "No verified medical label matching this medicine was found in the available sources, so no medical explanation is shown.",
    r_unavail: "Sections not available in the source: {s}", r_sources: "Sources", r_prod: "Product data", r_label: "Medical label (DailyMed)", r_loading: "Loading details...",
    r_disc: "Medical disclaimer: this explanation is for education only, not a diagnosis, prescription or dosing advice. Always consult a doctor or pharmacist.",
    n_t: "No reliable match found", n_b: "We could not find this medicine in the available sources. Try editing the name or strength, or search by active ingredient.",
    e_t: "Page not found", e_b: "The requested page does not exist.", home_back: "Back to home", retry: "Try again",
    foot: "© 2025 MedLens AI. For education only; not a substitute for a doctor or pharmacist.",
    
    
    err_no_input: "Enter a medicine name or active ingredient.", err_providers_unavailable: "Search sources are unavailable right now. Try again later.",
    err_expired: "This result expired. Please search again.", err_dailymed: "Could not fetch medicine data from the source.", err_network: "Could not reach the server. Make sure it is running.",
    err_invalid: "Please check the entered data.", err_generic: "An unexpected error occurred.", err_groq_key: "Groq key is not set. Put it in backend/.env and restart the server.", err_groq_key_invalid: "Groq rejected the API key. Check backend/.env (no spaces or quotes).", err_groq_rate: "Groq rate limit reached. Try again in a minute.", err_groq_model: "The Groq model is unavailable. Change GROQ_MODEL in backend/.env.", err_groq_fail: "Could not generate the explanation now."
  }
};
const Ctx = createContext();
export const useI18n = () => useContext(Ctx);
export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem("ml_lang") || "ar");
  const [theme, setTheme] = useState(() => localStorage.getItem("ml_theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
  useEffect(() => { const r = document.documentElement; r.lang = lang; r.dir = lang === "ar" ? "rtl" : "ltr"; localStorage.setItem("ml_lang", lang); }, [lang]);
  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem("ml_theme", theme); }, [theme]);
  const t = (k, v = {}) => (D[lang][k] ?? D.en[k] ?? k).replace(/\{(\w+)\}/g, (_, x) => v[x] ?? "");
  const te = (code) => D[lang]["err_" + code] ?? D[lang].err_generic;
  return <Ctx.Provider value={{
    lang, theme, t, te, toggleLang: () => setLang(lang === "ar" ? "en" : "ar"),
    toggleTheme: () => setTheme(theme === "dark" ? "light" : "dark")
  }}>{children}</Ctx.Provider>;
}
