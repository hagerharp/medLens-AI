"""اختبارات منطق الخلفية دون شبكة. شغّلها:  cd backend && python -m unittest discover -s tests -v
- تعمل بلا httpx/fastapi (يُحقن بديل فارغ فقط إن لم تكن مثبتة). المرشحون هنا بيانات اختبار داخل tests/ فقط ولا تدخل الإنتاج.
- لا تغطي اتصالات DailyMed/Brave/Google الحقيقية ولا HTTP لـ FastAPI: لها سكربت smoke_live.py."""
import asyncio, io, os, sys, types, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try: import httpx  # noqa
except ImportError:
    h = types.ModuleType("httpx")
    class _AC:
        def __init__(self, *a, **k): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
    h.AsyncClient = _AC; h.HTTPError = Exception; sys.modules["httpx"] = h
os.environ["NORMALIZER"] = "off"; os.environ["REFERENCE_SOURCES"] = "dailymed"
import tempfile, database; database.DB = os.path.join(tempfile.mkdtemp(), "t.db")
import imaging; imaging.CACHE_DIR = Path(tempfile.mkdtemp())
import utils, egypt_drugs, drug_api, providers, search_service as ss
from PIL import Image, ImageDraw

def png(w=300, h=300, kind="pattern", fmt="PNG"):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    if kind == "pattern":
        d = ImageDraw.Draw(im)
        for i in range(0, w, 20): d.rectangle([i, 0, i + 9, h], fill=(80, 20 + i % 200, 120))
    b = io.BytesIO(); im.save(b, fmt); return b.getvalue()

class Names(unittest.TestCase):
    def test_transliteration(self):
        for a, b in [("بنادول", "Panadol"), ("كتافلام", "Cataflam"), ("فولتارين", "Voltaren")]: self.assertGreaterEqual(utils.sim(a, b), 0.8, (a, b))
    def test_different_products_not_similar(self):
        self.assertLess(utils.sim("Panadol", "Cataflam"), 0.6)
    def test_multi_strength(self): self.assertEqual(utils.parse_strengths("500 mg + 65 mg tablets"), ["500 mg", "65 mg"])
    def test_hint_has_no_strength_or_form(self):
        self.assertEqual(set(egypt_drugs.lookup("بنادول")), {"name_en", "name_ar", "ingredients", "hint"})

class Images(unittest.TestCase):
    def test_good(self): self.assertEqual(imaging.vet_bytes(png())["content_type"], "image/png")
    def rej(self, data, why):
        with self.assertRaises(ValueError) as c: imaging.vet_bytes(data)
        self.assertEqual(str(c.exception), why)
    def test_tiny(self): self.rej(png(60, 60), "too_small")
    def test_blank(self): self.rej(png(300, 300, "blank"), "blank")
    def test_banner(self): self.rej(png(1200, 200), "bad_ratio")
    def test_not_image(self): self.rej(b"<html>404</html>", "not_an_image")
    def test_gif_rejected(self): self.rej(png(fmt="GIF"), "format")
    def test_generic_urls(self):
        for u in ["https://x.com/img/logo.png", "https://x.com/placeholder.jpg", "https://x.com/a.svg"]: self.assertTrue(imaging.looks_generic_url(u), u)
        self.assertFalse(imaging.looks_generic_url("https://x.com/panadol-500-box.jpg"))
    def test_ssrf(self):
        for u in ["http://example.com/a.jpg", "https://127.0.0.1/a.jpg", "https://10.0.0.5/a.jpg", "https://169.254.169.254/x", "https://[::1]/x"]: self.assertFalse(imaging.safe_url(u), u)

SPL = """<document xmlns="urn:hl7-org:v3"><effectiveTime value="20240102"/><author><assignedEntity><representedOrganization><name>Acme Pharma</name></representedOrganization></assignedEntity></author>
<component><structuredBody><component><section><code code="34067-9"/><text>INDICATIONS AND USAGE: Cataflam is indicated for relief of mild to moderate pain.</text></section></component>
<component><section><code code="77290-5"/><text>Lactation: present in breast milk.</text></section></component>
<component><section><subject><manufacturedProduct><manufacturedMedicine><name>Cataflam</name>
<ingredient classCode="ACTIB"><quantity><numerator value="50" unit="mg"/></quantity><ingredientSubstance><name>DICLOFENAC POTASSIUM</name></ingredientSubstance></ingredient>
<formCode displayName="TABLET"/></manufacturedMedicine></manufacturedProduct></subject>
<component><observationMedia ID="a"><value mediaType="image/jpeg"><reference value="cataflam-structure.jpg"/></value></observationMedia></component>
<component><observationMedia ID="b"><value mediaType="image/jpeg"><reference value="cataflam-carton-label.jpg"/></value></observationMedia></component></section></component></structuredBody></component></document>"""
class Spl(unittest.TestCase):
    def test_parse(self):
        import xml.etree.ElementTree as ET
        d = drug_api.parse_spl(ET.fromstring(SPL), "abc")
        self.assertEqual(d["manufacturer"], "Acme Pharma"); self.assertEqual(d["strengths"], ["50 mg"]); self.assertIn("lactation", d["sections"])
        self.assertIn("carton", drug_api.image_url("abc", d["images"])); self.assertNotIn("structure", drug_api.image_url("abc", d["images"]))
        self.assertEqual(drug_api.image_url("abc", ["molecule-formula.png"]), "")

def item(**k):
    b = {"id": "cat:1", "source": "catalog", "trust": "catalog", "market": "eg", "source_label": "L", "name": "Panadol", "name_ar": "بنادول", "ingredients": ["acetaminophen"],
         "strengths": ["500 mg"], "forms": ["tablet"], "manufacturer": "M", "image_url": "https://img.test/a.png", "source_url": "https://s.test/a", "description": "d", "description_level": "product"}
    return b | k
def run(coro): return asyncio.new_event_loop().run_until_complete(coro)
class Pipeline(unittest.TestCase):
    def setUp(self):
        database.init_db(); self.items = []; self.ref = []; self.fail = set()
        async def run_all(names, ings, ks=None):
            if ks == ["dailymed"]: return [{"name": "dailymed", "label": "DailyMed (NLM)", "status": "ok", "items": self.ref}]
            return [{"name": "catalog", "label": "Local catalog", "status": "ok", "items": self.items}]
        ss.providers.run_all = run_all
        async def fv(client, url):
            if url in self.fail: return None
            ph = "".join("1" if (i // 3) % 2 else "0" for i in range(256)) if "same" in url else format(hash(url) & (2**256 - 1), "0256b")[-256:]
            return {"content_type": "image/png", "sha1": __import__("hashlib").sha1(url.encode()).hexdigest(), "phash": ph, "source_url": url}
        ss.imaging.fetch_and_vet = fv
        async def pi(c, p): return ""
        ss.page_image = pi
        async def idesc(i): return "ingredient-level text"
        ss.ingredient_description = idesc
    def s(self, **q): return run(ss.search({"name": "", "active_ingredient": "", "strength": "", "dosage_form": "", **q}))
    def test_image_proxy_and_persisted(self):
        self.items = [item()]; r = self.s(name="Panadol"); m = r["matches"][0]
        self.assertEqual(m["image_url"], "/api/medicine/cat:1/image"); self.assertEqual(m["image_status"], "ok")
        self.assertNotIn("image_file", m); self.assertEqual(database.product_get("cat:1")["name"], "Panadol")
    def test_failed_image_is_blank_not_guessed(self):
        self.fail.add("https://img.test/a.png"); self.items = [item()]; m = self.s(name="Panadol")["matches"][0]
        self.assertEqual((m["image_url"], m["image_status"]), ("", "unavailable"))
    def test_generic_shared_image_dropped(self):
        self.items = [item(id="cat:1", name="Panadol", image_url="https://i.test/same1.png"), item(id="cat:2", name="Panadol Extra", name_ar="بنادول اكسترا", image_url="https://i.test/same2.png")]
        for m in self.s(name="Panadol")["matches"]: self.assertEqual(m["image_url"], "", m["name"])
    def test_strengths_kept_distinct(self):
        self.items = [item(id="cat:1", strengths=["500 mg"]), item(id="cat:2", strengths=["1000 mg"], image_url="https://img.test/b.png")]
        r = self.s(name="Panadol"); self.assertEqual(sorted(x["strengths"][0] for x in r["matches"]), ["1000 mg", "500 mg"])
        r = self.s(name="Panadol", strength="500 mg"); self.assertEqual(r["matches"][0]["strengths"], ["500 mg"]); self.assertEqual(r["matches"][0]["status"], "confirmed")
    def test_description_fallback_is_labelled_ingredient_level(self):
        self.items = [item(description="", description_level="")]; m = self.s(name="Panadol")["matches"][0]
        self.assertEqual((m["description"], m["description_level"]), ("ingredient-level text", "ingredient"))
    def test_dailymed_never_confirmed_and_separate(self):
        self.ref = [{"id": "dm:" + "a" * 36, "source": "dailymed", "trust": "official", "market": "us", "source_label": "DailyMed (NLM)", "name": "Panadol", "ingredients": ["acetaminophen"],
                     "strengths": ["500 mg"], "forms": ["TABLET"], "manufacturer": "GSK", "image_url": "", "source_url": "https://dm", "description": "x", "description_level": "product"}]
        r = self.s(name="Panadol"); self.assertEqual(r["matches"], []); self.assertEqual(r["reference"][0]["status"], "reference"); self.assertEqual(r["reference"][0]["market"], "us")
        self.assertEqual(ss.decide(r), "reference_only")
    def test_unrelated_not_returned(self):
        self.items = [item(name="Voltaren", name_ar="فولتارين", ingredients=["diclofenac sodium"])]
        self.assertEqual(self.s(name="Panadol")["matches"], [])
    def test_decide(self):
        c = lambda st, sc: {"status": st, "score": sc}
        self.assertEqual(ss.decide({"matches": [c("confirmed", 1)], "reference": []}), "single")
        self.assertEqual(ss.decide({"matches": [c("uncertain", .6)], "reference": []}), "unverified")
        self.assertEqual(ss.decide({"matches": [c("confirmed", 1), c("confirmed", .9)], "reference": []}), "multiple")
        self.assertEqual(ss.decide({"matches": [], "reference": []}), "none")
class CloudEdition(unittest.TestCase):
    """نسخة السحابة: تعبئة الكتالوج تلقائيًا، بحث بالاسم/المادة من الكتالوج، قاعدة البيانات، وغياب مفتاح Groq."""
    def test_seed_and_catalog_search(self):
        from providers import catalog
        old = database.DB; database.DB = os.path.join(tempfile.mkdtemp(), "seed.db")
        try:
            database.init_db(); self.assertEqual(database.catalog_count(), 0)
            n = database.seed_catalog(); self.assertGreater(n, 100); self.assertEqual(database.catalog_count(), n)
            self.assertEqual(database.seed_catalog(), 0)                      # لا يكرر التعبئة
            for q in ("Panadol", "بنادول"):
                r = run(catalog.search([q], [])); self.assertTrue(any("panadol" in (x["name"] or "").lower() for x in r), q)
            r = run(catalog.search([], ["acetaminophen"])); self.assertGreater(len(r), 1)   # البحث بالمادة الفعالة
        finally: database.DB = old
    def test_db_contact_and_product_roundtrip(self):
        old = database.DB; database.DB = os.path.join(tempfile.mkdtemp(), "rt.db")
        try:
            database.init_db(); database.save_contact("Ali", "a@b.co", "hello there")
            database.product_put({"id": "cat:1", "name": "X"}); self.assertEqual(database.product_get("cat:1")["name"], "X"); self.assertIsNone(database.product_get("cat:999"))
        finally: database.DB = old
    def test_missing_groq_key(self):
        import ai_explanation
        old = os.environ.pop("GROQ_API_KEY", None)
        try:
            with self.assertRaises(RuntimeError) as c: run(ai_explanation.explain({"name": "X", "ingredients": [], "sections": {"indications": "pain"}}, "en"))
            self.assertEqual(str(c.exception), "groq_key")
        finally:
            if old is not None: os.environ["GROQ_API_KEY"] = old
    def test_no_ocr_left(self):
        root = Path(__file__).resolve().parents[1]
        self.assertFalse((root / "ocr.py").exists())
        for f in root.glob("*.py"):
            if f.name in ("populate_images.py", "expand_catalog.py"): continue
            self.assertNotIn("easyocr", f.read_text(encoding="utf-8").lower(), f.name)
        self.assertNotIn("easyocr", (root / "requirements.txt").read_text().lower())


class AuthHistory(unittest.TestCase):
    """الحسابات وسجل البحث (طبقة قاعدة البيانات + auth.py بلا شبكة)"""
    @classmethod
    def setUpClass(cls):
        try: import fastapi  # noqa
        except ImportError:   # بديل فارغ إن لم يكن FastAPI مثبتًا
            f = types.ModuleType("fastapi")
            class HTTPException(Exception):
                def __init__(self, status_code, detail=None): self.status_code, self.detail = status_code, detail
            f.HTTPException = HTTPException; f.Header = lambda *a, **k: None; sys.modules["fastapi"] = f
        import auth; cls.auth = auth
    def setUp(self):
        self.old = database.DB; database.DB = os.path.join(tempfile.mkdtemp(), "a.db"); database.init_db()
    def tearDown(self): database.DB = self.old
    def test_password_hash(self):
        h = self.auth.hash_password("correct horse"); self.assertNotIn("correct", h)
        self.assertTrue(self.auth.verify_password("correct horse", h)); self.assertFalse(self.auth.verify_password("wrong", h))
        self.assertFalse(self.auth.verify_password("x", "garbage"))
    def test_duplicate_email_case_insensitive(self):
        self.assertIsNotNone(database.user_create("a@b.co", "A", "h")); self.assertIsNone(database.user_create("A@B.co", "A", "h"))
    def test_session_roundtrip_and_logout(self):
        uid = database.user_create("a@b.co", "A", "h"); tok = self.auth.new_session(uid)
        self.assertEqual(self.auth.optional_user("Bearer " + tok)["id"], uid)
        self.assertIsNone(self.auth.optional_user("Bearer nope")); self.assertIsNone(self.auth.optional_user(None))
        self.auth.logout("Bearer " + tok); self.assertIsNone(self.auth.optional_user("Bearer " + tok))
    def test_expired_session(self):
        import hashlib
        uid = database.user_create("a@b.co", "A", "h"); database.session_put(hashlib.sha256(b"t").hexdigest(), uid, 1)
        self.assertIsNone(self.auth.optional_user("Bearer t"))
    def test_current_user_requires_login(self):
        with self.assertRaises(Exception) as c: self.auth.current_user(None)
        self.assertEqual(c.exception.status_code, 401)
    def test_history_isolated_per_user_and_dedup(self):
        a = database.user_create("a@b.co", "A", "h"); b = database.user_create("b@b.co", "B", "h")
        database.history_add(a, "Panadol", "brand", 3); database.history_add(a, "paracetamol", "ingredient", 5)
        database.history_add(a, "panadol", "brand", 4)   # إعادة نفس البحث: تنتقل لأعلى بلا تكرار
        database.history_add(b, "Voltaren", "brand", 1)
        ha = database.history_list(a); self.assertEqual([h["query"] for h in ha], ["panadol", "paracetamol"]); self.assertEqual(ha[0]["results_count"], 4)
        self.assertEqual(len(database.history_list(b)), 1)
        self.assertFalse(database.history_delete(b, ha[0]["id"]))   # لا يحذف سجل مستخدم آخر
        self.assertTrue(database.history_delete(a, ha[0]["id"])); self.assertEqual(len(database.history_list(a)), 1)
        database.history_clear(a); self.assertEqual(database.history_list(a), []); self.assertEqual(len(database.history_list(b)), 1)
    def test_viewed_products_separate_and_dedup(self):
        a = database.user_create("a@b.co", "A", "h")
        database.history_add(a, "Panadol", "brand", 3)
        database.history_view_add(a, "cat:1", "Panadol 500"); database.history_view_add(a, "cat:2", "Cataflam"); database.history_view_add(a, "cat:1", "Panadol 500")
        v = database.history_list(a, "view"); self.assertEqual([x["product_id"] for x in v], ["cat:1", "cat:2"])
        self.assertEqual(v[0]["kind"], "view"); self.assertEqual(len(database.history_list(a, "search")), 1)   # الأنواع لا تختلط
    def test_history_cap(self):
        a = database.user_create("a@b.co", "A", "h")
        for i in range(database.HISTORY_MAX + 20): database.history_add(a, f"drug{i}", "brand", 1); database.history_view_add(a, f"cat:{i}", f"d{i}")
        h = database.history_list(a, "search", 500); self.assertEqual(len(h), database.HISTORY_MAX); self.assertEqual(h[0]["query"], f"drug{database.HISTORY_MAX + 19}")
        self.assertEqual(len(database.history_list(a, "view", 500)), database.HISTORY_MAX)
    def test_old_history_table_migrates(self):
        import sqlite3
        db = os.path.join(tempfile.mkdtemp(), "old.db"); database.DB = db
        with sqlite3.connect(db) as c: c.execute("CREATE TABLE search_history(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, query TEXT NOT NULL, search_type TEXT NOT NULL DEFAULT 'brand', results_count INTEGER NOT NULL DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"); c.execute("INSERT INTO search_history(user_id,query) VALUES(1,'old')")
        database.init_db(); self.assertEqual(database.history_list(1)[0]["query"], "old")
    def test_login_throttle(self):
        for _ in range(5): self.auth.record_fail("k")
        with self.assertRaises(Exception) as c: self.auth.check_throttle("k")
        self.assertEqual(c.exception.status_code, 429); self.auth.clear_fails("k"); self.auth.check_throttle("k")

if __name__ == "__main__": unittest.main()
