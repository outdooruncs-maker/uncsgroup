"""Render a 10-second Reel (1080x1350, 4:5, 30 fps, no audio) for each post in make_posts.POSTS.

Preview built Dec. 10, 2026 at the owner's request ("create preview reel what it would look like for each site").
With a "hook" (Sports Unc calendar, Dec. 18, 2026) the hook shows big from frame 0 to 1.8 s and the rest shifts
later; a "question" goes on the end card.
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

    # hook (optional, owner's call Dec. 18, 2026 for Sports Unc's calendar): the hook line, big, on screen from the
    # very first frame, because viewers decide in about a second; it gives way to the headline at HOOK_END.
    hook_l = None
    if post.get("hook"):
        hook_l = rgba_layer()
        d = ImageDraw.Draw(hook_l)
        d.rectangle([0, 0, RW, RH], fill=(0, 0, 0, 120))
        for size in range(112, 56, -4):
            hf2 = m.barlow(size)
            hl = m.wrap(post["hook"], hf2, SAFE_W)
            if len(hl) <= 4:
                break
        lh2 = round(hf2.size * 1.08)
        y0 = round(RH * 0.42) - lh2 * len(hl) // 2
        d.rectangle([SAFE_X0, y0 - 46, SAFE_X0 + 90, y0 - 36], fill=accent + (255,))
        for j, line in enumerate(hl):
            d.text((SAFE_X0, y0 + j * lh2), line, font=hf2, fill=(255, 255, 255, 255), anchor="la")
        hook_l = shadowed(hook_l)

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
    if post.get("question"):  # the day's question, also pinned as the first comment
        qf = m.barlow(58, "Bold")
        ql = m.wrap(post["question"], qf, SAFE_W)[:3]
        qy = by - 70 - round(qf.size * 1.15) * len(ql)
        for j, line in enumerate(ql):
            d.text((RW / 2, qy + j * round(qf.size * 1.15)), line, font=qf, fill=accent + (255,), anchor="ma")
    d.text((RW / 2, cy), cta, font=ff, fill=ink + (255,), anchor="mm")
    tw = ff.getlength(cta)
    d.line([RW / 2 - tw / 2, cy + 46, RW / 2 + tw / 2, cy + 46], fill=accent + (255,), width=6)
    handle = m.HANDLE.get(post["paper"], "")
    d.text((RW / 2, cy + 140), f"Follow {handle}", font=m.barlow(44, "Bold"), fill=meta + (255,), anchor="mm")
    d.rectangle([0, RH - 24, RW, RH], fill=accent + (255,))

    return dict(photo=photo_bgr, grad=to_np(grad), top=to_np(top_l), head=to_np(head_l),
                stats=[to_np(s) for s in stat_ls], end=to_np(end),
                hook=to_np(hook_l) if hook_l else None)


HOOK_END = 1.8  # with a hook: hook alone until here, then the usual timeline shifted by HOOK_SHIFT
HOOK_SHIFT = 1.4


# Story image (1080x1920). Owner's calls, Dec. 11, 2026: (1) the "Read the story" link sticker lands in the CENTER of
# a Story and must never cover the photo's subject (on Drip it hid the shoes); (2) keep the morning's full-bleed look
# (a small photo panel in an empty frame "doesn't look as good"). Layout: the photo runs edge to edge over the top
# half (cropped around `focus`) and fades into a blurred, darkened copy of itself; the sticker sits in STICKER_BAND,
# on that fade, below the photo's subject; kicker, headline and stats below it. The sticker is shrunk in the editor.
SW, SH = 1080, 1920
STICKER_BAND = (880, 1040)
PHOTO_H, FADE_FROM = 930, 700  # photo fully visible down to FADE_FROM, gone by PHOTO_H
# Instagram draws its header (account name, pause, menu) over the top ~220 px and the reply bar over the bottom
# ~240 px of a Story (seen on instagram.com, Dec. 11, 2026), so the logo starts and the stats end inside those lines.
SAFE_TOP = 230  # (the Reel keeps its own SAFE_BOTTOM above)
# On the phone app the reply bar sits BELOW the Story, not over it, so a 250 px margin left a blank strip (owner, Dec. 11):
# the stats end STORY_BOTTOM px above the bottom, and the headline and stats are a bit bigger to use the space.
STORY_BOTTOM = 110


def build_story_image(post, story, card=False):
    """The Story image (1080x1920, empty band for the link sticker). card=True gives the same look as a 4:5 feed
    card (1080x1350) with no sticker band: the fallback post when a Reel can't go up (owner's call, Dec. 12, 2026)."""
    if card:
        SH, PHOTO_H, FADE_FROM, TOP, BOTTOM, TEXT_TOP, SHADE0 = 1350, 780, 560, 64, 72, 600, 420
    else:
        SH, PHOTO_H, FADE_FROM, TOP, BOTTOM, TEXT_TOP, SHADE0 = 1920, globals()["PHOTO_H"], globals()["FADE_FROM"], SAFE_TOP, STORY_BOTTOM, STICKER_BAND[1] + 30, 640
    p = m.PAPERS[post["paper"]]
    accent, card, meta = (m.hex_rgb(p[k]) for k in ("accent", "card", "meta"))
    photo = ImageOps.exif_transpose(Image.open(story["_photo"])).convert("RGB")
    focus = post.get("focus", (0.5, 0.5))

    # background: the same photo, blurred and darkened
    bg = ImageOps.fit(photo, (SW, SH), Image.LANCZOS, centering=focus).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (SW, SH), (8, 10, 14)), 0.6)

    # the photo, edge to edge over the top, fading out by PHOTO_H
    top = ImageOps.fit(photo, (SW, PHOTO_H), Image.LANCZOS, centering=focus)
    ramp = np.ones(PHOTO_H, np.float32)
    ramp[FADE_FROM:] = np.linspace(1, 0, PHOTO_H - FADE_FROM) ** 1.4
    mask = Image.fromarray((np.repeat(ramp[:, None], SW, 1) * 255).astype(np.uint8), "L")
    bg.paste(top, (0, 0), mask)
    bg = bg.convert("RGBA")

    # shade: light at the very top (Instagram's header, logo), dark from the band down (text)
    g = np.zeros((SH, SW, 4), np.uint8)
    y = np.arange(SH, dtype=np.float32)
    a = np.clip(1 - y / 380, 0, 1) * 110 + np.clip((y - SHADE0) / 420, 0, 1) ** 1.3 * 200
    g[:, :, 3] = np.clip(a, 0, 255).astype(np.uint8)[:, None]
    bg = Image.alpha_composite(bg, Image.fromarray(g, "RGBA"))

    # logo chip + credit
    over_l = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(over_l)
    xtop, xh = p.get("xband", (0.0, 0.58))
    logo = m.render_logo(post["paper"], round(34 / xh))
    chip = [PAD - 22, TOP, PAD + logo.width + 22, TOP + logo.height + 36]
    d.rounded_rectangle(chip, radius=22, fill=card + (240,))
    over_l.paste(logo, (PAD, TOP + 18), logo)
    credit = story["image"]["credit"]
    cf = m.serif(24, 500)
    while cf.getlength(credit) > SW - 2 * PAD and cf.size > 15:
        cf = m.serif(cf.size - 1, 500)
    d.text((SW - PAD, chip[3] + 26), credit, font=cf, fill=(255, 255, 255, 230), anchor="ra")
    bg = Image.alpha_composite(bg, shadowed(over_l, 6))

    # (STICKER_BAND is left free on purpose)

    # stats at the bottom
    txt = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    col_gap = 30
    col_w = (SW - 2 * PAD - 2 * col_gap) / 3
    lf = m.serif(30, 450)
    nsize = 112
    while any(m.barlow(nsize).getlength(v) > col_w - 28 for v, _ in post["stats"]):
        nsize -= 2
    nf = m.barlow(nsize)
    nlab = max(len(m.wrap(lab, lf, col_w - 20)[:3]) for _, lab in post["stats"])
    panel_h = nsize + 24 + 18 + nlab * round(lf.size * 1.3) + 26
    stats_top = SH - BOTTOM - panel_h
    for i, (value, label) in enumerate(post["stats"]):
        x0 = PAD + i * (col_w + col_gap)
        d.rounded_rectangle([x0 - 14, stats_top, x0 + col_w + 4, stats_top + panel_h], radius=20, fill=card + (240,))
        d.text((x0 + 8, stats_top + 24), value, font=nf, fill=accent + (255,), anchor="la")
        for j, line in enumerate(m.wrap(label, lf, col_w - 20)[:3]):
            d.text((x0 + 8, stats_top + 24 + nsize + 18 + j * round(lf.size * 1.3)), line, font=lf, fill=meta + (255,), anchor="la")

    # kicker + headline between the sticker band and the stats, sitting just above the stats
    head = post.get("headline") or story["headline"]
    avail_top, avail_bot = TEXT_TOP, stats_top - 40
    kicker = (post.get("kicker") or story.get("eyebrow") or story.get("kicker") or "").upper()
    kf = m.barlow(40, "Bold")
    for size in range(104, 48, -2):
        hf = m.barlow(size)
        lines = m.wrap(head, hf, SW - 2 * PAD)
        lh = round(hf.size * 1.04)
        if len(lines) <= 4 and 74 + lh * len(lines) <= avail_bot - avail_top:
            break
    ky = avail_bot - (74 + lh * len(lines))
    d.rectangle([PAD, ky, PAD + 70, ky + 8], fill=accent + (255,))
    x = PAD
    for ch in kicker:
        d.text((x, ky + 54), ch, font=kf, fill=(255, 255, 255, 255), anchor="ls")
        x += kf.getlength(ch) + 3
    for j, line in enumerate(lines):
        d.text((PAD, ky + 74 + j * lh), line, font=hf, fill=(255, 255, 255, 255), anchor="la")
    bg = Image.alpha_composite(bg, shadowed(txt))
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
    sh = 0.0
    if L.get("hook") is not None:  # under the logo and credit, so the photo credit always reads
        f = over(f, L["hook"], 1.0 - ease((t - HOOK_END) / 0.35))
        sh = HOOK_SHIFT
        f = over(f, L["top"])
    else:
        f = over(f, L["top"], ease(t / 0.5))
    k = ease((t - 0.6 - sh) / 0.6)
    f = over(f, L["head"], k, int(60 * (1 - k)))
    for j, s in enumerate(L["stats"]):
        k = ease((t - 3.5 - sh * 0.6 - 0.6 * j) / 0.45)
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
            # Fallback feed card in the same look (4:5, no sticker band), posted only if the Reel can't go up.
            cardf = outdir / f"{m.DATE}-{name}-card.jpg"
            build_story_image(post, story_data, card=True).save(cardf, quality=90)
            print("wrote", cardf)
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
