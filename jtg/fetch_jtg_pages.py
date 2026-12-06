"""Capture current official JTG/Elsevier pages via the session Chrome (CDP); raw HTML + text + ledger."""
import asyncio, datetime, hashlib, json, os, re
from playwright.async_api import async_playwright
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data/raw/journal/jtg")
URLS = {
    "guide_for_authors": "https://www.sciencedirect.com/journal/journal-of-transport-geography/publish/guide-for-authors",
    "aims_scope": "https://www.sciencedirect.com/journal/journal-of-transport-geography/about/aims-and-scope",
    "open_access": "https://www.sciencedirect.com/journal/journal-of-transport-geography/publish/open-access-options",
    "journal_home": "https://www.sciencedirect.com/journal/journal-of-transport-geography",
    "elsevier_ai_policy": "https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals",
}
async def main():
    os.makedirs(OUT, exist_ok=True)
    led = []
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp("http://localhost:29229")
        ctx = b.contexts[0]; pg = await ctx.new_page()
        for k, u in URLS.items():
            r = await pg.goto(u, wait_until="networkidle", timeout=90000)
            await pg.wait_for_timeout(3000)
            html = await pg.content(); txt = await pg.inner_text("body")
            for ext, data in (("html", html), ("txt", txt)):
                f = f"{OUT}/{k}.{ext}"; open(f, "w", encoding="utf-8").write(data)
            led.append({"key": k, "url": u, "final_url": pg.url, "status": r.status if r else None,
                        "accessed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                        "bytes_html": len(html.encode()), "sha256_html": hashlib.sha256(html.encode()).hexdigest(),
                        "chars_text": len(txt), "title": await pg.title()})
            print(k, led[-1]["status"], led[-1]["chars_text"], led[-1]["title"][:80])
        await pg.close()
    json.dump(led, open(f"{OUT}/ledger.json", "w"), indent=1)
asyncio.run(main())
