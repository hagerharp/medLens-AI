"""تسجيل الدخول: كلمات المرور بـ scrypt (من مكتبة بايثون القياسية) وجلسات برموز عشوائية تُخزَّن تجزئتها في SQLite.
الرمز يُرسل في ترويسة Authorization: Bearer <token> (لا كوكيز، فلا CSRF). لا مكتبات إضافية."""
import hashlib, hmac, secrets, time
from fastapi import Header, HTTPException
import database

SESSION_DAYS = 30
_N, _R, _P = 2 ** 14, 8, 1


def hash_password(pw: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=_N, r=_R, p=_P, dklen=32)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${h.hex()}"


def verify_password(pw: str, stored: str) -> bool:
    try:
        _, n, r, p, salt, h = stored.split("$")
        calc = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
        return hmac.compare_digest(calc, bytes.fromhex(h))
    except (ValueError, TypeError):
        return False


def _th(token: str) -> str: return hashlib.sha256(token.encode()).hexdigest()


def new_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    database.session_put(_th(token), user_id, int(time.time()) + SESSION_DAYS * 86400)
    return token


def _bearer(authorization: str | None) -> str | None:
    if authorization and authorization.lower().startswith("bearer "): return authorization[7:].strip() or None
    return None


def optional_user(authorization: str | None = Header(None)):
    """المستخدم الحالي أو None (للمسارات التي تعمل للزائر أيضًا مثل البحث)"""
    t = _bearer(authorization)
    return database.session_user(_th(t)) if t else None


def current_user(authorization: str | None = Header(None)):
    u = optional_user(authorization)
    if not u: raise HTTPException(401, "unauthorized")
    return u


def logout(authorization: str | None):
    t = _bearer(authorization)
    if t: database.session_delete(_th(t))


# تقييد محاولات الدخول الفاشلة (في الذاكرة): 5 محاولات فاشلة لكل بريد+IP خلال 10 دقائق
_FAILS: dict = {}
_WINDOW, _MAX_FAILS = 600, 5


def check_throttle(key: str):
    now = time.time(); hits = [t for t in _FAILS.get(key, []) if now - t < _WINDOW]; _FAILS[key] = hits
    if len(hits) >= _MAX_FAILS: raise HTTPException(429, "too_many_attempts")
    if len(_FAILS) > 5000: _FAILS.clear()   # حماية الذاكرة


def record_fail(key: str): _FAILS.setdefault(key, []).append(time.time())
def clear_fails(key: str): _FAILS.pop(key, None)
