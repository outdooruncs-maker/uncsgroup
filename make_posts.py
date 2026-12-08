"""Instagram posts for @uncs_group, plus the link-in-bio page at uncsgroup.com/ig.

Each day:
  1. Pick one story per paper from its latest edition JSON (content/editions/).
  2. Edit DATE and POSTS below: the story id, three stats and the caption.
  3. Run:  python make_posts.py
     (needs Pillow and resvg-py:  pip install pillow resvg-py)

It writes, inside this repo:
  public/ig/<date>-<paper>.jpg    1080x1350 post images (the same files the page shows)
  public/ig/posts.json            every post so far, newest first (the page is built from it)
  public/ig/index.html            the link-in-bio page
  captions/<date>.md              the captions, ready to paste into Instagram

The paper repos must sit next to this one (../outdoor-unc, ../fununc, ../dripunc, ...).
Only stories with a photo are allowed: a story whose only picture is a creator's
video (YouTube etc.) is refused, and the photo credit is always printed on the image.
Running it again for the same date replaces that day's posts.
"""
import hashlib
import html
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
import resvg_py

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
FONTS = HERE / "tools" / "fonts"
OUT = HERE / "public" / "ig"
CAPTIONS = HERE / "captions"

W, H = 1080, 1350
PHOTO_H = 600
PAD = 64

# --------------------------------------------------------------------- papers
# Colours match the paper cards on www.uncsgroup.com (public/index.html).
# "xband" = (top, height) of the wordmark's lowercase letters as fractions of the trimmed logo's
# height. The footer sizes every logo by that letter height, so all papers' names read the same size.
PAPERS = {
    "outdoor": {"name": "Outdoor Unc", "repo": "outdoor-unc", "url": "https://www.outdoorunc.com",
                "logo": "outdoor-unc/assets/brand/logo-wire.svg", "xband": (0.237, 0.578),
                "card": "#fbfaf6", "edge": "#e6e2d8", "accent": "#d24a0b", "ink": "#17150f", "meta": "#5e584c"},
    "fun": {"name": "Fun Unc", "repo": "fununc", "url": "https://www.fununc.com",
            "logo": "fununc/assets/brand/logo-wire.svg", "ig_also": "@fununc.og", "xband": (0.315, 0.495),
            "card": "#f9fcfb", "edge": "#d6e6e3", "accent": "#0f766e", "ink": "#1f1a1c", "meta": "#5a5052"},
    "sports": {"name": "Sports Unc", "repo": "sportsunc", "url": "https://www.sportsunc.com",
               "logo": "sportsunc/assets/brand/logo-wire.svg", "xband": (0.33, 0.475),
               "card": "#fdfcfb", "edge": "#ead9d6", "accent": "#b3261e", "ink": "#16181b", "meta": "#55504d"},
    "finance": {"name": "Finance Unc", "repo": "financeunc", "url": "https://www.financeunc.com",
                "logo": "financeunc/assets/brand/logo-wire.svg", "xband": (0.242, 0.585),
                "card": "#fdfdfb", "edge": "#dfe3ea", "accent": "#1d4e89", "ink": "#16181b", "meta": "#4f5560"},
    "news": {"name": "News Unc", "repo": "newsunc", "url": "https://www.newsunc.com",
             "logo": "newsunc/assets/brand/logo-wire.svg", "xband": (0.0, 1.0),
             "card": "#fbf6f4", "edge": "#e7d8d3", "accent": "#7a1f3d", "ink": "#2a1a20", "meta": "#62525a"},
    "game": {"name": "Game Unc", "repo": "gameunc", "url": "https://www.gameunc.com",
             "logo": "gameunc/assets/brand/logo-wire.svg", "ig_also": "@gameunc.og", "xband": (0.122, 0.625),
             "card": "#fbfafd", "edge": "#e2ddee", "accent": "#5b3fd1", "ink": "#1f1a1c", "meta": "#5a5052"},
    # Added Dec. 5, 2026. Each posts to its own Instagram account ("ig"), not @uncs_group.
    # Fun and Game post on @uncs_group AND their own account ("ig_also"). See CLAUDE.md.
    # "source" says how stories are stored: "editions" (default, content/editions/*.json),
    # "fashion" (_source/content/editions, id-based URLs) or "casa" (_build/content.py).
    "drip": {"name": "Drip Unc", "repo": "dripunc", "url": "https://www.dripunc.com", "urls": "drip",
             "logo": "dripunc/assets/brand/logo-drip.svg", "xband": (0.19, 0.46), "ig": "@dripunc.og",
             "card": "#fafbfd", "edge": "#d9deea", "accent": "#2340ff", "ink": "#121212", "meta": "#4c5466"},
    "fashion": {"name": "Fashion Aunt", "repo": "fashionaunt", "url": "https://www.fashionaunt.com", "source": "fashion",
                "logo": "fashionaunt/_source/assets/brand/logo-wordmark.svg", "xband": (0.268, 0.642), "ig": "@fashionaunt.og",
                "card": "#fdfbfa", "edge": "#ecdde3", "accent": "#c8215f", "ink": "#141414", "meta": "#4a4a4a"},
    "casa": {"name": "Casa Aunt", "repo": "casaaunt", "url": "https://www.casaaunt.com", "source": "casa",
             "logo": "casaaunt/assets/brand/logo-wordmark.svg", "xband": (0.235, 0.762), "ig": "@casaaunt.og",
             "card": "#f6f3ee", "edge": "#e2dcd2", "accent": "#6f8468", "ink": "#1e2420", "meta": "#4e5550"},
}

# ---------------------------------------------------------------------- today
DATE = "2026-12-08"

# One entry per paper, in the order you'll post them (the page shows the last one first).
# "story" is the id in that paper's edition file.
# Optional: "key" for a paper's second post that day (file name and published.json key),
# "kicker" / "headline" to override the story's own, "focus" (x, y from
# 0 to 1) to choose which part of the photo survives the crop, "edition" to pick a
# file other than content/editions/<DATE>-<paper>.json or <DATE>.json.
POSTS = [
    {
        "paper": "outdoor",
        "story": "s-alaska-2027-draw-hunt-applications-close-dec-15",
        "kicker": "Hunting",
        "stats": [
            ("Dec. 15", "Applications close, 5 p.m. Alaska time"),
            ("6", "Hunts you can apply for per species"),
            ("0", "Points needed: Alaska has no point system"),
        ],
        "caption": (
            "If a Dall sheep ridge, a mountain goat or a Kodiak bear is on your someday list, this is the week. "
            "Alaska's 2027 draw hunt applications close at 5 p.m. Alaska time on Tuesday, Dec. 15, and results are "
            "due Feb. 19.\n\n"
            "Applications are online only, final and non-refundable, and you need a valid Alaska hunting license "
            "first. There's no point system, so a first-timer has the same shot as a ten-year veteran. Pick your "
            "hunts from the Draw Supplement one evening this week and get it done.\n\n"
            "Full story from Outdoor Unc: link in bio.\n\n"
            "#alaska #hunting #dallsheep #drawhunt #outdoorunc"
        ),
    },
    {
        "paper": "fun",
        "story": "s-spring-break-2027-caribbean-flights-neighbor-airports-savings",
        "kicker": "Spring break",
        "headline": "Caribbean Spring Break: A Short Drive to Another Airport Can Save a Family of Four $1,576",
        "stats": [
            ("$1,576", "Saved flying Baltimore, not Dulles, to Jamaica"),
            ("35–65%", "More per mile at single-airline hubs"),
            ("90 days", "Out: the window for March trips opens now"),
        ],
        "caption": (
            "Planning a Caribbean spring break? Where you fly from may matter more than when. A new fare index "
            "found a family of four can save up to $1,576 to Montego Bay by flying from Baltimore instead of "
            "Washington Dulles, and $1,492 by picking Raleigh-Durham over Charlotte.\n\n"
            "Hubs where one airline runs most international flights cost 35% to 65% more per mile. The 90-day "
            "window for March trips opens now: price your home airport against the next one over, add gas and "
            "parking, then book on the airline's own site.\n\n"
            "Full story from Fun Unc: link in bio.\n\n"
            "#springbreak #caribbean #travelhacks #cheapflights #fununc"
        ),
    },
    {
        "paper": "sports",
        "story": "s-seahawks-rout-cowboys-36-10-charbonnet-barner",
        "photo": {"file": "assets/ig-photos/seahawks-charbonnet-cowboys-2026-12-07.jpg", "credit": "Photo: Seattle Seahawks"},
        "focus": (0.5, 0.0),
        "kicker": "Monday Night Football",
        "stats": [
            ("5 for 5", "Seattle scored on every first-half drive"),
            ("111", "Rushing yards and 2 TDs for Charbonnet"),
            ("208", "Seahawks rushing yards on the night"),
        ],
        "caption": (
            "Ballgame by halftime. The Seahawks scored on all five first-half possessions and ran over the Cowboys "
            "36-10 on Monday Night Football. Zach Charbonnet had 111 yards and two touchdowns, and AJ Barner scored "
            "twice on tush pushes.\n\n"
            "Seattle ran for 208 yards and four touchdowns, its first four-TD night on the ground since 2014. The "
            "defense forced a Dak Prescott fumble and picked him off twice. Seattle (7-5) hosts the Giants on Sunday; "
            "Dallas (5-8) has lost three of four.\n\n"
            "Full story from Sports Unc: link in bio.\n\n"
            "#seahawks #cowboys #mnf #nfl #sportsunc"
        ),
    },
    {
        "paper": "news",
        "story": "s-supreme-court-arizona-proof-of-citizenship-voter-laws",
        "kicker": "Supreme Court",
        "stats": [
            ("2", "Arizona laws before the Court"),
            ("90 days", "Before an election: when voter purges are barred"),
            ("21.3M", "Americans who can't readily prove citizenship"),
        ],
        "caption": (
            "The Supreme Court hears arguments today on two 2022 Arizona laws: one requires documentary proof of "
            "citizenship to register with the state's form, the other orders monthly citizenship checks of voter "
            "rolls, even in the 90 days before an election.\n\n"
            "Lower courts said they break the 1993 National Voter Registration Act. Republicans defending them say "
            "states set voter eligibility. Noncitizen voting in federal elections is already illegal; a 2025 study "
            "estimated 21.3 million Americans can't readily show proof of citizenship.\n\n"
            "Full story from News Unc: link in bio.\n\n"
            "#supremecourt #votingrights #arizona #elections #newsunc"
        ),
    },
    {
        "paper": "game",
        "story": "s-gta-vi-update-1-003-001-mission-fixes-heat-haze-autosaves",
        "kicker": "Patch",
        "stats": [
            ("3", "Story missions unstuck"),
            ("~600MB", "Download on PS5 (1.77GB on Xbox)"),
            ("3rd", "Patch since the Nov. 19 launch"),
        ],
        "caption": (
            "Stuck on a GTA VI mission? Go back in. Update 1.003.001 is out today and fixes three missions that "
            "could stop you cold: Fully Catered, Power Play and The Cartel Heist.\n\n"
            "It also fixes autosaves, the shimmering heat haze, invisible player models and getting stuck in "
            "Joey's Mod Shop. It's about 600MB on PS5 and 1.77GB on Xbox. No new content, just fewer walls "
            "between you and the credits.\n\n"
            "Full story from Game Unc: link in bio.\n\n"
            "#gta6 #gtavi #rockstargames #gaming #gameunc"
        ),
    },
    {
        "paper": "finance",
        "story": "s-fed-december-2026-meeting-begins-hike-expected",
        "kicker": "Rates",
        "stats": [
            ("29 of 29", "Forecasters in a CNBC survey expect a hike"),
            ("2 p.m. ET", "Wednesday: the Fed's decision"),
            ("$311", "A year more on $10K at 3.50% vs. 0.39%"),
        ],
        "caption": (
            "The Fed's last meeting of 2026 started today, and a rate increase is widely expected Wednesday at "
            "2 p.m. Eastern. All 29 forecasters in a CNBC survey expect a quarter-point hike, lifting the target "
            "range from 3.75%-4.00% to 4.00%-4.25%.\n\n"
            "What it means for you: card rates usually follow within a billing cycle or two, but a quarter point "
            "adds only about $15 a year on a $6,000 balance. Savers can gain: $10,000 at 3.50% instead of the "
            "0.39% national average earns about $311 more a year. Not financial advice.\n\n"
            "Full story from Finance Unc: link in bio.\n\n"
            "#federalreserve #interestrates #savings #personalfinance #financeunc"
        ),
    },
    {
        "paper": "drip",
        "story": "s-adidas-rick-owens-mastodon-pro-10y",
        "kicker": "Drop alert",
        "headline": "adidas by Rick Owens Brings Back the Mastodon for Its 10th Birthday",
        "stats": [
            ("Dec. 10", "Drops Thursday on CONFIRMED"),
            ("1,000", "Numbered pairs worldwide"),
            ("2016", "The year the Mastodon debuted"),
        ],
        "caption": (
            "The Mastodon turns 10. adidas by Rick Owens is dropping the MSTDN PRO 10Y on Thursday, Dec. 10 on adidas "
            "CONFIRMED and Rick Owens' webstore, and it's 1,000 individually numbered pairs for the whole planet.\n\n"
            "Same blueprint as 2016: adidas' Pro Model blown up with that thick sole and premium leather, in black "
            "and cream. Price TBA. If it's been on your grail list for a decade, Thursday is the day fr. Retail "
            "first, resale is a trap.\n\n"
            "Full story from Drip Unc: link in bio.\n\n"
            "#rickowens #adidas #mastodon #sneakers #dripunc"
        ),
    },
    {
        "paper": "fashion",
        "story": "s-coach-chelsea-brooklyn-it-bags-deal-check",
        "kicker": "Bags",
        "headline": "Coach's Chelsea and Brooklyn: The It-Bags Under $500, and Whether to Wait for a Sale",
        "stats": [
            ("$325", "Chelsea 30, our pick"),
            ("$295", "Brooklyn 28 in suede"),
            ("+16%", "Coach's revenue last quarter"),
        ],
        "caption": (
            "Coach is having the year luxury houses want, and two bags are doing the work: the Chelsea, a neat flap "
            "shoulder bag, and the Brooklyn, a slouchy hobo. Both are under $500 on Coach's site.\n\n"
            "Our take: the Chelsea 30 at $325 is the better buy, structured and an everyday size. Get the Brooklyn "
            "only if you like a bag that slumps a little. Neither is on sale right now, and don't pay a reseller "
            "more than $425 for a sold-out Chelsea 36. Wait for a restock.\n\n"
            "Full story from Fashion Aunt: link in bio.\n\n"
            "#coach #coachbag #handbags #itbag #fashionaunt"
        ),
    },
    {
        "paper": "casa",
        "story": "pinterest-predicts-2027-home-trends-room-service-palazzo-pop-ancient-abodes",
        "kicker": "Trends",
        "headline": "Pinterest Predicts 2027: Hotel-Style Bedrooms, Italian Maximalism and Plaster Walls",
        "stats": [
            ("+220%", "Saves of \"bedside carafe\""),
            ("+290%", "Saves of fringed velvet pillows"),
            ("+320%", "Searches for \"rust patina\""),
        ],
        "caption": (
            "Pinterest's 2027 predictions are out, and the home trends are about real life: Room Service (your "
            "favorite hotel stay, at home), Palazzo Pop (Italian maximalism in jewel tones) and Ancient Abodes "
            "(raw plaster, stone and patina).\n\n"
            "Easiest win: make the bed like a good hotel, with crisp white sheets, two layers of pillows and a "
            "folded throw, then add a tray for your rings and a glass carafe. For Palazzo Pop, start with one "
            "piece of colored glass and a fringed velvet pillow.\n\n"
            "Full story from Casa Aunt: link in bio.\n\n"
            "#pinterestpredicts #hometrends #bedroomdecor #interiordesign #casaaunt"
        ),
    },
]


# ------------------------------------------------------------------- helpers
def slugify(text, maxlen=72):
    """Same as the papers' build.py, so the links match the story pages."""
    text = unicodedata.normalize("NFKD", str(text))
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if len(text) > maxlen:
        cut = text[:maxlen].rsplit("-", 1)[0]
        text = cut or text[:maxlen]
    return text or "untitled"


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight is not None:
        f.set_variation_by_axes([weight, min(60, max(8, size * 0.75))])
    return f


def barlow(size, weight="ExtraBold"):
    return font(f"BarlowCondensed-{weight}.ttf", size)


def serif(size, weight=400):
    return font("SourceSerif4-Variable.ttf", size, weight)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def wrap(text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if f.getlength(trial) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def edition_dir(paper):
    p = PAPERS[paper]
    sub = "_source/content/editions" if p.get("source") == "fashion" else "content/editions"
    return WORKSPACE / p["repo"] / sub


def edition_files(paper, date):
    """Every edition file a paper has for a date (morning, -pm, ...), newest name first."""
    return sorted(edition_dir(paper).glob(f"{date}*.json"), reverse=True)


def find_edition(paper, date=None):
    date = date or DATE
    p = PAPERS[paper]
    if p.get("_edition"):
        return p["_edition"]
    d = edition_dir(paper)
    for name in (f"{date}-{paper}.json", f"{date}.json"):
        if (d / name).exists():
            return d / name
    return None


def _drip_urls(repo):
    """Drip Unc's build.py: slug cut at 80 characters, numbered across all editions, newest file first."""
    def sl(t):
        t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower().replace("&", " and ")
        return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:80].rstrip("-")
    urls, seen = {}, set()
    for f in sorted((repo / "content" / "editions").glob("*.json"), reverse=True):
        for st in json.loads(f.read_text(encoding="utf-8"))["stories"]:
            cat, slug = sl(st["kicker"]), sl(st["headline"])
            url, n = f"/{cat}/{slug}/", 2
            while url in seen:
                url, n = f"/{cat}/{slug}-{n}/", n + 1
            seen.add(url)
            urls.setdefault(st["id"], url)
    return urls


def _photo_file(repo, src):
    src = str(src or "").lstrip("/")
    if not src:
        return None
    for cand in (repo / src, repo / "assets" / src, repo / "public" / "assets" / src, repo / "public" / src):
        if cand.is_file():
            return cand
    return None


def stories_from_edition(paper, path):
    """A paper's stories from one edition file, in a common shape: id, kicker, eyebrow, slot,
    headline, deck, body, image {src, credit, alt}, creator, status, _url, _photo (file or None)."""
    p = PAPERS[paper]
    repo = WORKSPACE / p["repo"]
    raw = json.loads(path.read_text(encoding="utf-8"))["stories"]
    drip = _drip_urls(repo) if p.get("urls") == "drip" else None
    fashion_secs = None
    if p.get("source") == "fashion":
        site = json.loads((repo / "_source" / "site.json").read_text(encoding="utf-8"))
        fashion_secs = {x["name"]: x["slug"] for x in site["sections"]}
    out, seen = [], set()
    for st in raw:
        s = dict(st)
        if isinstance(s.get("image"), str):  # Fashion Aunt keeps credit and alt beside the path
            credit = s.get("image_credit") or ""
            i = credit.find("Photo:")
            if i > 0:  # "Milan's Galleria... Photo: X / Unsplash": keep the credit, note a stand-in
                credit = ("Stand-in photo: " if re.search(r"stand-in|^not the", credit, re.I) else "Photo: ") + credit[i + 6:].strip()
            s["image"] = {"src": s["image"], "credit": credit, "alt": s.get("image_alt", "")}
        s["image"] = dict(s.get("image") or {})
        if drip is not None:
            path_ = drip.get(s["id"], "/")
        elif fashion_secs is not None:
            path_ = f"/{fashion_secs.get(s.get('kicker'), slugify(s.get('kicker') or ''))}/{re.sub(r'^[sdbw]-', '', s['id'])}/"
        else:  # the original six: slugs rebuilt in edition order, as their build.py does
            section = slugify(s.get("kicker") or "")
            base = slugify(s.get("headline", s.get("id", "")))
            slug, n = base, 2
            while (section, slug) in seen:
                slug, n = f"{base}-{n}", n + 1
            seen.add((section, slug))
            path_ = f"/{section}/{slug}/"
        s["_url"] = p["url"] + path_
        s["_photo"] = _photo_file(repo, s["image"].get("src"))
        out.append(s)
    return out


def _casa_module():
    import importlib.util
    build = WORKSPACE / PAPERS["casa"]["repo"] / "_build"
    sys.path.insert(0, str(build))
    try:
        spec = importlib.util.spec_from_file_location("casa_content", build / "content.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(build))
    return mod


def stories_casa():
    """Casa Aunt's stories from _build/content.py, newest first, with the image file names its
    build.py gives them (plan_images: first story by date to use a key names the file)."""
    C = _casa_module()
    repo = WORKSPACE / PAPERS["casa"]["repo"]
    imgfile = {}
    for s in sorted(C.STORIES, key=lambda s: s["date"]):
        for k in (s["img"], s.get("thumb")):
            if k and k not in imgfile:
                short = "-".join(re.sub(r"[^a-z0-9]+", "-", s["slug"]).strip("-").split("-")[:5])
                imgfile[k] = f"{s['date']}-casaaunt-{short}" + ("" if k == s["img"] else f"-{k}")
    out = []
    for s in sorted(C.STORIES, key=lambda s: (s["date"], s.get("updated", "")), reverse=True):
        credit = s.get("credit", "Unsplash") or ""  # same default the site prints under the photo
        if credit and not re.match(r"(photo|image|art|map|file photo)\b", credit, re.I):
            credit = "Photo: " + credit
        body = s.get("body") or []
        out.append({"id": s["slug"], "kicker": s.get("kicker"), "headline": s["title"], "deck": s.get("dek"),
                    "date": s["date"], "news": bool(s.get("news")), "slot": "lead" if s.get("lead") else None,
                    "body": [re.sub(r"<[^>]+>", "", x) for x in (body if isinstance(body, list) else [body])],
                    "image": {"src": imgfile.get(s["img"], ""), "credit": credit, "alt": s.get("alt", "")},
                    "_url": f"{PAPERS['casa']['url']}/{s['sec']}/{s['slug']}/",
                    "_photo": (repo / "assets" / "media" / f"{imgfile[s['img']]}.jpg") if s.get("img") in imgfile else None})
    return out


def stories_for(paper, date=None, edition=None):
    """Every story a paper has for a date (or a named edition file), in the common shape."""
    if PAPERS[paper].get("source") == "casa":
        return stories_casa()
    path = edition_dir(paper) / edition if edition else find_edition(paper, date)
    return stories_from_edition(paper, path) if path else []


def post_key(post):
    """File name and published.json key for a post: the paper, or "key" when a paper has a second post that day."""
    return post.get("key") or post["paper"]


def load_story(post):
    paper = post["paper"]
    stories = stories_for(paper, DATE, post.get("edition"))
    if not stories:
        sys.exit(f"{paper}: no edition for {DATE} in {edition_dir(paper)}")
    found = next((dict(s) for s in stories if s.get("id") == post["story"]), None)
    if not found:
        sys.exit(f"{paper}: story {post['story']} not found")
    if post.get("photo"):  # a licensed photo picked for the post, kept in this repo
        photo = HERE / post["photo"]["file"]
        if not photo.exists():
            sys.exit(f"{paper}: photo file not found: {photo}")
        found["image"] = dict(found.get("image") or {}, credit=post["photo"]["credit"])
        found["_photo"] = photo
        return found
    img = found.get("image") or {}
    src = str(img.get("src", ""))
    if not src or found.get("creator") or re.search(r"youtu|ytimg|tiktok|instagram|vimeo", src, re.I):
        sys.exit(f"{paper}: {post['story']} has no usable photo (creator video stills are not allowed)")
    if not img.get("credit"):
        sys.exit(f"{paper}: {post['story']} photo has no credit")
    if not found.get("_photo") or not Path(found["_photo"]).exists():
        sys.exit(f"{paper}: photo file not found: {src}")
    return found


def render_logo(paper, height):
    p = PAPERS[paper]
    svg = (WORKSPACE / p["logo"]).read_text(encoding="utf-8")
    colours = {"ink": p["ink"], "meta": p["meta"], "bg": p["card"], "brand": p["accent"], "closed": p["accent"]}
    svg = re.sub(r"var\(--([a-z0-9-]+)(?:\s*,\s*([^)]+))?\)",
                 lambda m: colours.get(m.group(1)) or (m.group(2) or "#000").strip(), svg)
    if "xmlns=" not in svg[:400]:
        svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    png = resvg_py.svg_to_bytes(svg_string=svg, height=height * 2, font_dirs=[str(FONTS)])
    im = Image.open(io.BytesIO(bytes(png))).convert("RGBA")
    im = im.crop(im.getbbox())  # trim the logo's own margins so every paper lines up
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


# -------------------------------------------------------------------- render
def render(post, story):
    p = PAPERS[post["paper"]]
    ink, meta, accent = hex_rgb(p["ink"]), hex_rgb(p["meta"]), hex_rgb(p["accent"])
    canvas = Image.new("RGB", (W, H), hex_rgb(p["card"]))
    draw = ImageDraw.Draw(canvas)

    # photo, cropped to fill the top band
    photo = ImageOps.exif_transpose(Image.open(story["_photo"])).convert("RGB")
    photo = ImageOps.fit(photo, (W, PHOTO_H), Image.LANCZOS, centering=post.get("focus", (0.5, 0.5)))
    canvas.paste(photo, (0, 0))
    draw.rectangle([0, PHOTO_H, W, PHOTO_H + 10], fill=accent)

    # photo credit, on the photo
    credit = story["image"]["credit"]
    cf = serif(19, 500)
    while cf.getlength(credit) > W - 80 and cf.size > 13:
        cf = serif(cf.size - 1, 500)
    tw = cf.getlength(credit)
    box = [W - 24 - tw - 28, PHOTO_H - 24 - 38, W - 24, PHOTO_H - 24]
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rounded_rectangle(box, radius=8, fill=(0, 0, 0, 150))
    canvas.paste(overlay, (0, 0), overlay)
    draw = ImageDraw.Draw(canvas)
    draw.text((box[0] + 14, (box[1] + box[3]) / 2), credit, font=cf, fill=(255, 255, 255), anchor="lm")

    # footer first, so the text above knows how much room it has
    logo_h = 72
    foot_top = H - 58 - logo_h
    xtop, xh = p.get("xband", (0.0, 0.58))
    logo = render_logo(post["paper"], round(42 / xh))  # lowercase letters 42 px tall
    logo_y = round(foot_top + logo_h / 2 - (xtop + xh / 2) * logo.height)
    draw.line([PAD, foot_top - 30, W - PAD, foot_top - 30], fill=hex_rgb(p["edge"]), width=2)
    canvas.paste(logo, (PAD, logo_y), logo)
    ff = barlow(36, "Bold")
    cta = "Full story: link in bio"
    draw.text((W - PAD, foot_top + logo_h / 2), cta, font=ff, fill=ink, anchor="rm")
    draw.line([W - PAD - ff.getlength(cta), foot_top + logo_h / 2 + 24, W - PAD, foot_top + logo_h / 2 + 24],
              fill=accent, width=4)

    # stats: three columns above the footer
    col_gap = 36
    col_w = (W - 2 * PAD - 2 * col_gap) / 3
    lf = serif(23, 450)
    label_lines = [wrap(lab, lf, col_w) for _, lab in post["stats"]]
    if max(len(x) for x in label_lines) > 3:
        lf = serif(21, 450)
        label_lines = [wrap(lab, lf, col_w) for _, lab in post["stats"]]
    num_size = 84
    while any(barlow(num_size).getlength(v) > col_w for v, _ in post["stats"]):
        num_size -= 2
    nf = barlow(num_size)
    label_lh = round(lf.size * 1.3)
    stats_h = num_size + 14 + label_lh * max(len(x) for x in label_lines)

    # kicker and headline: fit the headline in what's left, then centre the
    # kicker + headline + stats block between the photo and the footer
    area_top, area_bottom = PHOTO_H + 10, foot_top - 30
    kick_h, gap = 22 + 24, 44  # kicker cap height + space under it; headline-to-stats gap
    room = area_bottom - area_top - 2 * 40 - kick_h - gap - stats_h
    head = post.get("headline") or story["headline"]
    for size in range(84, 47, -2):
        hf = barlow(size)
        lines = wrap(head, hf, W - 2 * PAD)
        lh = round(size * 1.02)
        if len(lines) <= 4 and lh * len(lines) <= room:
            break
    else:
        sys.exit(f"{post['paper']}: headline does not fit; shorten it with \"headline\"")
    head_h = lh * len(lines)
    spare = room - head_h
    ky = area_top + 40 + 24 + spare // 2  # kicker baseline
    hy = ky + 22
    stats_top = hy + head_h + gap

    kicker = (post.get("kicker") or story.get("eyebrow") or story.get("kicker") or "").upper()
    kf = barlow(34, "Bold")
    x = PAD
    for ch in kicker:  # letter-spaced
        draw.text((x, ky), ch, font=kf, fill=accent, anchor="ls")
        x += kf.getlength(ch) + 2.5
    for j, line in enumerate(lines):
        draw.text((PAD, hy + j * lh), line, font=hf, fill=ink, anchor="la")

    for i, ((value, _), lines_) in enumerate(zip(post["stats"], label_lines)):
        x = PAD + i * (col_w + col_gap)
        if i:
            draw.line([x - col_gap / 2, stats_top + 6, x - col_gap / 2, stats_top + stats_h], fill=hex_rgb(p["edge"]), width=2)
        draw.text((x, stats_top), value, font=nf, fill=accent, anchor="la")
        for j, line in enumerate(lines_):
            draw.text((x, stats_top + num_size + 14 + j * label_lh), line, font=lf, fill=meta, anchor="la")
    return canvas


# ---------------------------------------------------------------------- page
PAGE = """<!doctype html>
<html lang="en">
<head>
<script>/* Analytics counts only real readers on the live site: not test copies (pages.dev), automated browsers, or a browser opted out with ?notrack=1 (undo with ?notrack=0). */(function(){{try{{var q=location.search,h=location.hostname,k='uncs:notrack';if(/[?&]notrack=1/.test(q))localStorage.setItem(k,'1');if(/[?&]notrack=0/.test(q))localStorage.removeItem(k);if(h.indexOf('www.')!==0||/pages[.]dev$/.test(h)||navigator.webdriver||localStorage.getItem(k)==='1'){{['G-58Z1QHH028','G-JT9N4QN4FG'].forEach(function(i){{window['ga-disable-'+i]=true;}});window.uncsNoTrack=true;}}}}catch(e){{}}}})();</script>
<meta charset="utf-8">
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','GTM-M87KMXHP');</script>
<!-- End Google Tag Manager -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-JT9N4QN4FG"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-JT9N4QN4FG');gtag('config','G-58Z1QHH028');</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uncs Group on Instagram: the stories we've posted</title>
<meta name="description" content="Every story Uncs Group has posted on Instagram, newest first. Tap a post to read the full story on News Unc, Outdoor Unc, Finance Unc, Sports Unc, Game Unc or Fun Unc.">
<link rel="canonical" href="https://www.uncsgroup.com/ig/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Uncs Group">
<meta property="og:title" content="Uncs Group on Instagram">
<meta property="og:url" content="https://www.uncsgroup.com/ig/">
<meta property="og:image" content="https://www.uncsgroup.com/assets/og.png">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap" rel="stylesheet">
<style>
:root{{--page:#fafaf8;--ink:#16181b;--meta:#5b6068;--rule:#d9dbde;
  --display:"Barlow Condensed","Arial Narrow",Arial,sans-serif;--serif:"Source Serif 4",Georgia,serif}}
*{{box-sizing:border-box}}
html,body{{margin:0;background:var(--page);color:var(--ink)}}
body{{font-family:var(--serif);font-size:17px;line-height:1.5}}
a{{color:inherit}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 clamp(16px,4vw,40px)}}
.top{{padding:28px 0 20px;border-bottom:1px solid var(--rule);display:flex;align-items:center;gap:16px;flex-wrap:wrap}}
.top img{{width:min(260px,62vw);height:auto;display:block}}
.top p{{margin:0;color:var(--meta);font-size:15px;flex:1 1 220px}}
h2{{font-family:var(--display);font-weight:700;font-size:22px;letter-spacing:.04em;text-transform:uppercase;
  color:var(--meta);margin:30px 0 14px}}
.grid{{list-style:none;margin:0;padding:0;display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr))}}
.post a{{display:block;text-decoration:none;border-radius:8px;overflow:hidden;border:1px solid var(--rule);
  border-top:5px solid var(--accent);background:var(--page)}}
.post a:focus-visible{{outline:3px solid var(--accent);outline-offset:3px}}
.post img{{display:block;width:100%;height:auto;aspect-ratio:4/5}}
.post .go{{display:flex;justify-content:space-between;gap:12px;padding:12px 14px;font-family:var(--display);
  font-weight:700;font-size:19px;letter-spacing:.02em}}
.post .go span:last-child{{color:var(--accent);white-space:nowrap}}
.post a:hover .go span:first-child{{text-decoration:underline;text-decoration-color:var(--accent);text-decoration-thickness:3px}}
.foot{{border-top:1px solid var(--rule);margin-top:40px;padding:20px 0 32px;color:var(--meta);font-size:14px}}
</style>
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-M87KMXHP" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<div class="wrap">
<header class="top">
  <a href="/"><img src="/assets/brand/uncsgroup-wordmark.svg" alt="Uncs Group" width="575" height="65"></a>
  <p>The stories from our Instagram, newest first. Tap one to read it.</p>
</header>
<main>
{days}
</main>
<footer class="foot">Photo credits are on each image. <a href="/">All six Uncs Group papers</a>.</footer>
</div>
</body>
</html>
"""


def nice_date(d):
    from datetime import date
    y, m, dd = map(int, d.split("-"))
    dt = date(y, m, dd)
    return f"{dt.strftime('%A, %B')} {dd}, {y}"


def image_version(name):
    """?v=<content hash>, so browsers fetch an image again when it is re-rendered (the site caches them for hours)."""
    f = Path(__file__).resolve().parent / "public" / "ig" / name
    return f"?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}" if f.exists() else ""


def build_page(posts):
    days, by_day = [], {}
    for p in posts:
        by_day.setdefault(p["date"], []).append(p)
    first = True
    for d in sorted(by_day, reverse=True):
        items = []
        for p in by_day[d]:
            loading = "eager" if first else "lazy"
            first = False
            items.append(
                f'<li class="post" style="--accent:{p["accent"]}"><a href="{html.escape(p["url"])}">'
                f'<img src="/ig/{html.escape(p["image"])}{image_version(p["image"])}" alt="{html.escape(p["alt"])}" width="1080" height="1350" loading="{loading}">'
                f'<span class="go"><span>{html.escape(p["paper_name"])}</span><span>Read the story</span></span></a></li>')
        days.append(f'<section><h2>{nice_date(d)}</h2>\n<ul class="grid">\n' + "\n".join(items) + "\n</ul></section>")
    return PAGE.format(days="\n".join(days))


# ---------------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CAPTIONS.mkdir(exist_ok=True)
    manifest = OUT / "posts.json"
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else []
    old = [p for p in old if p["date"] != DATE]

    new, md = [], [f"# Instagram captions, {nice_date(DATE)}\n"]
    for i, post in enumerate(POSTS):
        assert len(post["stats"]) == 3, f"{post['paper']}: needs exactly three stats"
        story = load_story(post)
        img = render(post, story)
        name = f"{DATE}-{post_key(post)}.jpg"
        img.save(OUT / name, "JPEG", quality=88, optimize=True, progressive=True)
        p = PAPERS[post["paper"]]
        head = post.get("headline") or story["headline"]
        new.append({"date": DATE, "order": i, "paper": post["paper"], "paper_name": p["name"],
                    "accent": p["accent"], "story": post["story"], "headline": head,
                    "url": story["_url"], "image": name,
                    "alt": f"{p['name']}: {head}. Photo: {story['image'].get('alt', '')}".strip(),
                    "credit": story["image"]["credit"]})
        md.append(f"## {i + 1}. {p['name']}: {head}\n\nImage: `public/ig/{name}`  \nStory: {story['_url']}\n\n"
                  f"```\n{full_caption(post, story)}\n```\n")
        print(f"  {name}  ->  {story['_url']}")

    # POSTS is the order you post them in, so the last one is the newest: show it first
    posts = sorted(new + old, key=lambda p: (p["date"], p["order"]), reverse=True)
    manifest.write_text(json.dumps(posts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "index.html").write_text(build_page(posts), encoding="utf-8")
    (CAPTIONS / f"{DATE}.md").write_text("\n".join(md), encoding="utf-8")
    print(f"  public/ig/index.html ({len(posts)} posts), captions/{DATE}.md")


def full_caption(post, story):
    return f"{post['caption']}\n\n{story['image']['credit']}"


# ------------------------------------------------------------------ publish
# Posts the day's images to Instagram through Meta's official Graph API.
# Needs, in the environment (never in this file):
#   IG_ACCESS_TOKEN   a token with instagram_business_content_publish (Instagram
#                     login, starts "IG...") or instagram_content_publish (Facebook login)
#   IG_USER_ID        optional; looked up from the token if missing
# Images are fetched by Instagram from www.uncsgroup.com/ig/, so commit and push first.
import os
import time
import urllib.error
import urllib.parse
import urllib.request

SITE_IG = "https://www.uncsgroup.com/ig/"
PUBLISHED = HERE / "captions" / "published.json"  # what has gone out, so nothing posts twice


def graph(method, path, token, **params):
    host = "graph.instagram.com" if token.startswith("IG") else "graph.facebook.com"
    version = os.environ.get("IG_GRAPH_VERSION", "v23.0")
    params["access_token"] = token
    data = urllib.parse.urlencode(params).encode()
    url = f"https://{host}/{version}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("User-Agent", "uncsgroup-make-posts")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        sys.exit(f"Instagram API error on {path}: {e.code} {body.replace(token, '<token>')}")


def ig_user_id(token):
    if os.environ.get("IG_USER_ID"):
        return os.environ["IG_USER_ID"]
    if token.startswith("IG"):
        me = graph("GET", "me", token, fields="user_id,username")
        print(f"  Instagram account: @{me.get('username')}")
        return me["user_id"]
    pages = graph("GET", "me/accounts", token, fields="name,instagram_business_account{id,username}")
    for pg in pages.get("data", []):
        acct = pg.get("instagram_business_account")
        if acct:
            print(f"  Instagram account: @{acct.get('username')} (via Page {pg.get('name')})")
            return acct["id"]
    sys.exit("No Instagram professional account is linked to this token's Facebook Pages.")


def wait_ready(container, token):
    for _ in range(30):
        st = graph("GET", container, token, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram could not process {container}: {st}")
        time.sleep(5)
    sys.exit(f"Instagram still processing {container} after 150s; try again later.")


def publish(go, carousel):
    items = []
    for post in POSTS:
        story = load_story(post)
        name = f"{DATE}-{post_key(post)}.jpg"
        local = OUT / name
        url = SITE_IG + name
        try:
            # Cloudflare turns away Python's default user agent
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0 (compatible; uncsgroup-make-posts)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                live = int(r.headers.get("Content-Length") or -1)
        except urllib.error.URLError as e:
            sys.exit(f"{url} is not live ({e}); commit and push first.")
        if live not in (-1, local.stat().st_size):
            sys.exit(f"{url} on the site differs from public/ig/{name}; push the latest images first.")
        items.append((post, story, url))

    done = json.loads(PUBLISHED.read_text(encoding="utf-8")) if PUBLISHED.exists() else {}
    already = done.get(DATE, {})
    todo = [(p, s, u) for p, s, u in items if post_key(p) not in already and not (carousel and already)]
    if not todo:
        print(f"  Nothing to post: {DATE} is already on Instagram ({', '.join(already)}).")
        return

    print(f"  {'One carousel of' if carousel else 'Separate posts for'} {len(todo)} image(s), in this order:")
    for p, s, u in todo:
        print(f"   - {PAPERS[p['paper']]['name']}: {u}")
    if carousel:
        print("  Carousel caption: the first post's caption, then a line for each of the others.")
    if not go:
        print("  Dry run: nothing posted. Add --go to post for real.")
        return

    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not token:
        sys.exit("Set IG_ACCESS_TOKEN first (see README: Posting to Instagram).")
    uid = ig_user_id(token)
    limit = graph("GET", f"{uid}/content_publishing_limit", token, fields="quota_usage,config")
    print(f"  Publishing limit: {json.dumps(limit.get('data', limit))}")

    def record(paper, media_id):
        done.setdefault(DATE, {})[paper] = media_id
        PUBLISHED.write_text(json.dumps(done, indent=1) + "\n", encoding="utf-8")

    if carousel:
        children = []
        for p, s, u in todo:
            c = graph("POST", f"{uid}/media", token, image_url=u, is_carousel_item="true")["id"]
            wait_ready(c, token)
            children.append(c)
        first_post, first_story, _ = todo[0]
        others = "\n".join(f"{i + 2}. {PAPERS[p['paper']]['name']}: {p.get('headline') or s['headline']}"
                           for i, (p, s, _) in enumerate(todo[1:]))
        credits = "\n".join(f"{PAPERS[p['paper']]['name']}: {s['image']['credit']}" for p, s, _ in todo)
        caption = f"{first_post['caption']}\n\nAlso today:\n{others}\n\n{credits}"
        c = graph("POST", f"{uid}/media", token, media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
        wait_ready(c, token)
        media = graph("POST", f"{uid}/media_publish", token, creation_id=c)["id"]
        for p, _, _ in todo:
            record(post_key(p), media)
        print(f"  Posted carousel: media id {media}")
        return

    for p, s, u in todo:
        c = graph("POST", f"{uid}/media", token, image_url=u, caption=full_caption(p, s))["id"]
        wait_ready(c, token)
        media = graph("POST", f"{uid}/media_publish", token, creation_id=c)["id"]
        record(post_key(p), media)
        print(f"  Posted {PAPERS[p['paper']]['name']}: media id {media}")
        time.sleep(3)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true",
                    help="post today's images to Instagram instead of rendering (a dry run unless --go)")
    ap.add_argument("--go", action="store_true", help="with --publish: really post")
    ap.add_argument("--carousel", action="store_true", help="with --publish: one carousel post instead of six")
    args = ap.parse_args()
    if args.publish:
        publish(args.go, args.carousel)
    else:
        main()
