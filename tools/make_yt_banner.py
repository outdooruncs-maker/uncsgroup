"""YouTube channel banner (2560x1440): wordmark and tagline inside the 1546x423 center area every device shows.
    python3 tools/make_yt_banner.py sports "The sports stories people argue about, explained."   -> out/youtube/banner-<paper>.png"""
import io
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import make_posts as m  # noqa: E402
paper, tag = sys.argv[1], sys.argv[2]
W, H = 2560, 1440
icon = Image.open(ROOT / f"out/youtube/{paper}.png").convert("RGB")
bg = icon.getpixel((400, 8))
im = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(im)
if paper == "uncs":
    import resvg_py
    svg = (ROOT / "public/assets/brand/uncsgroup-wordmark-dark.svg").read_text()
    logo = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, height=170)))).convert("RGBA")
    im.paste(logo, ((W - logo.width) // 2, 590), logo)
else:
    logo = m.render_logo(paper, 170)
    pw, ph = logo.width + 120, 250
    x, y = (W - pw) // 2, 540
    d.rounded_rectangle([x, y, x + pw, y + ph], radius=48, fill=m.hex_rgb(m.PAPERS[paper]["card"]))
    im.paste(logo, (x + 60, y + (ph - logo.height) // 2), logo)
f = m.barlow(72, "SemiBold")
while f.getlength(tag) > 1460:
    f = m.barlow(f.size - 2, "SemiBold")
d.text((W / 2, 860), tag, font=f, fill="white", anchor="mm")
im.save(ROOT / f"out/youtube/banner-{paper}.png")
