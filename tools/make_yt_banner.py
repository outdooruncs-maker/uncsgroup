"""YouTube channel banner (2560x1440): wordmark and tagline inside the 1546x423 center area every device shows.
    python3 tools/make_yt_banner.py sports "The sports stories people argue about, explained." ["smaller second line"]   -> out/youtube/banner-<paper>.png
Needs the paper's 800x800 profile picture at out/youtube/<paper>.png (its icon-512.png enlarged) for the background color."""
import io
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import make_posts as m  # noqa: E402
# Height of the small letters (o, n, c) in each wordmark rendered 170 px tall. Measure it again if a logo changes.
LETTERS = {"outdoor": 98, "fun": 85, "sports": 80, "finance": 99, "news": 170, "game": 106, "drip": 78, "fashion": 110, "casa": 130}
X_HEIGHT = 96  # small-letter height on every banner
paper, tag = sys.argv[1], sys.argv[2]
W, H = 2560, 1440
icon = Image.open(ROOT / f"out/youtube/{paper}.png").convert("RGB")
bg = icon.getpixel((400, 8))
im = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(im)
if paper == "uncs":
    import resvg_py
    svg = (ROOT / "public/assets/brand/uncsgroup-wordmark-dark.svg").read_text()
    logo = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, height=125 if len(sys.argv) > 3 else 170)))).convert("RGBA")
    im.paste(logo, ((W - logo.width) // 2, 545 if len(sys.argv) > 3 else 590), logo)
else:
    # Every paper's letters are the same size: the logo's height comes from its small-letter height, not the other way round.
    logo = m.render_logo(paper, round(X_HEIGHT * 170 / LETTERS[paper]))
    pw, ph = logo.width + 120, 250
    x, y = (W - pw) // 2, 540
    d.rounded_rectangle([x, y, x + pw, y + ph], radius=48, fill=m.hex_rgb(m.PAPERS[paper]["card"]))
    im.paste(logo, (x + 60, y + (ph - logo.height) // 2), logo)
sub = sys.argv[3] if len(sys.argv) > 3 else ""
for text, size, y, color in ((tag, 96 if sub else 66, 778 if sub else 860, "white"), (sub, 46, 874, "#c9c4b8")):
    f = m.barlow(size, "SemiBold")
    while f.getlength(text) > 1460:
        f = m.barlow(f.size - 2, "SemiBold")
    d.text((W / 2, y), text, font=f, fill=color, anchor="mm")
im.save(ROOT / f"out/youtube/banner-{paper}.png")
