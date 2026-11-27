"""Rigenera le grafiche dei profili social da social/modello.html.
Richiede playwright e Chrome: pip install playwright && playwright install chromium"""
import asyncio, pathlib
from playwright.async_api import async_playwright
QUI = pathlib.Path(__file__).resolve().parent
USCITE = {"profilo": "foto-profilo-1080.png", "facebook": "copertina-facebook-1640x624.png",
          "linkedin": "copertina-linkedin-1584x396.png", "x": "copertina-x-1500x500.png"}
async def main():
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        except Exception:
            b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1700, "height": 1200})
        await pg.goto((QUI / "modello.html").as_uri())
        await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500)
        for sel, nome in USCITE.items():
            await pg.locator("#" + sel).screenshot(path=str(QUI / nome))
        await b.close()
asyncio.run(main())
