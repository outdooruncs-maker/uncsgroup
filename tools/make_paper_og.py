"""Render each paper's default link-preview image (1200x630) from its current wordmark.

The link preview (Messages, Slack, Facebook, X...) shows this image for a paper's home and
section pages. Re-run it whenever a paper's logo changes:

    python3 tools/make_paper_og.py <workspace folder> [paper ...]

It writes <repo>/assets/brand/og-default.png for each paper. Needs Playwright + Chrome.
"""
import base64, pathlib, sys
from playwright.sync_api import sync_playwright

_FONT_DIR = pathlib.Path(__file__).resolve().parent / "fonts"


def _font(name):  # inline the font: a page set from a string can't load file:// fonts
    return "data:font/ttf;base64," + base64.b64encode((_FONT_DIR / name).read_bytes()).decode()

# repo, logo file, accent, background, ink, tagline, beats, domain
PAPERS = {
    "outdoor": ("outdoor-unc", "assets/brand/logo-wire.svg", "#d24a0b", "#faf8f5", "#181b19",
                "Everything that changed since you last went out",
                "Closures · Fire updates · Conditions · Gear", "outdoorunc.com"),
    "sports": ("sportsunc", "assets/brand/logo-wire.svg", "#b3261e", "#faf8f5", "#181b19",
               "Stats, scores and the big games we can't wait for",
               "Scores · Schedules · Stats · Big games", "sportsunc.com"),
    "finance": ("financeunc", "assets/brand/logo-wire.svg", "#1d4e89", "#faf8f5", "#181b19",
                "Everything that changed in your money since you last checked",
                "Rates · Deadlines · Taxes · Markets", "financeunc.com"),
    "news": ("newsunc", "assets/brand/logo-wire.svg", "#7a1f3d", "#faf8f5", "#181b19",
             "What changed in the news since you last looked",
             "U.S. · World · Weather · Sources on every line", "newsunc.com"),
    "game": ("gameunc", "assets/brand/logo-wire.svg", "#5b3fd1", "#faf8f5", "#181b19",
             "Your daily loot drop",
             "Games · Esports · Cards · Tabletop · Deals", "gameunc.com"),
    "fun": ("fununc", "assets/brand/logo-wire.svg", "#0f766e", "#faf8f5", "#181b19",
            "Plans for the fun stuff",
            "Where to eat · This weekend · Where to go next", "fununc.com"),
    "drip": ("dripunc", "assets/brand/logo-drip-navy.svg", "#96a8ff", "#14213d", "#fff8eb",
             "Peep the drip.",
             "Release dates · Watches · Style · Tech · EDC · Rides", "dripunc.com"),
    "fashion": ("fashionaunt", "_source/assets/brand/logo-wordmark.svg", "#c8215f", "#fbf7f4", "#181b19",
                "The news, the dates, the deals",
                "Fashion news · Sale dates · Deals worth it", "fashionaunt.com"),
    "casa": ("casaaunt", "assets/brand/logo-wordmark.svg", "#6f8468", "#f6f3ee", "#181b19",
             "Good-looking homes, inside and out",
             "Rooms · Ideas · Paint and color · Outdoor", "casaaunt.com"),
}
# where each paper's build looks for the image (default: assets/brand/og-default.png)
OUT = {"fashion": "_source/assets/brand/og-card.png"}

CSS = f"""
@font-face{{font-family:"BC";font-weight:700;src:url("{_font('BarlowCondensed-Bold.ttf')}")}}
@font-face{{font-family:"BC";font-weight:600;src:url("{_font('BarlowCondensed-SemiBold.ttf')}")}}
@font-face{{font-family:"B";font-weight:600;src:url("{_font('Barlow-SemiBold.ttf')}")}}
*{{margin:0;box-sizing:border-box}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{display:flex;flex-direction:column;justify-content:center;padding:0 90px;position:relative}}
.bar{{position:absolute;top:0;left:0;right:0;height:14px}}
.logo{{display:block;height:150px;width:auto;max-width:1020px;object-fit:contain;object-position:left}}
.tag{{font:700 46px/1.1 "BC";text-transform:uppercase;letter-spacing:.5px;margin-top:40px}}
.beats{{font:600 26px/1.3 "B";margin-top:18px;opacity:.75}}
.foot{{position:absolute;left:90px;right:90px;bottom:44px;display:flex;justify-content:space-between;
      font:600 24px "BC";letter-spacing:2px;text-transform:uppercase;opacity:.8}}
"""


def render(ws, key):
    repo, logo, accent, bg, ink, tag, beats, domain = PAPERS[key]
    root = pathlib.Path(ws) / repo
    svg = base64.b64encode((root / logo).read_bytes()).decode()
    html = f"""<!doctype html><html><head><style>{CSS}</style></head>
<body style="background:{bg};color:{ink}"><div class="bar" style="background:{accent}"></div>
<img class="logo" src="data:image/svg+xml;base64,{svg}">
<div class="tag">{tag}</div><div class="beats">{beats}</div>
<div class="foot"><span>{domain}</span><span>An Uncs Group paper</span></div></body></html>"""
    out = root / OUT.get(key, "assets/brand/og-default.png")
    with sync_playwright() as pw:
        try:
            b = pw.chromium.launch()
        except Exception:
            b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.set_content(html, wait_until="load")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out))
        b.close()
    print("wrote", out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for k in sys.argv[2:] or PAPERS:
        render(sys.argv[1], k)
