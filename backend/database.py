import sqlite3, os, json
DB = os.getenv("DATABASE_PATH") or os.path.join(os.path.dirname(__file__), "medlens.db")   # على استضافة بقرص دائم: DATABASE_PATH=/data/medlens.db
COLS = ("name_en", "name_ar", "ingredient", "strength", "form", "manufacturer", "image_url", "source_url", "source_label", "description", "description_ar")
def _c(): return sqlite3.connect(DB)
def init_db():
    with _c() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS contacts(id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, email TEXT NOT NULL, message TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("CREATE TABLE IF NOT EXISTS catalog(id INTEGER PRIMARY KEY AUTOINCREMENT, " + ", ".join(f"{k} TEXT DEFAULT ''" for k in COLS) + ")")
        have = {r[1] for r in c.execute("PRAGMA table_info(catalog)")}      # ترحيل قواعد بيانات قديمة بلا أعمدة الوصف
        for k in COLS:
            if k not in have: c.execute(f"ALTER TABLE catalog ADD COLUMN {k} TEXT DEFAULT ''")
        # المنتجات المعروضة تُحفظ هنا حتى تعمل صفحة التفاصيل بعد إعادة تشغيل الخادم أو تحديث الصفحة (كانت في ذاكرة مؤقتة فتنتهي)
        c.execute("CREATE TABLE IF NOT EXISTS products(id TEXT PRIMARY KEY, data TEXT NOT NULL, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        # حسابات المستخدمين وجلساتهم (الرمز نفسه لا يُخزَّن، يُخزَّن تجزئته فقط) وسجل البحث
        c.execute("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
        name TEXT NOT NULL DEFAULT '', pw_hash TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL,
        expires_at INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS search_history(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        query TEXT NOT NULL, search_type TEXT NOT NULL DEFAULT 'brand', results_count INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        hcols = {r[1] for r in c.execute("PRAGMA table_info(search_history)")}   # ترحيل: نوع السجل (بحث/فتح دواء) ومعرّف المنتج
        if "kind" not in hcols: c.execute("ALTER TABLE search_history ADD COLUMN kind TEXT NOT NULL DEFAULT 'search'")
        if "product_id" not in hcols: c.execute("ALTER TABLE search_history ADD COLUMN product_id TEXT NOT NULL DEFAULT ''")
        c.execute("CREATE INDEX IF NOT EXISTS idx_history_user ON search_history(user_id, id DESC)")
def seed_catalog(csv_path=None):
    """يملأ الكتالوج من egypt_catalog.csv عند أول تشغيل (القاعدة غير مرفوعة مع المشروع) إن كان فارغًا"""
    import csv
    p = csv_path or os.path.join(os.path.dirname(__file__), "egypt_catalog.csv")
    if catalog_count() or not os.path.exists(p): return 0
    with open(p, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if (r.get("name_en") or r.get("name_ar"))]
    catalog_add(rows); return len(rows)
def save_contact(name, email, message):
    with _c() as c: c.execute("INSERT INTO contacts(name,email,message) VALUES(?,?,?)", (name, email, message))
def catalog_count():
    with _c() as c: return c.execute("SELECT COUNT(*) FROM catalog").fetchone()[0]
def catalog_rows():
    with _c() as c:
        c.row_factory = sqlite3.Row; return [dict(r) for r in c.execute("SELECT * FROM catalog")]
def catalog_row(rid):
    with _c() as c:
        c.row_factory = sqlite3.Row; r = c.execute("SELECT * FROM catalog WHERE id=?", (rid,)).fetchone(); return dict(r) if r else None
def catalog_add(rows):
    with _c() as c:
        c.executemany(f"INSERT INTO catalog({','.join(COLS)}) VALUES({','.join('?' * len(COLS))})", [[r.get(k, "") or "" for k in COLS] for r in rows])
def product_put(p):
    with _c() as c: c.execute("INSERT INTO products(id,data) VALUES(?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data, updated_at=CURRENT_TIMESTAMP", (p["id"], json.dumps(p, ensure_ascii=False)))
def product_get(pid):
    with _c() as c:
        r = c.execute("SELECT data FROM products WHERE id=?", (pid,)).fetchone(); return json.loads(r[0]) if r else None


# ---------- المستخدمون والجلسات ----------
def user_create(email, name, pw_hash):
    """يُرجع id المستخدم الجديد، أو None إن كان البريد مسجّلًا من قبل"""
    try:
        with _c() as c:
            return c.execute("INSERT INTO users(email,name,pw_hash) VALUES(?,?,?)", (email, name, pw_hash)).lastrowid
    except sqlite3.IntegrityError:
        return None
def user_by_email(email):
    with _c() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone(); return dict(r) if r else None
def user_by_id(uid):
    with _c() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT id,email,name FROM users WHERE id=?", (uid,)).fetchone(); return dict(r) if r else None
def session_put(token_hash, user_id, expires_at):
    with _c() as c:
        c.execute("DELETE FROM sessions WHERE expires_at < strftime('%s','now')")   # تنظيف الجلسات المنتهية
        c.execute("INSERT INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)", (token_hash, user_id, expires_at))
def session_user(token_hash):
    with _c() as c:
        r = c.execute("SELECT user_id FROM sessions WHERE token_hash=? AND expires_at > strftime('%s','now')", (token_hash,)).fetchone()
    return user_by_id(r[0]) if r else None
def session_delete(token_hash):
    with _c() as c: c.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash,))

# ---------- سجل البحث والأدوية المفتوحة ----------
HISTORY_MAX = 100   # أقصى عدد لكل نوع (بحث / دواء مفتوح) لكل مستخدم؛ الأقدم يُحذف
def _prune(c, user_id, kind):
    c.execute("DELETE FROM search_history WHERE user_id=? AND kind=? AND id NOT IN (SELECT id FROM search_history WHERE user_id=? AND kind=? ORDER BY id DESC LIMIT ?)",
              (user_id, kind, user_id, kind, HISTORY_MAX))
def history_add(user_id, query, search_type, results_count):
    """يسجّل عملية بحث. إعادة نفس البحث تنقله لأعلى القائمة بدل تكراره"""
    with _c() as c:
        c.execute("DELETE FROM search_history WHERE user_id=? AND kind='search' AND lower(query)=lower(?) AND search_type=?", (user_id, query, search_type))
        c.execute("INSERT INTO search_history(user_id,query,search_type,results_count,kind) VALUES(?,?,?,?,'search')", (user_id, query, search_type, results_count))
        _prune(c, user_id, "search")
def history_view_add(user_id, product_id, name):
    """يسجّل فتح صفحة دواء. إعادة فتح نفس الدواء تنقله لأعلى القائمة"""
    with _c() as c:
        c.execute("DELETE FROM search_history WHERE user_id=? AND kind='view' AND product_id=?", (user_id, product_id))
        c.execute("INSERT INTO search_history(user_id,query,search_type,results_count,kind,product_id) VALUES(?,?,'brand',0,'view',?)", (user_id, name, product_id))
        _prune(c, user_id, "view")
def history_list(user_id, kind="search", limit=HISTORY_MAX):
    with _c() as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute("SELECT id,query,search_type,results_count,kind,product_id,created_at FROM search_history WHERE user_id=? AND kind=? ORDER BY id DESC LIMIT ?", (user_id, kind, limit))]
def history_delete(user_id, hid):
    with _c() as c: return c.execute("DELETE FROM search_history WHERE id=? AND user_id=?", (hid, user_id)).rowcount > 0
def history_clear(user_id):
    with _c() as c: c.execute("DELETE FROM search_history WHERE user_id=?", (user_id,))
