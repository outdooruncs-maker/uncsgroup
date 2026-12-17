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
DATE = "2026-12-17"

# One entry per paper, in the order you'll post them (the page shows the last one first).
# "story" is the id in that paper's edition file.
# Optional: "key" for a paper's second post that day (file name and published.json key),
# "kicker" / "headline" to override the story's own, "focus" (x, y from
# 0 to 1) to choose which part of the photo survives the crop, "edition" to pick a
# file other than content/editions/<DATE>-<paper>.json or <DATE>.json.
POSTS = [
    {
        "paper": "outdoor",
        "story": "s-nps-firearms-allowed-public-areas-park-visitor-centers",
        "kicker": "Public land",
        "headline": "National Parks Now Allow Lawfully Carried Guns in Visitor Centers",
        "stats": [
            ("Dec. 16", "Park Service page updated"),
            ("2010", "Since carry was allowed on park land"),
            ("0", "Change to the no-shooting rule"),
        ],
        "fb_hook": "A rule change at national parks: lawful gun carriers can now walk into visitor center lobbies.",
        "fb_time": "09:00",
        "caption": (
            "One rule change to know before your next park trip. Visitors who lawfully carry a firearm may now enter "
            "public areas of National Park Service buildings, including visitor center lobbies, the Park Service says "
            "on its firearms page, updated Dec. 16. Employee offices and other restricted areas are still off limits.\n\n"
            "Everything else stays the same: follow federal, state and local gun laws, rules can change at a state "
            "line, and firing a gun in a park is still prohibited. Not sure about a building? Call the park ahead.\n\n"
            "Full story from Outdoor Unc: link in bio.\n\n"
            "#nationalparks #publiclands #nps #parkrules #outdoorunc"
        ),
    },
    {
        "paper": "fun",
        "story": "s-disneyland-new-entry-gates-scan-ticket-take-photo-app-upload",
        "kicker": "Theme parks",
        "headline": "Disneyland's Turnstiles Are Out: How the New Entry Gates Work",
        "stats": [
            ("2", "Parks getting the new gates"),
            ("1", "Photo per multi-day ticket"),
            ("0", "Gate photos if you upload in the app"),
        ],
        "fb_hook": "Disneyland just swapped its turnstiles for camera gates, and one app trick lets you skip the photo.",
        "fb_time": "17:00",
        "caption": (
            "The turnstiles are out. Disneyland Resort is putting new automated entry gates at both parks' main "
            "entrances, Disney said Dec. 16: scan your ticket, tap the camera icon for a photo, and the gate opens.\n\n"
            "Here's the move: upload your photo in the Disneyland app before your first visit and link it to your "
            "ticket or Magic Key, and you skip the photo at the gate. Multi-day ticket? You only do it once. Gates fit "
            "strollers, wheelchairs and ECVs.\n\n"
            "Full story from Fun Unc: link in bio.\n\n"
            "#disneyland #disneylandtips #californiaadventure #magickey #fununc"
        ),
    },
    {
        "paper": "sports",
        "story": "s-duke-beats-ucla-65-56-ends-41-game-winning-streak-crump",
        "kicker": "Women's hoops",
        "headline": "Streak Over: No. 16 Duke Ends UCLA's 41-Game Run, 65-56",
        "stats": [
            ("41", "Straight UCLA wins, snapped"),
            ("19", "Career-high points for Crump"),
            ("21", "UCLA turnovers"),
        ],
        "fb_hook": "UCLA hadn't lost in 41 games. Then No. 16 Duke showed up in Phoenix.",
        "fb_time": "09:30",
        "caption": (
            "Forty-one straight, done. No. 16 Duke beat defending champion UCLA 65-56 in Phoenix on Wednesday night, "
            "ending the 11th-longest winning streak in NCAA women's history.\n\n"
            "Aaliyah Crump hit 5 of 9 threes for a career-high 19, Duke led 40-21 at the half and turned 21 UCLA "
            "turnovers into 24 points. Next up Saturday in Las Vegas: Duke vs. No. 3 Texas, UCLA vs. No. 1 South "
            "Carolina. Big Saturday.\n\n"
            "Full story from Sports Unc: link in bio.\n\n"
            "#wbb #dukewbb #uclawbb #collegebasketball #sportsunc"
        ),
    },
    {
        "paper": "news",
        "story": "s-trump-vetoes-epstein-files-transparency-act-ii",
        "kicker": "Politics",
        "headline": "Trump Vetoes Second Epstein Files Bill; House Plans Override Vote",
        "stats": [
            ("419-4", "House vote on Dec. 1"),
            ("3rd", "Veto since January 2025"),
            ("2/3", "Needed in both chambers"),
        ],
        "fb_hook": "The Epstein files bill passed the House 419-4. Trump vetoed it, and the House votes on an override today.",
        "fb_time": "10:00",
        "caption": (
            "President Trump vetoed the second Epstein Files Transparency Act late Wednesday, minutes before it would "
            "have become law without his signature, CBS News and Axios reported. The House had passed it 419-4 and the "
            "Senate without objection.\n\n"
            "The bill would let survivors, members of Congress and state attorneys general sue the Justice Department "
            "over withheld records. Trump called it \"patently unconstitutional.\" Rep. Thomas Massie said the House "
            "would debate an override Thursday morning; it needs two-thirds in both chambers.\n\n"
            "Full story from News Unc: link in bio.\n\n"
            "#news #epsteinfiles #congress #veto #newsunc"
        ),
    },
    {
        "paper": "game",
        "story": "s-squadron-42-release-date-june-30-2027-pc",
        "kicker": "Release date",
        "headline": "Squadron 42 Lands June 30, 2027, 14 Years After Its Reveal",
        "stats": [
            ("June 30", "2027 release on PC"),
            ("2012", "Year it was announced"),
            ("VR", "Full support at launch"),
        ],
        "fb_hook": "Announced in 2012, Squadron 42 finally has a release date, with Mark Hamill and Gary Oldman.",
        "fb_time": "10:30",
        "caption": (
            "It has a date. Squadron 42, the single-player story game set in the Star Citizen universe, launches June "
            "30, 2027 on PC via Steam and RSI, Cloud Imperium Games announced Dec. 16. It was first revealed in October "
            "2012.\n\n"
            "You play a rookie in the UEE Navy: dogfights, on-foot combat and capital ships, with Mark Hamill, Gary "
            "Oldman, Gillian Anderson and Henry Cavill in the cast. Full VR support at launch; no price yet. Wishlist "
            "it, or wait and see?\n\n"
            "Full story from Game Unc: link in bio.\n\n"
            "#squadron42 #starcitizen #pcgaming #steam #gameunc"
        ),
    },
    {
        "paper": "finance",
        "story": "s-google-ftc-1-billion-childrens-privacy-gemini-schools",
        "kicker": "Consumer alert",
        "headline": "Google to Pay $1 Billion in FTC Children's Privacy Settlement",
        "stats": [
            ("$1B", "Largest COPPA settlement"),
            ("$170M", "YouTube's 2019 settlement"),
            ("13", "Age under which consent is required"),
        ],
        "fb_hook": "Google will pay $1 billion over letting kids under 13 use Gemini. Here's what parents can check now.",
        "fb_time": "12:00",
        "caption": (
            "A record for kids' privacy. Google will pay $1 billion to settle FTC allegations that it opened Gemini to "
            "children under 13 without parental permission, an FTC official told Reuters on Dec. 16. Fortune called it "
            "the largest settlement ever under the children's privacy law; YouTube's 2019 case was $170 million.\n\n"
            "What parents can do now: open Family Link, review which Google apps and AI features your child's account "
            "can use, and turn off anything you haven't approved. Schools get an AI-free Search option in the coming "
            "months. This is news, not investment or legal advice.\n\n"
            "Full story from Finance Unc: link in bio.\n\n"
            "#google #privacy #parenting #consumeralert #financeunc"
        ),
    },
    {
        "paper": "drip",
        "story": "s-street-souk-nike-air-force-1-slime-greens-dec-21",
        "kicker": "Sneakers",
        "headline": "Street Souk x Nike AF1 \"Slime Greens\" Hits SNKRS Dec. 21 for $130",
        "stats": [
            ("$130", "Retail on SNKRS"),
            ("Dec. 21", "U.S. drop date"),
            ("Lagos", "Where it drops first, Dec. 19"),
        ],
        "fb_hook": "Nike's first sneaker with Lagos' Street Souk drops at home first. The U.S. gets it Monday for $130.",
        "fb_time": "11:00",
        "caption": (
            "Lagos first, the world second. The Street Souk x Nike Air Force 1 Low \"Slime Greens\" debuts at the "
            "Street Souk convention in Lagos on Dec. 19, then hits SNKRS on Monday, Dec. 21 for $130, per Nike's "
            "SNKRS page.\n\n"
            "White croc-embossed leather, slime-green patent croc and a lizard mascot biting the Swoosh on the heel, "
            "co-designed by Street Souk's founders, siblings Ireti and Teezee Zaccheaus. Set the reminder, keep it "
            "retail, no cap.\n\n"
            "Full story from Drip Unc: link in bio.\n\n"
            "#nike #airforce1 #streetsouk #sneakers #dripunc"
        ),
    },
    {
        "paper": "fashion",
        "story": "s-armani-sells-15-percent-loreal-essilorluxottica-armani-family",
        "kicker": "News",
        "headline": "Armani Sells 15% of the House to L'Oréal, EssilorLuxottica and the Family",
        "stats": [
            ("15%", "Stake sold"),
            ("10%", "To L'Oréal, plus a board seat"),
            ("~€5.3B", "Reported company value"),
        ],
        "fb_hook": "For the first time, Giorgio Armani's company is selling a piece of itself. Here's who's buying.",
        "fb_time": "13:00",
        "caption": (
            "A first for the house. The Giorgio Armani foundation said Dec. 16 it is selling 15% of Giorgio Armani "
            "S.p.A.: 10% to L'Oréal with a board seat, 3% to the Armani heirs and 2% to EssilorLuxottica. Reuters put "
            "the deal at just under €800 million, valuing the company at about €5.3 billion; neither side confirmed "
            "that.\n\n"
            "Aunt's take: nothing changes in the stores this season. Your foundation, sunglasses and suit come from "
            "the same makers as last week. The deal is expected to close early in 2027.\n\n"
            "Full story from Fashion Aunt: link in bio.\n\n"
            "#armani #giorgioarmani #loreal #fashionnews #fashionaunt"
        ),
    },
    {
        "paper": "casa",
        "story": "plum-paint-2027-brinjal-222-amazon-soil-2115-30-how-to-use-smoky-plum",
        "kicker": "Paint",
        "headline": "Plum Is the Paint Color Designers Are Embracing for 2027",
        "stats": [
            ("2", "Smoky plums to know"),
            ("13.3", "LRV of Amazon Soil"),
            ("2 ft", "Sample square to test"),
        ],
        "fb_hook": "Designers say plum is the paint color for 2027. Here's how to try it without painting a whole room.",
        "fb_time": "15:00",
        "caption": (
            "Plum is having a moment. Designers told Homes & Gardens on Dec. 17 that a rich, smoky plum is more "
            "versatile than you'd think, and two paints lead: Farrow & Ball's Brinjal (No. 222) and Benjamin Moore's "
            "Amazon Soil (2115-30).\n\n"
            "Try it small first: paint built-ins, a door or an alcove, pair it with chartreuse, burnt orange or navy, "
            "and test a two-foot square in morning and evening light. With an LRV of 13.3, Amazon Soil reads deep and "
            "cozy.\n\n"
            "Full story from Casa Aunt: link in bio.\n\n"
            "#paintcolors #plum #interiordesign #homedecor #casaaunt"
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


# ------------------------------------------------------------ Facebook Page (from Dec. 11, 2026)
# Owner's call, Dec. 10, 2026, after looking at SFGATE's Page: on Facebook each paper gets a photo-first card
# (big photo, slim dark strip with a small logo and the headline), a one-line hook as the post text, and the
# story link as the Page's FIRST COMMENT ("Read more: <url>"), not in the post. The nine posts are scheduled
# across the day (FB_SLOTS, Los Angeles time) instead of all going up at once. Set "fb_hook" on each post
# (one curiosity line, no hashtags, no link); "fb_time" ("HH:MM") overrides its slot.
FB_W, FB_H = 1080, 1350
FB_SLOTS = ["07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "15:00", "17:00"]


def fb_time(post, i):
    return post.get("fb_time") or FB_SLOTS[i % len(FB_SLOTS)]


def fb_caption(post, story):
    return (post.get("fb_hook") or post.get("headline") or story["headline"]).strip()


def fb_comment(story):
    return f"Read more: {story['_url']}"


def render_fb(post, story):
    p = PAPERS[post["paper"]]
    accent = hex_rgb(p["accent"])
    head = post.get("headline") or story["headline"]
    # headline first, so the strip is exactly as tall as it needs
    for size in range(76, 47, -2):
        hf = barlow(size)
        lines = wrap(head, hf, FB_W - 2 * PAD)
        if len(lines) <= 3:
            break
    lh = round(hf.size * 1.04)
    chip_h = 64
    strip_h = 36 + chip_h + 26 + lh * len(lines) + 44
    photo_h = FB_H - strip_h
    canvas = Image.new("RGB", (FB_W, FB_H), (17, 17, 17))
    photo = ImageOps.exif_transpose(Image.open(story["_photo"])).convert("RGB")
    photo = ImageOps.fit(photo, (FB_W, photo_h), Image.LANCZOS, centering=post.get("focus", (0.5, 0.5)))
    canvas.paste(photo, (0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, photo_h, FB_W, photo_h + 6], fill=accent)

    # credit, small, bottom right of the photo
    credit = story["image"]["credit"]
    cf = serif(19, 500)
    while cf.getlength(credit) > FB_W - 80 and cf.size > 13:
        cf = serif(cf.size - 1, 500)
    tw = cf.getlength(credit)
    box = [FB_W - 20 - tw - 24, photo_h - 18 - 34, FB_W - 20, photo_h - 18]
    ov = Image.new("RGBA", (FB_W, FB_H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, radius=8, fill=(0, 0, 0, 150))
    canvas.paste(ov, (0, 0), ov)
    draw = ImageDraw.Draw(canvas)
    draw.text((box[0] + 12, (box[1] + box[3]) / 2), credit, font=cf, fill=(255, 255, 255), anchor="lm")

    # small logo chip, then the headline in white
    xtop, xh = p.get("xband", (0.0, 0.58))
    logo = render_logo(post["paper"], round(30 / xh))
    cy = photo_h + 6 + 30
    chip = [PAD - 16, cy, PAD + logo.width + 16, cy + chip_h]
    draw.rounded_rectangle(chip, radius=12, fill=hex_rgb(p["card"]))
    ly = round(cy + chip_h / 2 - (xtop + xh / 2) * logo.height)
    canvas.paste(logo, (PAD, ly), logo)
    hy = chip[3] + 26
    for j, line in enumerate(lines):
        draw.text((PAD, hy + j * lh), line, font=hf, fill=(255, 255, 255), anchor="la")
    return canvas


# ------------------------------------------------------------ carousel (@uncs_group)
# Since Dec. 10, 2026 (owner's call, Dec. 9): @uncs_group gets ONE carousel a day instead of nine posts.
# Slide 1 is the cover (render_cover), then every paper's card in POSTS order. The caption is
# carousel_caption(). Each paper's own .og account still gets its own card and caption.
EMOJI = {"news": "📰", "finance": "💰", "sports": "🏈", "outdoor": "🏕️", "game": "🎮", "fun": "✈️",
         "drip": "👟", "fashion": "💄", "casa": "🏡"}
HANDLE = {"outdoor": "@outdoorunc.og", "fun": "@fununc.og", "sports": "@sportsunc.og", "news": "@newsunc.og",
          "game": "@gameunc.og", "finance": "@financeunc.og", "drip": "@dripunc.og",
          "fashion": "@fashionaunt.og", "casa": "@casaaunt.og"}
GROUP_INK, GROUP_PAGE, GROUP_META, GROUP_RULE = "#16181b", "#fafaf8", "#5b6068", "#d9dbde"


def short_date(d):
    from datetime import date
    y, m, dd = map(int, d.split("-"))
    dt = date(y, m, dd)
    mon = dt.strftime("%b") + ("." if dt.strftime("%b") != "May" else "")
    return f"{dt.strftime('%A')}, {mon} {dd}"


def render_cover(items):
    """items: [(post, story)] in slide order. Returns the 1080x1350 cover slide."""
    canvas = Image.new("RGB", (W, H), hex_rgb(GROUP_PAGE))
    draw = ImageDraw.Draw(canvas)
    ink, meta, rule = hex_rgb(GROUP_INK), hex_rgb(GROUP_META), hex_rgb(GROUP_RULE)

    # Uncs Group wordmark
    svg = (HERE / "public" / "assets" / "brand" / "uncsgroup-wordmark.svg").read_text(encoding="utf-8")
    png = resvg_py.svg_to_bytes(svg_string=svg, height=140, font_dirs=[str(FONTS)])
    wm = Image.open(io.BytesIO(bytes(png))).convert("RGBA")
    wm = wm.crop(wm.getbbox())
    wm = wm.resize((620, round(wm.height * 620 / wm.width)), Image.LANCZOS)
    canvas.paste(wm, ((W - wm.width) // 2, 70), wm)
    y = 70 + wm.height + 34
    sub = f"{short_date(DATE).upper()}  ·  TODAY'S TOP STORY FROM EACH PAPER"
    sf = barlow(34, "Bold")
    draw.text((W / 2, y), sub, font=sf, fill=meta, anchor="ma")
    y += 34 + 34
    draw.line([PAD, y, W - PAD, y], fill=rule, width=2)

    # one row per paper: accent bar, wordmark, headline
    foot_h = 96
    row_h = (H - foot_h - y - 10) / len(items)
    logo_w = 250
    hx = PAD + 22 + logo_w + 28
    hw = W - PAD - hx
    for i, (post, story) in enumerate(items):
        p = PAPERS[post["paper"]]
        top = y + 10 + i * row_h
        mid = top + row_h / 2
        accent = hex_rgb(p["accent"])
        draw.rectangle([PAD, top + 14, PAD + 8, top + row_h - 14], fill=accent)
        xtop, xh = p.get("xband", (0.0, 0.58))
        logo = render_logo(post["paper"], round(24 / xh))  # lowercase letters 24 px tall on every logo
        if logo.width > logo_w:
            logo = logo.resize((logo_w, round(logo.height * logo_w / logo.width)), Image.LANCZOS)
        ly = round(mid - (xtop + xh / 2) * logo.height)
        canvas.paste(logo, (PAD + 22, ly), logo)
        head = post.get("headline") or story["headline"]
        for size in (34, 32, 30, 28):
            hf = barlow(size, "Bold")
            lines = wrap(head, hf, hw)
            if len(lines) <= 2:
                break
        if len(lines) > 2:
            lines = lines[:2]
            while hf.getlength(lines[1] + "…") > hw:
                lines[1] = lines[1].rsplit(" ", 1)[0]
            lines[1] += "…"
        lh = round(hf.size * 1.05)
        ty = mid - lh * len(lines) / 2
        for j, line in enumerate(lines):
            draw.text((hx, ty + j * lh), line, font=hf, fill=ink, anchor="la")
        if i < len(items) - 1:
            draw.line([PAD + 22, top + row_h, W - PAD, top + row_h], fill=rule, width=1)

    # footer
    fy = H - foot_h
    draw.line([PAD, fy, W - PAD, fy], fill=rule, width=2)
    ff = barlow(36, "Bold")
    swipe = f"Swipe for all {len(items)}"
    draw.text((PAD, fy + foot_h / 2), swipe, font=ff, fill=ink, anchor="lm")
    ax, ay = PAD + ff.getlength(swipe) + 18, fy + foot_h / 2 + 2  # arrow (Barlow has no → glyph)
    draw.line([ax, ay, ax + 40, ay], fill=ink, width=5)
    draw.polygon([(ax + 48, ay), (ax + 32, ay - 11), (ax + 32, ay + 11)], fill=ink)
    draw.text((W - PAD, fy + foot_h / 2), "Full stories: link in bio", font=ff, fill=ink, anchor="rm")
    return canvas


def carousel_caption(items):
    """The @uncs_group carousel caption: one line per paper (slide order), then credits."""
    lines = [f"Today's top story from each of our {len(items)} papers, one swipe. 🧢", ""]
    for post, story in items:
        p = post["paper"]
        head = post.get("headline") or story["headline"]
        lines.append(f"{EMOJI.get(p, '•')} {PAPERS[p]['name']}: {head} ({HANDLE[p]})")
    lines += ["", "Full stories at the link in bio. Follow each paper for more.", "",
              "#uncsgroup #news #deals #outdoors #sports #gaming #travel #fashion #homedecor", "",
              "Credits: " + "; ".join(f"{PAPERS[p['paper']]['name']} photo: " + re.sub(r"^(Photo|Image|Photos)s?:\s*", "", s['image']['credit'])
                                     for p, s in items)]
    return "\n".join(lines)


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


def build_page(posts, paper=None):
    """The link-in-bio page. With paper=<key>, that paper's own page at /ig/<key>/ (owner's call, Dec. 10, 2026):
    each paper's Instagram bio links there, so "link in bio" lands on its newest story first."""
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
    page = PAGE.format(days="\n".join(days))
    if paper:
        name = next((p["paper_name"] for p in posts), paper)
        page = (page.replace('<link rel="canonical" href="https://www.uncsgroup.com/ig/">',
                             f'<link rel="canonical" href="https://www.uncsgroup.com/ig/{paper}/">')
                    .replace('<meta property="og:url" content="https://www.uncsgroup.com/ig/">',
                             f'<meta property="og:url" content="https://www.uncsgroup.com/ig/{paper}/">')
                    .replace("<title>Uncs Group on Instagram: the stories we've posted</title>",
                             f"<title>{html.escape(name)} on Instagram: the stories we've posted</title>")
                    .replace("<p>The stories from our Instagram, newest first. Tap one to read it.</p>",
                             f"<p>{html.escape(name)}'s stories from Instagram, newest first. Tap one to read it. "
                             f'<a href="/ig/">All papers</a></p>'))
    return page


# ---------------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CAPTIONS.mkdir(exist_ok=True)
    manifest = OUT / "posts.json"
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else []
    old = [p for p in old if p["date"] != DATE or p.get("extra")]  # keep the day's extra posts

    new, md, items = [], [f"# Instagram captions, {nice_date(DATE)}\n"], []
    for i, post in enumerate(POSTS):
        assert len(post["stats"]) == 3, f"{post['paper']}: needs exactly three stats"
        story = load_story(post)
        items.append((post, story))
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
        fb_name = f"{DATE}-{post_key(post)}-fb.jpg"
        render_fb(post, story).save(OUT / fb_name, "JPEG", quality=88, optimize=True, progressive=True)
        new[-1]["fb_image"], new[-1]["fb_time"] = fb_name, fb_time(post, i)
        md.append(f"Facebook ({fb_time(post, i)} PT): `public/ig/{fb_name}`\n\n```\n{fb_caption(post, story)}\n```\n\n"
                  f"First comment:\n\n```\n{fb_comment(story)}\n```\n")
        print(f"  {name}  ->  {story['_url']}  (Facebook {fb_time(post, i)})")

    # @uncs_group carousel: cover slide + every card, one caption
    cover = f"{DATE}-cover.jpg"
    render_cover(items).save(OUT / cover, "JPEG", quality=88, optimize=True, progressive=True)
    slides = [cover] + [f"{DATE}-{post_key(p)}.jpg" for p, _ in items]
    md.insert(1, "## @uncs_group carousel (Instagram)\n\nSlides, in order: "
              + ", ".join(f"`public/ig/{s}`" for s in slides)
              + f"\n\n```\n{carousel_caption(items)}\n```\n")
    print(f"  {cover}  (carousel cover, {len(slides)} slides)")

    # POSTS is the order you post them in, so the last one is the newest: show it first
    posts = sorted(new + old, key=lambda p: (p["date"], p["order"]), reverse=True)
    manifest.write_text(json.dumps(posts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "index.html").write_text(build_page(posts), encoding="utf-8")
    for key in sorted({p["paper"] for p in posts}):  # /ig/<paper>/ for each paper's own Instagram bio
        (OUT / key).mkdir(exist_ok=True)
        (OUT / key / "index.html").write_text(build_page([p for p in posts if p["paper"] == key], key), encoding="utf-8")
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


# ------------------------------------------------------------ extra posts (from Dec. 11, 2026)
# Owner's call, Dec. 10, 2026: @uncs_group posts each paper's lead once a day (the carousel), and each paper's
# own Instagram posts 2 MORE of its stories through the day as Reels (about 11:20 a.m. and 5:20 p.m.). The
# scheduled task "Uncs Group: paper accounts' extra Reels" writes captions/extras/<DATE>-<slot>.json:
#   {"date": "YYYY-MM-DD", "slot": "am"|"pm", "posts": [ {post like POSTS, plus "key": "<paper>-am"|"<paper>-pm",
#    and "caption"} ]}
# and runs `python -X utf8 make_posts.py --extras <file>`: it renders each card (for the /ig/ link pages), adds
# the posts to public/ig/posts.json (marked "extra") and rebuilds /ig/ and /ig/<paper>/, so "link in bio" finds
# them. Then `python3 tools/make_reels.py --posts <file>` renders the Reels.
def main_extras(path):
    global DATE
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    DATE = data["date"]
    manifest = OUT / "posts.json"
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else []
    keys = {post_key(p) for p in data["posts"]}
    old = [p for p in old if not (p["date"] == DATE and p.get("key") in keys)]
    new, md = [], [f"# Extra posts, {nice_date(DATE)} ({data.get('slot', '')})\n"]
    for i, post in enumerate(data["posts"]):
        assert post.get("key"), "extra posts need a key, e.g. sports-am"
        assert len(post["stats"]) == 3, f"{post['key']}: needs exactly three stats"
        story = load_story(post)
        name = f"{DATE}-{post_key(post)}.jpg"
        render(post, story).save(OUT / name, "JPEG", quality=88, optimize=True, progressive=True)
        p = PAPERS[post["paper"]]
        head = post.get("headline") or story["headline"]
        new.append({"date": DATE, "order": 100 + (50 if data.get("slot") == "pm" else 0) + i, "paper": post["paper"],
                    "paper_name": p["name"], "accent": p["accent"], "story": post["story"], "headline": head,
                    "url": story["_url"], "image": name, "key": post_key(post), "extra": True,
                    "alt": f"{p['name']}: {head}. Photo: {story['image'].get('alt', '')}".strip(),
                    "credit": story["image"]["credit"]})
        md.append(f"## {p['name']} ({post_key(post)}): {head}\n\nStory: {story['_url']}\n\n"
                  f"```\n{full_caption(post, story)}\n```\n")
        print(f"  {name}  ->  {story['_url']}")
    posts = sorted(new + old, key=lambda p: (p["date"], p["order"]), reverse=True)
    manifest.write_text(json.dumps(posts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "index.html").write_text(build_page(posts), encoding="utf-8")
    for key in sorted({p["paper"] for p in posts}):
        (OUT / key).mkdir(exist_ok=True)
        (OUT / key / "index.html").write_text(build_page([p for p in posts if p["paper"] == key], key), encoding="utf-8")
    (CAPTIONS / "extras").mkdir(exist_ok=True)
    (CAPTIONS / "extras" / f"{DATE}-{data.get('slot', 'x')}.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true",
                    help="post today's images to Instagram instead of rendering (a dry run unless --go)")
    ap.add_argument("--go", action="store_true", help="with --publish: really post")
    ap.add_argument("--carousel", action="store_true", help="with --publish: one carousel post instead of six")
    ap.add_argument("--extras", metavar="FILE", help="add a slot's extra posts (captions/extras/<date>-<slot>.json)")
    args = ap.parse_args()
    if args.extras:
        main_extras(args.extras)
    elif args.publish:
        publish(args.go, args.carousel)
    else:
        main()
