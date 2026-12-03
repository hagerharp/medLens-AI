"""فحص صور المنتجات: لا تُعرض صورة إلا بعد أن يجلبها الخادم فعلًا ويتحقق أنها صورة صالحة وغير عامة (شعار/أيقونة).
الواجهة لا تحمّل الصور من مواقع خارجية أبدًا، بل من /api/medicine/<id>/image (نفس أصل الخادم)، فتختفي مشاكل
CORS وحظر الـ hotlink والمحتوى المختلط (http داخل https) وعناوين الصور المنتهية.
"""
import hashlib, io, ipaddress, logging, os, re, socket
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image

CACHE_DIR = Path(os.getenv("IMAGE_CACHE_DIR") or Path(__file__).parent / "image_cache")
MAX_BYTES = 5 * 1024 * 1024
MIN_SIDE = 120                 # أصغر من ذلك غالبًا أيقونة أو شعار
MAX_RATIO = 4.0                # لافتات عريضة جدًا ليست صور منتج
ALLOWED = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}
EXT = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
GENERIC_URL = re.compile(r"(logo|favicon|sprite|placeholder|no[-_]?image|default|avatar|icon|banner|header|og[-_]?default|blank|spacer|\.svg(\?|$))", re.I)


def looks_generic_url(url: str) -> bool:
    return bool(GENERIC_URL.search(url or ""))


def safe_url(url: str) -> bool:
    """https فقط، ولا يُسمح بعناوين داخلية/محلية (حماية SSRF)"""
    try:
        u = urlparse(url)
        if u.scheme != "https" or not u.hostname: return False
        for info in socket.getaddrinfo(u.hostname, u.port or 443, proto=socket.IPPROTO_TCP):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast: return False
        return True
    except Exception:
        return False


def vet_bytes(data: bytes):
    """يعيد dict بخصائص الصورة، أو يرفع ValueError بسبب الرفض"""
    if not data: raise ValueError("empty")
    if len(data) > MAX_BYTES: raise ValueError("too_large")
    try:
        img = Image.open(io.BytesIO(data)); fmt = img.format; img.verify()
        img = Image.open(io.BytesIO(data)); img.load()      # فك الترميز فعليًا: يكشف الملفات التالفة
    except Exception: raise ValueError("not_an_image")
    if fmt not in ALLOWED: raise ValueError("format")
    w, h = img.size
    if min(w, h) < MIN_SIDE: raise ValueError("too_small")
    if max(w, h) / min(w, h) > MAX_RATIO: raise ValueError("bad_ratio")
    g = img.convert("L").resize((16, 16))                 # بصمة بصرية لكشف الصور العامة المتكررة بين منتجات مختلفة
    px = list(g.get_flattened_data() if hasattr(g, 'get_flattened_data') else g.getdata()); avg = sum(px) / len(px)
    if max(px) - min(px) < 12: raise ValueError("blank")  # صورة فارغة/لون واحد
    phash = "".join("1" if p > avg else "0" for p in px)
    return {"content_type": ALLOWED[fmt], "width": w, "height": h, "sha1": hashlib.sha1(data).hexdigest(), "phash": phash}


def path_for(info) -> Path:
    return CACHE_DIR / f"{info['sha1']}.{EXT[info['content_type']]}"


async def fetch_and_vet(client, url: str):
    """يجلب الصورة (بدون تتبّع تحويلات غير مفحوصة) ويتحقق منها ويحفظها. يعيد info أو None مع تسجيل السبب"""
    cur = url
    try:
        for _ in range(3):
            if not safe_url(cur) or looks_generic_url(cur): logging.info("image rejected (url): %s", cur); return None
            r = await client.get(cur, timeout=8, follow_redirects=False,
                                headers={"Accept": "image/*", "User-Agent": "MedLensAI/1.0 (+image-check)"})
            if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("location"):
                nxt = r.headers["location"]
                cur = nxt if nxt.startswith("http") else f"{urlparse(cur).scheme}://{urlparse(cur).netloc}{nxt}"; continue
            if r.status_code != 200: logging.info("image rejected (http %s): %s", r.status_code, cur); return None
            if not r.headers.get("content-type", "").lower().startswith("image/"): logging.info("image rejected (content-type): %s", cur); return None
            info = vet_bytes(r.content)
            CACHE_DIR.mkdir(exist_ok=True); p = path_for(info)
            if not p.exists(): p.write_bytes(r.content)
            info["source_url"] = url
            return info
    except ValueError as e: logging.info("image rejected (%s): %s", e, url)
    except Exception as e: logging.info("image fetch failed (%r): %s", e, url)
    return None


def hamming(a: str, b: str) -> int: return sum(x != y for x, y in zip(a, b))
