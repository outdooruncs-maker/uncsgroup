"""Render a 9-second Reel (1080x1350, 4:5, 30 fps, no audio) for each post in make_posts.POSTS.

Hook-first layout (owner's call, Dec. 21, 2026; see the comment above build()): wordmark pill and @handle on a dark
top panel, the photo below it never covered by text. The `hook` is on screen from the first frame, the `payoff` from
3.6 s, then "Full story: link in bio" (with the `question`, if any) from 6.8 s. Without a hook the headline stands in;
without a payoff, the headline (after a hook) or the first stat. *Asterisks* mark words for the accent marker box.
Instagram adds music in the app, so the file has no audio.

    python3 tools/make_reels.py [OUTDIR] [--stills] [--shorts] [papers...]   (default OUTDIR: out/reels, gitignored; also writes <DATE>-<paper>-story.jpg,
    with an empty center band where the Story's "Read the story" link sticker goes)
"""
import re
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
RW, RH, FPS, SECS = 1080, REEL_H, 30, 9
N = FPS * SECS
PAD = 72
# Instagram safe zone for the Reel (owner's call, Dec. 11, 2026: the 11:20 extras showed the headline cut off).
# The profile's Reels grid and the full-screen Reels feed crop a 4:5 Reel to 9:16 (only x ~160-920 of 1080 stays),
# and the phone's caption, handle and like buttons sit over the bottom. So every word, the logo and the stats stay
# inside x SAFE_X0..SAFE_X1 and end SAFE_BOTTOM px above the bottom; only the photo runs full frame.
SAFE_X0, SAFE_X1, SAFE_BOTTOM = 175, 905, 260
SAFE_W = SAFE_X1 - SAFE_X0
# YouTube Shorts (--shorts): 9:16, the same layout moved down clear of the top buttons, the site's address instead of
# "link in bio", and the YouTube handle. Text ends well above the title and buttons at the bottom.
SHORTS = False
YT_HANDLE = {}  # paper -> "@handle"; without one, the handle and "Follow" line are left out
SITE = {"outdoor": "outdoorunc.com", "fun": "fununc.com", "sports": "sportsunc.com", "news": "newsunc.com",
        "game": "gameunc.com", "finance": "financeunc.com", "drip": "dripunc.com", "fashion": "fashionaunt.com",
        "casa": "casaaunt.com"}


def paper_name(paper):
    return f"{paper.capitalize()} {'Aunt' if paper in ('fashion', 'casa') else 'Unc'}"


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


# Reel layout (owner's call, Dec. 21, 2026: "hook-first", modelled on big news pages like @wealth): the top of the
# frame is a dark panel with the paper's wordmark pill, its @handle and a big hook line; the photo fills the bottom
# panel and is never covered by text. Three beats: the hook from the very first frame, the payoff line at BEAT2, then
# the call to action (with the day's question, if any) at BEAT3; the photo pushes in slowly the whole time.
# Words wrapped in *asterisks* in `hook`/`payoff` get a marker box in the paper's accent color; "~" is a space that
# never breaks a line ("*6~agree*"). The asterisks are only markup and never show.
PHOTO_TOP = 690  # the photo panel runs from here to the bottom edge
BG = (10, 10, 12)
PILL_PAD, PILL_H, PILL_Y, XH = 26, 92, 78, 34  # lowercase letters XH px tall on every paper; pill fits the wordmark
BEAT2, BEAT3, XFADE = 3.6, 6.8, 0.25


def _tokens(text):
    out = []
    for part in re.split(r"(\*[^*]+\*)", text):
        hi = part.startswith("*") and part.endswith("*") and len(part) > 1
        for w in part.strip("*").split(" "):
            if w:
                out.append((w.replace("~", " "), hi))
    return out


def _lines(text, font, width):
    lines, cur, cw = [], [], 0
    sp = font.getlength(" ")
    for w, hi in _tokens(text):
        wl = font.getlength(w)
        if cur and cw + sp + wl > width:
            lines.append(cur)
            cur, cw = [], 0
        cw += (sp if cur else 0) + wl
        cur.append((w, hi))
    if cur:
        lines.append(cur)
    if len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 2:  # no one-word last line
        lines[-1].insert(0, lines[-2].pop())
    return lines


def text_beat(text, accent, max_size, top, bottom, max_lines=5):
    """White text with marker boxes, as big as fits between top and bottom, inside the safe zone."""
    L = rgba_layer()
    d = ImageDraw.Draw(L)
    for size in range(max_size, 40, -2):
        f = m.barlow(size)
        lines = _lines(text, f, SAFE_W)
        lh = round(size * 1.18)
        if len(lines) <= max_lines and lh * len(lines) <= bottom - top and \
                all(sum(f.getlength(w) for w, _ in ln) + f.getlength(" ") * (len(ln) - 1) <= SAFE_W for ln in lines):
            break
    sp = f.getlength(" ")
    y = top + (bottom - top - lh * len(lines)) // 2
    for ln in lines:
        x, i = SAFE_X0, 0
        while i < len(ln):  # one marker box per run of highlighted words on the line
            if ln[i][1]:
                x0, j = x, i
                while j < len(ln) and ln[j][1]:
                    x += (sp if j > i else 0) + f.getlength(ln[j][0])
                    j += 1
                d.rounded_rectangle([x0 - 10, y + size * 0.08, x + 10, y + size * 1.12], radius=10, fill=accent + (255,))
                x += sp
                i = j
            else:
                x += f.getlength(ln[i][0]) + sp
                i += 1
        x = SAFE_X0
        for w, _ in ln:
            d.text((x, y), w, font=f, fill=(255, 255, 255, 255), anchor="la")
            x += f.getlength(w) + sp
        y += lh
    return L


def build(post, story):
    paper = post["paper"]
    p = m.PAPERS[paper]
    accent, card = m.hex_rgb(p["accent"]), m.hex_rgb(p["card"])
    accent = tuple(int(v + (255 - v) * 0.08) for v in accent)  # a touch lighter, so it reads on the dark panel

    # photo panel: cropped around `focus`, a little room for the push-in
    ph = RH - PHOTO_TOP
    photo = ImageOps.exif_transpose(Image.open(story["_photo"])).convert("RGB")
    photo = ImageOps.fit(photo, (RW, ph), Image.LANCZOS, centering=post.get("focus", (0.5, 0.45)))
    photo_bgr = cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR).astype(np.float32)

    # static: wordmark pill + handle, accent rule over the photo, photo credit on the photo
    top = rgba_layer()
    d = ImageDraw.Draw(top)
    xtop, xh = p.get("xband", (0.0, 0.58))
    logo = m.render_logo(paper, round(XH / xh))
    pill_w = logo.width + 2 * PILL_PAD
    d.rounded_rectangle([SAFE_X0, PILL_Y, SAFE_X0 + pill_w, PILL_Y + PILL_H], radius=22, fill=card + (255,))
    top.paste(logo, (SAFE_X0 + PILL_PAD, PILL_Y + (PILL_H - XH) // 2 - round(xtop * logo.height)), logo)
    handle = YT_HANDLE.get(paper, "") if SHORTS else m.HANDLE.get(paper, "")
    hf = m.barlow(30, "Bold")
    while hf.getlength(handle) > SAFE_W - pill_w - 20 and hf.size > 20:
        hf = m.barlow(hf.size - 1, "Bold")
    d.text((SAFE_X1, PILL_Y + PILL_H / 2), handle, font=hf, fill=(200, 200, 200, 255), anchor="rm")
    d.rectangle([0, PHOTO_TOP - 8, RW, PHOTO_TOP], fill=accent + (255,))
    credit = story["image"]["credit"]
    cf = m.serif(22, 500)
    while cf.getlength(credit) > SAFE_W - 20 and cf.size > 15:
        cf = m.serif(cf.size - 1, 500)
    tw = cf.getlength(credit)
    if SHORTS:  # in the dark panel, so it never covers the photo's subject
        d.text((SAFE_X0, PHOTO_TOP - 22), credit, font=cf, fill=(200, 200, 200, 255), anchor="ls")
    else:
        d.rounded_rectangle([SAFE_X1 - tw - 16, PHOTO_TOP + 14, SAFE_X1 + 4, PHOTO_TOP + 28 + cf.size], radius=8, fill=(0, 0, 0, 150))
        d.text((SAFE_X1 - 6, PHOTO_TOP + 21), credit, font=cf, fill=(255, 255, 255, 235), anchor="ra")

    t_top, t_bot = PILL_Y + PILL_H + 24, PHOTO_TOP - (64 if SHORTS else 40)
    head = post.get("headline") or story["headline"]
    hook = post.get("hook") or head
    if post.get("payoff"):
        payoff = post["payoff"]
    elif post.get("hook"):
        payoff = head
    else:
        value, label = post["stats"][0]
        payoff = f"*{value.replace(' ', '~')}* {label}"
    hook_l = text_beat(hook, accent, 100, t_top, t_bot)
    pay_l = text_beat(payoff, accent, 88, t_top, t_bot)

    # call to action (and the day's question, also pinned as the first comment)
    cta = rgba_layer()
    d = ImageDraw.Draw(cta)
    y, q = t_top + 10, post.get("question")
    if q:
        qf = m.barlow(54)
        for ln in m.wrap(q, qf, SAFE_W)[:3]:
            d.text((SAFE_X0, y), ln, font=qf, fill=(255, 255, 255, 255), anchor="la")
            y += round(qf.size * 1.15)
        y += 22
        size = 72
    else:
        y += 30
        size = 96
    ff = m.barlow(size)
    d.text((SAFE_X0, y), "Full story:", font=ff, fill=(255, 255, 255, 255), anchor="la")
    y += round(size * 1.17)
    link = SITE[paper] if SHORTS else "link in bio"
    while ff.getlength(link) > SAFE_W - 10:
        ff = m.barlow(ff.size - 2)
    lw = ff.getlength(link)
    d.rounded_rectangle([SAFE_X0 - 10, y + size * 0.06, SAFE_X0 + lw + 10, y + size * 1.14], radius=12, fill=accent + (255,))
    d.text((SAFE_X0, y), link, font=ff, fill=(255, 255, 255, 255), anchor="la")
    y += round(size * 1.55)
    d.text((SAFE_X0, y), f"Subscribe to {paper_name(paper)}" if SHORTS else f"Follow {handle} for more", font=m.barlow(44 if q else 48, "Bold"), fill=(205, 205, 205, 255), anchor="la")

    return dict(photo=photo_bgr, top=to_np(top), hook=to_np(hook_l), payoff=to_np(pay_l), cta=to_np(cta))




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
    f = np.empty((RH, RW, 3), np.float32)
    f[:] = BG[::-1]
    ph = RH - PHOTO_TOP
    M = cv2.getRotationMatrix2D((RW / 2, ph * 0.40), 0, 1.0 + 0.10 * (i / (N - 1)))
    f[PHOTO_TOP:] = cv2.warpAffine(L["photo"], M, (RW, ph), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = over(f, L["top"])
    k2, k3 = ease((t - BEAT2) / XFADE), ease((t - BEAT3) / XFADE)
    f = over(f, L["hook"], 1 - k2)
    f = over(f, L["payoff"], k2 * (1 - k3), int(30 * (1 - k2)))
    f = over(f, L["cta"], k3, int(30 * (1 - k3)))
    return np.clip(f, 0, 255).astype(np.uint8)



def main():
    global REEL_H, PHOTO_TOP, PILL_Y, SHORTS
    if "--shorts" in sys.argv:
        sys.argv.remove("--shorts")
        SHORTS, REEL_H, PILL_Y, PHOTO_TOP = True, 1920, 190, 860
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
        if not stills and not SHORTS:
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
            for t in (0.3, 4.5, 8.5):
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
            tmp.rename(outdir / f"{m.DATE}-{name}-{'short' if SHORTS else 'reel'}.mp4")
            print("wrote", outdir / f"{m.DATE}-{name}-{'short' if SHORTS else 'reel'}.mp4")


if __name__ == "__main__":
    main()
