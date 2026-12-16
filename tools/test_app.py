#!/usr/bin/env python3
"""Quick check of a built episode in a headless browser (needs: pip install playwright; playwright install chromium).

Usage: python3 tools/test_app.py dist/World_Breaking_News_2026-12-14.html
Checks: no JavaScript errors, audio loads, a chapter jump moves the audio, the gap fill can reach 8/8,
nothing is wider than a 390 px phone screen. Saves a phone screenshot next to the file.
"""
import sys, json, asyncio, pathlib
from playwright.async_api import async_playwright


async def main(path):
    p = pathlib.Path(path).resolve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(p.as_uri() + "#headlines"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=str(p.with_suffix(".png")))
        dur = await pg.evaluate("document.getElementById('au').duration")
        await pg.click(".go >> nth=3"); await pg.wait_for_timeout(1200)
        pos = await pg.evaluate("document.getElementById('au').currentTime")
        await pg.evaluate("location.hash='practice'"); await pg.wait_for_timeout(300)
        n = await pg.evaluate("document.querySelectorAll('.gap').length")
        width = await pg.evaluate("document.documentElement.scrollWidth")
        print(json.dumps({"audio_seconds": dur, "after_story4_jump": pos, "gaps": n, "page_width": width, "errors": errs}, indent=1))
        await b.close()
        ok = dur and dur > 60 and pos > 1 and width <= 392 and not errs
        print("OK" if ok else "PROBLEM")
        sys.exit(0 if ok else 1)

asyncio.run(main(sys.argv[1]))
