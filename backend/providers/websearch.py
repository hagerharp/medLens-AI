"""بحث ويب عبر Google Programmable Search API (رسمي). اضبط الـ CSE على مواقع الأدوية المصرية الموثوقة التي تختارها.
الصورة تُؤخذ فقط من نتيجة البحث نفسها (صفحة المنتج) ولا تُعرض إلا بعد أن يجلبها الخادم ويتحقق منها (imaging.py)."""
import os, re, hashlib, httpx
import egypt_drugs
from utils import sim, norm, parse_strengths, detect_form, clean_snippet
LABEL = "Web search (Google)"
def configured(): return bool(os.getenv("GOOGLE_CSE_KEY") and os.getenv("GOOGLE_CSE_CX"))
def keep(n, title, text): return sim(n, title) >= 0.6 or norm(n) in norm(title)   # العنوان يحدد هوية الصفحة؛ ذكر الاسم في المقتطف وحده لا يكفي
def cand(title, text, link, img, label, snippet=""):
    found = [i for i in egypt_drugs.vocabulary() if i.split()[0] in norm(text)]   # مواد مذكورة في نص نتيجة البحث نفسها (غير مؤكدة)
    f = detect_form(text)
    return {"id": "web:" + hashlib.sha1(link.encode()).hexdigest()[:12], "source": "web", "trust": "web", "market": "web", "source_label": label,
            "name": re.split(r"\s[-|–—]\s", title)[0].strip(), "ingredients": found, "ingredients_from": "snippet",
            "strengths": parse_strengths(text), "forms": [f] if f else [], "manufacturer": "",
            "image_url": img if img.startswith("https://") else "", "source_url": link,
            "description": clean_snippet(snippet), "description_level": "product" if snippet.strip() else ""}
async def search(names, ings):
    out, seen = [], set()
    async with httpx.AsyncClient(timeout=15) as c:
        for n in names[:2]:
            r = await c.get("https://www.googleapis.com/customsearch/v1",
                            params={"key": os.environ["GOOGLE_CSE_KEY"], "cx": os.environ["GOOGLE_CSE_CX"], "q": n, "num": 8})
            r.raise_for_status()
            for it in r.json().get("items", []):
                title, link = it.get("title", ""), it.get("link", "")
                text = f'{title} {it.get("snippet", "")}'
                if link in seen or not keep(n, title, text): continue
                seen.add(link); pm = it.get("pagemap", {})
                out.append(cand(title, text, link, (pm.get("cse_image") or [{}])[0].get("src", ""), it.get("displayLink", LABEL), it.get("snippet", "")))
    return out
