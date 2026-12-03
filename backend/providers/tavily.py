"""بحث ويب عبر Tavily API (مفتاح مجاني اختياري).
Tavily يوفر 1000 بحث/شهر مجاناً بمفتاح API مجاني.
سجّل في https://tavily.com واحصل على مفتاح مجاني ثم ضعه في TAVILY_API_KEY في .env."""
import os, hashlib, logging, re
from urllib.parse import urlparse
import httpx

import egypt_drugs
from utils import sim, norm, parse_strengths, detect_form, clean_snippet

LABEL = "Web search (Tavily)"


def configured():
    return bool(os.getenv("TAVILY_API_KEY", "").strip())


def _keep(name, title, text):
    return sim(name, title) >= 0.55 or norm(name) in norm(title) or norm(name) in norm(text)


def _cand(title, text, link, snippet=""):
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
    """بحث Tavily — يحتاج مفتاح API مجاني"""
    key = os.getenv("TAVILY_API_KEY", "").strip()
    if not key:
        return []

    out, seen = [], set()
    queries = []
    for n in names[:3]:
        queries.append(f"{n} medicine Egypt دواء")
    if ings:
        for ing in ings[:2]:
            queries.append(f"{ing} medicine Egypt")

    async with httpx.AsyncClient(timeout=15) as client:
        for query in queries:
            try:
                r = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": key,
                        "query": query,
                        "search_depth": "basic",
                        "max_results": 8,
                        "include_answer": False,
                    },
                )
                if r.status_code == 401:
                    logging.warning("Tavily API key invalid")
                    return out
                if r.status_code == 429:
                    logging.warning("Tavily rate limit reached")
                    break
                r.raise_for_status()
                data = r.json()
                for it in data.get("results", []):
                    title = it.get("title", "")
                    link = it.get("url", "")
                    content = it.get("content", "")
                    text = f"{title} {content}"

                    if not link or link in seen:
                        continue
                    if not any(_keep(n, title, text) for n in (names or ings)):
                        continue
                    seen.add(link)
                    out.append(_cand(title, text, link, content))
            except Exception as e:
                logging.warning("Tavily search failed for %r: %s", query, e)
                continue

    return out[:12]
