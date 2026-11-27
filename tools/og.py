"""Rigenera assets/img/og.png (immagine di condivisione) da tools/og.html.
Richiede playwright e Chrome: pip install playwright && playwright install chromium"""
import asyncio, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
async def main():
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        except Exception:
            b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        await pg.goto((ROOT / "tools" / "og.html").as_uri())
        await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(400)
        await pg.locator(".og").screenshot(path=str(ROOT / "assets" / "img" / "og.png"))
        await b.close()
asyncio.run(main())
