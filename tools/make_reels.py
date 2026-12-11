"""Render a 10-second Reel (1080x1350, 4:5, 30 fps, no audio) for each post in make_posts.POSTS.

Preview built Dec. 10, 2026 at the owner's request ("create preview reel what it would look like for each site").
Timeline: photo with a slow zoom the whole time; paper logo and credit from the start; kicker and headline rise in at
0.6 s; the three stats appear one by one from 3.5 s; an end card (logo, "Full story: link in bio", handle) from 7.5 s.
Instagram adds music in the app, so the file has no audio.

    python3 tools/make_reels.py [OUTDIR] [--stills] [papers...]   (default OUTDIR: out/reels, gitignored; also writes <DATE>-<paper>-story.jpg,
    with an empty center band where the Story's "Read the story" link sticker goes)
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_posts as m  # noqa: E402

# The Reel is 4:5 (1080x1350): Business Suite's Instagram composer only takes videos from 4:5 to 16:9
# (a 9:16 upload shows "Wrong aspect ratio", tested Dec. 10, 2026). The Story image stays 1080x1920.
REEL_H = 1350
RW, RH, FPS, SECS = 1080, REEL_H, 30, 10
N = FPS * SECS
PAD = 72
# Instagram safe zone for the Reel (owner's call, Dec. 11, 2026: the 11:20 extras showed the headline cut off).
# The profile's Reels grid and the full-screen Reels feed crop a 4:5 Reel to 9:16 (only x ~160-920 of 1080 stays),
# and the phone's caption, handle and like buttons sit over the bottom. So every word, the logo and the stats stay
# inside x SAFE_X0..SAFE_X1 and end SAFE_BOTTOM px above the bottom; only the photo runs full frame.
SAFE_X0, SAFE_X1, SAFE_BOTTOM = 175, 905, 260
SAFE_W = SAFE_X1 - SAFE_X0


def rgba_layer():
    return Image.new("RGBA", (RW, RH), (0, 0, 0, 0))


def shadowed(layer, r=10, alpha=170):
    a = layer.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, v * alpha // 255 * 2))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a)
    return Image.alpha_composite(sh, layer)


def to_np(layer):
    a = np.asarray(layer)
    return a[:, :, :3][:, :, ::-1].astype(np.float32), (a[:, :, 3:4].astype(np.float32) / 255.0)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def build(post, story):
    p = m.PAPERS[post["paper"]]
    accent, ink, card, meta = (m.hex_rgb(p[k]) for k in ("accent", "ink", "card", "meta"))

    # photo, scaled once to cover the frame with room to zoom
    photo = ImageOps.exif_transpose(Image.open(story["_photo"])).convert("RGB")
    photo = ImageOps.fit(photo, (RW, RH), Image.LANCZOS, centering=post.get("focus", (0.5, 0.5)))
    photo_bgr = cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR)

    # static: dark gradient at top and bottom so text reads
    grad = rgba_layer()
    g = np.zeros((RH, RW, 4), np.uint8)
    for y in range(RH):
        top = max(0.0, 1 - y / 520) * 150
        bot = min(1.0, max(0.0, (y - RH * 0.30) / (RH * 0.30))) ** 1.2 * 225
        g[y, :, 3] = int(min(255, top + bot))
    grad = Image.fromarray(g, "RGBA")

    # logo chip + credit (from the start)
    top_l = rgba_layer()
    d = ImageDraw.Draw(top_l)
    xtop, xh = p.get("xband", (0.0, 0.58))
    logo = m.render_logo(post["paper"], round(34 / xh))
    if logo.width > SAFE_W - 44:
        logo = logo.resize((SAFE_W - 44, round(logo.height * (SAFE_W - 44) / logo.width)), Image.LANCZOS)
    chip = [SAFE_X0, 110, SAFE_X0 + logo.width + 44, 110 + logo.height + 36]
    d.rounded_rectangle(chip, radius=22, fill=card + (240,))
    top_l.paste(logo, (SAFE_X0 + 22, 128), logo)
    credit = story["image"]["credit"]
    cf = m.serif(24, 500)
    while cf.getlength(credit) > SAFE_W and cf.size > 18:
        cf = m.serif(cf.size - 1, 500)
    for j, line in enumerate(m.wrap(credit, cf, SAFE_W)[:2]):
        d.text((SAFE_X1, chip[3] + 30 + j * round(cf.size * 1.25)), line, font=cf, fill=(255, 255, 255, 230), anchor="ra")
    top_l = shadowed(top_l, 6)

    col_gap = 18
    col_w = (SAFE_W - 2 * col_gap) / 3
    lf = m.serif(25, 450)
    nsize = 104
    while any(m.barlow(nsize).getlength(v) > col_w - 24 for v, _ in post["stats"]):
        nsize -= 2
    nf = m.barlow(nsize)
    nlab = max(len(m.wrap(lab, lf, col_w - 20)[:4]) for _, lab in post["stats"])
    panel_h = nsize + 24 + 18 + nlab * round(lf.size * 1.3) + 30
    stats_top = RH - SAFE_BOTTOM - panel_h

    # kicker + headline (rise in)
    head_l = rgba_layer()
    d = ImageDraw.Draw(head_l)
    head = post.get("headline") or story["headline"]
    for size in range(84, 48, -2):
        hf = m.barlow(size)
        lines = m.wrap(head, hf, SAFE_W)
        if len(lines) <= 4:
            break
    lh = round(hf.size * 1.04)
    hy = stats_top - 50 - lh * len(lines)
    kicker = (post.get("kicker") or story.get("eyebrow") or story.get("kicker") or "").upper()
    kf = m.barlow(38, "Bold")
    x = SAFE_X0
    d.rectangle([SAFE_X0, hy - 92, SAFE_X0 + 70, hy - 84], fill=accent + (255,))
    for ch in kicker:
        d.text((x, hy - 30), ch, font=kf, fill=(255, 255, 255, 255), anchor="ls")
        x += kf.getlength(ch) + 3
    for j, line in enumerate(lines):
        d.text((SAFE_X0, hy + j * lh), line, font=hf, fill=(255, 255, 255, 255), anchor="la")
    head_l = shadowed(head_l)

    # stats, one layer each (appear one by one)
    stat_ls = []
    for i, (value, label) in enumerate(post["stats"]):
        L = rgba_layer()
        d = ImageDraw.Draw(L)
        x0 = SAFE_X0 + i * (col_w + col_gap)
        d.rounded_rectangle([x0, stats_top, x0 + col_w, stats_top + panel_h], radius=20, fill=card + (235,))
        d.text((x0 + 14, stats_top + 24), value, font=nf, fill=accent + (255,), anchor="la")
        for j, line in enumerate(m.wrap(label, lf, col_w - 20)[:4]):
            d.text((x0 + 14, stats_top + 24 + nsize + 18 + j * round(lf.size * 1.3)), line, font=lf, fill=meta + (255,), anchor="la")
        stat_ls.append(L)

    # end card
    end = Image.new("RGBA", (RW, RH), card + (255,))
    d = ImageDraw.Draw(end)
    big = m.render_logo(post["paper"], round(70 / xh))
    if big.width > SAFE_W:
        big = big.resize((SAFE_W, round(big.height * SAFE_W / big.width)), Image.LANCZOS)
    by = round(RH * 0.40) - big.height // 2
    end.paste(big, ((RW - big.width) // 2, by), big)
    ff = m.barlow(64, "Bold")
    cta = "Full story: link in bio"
    cy = by + big.height + 150
    d.text((RW / 2, cy), cta, font=ff, fill=ink + (255,), anchor="mm")
    tw = ff.getlength(cta)
    d.line([RW / 2 - tw / 2, cy + 46, RW / 2 + tw / 2, cy + 46], fill=accent + (255,), width=6)
    handle = m.HANDLE.get(post["paper"], "")
    d.text((RW / 2, cy + 140), f"Follow {handle}", font=m.barlow(44, "Bold"), fill=meta + (255,), anchor="mm")
    d.rectangle([0, RH - 24, RW, RH], fill=accent + (255,))

    return dict(photo=photo_bgr, grad=to_np(grad), top=to_np(top_l), head=to_np(head_l),
                stats=[to_np(s) for s in stat_ls], end=to_np(end))


# Story image (1080x1920), owner's call Dec. 11, 2026: the "Read the story" link sticker lands in the CENTER of a
# Story, so it must never cover the photo. Layout: logo on top, the whole photo (never cropped tight) in the top
# panel, an EMPTY band around the center (y 880-1040) where the sticker sits, then kicker, headline and stats.
SW, SH = 1080, 1920
STICKER_BAND = (880, 1040)
# Instagram draws its header (account name, pause, menu) over the top ~220 px and the reply bar over the bottom
# ~240 px of a Story (seen on instagram.com, Dec. 11, 2026), so the logo starts and the stats end inside those lines.
SAFE_TOP, SAFE_BOTTOM = 230, 250


def build_story_image(post, story):
    p = m.PAPERS[post["paper"]]
    accent, card, meta = (m.hex_rgb(p[k]) for k in ("accent", "card", "meta"))
    photo = ImageOps.exif_transpose(Image.open(story["_photo"])).convert("RGB")

    # background: the same photo, blurred and darkened
    bg = ImageOps.fit(photo, (SW, SH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (SW, SH), (8, 10, 14)), 0.62).convert("RGBA")
    d = ImageDraw.Draw(bg)

    # logo chip
    xtop, xh = p.get("xband", (0.0, 0.58))
    logo = m.render_logo(post["paper"], round(34 / xh))
    chip = [PAD - 22, SAFE_TOP, PAD + logo.width + 22, SAFE_TOP + logo.height + 36]
    d.rounded_rectangle(chip, radius=22, fill=card + (240,))
    bg.paste(logo, (PAD, SAFE_TOP + 18), logo)

    # photo panel: the whole photo, fitted inside the box (contain), rounded corners
    top, bottom = chip[3] + 28, STICKER_BAND[0] - 52
    box_w, box_h = SW - 2 * PAD, bottom - top
    ph = photo.copy()
    ph.thumbnail((box_w, box_h), Image.LANCZOS)
    if ph.width < box_w * 0.8 and ph.height < box_h * 0.8:  # small source: scale up to fill the box
        k = min(box_w / ph.width, box_h / ph.height)
        ph = photo.resize((round(photo.width * k), round(photo.height * k)), Image.LANCZOS)
    px, py = (SW - ph.width) // 2, top + (box_h - ph.height) // 2
    mask = Image.new("L", ph.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], radius=28, fill=255)
    shadow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([px, py + 10, px + ph.width, py + ph.height + 10], radius=28, fill=(0, 0, 0, 150))
    bg = Image.alpha_composite(bg, shadow.filter(ImageFilter.GaussianBlur(18)))
    bg.paste(ph, (px, py), mask)
    d = ImageDraw.Draw(bg)
    credit = story["image"]["credit"]
    cf = m.serif(24, 500)
    while cf.getlength(credit) > SW - 2 * PAD and cf.size > 15:
        cf = m.serif(cf.size - 1, 500)
    d.text((SW - PAD, py + ph.height + 14), credit, font=cf, fill=(255, 255, 255, 210), anchor="ra")

    # (STICKER_BAND is left empty on purpose)

    # stats panel at the bottom
    col_gap = 30
    col_w = (SW - 2 * PAD - 2 * col_gap) / 3
    lf = m.serif(28, 450)
    nsize = 96
    while any(m.barlow(nsize).getlength(v) > col_w - 28 for v, _ in post["stats"]):
        nsize -= 2
    nf = m.barlow(nsize)
    nlab = max(len(m.wrap(lab, lf, col_w - 20)[:3]) for _, lab in post["stats"])
    panel_h = nsize + 24 + 18 + nlab * round(lf.size * 1.3) + 26
    stats_top = SH - SAFE_BOTTOM - panel_h
    for i, (value, label) in enumerate(post["stats"]):
        x0 = PAD + i * (col_w + col_gap)
        d.rounded_rectangle([x0 - 14, stats_top, x0 + col_w + 4, stats_top + panel_h], radius=20, fill=card + (240,))
        d.text((x0 + 8, stats_top + 24), value, font=nf, fill=accent + (255,), anchor="la")
        for j, line in enumerate(m.wrap(label, lf, col_w - 20)[:3]):
            d.text((x0 + 8, stats_top + 24 + nsize + 18 + j * round(lf.size * 1.3)), line, font=lf, fill=meta + (255,), anchor="la")

    # kicker + headline between the sticker band and the stats
    head = post.get("headline") or story["headline"]
    avail_top, avail_bot = STICKER_BAND[1] + 40, stats_top - 40
    kicker = (post.get("kicker") or story.get("eyebrow") or story.get("kicker") or "").upper()
    kf = m.barlow(36, "Bold")
    for size in range(84, 44, -2):
        hf = m.barlow(size)
        lines = m.wrap(head, hf, SW - 2 * PAD)
        lh = round(hf.size * 1.04)
        if len(lines) <= 4 and 70 + lh * len(lines) <= avail_bot - avail_top:
            break
    block = 70 + lh * len(lines)
    ky = avail_top + max(0, (avail_bot - avail_top - block) // 2)
    d.rectangle([PAD, ky, PAD + 70, ky + 8], fill=accent + (255,))
    x = PAD
    for ch in kicker:
        d.text((x, ky + 52), ch, font=kf, fill=(255, 255, 255, 255), anchor="ls")
        x += kf.getlength(ch) + 3
    for j, line in enumerate(lines):
        d.text((PAD, ky + 70 + j * lh), line, font=hf, fill=(255, 255, 255, 255), anchor="la")
    return bg.convert("RGB")


def over(frame, layer, k=1.0, dy=0):
    rgb, a = layer
    if k <= 0:
        return frame
    if dy:
        rgb = np.roll(rgb, dy, axis=0)
        a = np.roll(a, dy, axis=0)
    a = a * k
    return frame * (1 - a) + rgb * a


def frame_at(L, i):
    t = i / FPS
    z = 1.0 + 0.12 * (i / (N - 1))
    M = cv2.getRotationMatrix2D((RW / 2, RH * 0.45), 0, z)
    f = cv2.warpAffine(L["photo"], M, (RW, RH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    f = over(f, L["grad"])
    f = over(f, L["top"], ease(t / 0.5))
    k = ease((t - 0.6) / 0.6)
    f = over(f, L["head"], k, int(60 * (1 - k)))
    for j, s in enumerate(L["stats"]):
        k = ease((t - 3.5 - 0.6 * j) / 0.45)
        f = over(f, s, k, int(40 * (1 - k)))
    f = over(f, L["end"], ease((t - 7.5) / 0.5))
    return np.clip(f, 0, 255).astype(np.uint8)


def main():
    if "--posts" in sys.argv[1:2]:
        sys.argv.insert(1, "--")
    outdir = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else Path(__file__).resolve().parent.parent / "out" / "reels")
    outdir.mkdir(parents=True, exist_ok=True)
    stills = "--stills" in sys.argv
    posts = m.POSTS
    if "--posts" in sys.argv:  # a slot's extra posts (see make_posts.main_extras)
        import json
        f = sys.argv[sys.argv.index("--posts") + 1]
        data = json.loads(Path(f).read_text(encoding="utf-8"))
        m.DATE, posts = data["date"], data["posts"]
        sys.argv.remove(f)
    only = [a for a in sys.argv[2:] if not a.startswith("--")]
    for post in posts:
        if only and post["paper"] not in only:
            continue
        global RH
        story_data = m.load_story(post)
        name = m.post_key(post)
        if not stills:
            # Story image (1080x1920): photo on top, empty center band for the link sticker (build_story_image).
            story = outdir / f"{m.DATE}-{name}-story.jpg"
            build_story_image(post, story_data).save(story, quality=90)
            print("wrote", story)
        RH = REEL_H
        L = build(post, story_data)
        if stills:
            for t in (1.5, 5.5, 9.0):
                cv2.imwrite(str(outdir / f"{name}-{t}.jpg"), frame_at(L, int(t * FPS)), [cv2.IMWRITE_JPEG_QUALITY, 85])
            continue
        tmp = outdir / f".{name}.part.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{RW}x{RH}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(N):
            pr.stdin.write(frame_at(L, i).tobytes())
        pr.stdin.close()
        if pr.wait() == 0:
            tmp.rename(outdir / f"{m.DATE}-{name}-reel.mp4")
            print("wrote", outdir / f"{m.DATE}-{name}-reel.mp4")


if __name__ == "__main__":
    main()
