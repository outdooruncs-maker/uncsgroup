#!/usr/bin/env python3
"""Sports Unc calendar carousels and single-image posts (owner's call, Dec. 18, 2026).

The 30-day calendar (plans/sports-calendar.json) has reel, carousel and image days. Reels go through the usual
make_posts / make_reels pipeline. This tool makes and posts the other two from a spec file:

    plans/carousels/<DATE>-<slug>.json
    {"date": "YYYY-MM-DD", "paper": "<optional: another paper's key; render only>", "footer": "<optional: replaces the handle>", "type": "carousel" | "image",
     "caption": "<caption, under 20 words before the CTA, then 'Full story: link in bio.' if there is a story,
                 3-5 hashtags, and any photo credit>",
     "question": "<the day's question: posted as the account's own first comment>",
     "slides": [{"role": "hook" | "value" | "cta", "title": "...", "body": "...", "tag": "<optional corner tag>"}]}

    python3 tools/sports_cards.py render <spec>          writes public/ig/sports/cal-<DATE>-<n>.jpg (1080x1350)
    python3 tools/sports_cards.py publish <spec> [--go]  posts to @sportsunc.og and the Sports Unc Facebook Page

Commit and push the images BEFORE publish: Instagram fetches them from www.uncsgroup.com/ig/sports/.
publish records what went up under captions/published.json -> <DATE> -> "sports-cal", so running it again only
does what's missing. Without --go it is a dry run.
"""
import json
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import make_posts as m  # noqa: E402

W, H = 1080, 1350
X0, X1 = 96, 984
OUTDIR = HERE / "public" / "ig" / "sports"
SITE = "https://www.uncsgroup.com/ig/sports/"
P = m.PAPERS["sports"]
ACCENT, INK, CARD, META = (m.hex_rgb(P[k]) for k in ("accent", "ink", "card", "meta"))


def fit(text, maxsize, minsize, width, maxlines, face=m.barlow):
    for size in range(maxsize, minsize - 1, -2):
        f = face(size)
        lines = m.wrap(text, f, width)
        if len(lines) <= maxlines:
            return f, lines
    return f, lines[:maxlines]


def fit_lines(text, maxsize, minsize, width, maxlines, face):
    """Like fit, but each "\\n"-separated part starts its own line."""
    for size in range(maxsize, minsize - 1, -2):
        f = face(size)
        lines = [ln for part in text.split("\n") for ln in m.wrap(part, f, width)]
        if len(lines) <= maxlines:
            return f, lines
    return f, lines[:maxlines]


def photo_slide(spec, i):
    """A slide with "photo" (in assets/photos/shorts/), "focus", "credit" and "logo": "right": photo on top, text below. *Words* get the accent box."""
    paper, s, n = spec.get("paper", "sports"), spec["slides"][i], len(spec["slides"])
    ph = 800
    im = Image.new("RGB", (W, H), INK)
    src = Image.open(HERE / "assets/photos/shorts" / s["photo"]).convert("RGB")
    im.paste(ImageOps.fit(src, (W, ph), Image.LANCZOS, centering=tuple(s.get("focus", (0.5, 0.4)))), (0, 0))
    d = ImageDraw.Draw(im)
    logo = m.render_logo(paper, 52)
    lx = W - logo.width - 80 if s.get("logo") == "right" else 40
    d.rounded_rectangle([lx, 40, lx + logo.width + 40, 40 + logo.height + 28], radius=16, fill=CARD)
    im.paste(logo, (lx + 20, 54), logo)
    d.rectangle([0, ph, W, ph + 8], fill=ACCENT)
    d.text((X0, ph + 26), s["credit"], font=m.serif(24, 400), fill=(190, 184, 180), anchor="la")
    tf, tl = fit(s["title"].replace("*", ""), 100, 60, X1 - X0, 2)
    marked, on = [], False
    for w in s["title"].split():
        on = on or w.startswith("*")
        marked.append(on)
        on = on and not w.endswith("*")
    y, k, lh = ph + 74, 0, round(tf.size * 1.14)
    for line in tl:
        x = X0
        ws = line.split()
        for j, w in enumerate(ws):
            ww, sp = tf.getlength(w), tf.getlength(" ")
            if marked[k]:
                more = j + 1 < len(ws) and marked[k + 1]
                d.rectangle([x - 8, y + 2, x + ww + (sp if more else 8), y + lh - 6], fill=ACCENT)
            d.text((x, y + lh / 2 - 2), w, font=tf, fill=(255, 255, 255), anchor="lm")
            x, k = x + ww + sp, k + 1
        y += lh
    bf, bl = fit_lines(s["body"], 46, 32, X1 - X0, 4, lambda z: m.serif(z, 500))
    for j, line in enumerate(bl):
        d.text((X0, y + 18 + j * round(bf.size * 1.32)), line, font=bf, fill=(226, 220, 216), anchor="la")
    for k in range(n):
        x, r = W / 2 - 17 * (n - 1) + k * 34, 9 if k == i else 6
        d.ellipse([x - r, H - 96 - r, x + r, H - 96 + r], fill=ACCENT if k == i else (150, 144, 140))
    d.text((W / 2, H - 50), spec.get("footer") or m.HANDLE[paper], font=m.barlow(30, "Bold"), fill=(214, 208, 204), anchor="mm")
    return im


def slide(spec, i):
    if spec["slides"][i].get("photo"):
        return photo_slide(spec, i)
    paper = spec.get("paper", "sports")
    ACCENT, INK, CARD, META = (m.hex_rgb(m.PAPERS[paper][k]) for k in ("accent", "ink", "card", "meta"))
    s = spec["slides"][i]
    n = len(spec["slides"])
    dark = s.get("role") in ("hook", "cta") or spec["type"] == "image"
    bg, fg, sub = (INK, (255, 255, 255), (214, 208, 204)) if dark else (CARD, INK, META)
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    logo = m.render_logo(paper, 64)
    if dark:  # the wire logo is drawn for light cards: put it on a light chip
        chip = Image.new("RGB", (logo.width + 40, logo.height + 28), CARD)
        im.paste(chip, (X0 - 20, 70))
        im.paste(logo, (X0, 84), logo)
    else:
        im.paste(logo, (X0, 84), logo)
    if s.get("tag"):
        tf = m.barlow(34, "Bold")
        tw = tf.getlength(s["tag"])
        d.rounded_rectangle([X1 - tw - 40, 80, X1, 140], radius=30, fill=ACCENT)
        d.text((X1 - tw / 2 - 20, 110), s["tag"], font=tf, fill=(255, 255, 255), anchor="mm")
    big = s.get("role") in ("hook", "cta") or spec["type"] == "image"
    tf, tl = fit(s["title"], 120 if big else 104, 56, X1 - X0, 4 if big else 3)
    lh = round(tf.size * 1.06)
    # "\n" in a body keeps one item per line (a schedule); image cards may run to 12 lines
    bf, bl = fit_lines(s.get("body", ""), 52, 30, X1 - X0, 12 if spec["type"] == "image" else 7,
                       lambda z: m.serif(z, 500)) if s.get("body") else (None, [])
    blh = round(bf.size * 1.35) if bf else 0
    block = lh * len(tl) + (60 + blh * len(bl) if bl else 0)
    y = max(260, (H - block) // 2 - 20)
    d.rectangle([X0, y - 44, X0 + 96, y - 32], fill=ACCENT)
    for j, line in enumerate(tl):
        d.text((X0, y + j * lh), line, font=tf, fill=fg, anchor="la")
    y += lh * len(tl) + 60
    for j, line in enumerate(bl):
        d.text((X0, y + j * blh), line, font=bf, fill=sub, anchor="la")
    if n > 1:  # progress dots, so people know how much is left
        gap = 34
        x = W / 2 - gap * (n - 1) / 2
        for k in range(n):
            r = 9 if k == i else 6
            d.ellipse([x + k * gap - r, H - 110 - r, x + k * gap + r, H - 110 + r],
                      fill=ACCENT if k == i else (sub if dark else (200, 194, 190)))
    d.text((W / 2, H - 60), spec.get("footer") or m.HANDLE[paper], font=m.barlow(30, "Bold"), fill=sub, anchor="mm")
    return im


def names(spec):
    who = "" if spec.get("paper", "sports") == "sports" else spec["paper"] + "-"
    return [f"cal-{spec['date']}-{who}{i + 1}.jpg" for i in range(len(spec["slides"]))]


def render(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for i, n in enumerate(names(spec)):
        slide(spec, i).save(OUTDIR / n, quality=92)
        print("wrote", (OUTDIR / n).relative_to(HERE))


def publish(path, go=False):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    if spec.get("paper", "sports") != "sports":
        sys.exit("publish is for Sports only; post other papers' carousels in Business Suite.")
    date, files = spec["date"], names(spec)
    if spec["type"] == "image" and len(files) != 1:
        sys.exit("An image day has exactly one slide.")
    done = json.loads(m.PUBLISHED.read_text(encoding="utf-8")) if m.PUBLISHED.exists() else {}
    rec = done.setdefault(date, {}).setdefault("sports-cal", {"type": spec["type"], "slides": len(files)})
    todo = [k for k in ("ig_post", "ig_comment", "page_post") if not rec.get(k)]
    print(f"  {date} Sports Unc calendar {spec['type']} ({len(files)} slide(s)): to do {', '.join(todo) or 'nothing'}")
    if not todo or not go:
        if todo:
            print("  Dry run: add --go to post.")
        return 0
    for n in files:  # Instagram fetches the images from the site: they must be live
        try:
            with urllib.request.urlopen(urllib.request.Request(SITE + n, method="HEAD",
                                        headers={"User-Agent": "Mozilla/5.0 (compatible; uncsgroup-make-posts)"}), timeout=30):
                pass
        except Exception as e:  # noqa: BLE001
            sys.exit(f"{SITE + n} is not live ({e}); commit and push first.")

    def save():
        m.PUBLISHED.write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    pid = m.FB_PAGES["sports"]
    a = m.page_accounts()[pid]
    caption = spec["caption"]
    fails = 0
    try:
        if not rec.get("ig_post"):
            for mid, cap in m._recent(f"{a['ig']}/media", a["token"], "caption"):
                if m._same(cap, caption):
                    rec["ig_post"] = f"{mid} (found already up)"
                    break
            else:
                if spec["type"] == "carousel":
                    kids = [m.graph("POST", f"{a['ig']}/media", a["token"], image_url=SITE + n, is_carousel_item="true")["id"]
                            for n in files]
                    for c in kids:
                        m.wait_ig(c, a["token"], 3)
                    c = m.graph("POST", f"{a['ig']}/media", a["token"], media_type="CAROUSEL", children=",".join(kids),
                                caption=caption)["id"]
                else:
                    c = m.graph("POST", f"{a['ig']}/media", a["token"], image_url=SITE + files[0], caption=caption)["id"]
                m.wait_ig(c, a["token"], 3)
                rec["ig_post"] = m.graph("POST", f"{a['ig']}/media_publish", a["token"], creation_id=c)["id"]
                rec["ig_time"] = m.la_now()
            save()
            print(f"  @{a['handle']}: {spec['type']} {rec['ig_post']}")
        if not rec.get("ig_comment") and spec.get("question"):
            m.graph("POST", f"{rec['ig_post'].split()[0]}/comments", a["token"], message=spec["question"])
            rec["ig_comment"] = f"done {m.la_now()}"
            save()
            print("  question comment posted")
    except m.GraphError as e:
        fails += 1
        print(f"  FAILED Instagram: {m.redact(e)}")
    try:
        if not rec.get("page_post"):
            msg = caption.replace("link in bio", "sportsunc.com")
            if spec.get("question"):
                msg += f"\n\n{spec['question']}"
            if len(files) == 1:
                res = m.graph("POST", f"{pid}/photos", a["token"], files={"source": OUTDIR / files[0]}, message=msg)
                rec["page_post"] = res.get("post_id") or res["id"]
            else:
                ids = [m.graph("POST", f"{pid}/photos", a["token"], files={"source": OUTDIR / n}, published="false")["id"]
                       for n in files]
                media = {f"attached_media[{i}]": json.dumps({"media_fbid": x}) for i, x in enumerate(ids)}
                rec["page_post"] = m.graph("POST", f"{pid}/feed", a["token"], message=msg, **media)["id"]
            save()
            print(f"  Sports Unc Facebook Page: {rec['page_post']}")
    except m.GraphError as e:
        fails += 1
        print(f"  FAILED Facebook Page: {m.redact(e)}")
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("render", "publish"):
        sys.exit(__doc__)
    if sys.argv[1] == "render":
        render(sys.argv[2])
    else:
        sys.exit(publish(sys.argv[2], "--go" in sys.argv))
