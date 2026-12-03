"""بحث ويب بديل عبر Brave Search API (رسمي). WEB_SITES=موقع1.com,موقع2.com لتقييد البحث بمواقع محددة."""
import os, re, httpx
from urllib.parse import urlparse
from . import websearch as w
LABEL = "Web search (Brave)"
def configured(): return bool(os.getenv("BRAVE_API_KEY"))
async def search(names, ings):
    sites = [s.strip() for s in os.getenv("WEB_SITES", "").split(",") if s.strip()]
    suffix = " (" + " OR ".join("site:" + s for s in sites) + ")" if sites else " medicine دواء"
    out, seen = [], set()
    async with httpx.AsyncClient(timeout=15) as c:
        for n in names[:2]:
            r = await c.get("https://api.search.brave.com/res/v1/web/search", params={"q": n + suffix, "count": 8},
                            headers={"X-Subscription-Token": os.environ["BRAVE_API_KEY"], "Accept": "application/json"})
            r.raise_for_status()
            for it in r.json().get("web", {}).get("results", []):
                title, link = re.sub(r"<[^>]+>", "", it.get("title", "")), it.get("url", "")
                text = f'{title} {re.sub(r"<[^>]+>", "", it.get("description", ""))}'
                if link in seen or not w.keep(n, title, text): continue
                seen.add(link)
                out.append(w.cand(title, text, link, "", urlparse(link).netloc or LABEL, re.sub(r"<[^>]+>", "", it.get("description", ""))))
    return out
