"""بحث ويب مجاني عبر DuckDuckGo (بدون مفتاح API).
يُستخدم كمزود بحث أساسي عند عدم وجود مفاتيح Google/Brave.
الصورة تُؤخذ من نتائج البحث ولا تُعرض إلا بعد فحصها (imaging.py)."""
import hashlib, logging, re
from urllib.parse import urlparse

try:
    from duckduckgo_search import DDGS as _DDGS
    _HAS_DDGS = True
except ImportError:
    _HAS_DDGS = False
    logging.warning("duckduckgo-search not installed — ddgs provider disabled")

import egypt_drugs
from utils import sim, norm, parse_strengths, detect_form, clean_snippet

LABEL = "Web search (DuckDuckGo)"

# مواقع أدوية مصرية موثوقة — نعطيها أولوية أعلى في النتائج
EG_SITES = {"chefaa.com", "yaoota.com", "tdawi.com", "sehatk.com", "altibbi.com",
            "webteb.com", "tabletwise.net", "drugs.com", "medscape.com",
            "supercommerce.io", "dawaya.com", "sallyapp.com", "elezaby.com",
            "pharmaoverses.com", "sigmatech-eg.com"}


def configured():
    return _HAS_DDGS


def _keep(name, title, text):
    """هل نتيجة البحث تخص هذا الدواء فعلاً؟"""
    return sim(name, title) >= 0.55 or norm(name) in norm(title) or norm(name) in norm(text)


def _cand(title, text, link, snippet=""):
    """بناء مرشح من نتيجة بحث"""
    found = [i for i in egypt_drugs.vocabulary() if i.split()[0] in norm(text)]
    f = detect_form(text)
    domain = urlparse(link).netloc.lstrip("www.")
    return {
        "id": "web:" + hashlib.sha1(link.encode()).hexdigest()[:12],
        "source": "web", "trust": "web", "market": "web",
        "source_label": domain or LABEL,
        "name": re.split(r"\s[-|–—]\s", title)[0].strip(),
        "ingredients": found, "ingredients_from": "snippet",
        "strengths": parse_strengths(text),
        "forms": [f] if f else [],
        "manufacturer": "",
        "image_url": "",
        "source_url": link,
        "description": clean_snippet(snippet),
        "description_level": "product" if snippet.strip() else "",
    }


async def search(names, ings):
    """بحث DuckDuckGo — يعمل بدون أي مفتاح API"""
    if not _HAS_DDGS:
        return []

    out, seen = [], set()
    queries = []

    # بناء استعلامات البحث
    for n in names[:3]:
        queries.append(f"{n} medicine دواء مصر")
    if ings:
        for ing in ings[:2]:
            queries.append(f"{ing} medicine Egypt")

    for query in queries:
        try:
            ddgs = _DDGS()
            results = ddgs.text(query, max_results=8, region="xa-ar")
            for it in (results or []):
                title = it.get("title", "")
                link = it.get("href", "") or it.get("link", "")
                body = it.get("body", "") or it.get("snippet", "")
                text = f"{title} {body}"

                if not link or link in seen:
                    continue
                # تحقق من أن النتيجة تخص الدواء المطلوب
                if not any(_keep(n, title, text) for n in (names or ings)):
                    continue

                seen.add(link)
                out.append(_cand(title, text, link, body))
        except Exception as e:
            logging.warning("DDGS search failed for %r: %s", query, e)
            continue

    # ترتيب: مواقع مصرية أولاً
    def _priority(c):
        domain = urlparse(c["source_url"]).netloc.lstrip("www.")
        return 0 if any(s in domain for s in EG_SITES) else 1
    out.sort(key=_priority)
    return out[:12]
