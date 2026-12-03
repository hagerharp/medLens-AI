import os, json, logging, re, smtplib, ssl
from email.message import EmailMessage
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(__file__).parent / ".env", override=True)  # يقرأ backend/.env مهما كان مجلد التشغيل
import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
import utils, ai_explanation, database, search_service, providers, medical, drug_api, imaging, auth
from utils import canon, first_sentences

app = FastAPI(title="MedLens AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").split(",") if o.strip()],
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_methods=["*"], allow_headers=["*"]
)
database.init_db()
database.seed_catalog()
if not utils.env("GROQ_API_KEY"):
    logging.warning("GROQ_API_KEY غير مضبوط: البحث يعمل لكن الشرح الذكي والأسئلة معطّلان حتى تضبطه كمتغير بيئة")

PID = r"^(dm:[0-9a-fA-F-]{36}|cat:\d{1,9}|web:[0-9a-f]{12}|x:[0-9a-f]{12})$"


class SearchIn(BaseModel):
    name: str = Field("", max_length=150)
    active_ingredient: str = Field("", max_length=200)
    strength: str = Field("", max_length=60)
    dosage_form: str = Field("", max_length=60)
    search_type: str = Field("auto", pattern=r"^(auto|brand|ingredient)$")


class ExplainIn(BaseModel):
    id: str = Field(pattern=PID)
    lang: str = Field("ar", pattern=r"^(ar|en)$")


class AskIn(BaseModel):
    id: str = Field(pattern=PID)
    question: str = Field(min_length=3, max_length=300)
    lang: str = Field("ar", pattern=r"^(ar|en)$")


class RegisterIn(BaseModel):
    name: str = Field("", max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    password: str = Field(min_length=1, max_length=128)


class ContactIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    message: str = Field(min_length=5, max_length=2000)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)


@app.get("/healthz")
def healthz(): return {"status": "ok", "service": "MedLens AI"}


@app.get("/api/status")
def status():
    """تشخيص الإعداد دون كشف أي مفتاح"""
    return {
        "env_file_found": (Path(__file__).parent / ".env").exists(),
        "groq_key_set": bool(utils.env("GROQ_API_KEY")),
        "groq_model": utils.env("GROQ_MODEL", "openai/gpt-oss-120b"),
        "providers": {k: m.configured() for k, m in providers.REG.items()},
        "label_sources": utils.env("LABEL_SOURCES", "dailymed,openfda"),
        "catalog_rows": database.catalog_count(),
        "reference_sources": utils.env("REFERENCE_SOURCES", "dailymed"),
        "contact_email_set": bool(utils.env("CONTACT_EMAIL")),
    }


async def _search(qd):
    try:
        return await search_service.search(qd)
    except providers.Unavailable as e:
        raise HTTPException(502, detail={"code": "providers_unavailable", "providers": e.status})


def _err(e: HTTPException):
    return JSONResponse(
        {"detail": e.detail["code"], "providers": e.detail["providers"]},
        status_code=e.status_code
    ) if isinstance(e.detail, dict) else None


@app.post("/api/medicine/search")
async def api_search(q: SearchIn, user=Depends(auth.current_user)):
    qd = {k: v.strip() for k, v in q.model_dump().items()}
    if not (qd["name"] or qd["active_ingredient"]):
        raise HTTPException(400, "no_input")
    if qd["active_ingredient"] and not qd["name"]:
        qd["search_type"] = "ingredient"
    try:
        res = await _search(qd)
    except HTTPException as e:
        r = _err(e)
        if r: return r
        raise
    try:   # فشل تسجيل السجل لا يعطّل البحث
        database.history_add(user["id"], qd["name"] or qd["active_ingredient"],
                             "ingredient" if qd["search_type"] == "ingredient" else "brand",
                             len(res.get("matches", [])) + len(res.get("reference", [])))
    except Exception:
        logging.exception("history")
    return res


def shape(p):
    p = dict(p)
    p["image_url"] = f"/api/medicine/{p['id']}/image" if p.get("image_file") else ""
    return search_service.public(p) | {"image_url": p["image_url"]}


async def _product(id_, label=None):
    p = database.product_get(id_)
    if p: return p
    if id_.startswith("cat:"):
        r = database.catalog_row(int(id_[4:]))
        if not r: return None
        from providers import catalog
        p_list = await catalog.search([r["name_en"] or r["name_ar"]], [])
        p = next((x for x in p_list if x["id"] == id_), None)
    elif id_.startswith("dm:") and label and label.get("dm"):
        d = label["dm"]
        p = {
            "id": id_, "source": "dailymed", "source_label": "DailyMed (NLM)",
            "trust": "official", "market": "us", "status": "reference",
            "name": d["name"], "ingredients": d["ingredients"],
            "strengths": d["strengths"], "forms": d["forms"],
            "manufacturer": d["manufacturer"], "source_url": d["url"], "setid": id_[3:],
            "image_url": drug_api.image_url(id_[3:], d["images"]),
            "description": first_sentences(d["sections"].get("indications", "")),
            "description_level": "product" if d["sections"].get("indications") else "",
            "description_ar": "", "name_ar": "",
        }
    if p:
        async with httpx.AsyncClient() as c:
            await search_service.attach_image(c, p)
        database.product_put(p)
    return p


LABELS = {}


async def _resolve(id_):
    """المنتج + النشرة المدمجة من المصادر."""
    if id_ in LABELS: return LABELS[id_]
    dm = id_.startswith("dm:")
    product = None if dm else await _product(id_)
    if not dm and not product: raise HTTPException(404, "expired")
    ings = [] if dm else [canon(i) for i in product["ingredients"]]
    try:
        label, failed = await medical.get_label(ings, id_[3:] if dm else None)
    except Exception:
        logging.exception("label")
        raise HTTPException(502, "dailymed")
    if dm:
        if not (label and label["dm"]): raise HTTPException(502, "dailymed")
        product = await _product(id_, label)
    if not failed:
        if len(LABELS) > 100: LABELS.pop(next(iter(LABELS)))
        LABELS[id_] = (product, label, failed)
    return product, label, failed


@app.get("/api/medicine/{pid}/image")
async def api_image(pid: str):
    if not re.match(PID, pid): raise HTTPException(404, "not_found")
    p = database.product_get(pid)
    f = p and p.get("image_file")
    if not f or not re.match(r"^[0-9a-f]{40}\.(jpg|png|webp)$", f) or not (imaging.CACHE_DIR / f).exists():
        raise HTTPException(404, "no_image")
    return FileResponse(
        imaging.CACHE_DIR / f,
        media_type={"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}[f.rsplit(".", 1)[1]],
        headers={"Cache-Control": "public, max-age=86400", "X-Content-Type-Options": "nosniff"},
    )


@app.get("/api/medicine/{pid}/similar")
async def api_similar(pid: str, user=Depends(auth.current_user)):
    """أدوية مشابهة (نفس المواد الفعالة) من الكتالوج المصري، باستثناء المنتج نفسه."""
    if not re.match(PID, pid): raise HTTPException(404, "not_found")
    product = database.product_get(pid)
    if not product:
        # حاول جلبه من الكتالوج مباشرة
        if pid.startswith("cat:"):
            r = database.catalog_row(int(pid[4:]))
            if not r: raise HTTPException(404, "not_found")
            from providers import catalog
            p_list = await catalog.search([r["name_en"] or r["name_ar"]], [])
            product = next((x for x in p_list if x["id"] == pid), None)
        if not product: raise HTTPException(404, "not_found")

    ings = [canon(i) for i in product.get("ingredients", [])]
    if not ings: return {"similar": []}

    from providers import catalog as cat_provider
    # البحث بالمادة الفعالة الأولى (المادة الرئيسية) لإيجاد منتجات مشابهة
    # (البحث بكل المواد معاً يُضيّق النتائج لمنتجات بنفس التركيبة تماماً)
    primary_ing = ings[:1]  # المادة الرئيسية فقط
    candidates = await cat_provider.search([], primary_ing)

    similar = []
    for c in candidates:
        if c["id"] == pid: continue
        similar.append(search_service.public(c) | {"image_url": f"/api/medicine/{c['id']}/image" if c.get("image_file") else ""})

    return {"similar": similar[:8]}


@app.post("/api/medicine/explain")
async def api_explain(b: ExplainIn, user=Depends(auth.current_user)):
    product, label, failed = await _resolve(b.id)
    try: database.history_view_add(user["id"], b.id, product.get("name_ar") if b.lang == "ar" and product.get("name_ar") else product["name"])
    except Exception: logging.exception("history_view")
    expl = ai_error = None
    if label and label["sections"]:
        try:
            expl = await ai_explanation.explain(
                {"name": product["name"], "ingredients": product["ingredients"], "sections": label["sections"]},
                b.lang
            )
        except RuntimeError as e:
            ai_error = str(e)
        except (httpx.HTTPError, json.JSONDecodeError, KeyError, TypeError):
            ai_error = "groq_fail"
    exact = bool(label) and any(s["level"] == "product" for s in label["sources"])
    return {
        "product": shape(product),
        "label": label and {
            "sources": label["sources"],
            "ingredient_level": not exact or len(label["sources"]) > 1,
            "product_level": exact,
        },
        "explanation": expl,
        "ai_error": ai_error,
        "source_errors": failed,
    }


@app.post("/api/medicine/ask")
async def api_ask(b: AskIn, user=Depends(auth.current_user)):
    product, label, _ = await _resolve(b.id)
    if not label or not label["sections"]:
        raise HTTPException(404, "no_sources")
    try:
        return await ai_explanation.ask(
            {"name": product["name"], "ingredients": product["ingredients"], "sections": label["sections"]},
            b.question.strip(), b.lang
        )
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except (httpx.HTTPError, json.JSONDecodeError, KeyError, TypeError):
        raise HTTPException(502, "groq_fail")


def _client_key(request: Request, email: str) -> str:
    return f"{request.client.host if request.client else '?'}|{email}"


@app.post("/api/auth/register")
def api_register(b: RegisterIn):
    email = b.email.strip().lower()
    uid = database.user_create(email, b.name.strip(), auth.hash_password(b.password))
    if uid is None: raise HTTPException(409, "email_taken")
    return {"token": auth.new_session(uid), "user": database.user_by_id(uid)}


@app.post("/api/auth/login")
def api_login(b: LoginIn, request: Request):
    email = b.email.strip().lower(); key = _client_key(request, email)
    auth.check_throttle(key)
    u = database.user_by_email(email)
    # نفس الرسالة لبريد غير موجود أو كلمة مرور خاطئة (لا نكشف أي البريدات مسجّل)
    if not u or not auth.verify_password(b.password, u["pw_hash"]):
        auth.record_fail(key); raise HTTPException(401, "bad_credentials")
    auth.clear_fails(key)
    return {"token": auth.new_session(u["id"]), "user": {"id": u["id"], "email": u["email"], "name": u["name"]}}


@app.post("/api/auth/logout")
def api_logout(authorization: str | None = Header(None)):
    auth.logout(authorization); return {"ok": True}


@app.get("/api/auth/me")
def api_me(user=Depends(auth.current_user)): return {"user": user}


@app.get("/api/history")
def api_history(user=Depends(auth.current_user)):
    return {"searches": database.history_list(user["id"], "search"), "views": database.history_list(user["id"], "view")}


@app.delete("/api/history/{hid}")
def api_history_delete(hid: int, user=Depends(auth.current_user)):
    if not database.history_delete(user["id"], hid): raise HTTPException(404, "not_found")
    return {"ok": True}


@app.delete("/api/history")
def api_history_clear(user=Depends(auth.current_user)):
    database.history_clear(user["id"]); return {"ok": True}


def _send_email(to_addr: str, subject: str, body: str):
    """إرسال بريد إلكتروني عبر SMTP المضبوط في .env (اختياري)."""
    smtp_host = utils.env("SMTP_HOST", "")
    smtp_port = int(utils.env("SMTP_PORT", "587"))
    smtp_user = utils.env("SMTP_USER", "")
    smtp_pass = utils.env("SMTP_PASS", "")
    from_addr = utils.env("SMTP_FROM", smtp_user)
    if not (smtp_host and smtp_user and smtp_pass):
        logging.info("SMTP not configured — contact saved to DB only")
        return False
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = from_addr
        msg["To"] = to_addr
        msg.set_content(body)
        ctx = ssl.create_default_context()
        with smtplib.SMTP(smtp_host, smtp_port) as s:
            s.starttls(context=ctx)
            s.login(smtp_user, smtp_pass)
            s.send_message(msg)
        return True
    except Exception as e:
        logging.warning("Email send failed: %s", e)
        return False


@app.post("/api/contact")
def api_contact(c: ContactIn):
    database.save_contact(c.name.strip(), c.email.strip(), c.message.strip())
    to = utils.env("CONTACT_EMAIL", "")
    if to and "@" in to:
        body = f"MedLens AI — رسالة جديدة\n\nالاسم: {c.name}\nالبريد: {c.email}\n\n{c.message}"
        _send_email(to, f"MedLens AI — رسالة من {c.name}", body)
    return {"ok": True}


# --- تقديم الواجهة المبنية (frontend/dist) من نفس الخدمة: رابط واحد وHTTPS واحد بلا CORS ---
DIST = Path(os.getenv("FRONTEND_DIST", "") or Path(__file__).parent.parent / "frontend" / "dist")
if (DIST / "index.html").exists():
    from fastapi.staticfiles import StaticFiles
    if (DIST / "assets").exists(): app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"): raise HTTPException(404, "not_found")
        f = (DIST / path).resolve()
        if path and f.is_file() and DIST.resolve() in f.parents: return FileResponse(f)
        return FileResponse(DIST / "index.html")
else:
    @app.get("/")
    def health(): return {"status": "ok", "service": "MedLens AI"}
