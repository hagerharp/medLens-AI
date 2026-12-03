"""مزودو البحث: كل وحدة تعرّف LABEL و configured() و async search(names, ings) -> قائمة مرشحين.
- المزودون الأساسيون (منتج مصري): SEARCH_PROVIDERS=catalog,ddgs,web,brave,tavily في .env
- المرجع الأمريكي (DailyMed): خارج مطابقة المنتج المصري؛ يُعرض منفصلًا وموسومًا "نشرة أمريكية" (REFERENCE_SOURCES=dailymed أو off).
لإضافة مزود جديد: أنشئ وحدة وسجّلها في REG."""
import asyncio, logging, os
from . import brave, catalog, dailymed, websearch, ddgs, tavily

REG = {
    "catalog": catalog,
    "ddgs": ddgs,
    "web": websearch,
    "brave": brave,
    "tavily": tavily,
    "dailymed": dailymed,
}

class Unavailable(Exception):
    def __init__(self, status): self.status = status


def keys(var, default):
    return [k.strip() for k in os.getenv(var, default).split(",") if k.strip() in REG]


async def run_all(names, ings, ks=None):
    """تشغيل كل المزودين بالتوازي. إذا لم يكن المزود مُعدًّا، يُسجَّل كذلك بدلاً من الفشل.
    ترتيب المزودين الافتراضي: catalog أولاً (محلي)، ثم ddgs (مجاني بلا مفتاح)، ثم tavily/web/brave (يحتاج مفاتيح).
    """
    async def one(k):
        m = REG[k]
        base = {"name": k, "label": m.LABEL, "items": []}
        if not m.configured():
            return base | {"status": "not_configured"}
        try:
            items = await asyncio.wait_for(m.search(names, ings), timeout=30)
            return base | {"status": "ok", "items": items}
        except asyncio.TimeoutError:
            logging.warning("provider %s timed out", k)
            return base | {"status": "timeout"}
        except Exception as e:
            logging.warning("provider %s failed: %s", k, e)
            return base | {"status": "error"}

    if ks is not None:
        run_keys = ks
    else:
        # catalog,ddgs,tavily,web,brave — بترتيب الأولوية، بدون dailymed (يُستخدم منفصلاً كمرجع)
        default = "catalog,ddgs,tavily,web,brave"
        run_keys = [k for k in keys("SEARCH_PROVIDERS", default) if k != "dailymed"]

    return await asyncio.gather(*[one(k) for k in run_keys])
