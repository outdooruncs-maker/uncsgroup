"""Render the link-preview image public/assets/og.png (1200x630) from public/index.html.

It reuses the page's own paper cards (logo + promise), so a new paper added to the
page shows up here too. Run: python3 tools/make_og.py  (needs Playwright + Chromium)
"""
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
F = (ROOT / "tools" / "fonts").as_uri()
CSS = f"""
@font-face{{font-family:"Barlow Condensed";font-weight:600;src:url("{F}/BarlowCondensed-SemiBold.ttf")}}
@font-face{{font-family:"Barlow Condensed";font-weight:700;src:url("{F}/BarlowCondensed-Bold.ttf")}}
@font-face{{font-family:"Barlow Condensed";font-weight:800;src:url("{F}/BarlowCondensed-ExtraBold.ttf")}}
@font-face{{font-family:"Source Serif 4";src:url("{F}/SourceSerif4-Variable.ttf")}}
html,body{{width:1200px;height:630px;overflow:hidden}}
.wrap{{max-width:none;padding:0 48px}}
.top{{padding:40px 0 26px}}
.glogo{{width:380px}}
.lede,footer,.beats,.go,.foot{{display:none!important}}
.papers{{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:16px;padding:28px 0 0}}
.paper{{padding:24px 22px 22px;gap:10px;min-height:0}}
.paper .logo{{width:100%;max-width:300px}}
.promise{{font-size:23px!important;margin:0}}
"""

with sync_playwright() as pw:
    try:
        b = pw.chromium.launch()
    except Exception:  # no bundled Chromium: use the system Chrome
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1200, "height": 630}, color_scheme="light")
    pg.route("**fonts.googleapis.com**", lambda r: r.abort())
    pg.goto((ROOT / "public" / "index.html").as_uri())
    pg.add_style_tag(content=CSS)
    if pg.locator(".paper").count() > 6:  # three rows: logos only
        pg.add_style_tag(content=".top{padding:34px 0 22px}.glogo{width:350px}.papers{padding:24px 0 0;gap:14px}"
                                 ".paper{padding:26px 22px 24px}.promise{display:none!important}.paper .logo{max-width:280px}")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(800)
    pg.screenshot(path=str(ROOT / "public" / "assets" / "og.png"))
    b.close()
print("wrote public/assets/og.png")
