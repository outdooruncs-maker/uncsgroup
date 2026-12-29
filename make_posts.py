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
DATE = "2026-12-29"

# One entry per paper, in the order you'll post them (the page shows the last one first).
# "story" is the id in that paper's edition file.
# Optional: "key" for a paper's second post that day (file name and published.json key),
# "kicker" / "headline" to override the story's own, "focus" (x, y from
# 0 to 1) to choose which part of the photo survives the crop, "edition" to pick a
# file other than content/editions/<DATE>-<paper>.json or <DATE>.json.
POSTS = [{'paper': 'outdoor',
  'story': 's-california-state-parks-forward-three-new-central-valley-parks-henry-coe-mount-stakes',
  'kicker': 'State parks',
  'headline': 'California Is Planning Three New State Parks',
  'hook': 'California wants *three new state parks.*',
  'payoff': 'All in the *Central Valley.* And Henry Coe is about to grow by *3,856 acres.*',
  'stats': [('3', 'New parks planned'),
            ('93,800', 'Acres at Henry Coe, soon'),
            ('5,700+', 'Californians weighed in')],
  'focus': (0.5, 0.5),
  'fb_hook': 'California just mapped out three new state parks, and one of them could get campsites.',
  'caption': 'Three new California state parks are on the drawing board, all in the Central Valley: Dust Bowl Camp '
             'in Kern County, Feather River Park in Yuba County, and the San Joaquin River Parkway in Fresno and '
             'Madera counties.\n'
             '\n'
             "Don't load the car yet. There are no opening dates, and nothing about camping is final.\n"
             '\n'
             'The nearer win: Henry W. Coe State Park is set to add the 3,856-acre Mount Stakes property early next '
             'year, growing to nearly 93,800 acres.\n'
             '\n'
             'What should the new parks have first: campsites, trails or river access?\n'
             '\n'
             'Pictured: looking south from Mount Stakes into Henry Coe.\n'
             '\n'
             'Full story from Outdoor Unc: link in bio.\n'
             '\n'
             '#california #stateparks #camping #henrycoe #outdoorunc',
  'edition': '2026-12-28-outdoor.json'},
 {'paper': 'fun',
  'story': 's-cuba-airspace-ban-caribbean-flights-delta-waiver-american-cancels-cuba-through-jan-1',
  'kicker': 'Travel alert',
  'headline': 'Flying to the Caribbean This Week? Check Your Flight',
  'hook': 'Flying to the Caribbean this week? *Check your flight now.*',
  'payoff': 'Planes are *routing around Cuba.* Delta is waiving changes for *four airports.*',
  'stats': [('4', "Airports in Delta's waiver"),
            ('Jan. 1', "American's Cuba flights off through"),
            ('Jan. 2', 'Rebook and fly by')],
  'focus': (0.5, 0.45),
  'fb_hook': 'Flying to Jamaica or Grand Cayman this week? Check your flight before you leave home.',
  'caption': "Heading to the Caribbean for New Year's? Check your flight before you leave for the airport. After "
             "Monday's U.S. strikes in Havana, the FAA barred U.S. airlines from Cuban airspace, and flights are "
             'being routed around it. Some will run longer or late. As of Monday night the ban ran to 9 a.m. ET '
             "Tuesday, and it wasn't clear if it would be extended.\n"
             '\n'
             'Delta is letting people change Dec. 29-30 trips to, from or through Havana, Grand Cayman, Kingston and '
             'Montego Bay. Rebook and fly by Jan. 2 in the same cabin and the fare difference is waived.\n'
             '\n'
             'American canceled its Cuba flights through Jan. 1. Carnival says its Caribbean cruises are sailing as '
             'planned.\n'
             '\n'
             'Are you flying this week? What is your airline telling you?\n'
             '\n'
             "Pictured: a departures board at Miami's airport in 2010.\n"
             '\n'
             'Full story from Fun Unc: link in bio.\n'
             '\n'
             '#caribbean #traveltips #jamaica #flightdelays #fununc',
  'photo': {'file': 'assets/photos/2026-12-29-fun.jpg', 'credit': 'Miami airport, 2010: Bobby Hidy, CC BY-SA 2.0'}},
 {'paper': 'sports',
  'story': 's-alcaraz-right-knee-treatment-six-kings-third-place-zverev',
  'kicker': 'Tennis',
  'headline': 'Alcaraz Says His Right Knee "Concerns" Him',
  'hook': 'Alcaraz says his knee *concerns him.*',
  'payoff': "The Australian Open starts *Jan. 17.* He's the *defending champion.*",
  'stats': [('6-4, 7-5', 'Loss to Musetti'), ('No. 3', "Alcaraz's ranking"), ('Jan. 17', 'Australian Open starts')],
  'focus': (0.62, 0.35),
  'fb_hook': 'Alcaraz says his right knee concerns him, less than three weeks before the Australian Open.',
  'caption': 'His title defense starts in under three weeks, and his knee is on his mind.\n'
             '\n'
             'Carlos Alcaraz lost to Lorenzo Musetti 6-4, 7-5 on Monday in Riyadh, then said his right knee '
             '"concerns me a little bit." He also said it isn\'t why he lost, and that it\'ll be okay in the next '
             'few days. He plays Zverev on Wednesday.\n'
             '\n'
             "Who wins in Melbourne if he isn't 100 percent?\n"
             '\n'
             'Full story: link in bio.\n'
             '\n'
             '#alcaraz #tennis #australianopen #sixkingsslam #sportsunc',
  'question': "Who wins Melbourne if he isn't 100%?",
  'photo': {'file': 'assets/photos/2026-12-29-sports.jpg', 'credit': 'Davis Cup Finals, Nov. 2026: Asdalol, CC0'}},
 {'paper': 'news',
  'story': 's-trump-total-control-hormuz-qatari-lng-carrier-bu-samra-hit',
  'kicker': 'World',
  'headline': 'A Gas Carrier Is Hit as Trump Claims "Total Control" of Hormuz',
  'hook': 'Trump says the U.S. has *total control of Hormuz.*',
  'payoff': 'The same day, a *Qatari gas carrier was hit* crossing it.',
  'stats': [('4th', 'Qatari gas carrier incident this month'), ('0', 'Crew injured'), ('Dec. 28', 'Day of both')],
  'focus': (0.5, 0.5),
  'fb_hook': 'Trump claimed total control of the Strait of Hormuz the same day a gas carrier was hit there.',
  'caption': 'President Trump told reporters Monday the U.S. has "total control of the Hormuz Strait" and that the '
             'war with Iran is in its "final period."\n'
             '\n'
             'The same day, the Qatari gas carrier Bu Samra was hit by "unidentified objects" while crossing the '
             "strait, its owner said Tuesday. No one was hurt, and the owner didn't say who was responsible. Al "
             'Jazeera counts it as the fourth incident involving a Qatari gas carrier in Gulf waters this month.\n'
             '\n'
             'The U.S. military also said it destroyed an Iranian sea drone Monday that it suspected of trying to '
             'lay mines there.\n'
             '\n'
             'What would convince you the strait is safe again?\n'
             '\n'
             "Pictured: the Mozah, another carrier in the same fleet, in 2010. It isn't the ship that was hit.\n"
             '\n'
             'Full story from News Unc: link in bio.\n'
             '\n'
             '#hormuz #iran #qatar #worldnews #newsunc',
  'photo': {'file': 'assets/photos/2026-12-29-news.jpg',
            'credit': 'Not the ship hit. Mozah, 2010: Nakilat, CC BY-SA 4.0'}},
 {'paper': 'game',
  'story': 'b-indie-spotlight-no-more-bzzz-mosquito-co-op',
  'kicker': 'Indie spotlight',
  'headline': 'No More BzZz Makes You Kill All 110 Trillion Mosquitoes',
  'hook': 'Your job: kill *every mosquito on Earth.*',
  'payoff': 'All *110 trillion.* Start with *a newspaper.* End with *flamethrowers.*',
  'stats': [('110 trillion', 'Mosquitoes to kill'), ('4', 'Players in co-op'), ('Today', 'Out on Steam')],
  'focus': (0.5, 0.5),
  'fb_hook': "There's a new co-op game where you kill every mosquito on Earth. All 110 trillion of them.",
  'caption': "You know the sound. Light on, it stops. Light off, it's back. No More BzZz, set to launch today on "
             'Steam, lets you settle the score with all 110 trillion mosquitoes on Earth.\n'
             '\n'
             'You start with a rolled-up newspaper and a frying pan, then work up to tennis-ball launchers, a music '
             'cannon and giant mosquito bosses. Up to four players can team up online, and yes, you sell the bugs as '
             'protein bars.\n'
             '\n'
             'The developers say they used AI tools for translations, promo images and some 3D models and menus, '
             "reviewed by people. They also sent us two free keys; we weren't paid for this.\n"
             '\n'
             "What's your real-life mosquito weapon of choice?\n"
             '\n'
             'Full story from Game Unc: link in bio.\n'
             '\n'
             '#indiegames #steam #coopgames #nomorebzzz #gameunc'},
 {'paper': 'finance',
  'story': 's-us-goods-trade-deficit-november-2026-162-7-billion',
  'kicker': 'Economy',
  'headline': 'U.S. Goods Trade Deficit Widens to $162.7 Billion',
  'hook': "America's trade gap grew *$13 billion in a month.*",
  'payoff': 'It hit *$162.7 billion* in November. *Exports fell. Imports rose.*',
  'stats': [('$162.7B', 'November goods deficit'), ('$149.7B', 'October'), ('-$6.6B', 'Change in exports')],
  'focus': (0.5, 0.5),
  'fb_hook': "America's trade gap grew by $13 billion in a single month.",
  'caption': 'The U.S. bought $162.7 billion more in goods than it sold in November, up from $149.7 billion in '
             'October, the Census Bureau said Monday. Exports fell $6.6 billion. Imports rose $6.5 billion.\n'
             '\n'
             "What it means isn't settled. A wider gap can come from strong demand for imports, weaker demand for "
             'U.S. goods abroad, or companies buying early before tariff changes. These are early numbers, and they '
             'often get revised.\n'
             '\n'
             'Is a big trade gap a problem, or a sign people are buying?\n'
             '\n'
             'Pictured: the Port of Savannah in 2021.\n'
             '\n'
             'Full story from Finance Unc: link in bio. News, not financial advice.\n'
             '\n'
             '#economy #trade #tariffs #imports #financeunc',
  'edition': '2026-12-28-finance.json',
  'photo': {'file': 'assets/photos/2026-12-29-finance.jpg',
            'credit': 'Port of Savannah, 2021: U.S. Customs and Border Protection'}},
 {'paper': 'drip',
  'story': 'b-porsche-electric-718-boxster-debut-feb-23',
  'kicker': 'Rides',
  'headline': "Porsche's Electric 718 Boxster Debuts Feb. 23",
  'hook': "Porsche's next Boxster *has no engine.*",
  'payoff': 'The electric 718 debuts *Feb. 23.* It even gets *paddles and a Boxster sound.*',
  'stats': [('Feb. 23', 'World debut'),
            ('40/60', 'Weight split, front to rear'),
            ('Under 3 sec', '0-100 km/h, top model claim')],
  'focus': (0.55, 0.5),
  'fb_hook': "Porsche's next Boxster has no engine. It does have paddles and a recreated Boxster sound.",
  'caption': 'The electric Boxster finally has a date: Tuesday, Feb. 23, 2027.\n'
             '\n'
             'Porsche says the battery sits right behind the seats, where the engine used to go, for a 40/60 weight '
             'split and a low seat. E-Shift adds steering-wheel paddles and a recreated Boxster sound. The claim for '
             'the top model: 0-100 km/h in under 3 seconds, per Autocar India. No price yet.\n'
             '\n'
             'Fake shifts and a fake flat-six: fun, or keep it?\n'
             '\n'
             'Full story from Drip Unc: link in bio.\n'
             '\n'
             '#porsche #boxster #718 #electriccars #dripunc'},
 {'paper': 'fashion',
  'story': 's-gucci-bellettini-ripped-off-consumer-codacons-antitrust-complaint-gg-marmont',
  'kicker': 'Gucci',
  'headline': 'Gucci\'s CEO on Video: "We Ripped Off the Consumer"',
  'hook': 'Gucci\'s CEO said it: *"we ripped off the consumer."*',
  'payoff': 'She meant the *GG Marmont bag.* Now an Italian group wants *an investigation.*',
  'stats': [('€1,700', 'Marmont at launch, about'), ('€2,300', 'Later price'), ('Half', 'Leather cost, by then')],
  'focus': (0.5, 0.4),
  'fb_hook': 'Gucci\'s CEO was caught on video saying "we ripped off the consumer."',
  'caption': 'A leaked clip from a Dec. 4 staff meeting shows Gucci CEO Francesca Bellettini talking about the GG '
             'Marmont bag and saying "we ripped off the consumer."\n'
             '\n'
             'The numbers in the clip, as FashionUnited and The Fashion Law report them: about €1,700 at launch with '
             'leather at about €80 a foot, then €2,300 later with leather at €40.\n'
             '\n'
             "Italian consumer group Codacons has asked the competition authority to look into it. That's a request, "
             'not a ruling. Gucci says quality and value are priorities, the videos are excerpts from an internal '
             'meeting, and it will answer any questions from the authority. It brought out an updated Marmont in '
             'better lambskin in mid-2025 without raising the price.\n'
             '\n'
             'Would you still buy one new, or go pre-owned?\n'
             '\n'
             'Full story from Fashion Aunt: link in bio.\n'
             '\n'
             '#gucci #ggmarmont #luxurybags #fashionnews #fashionaunt'},
 {'paper': 'casa',
  'story': '2027-paint-color-forecasts-tallied-nahb-13-picks-four-warm-browns-five-muted-tones-four-greens',
  'kicker': 'Color',
  'headline': '13 Paint Color Picks for 2027, and No Cool Gray',
  'hook': '13 color picks for 2027. *Zero cool grays.*',
  'payoff': "Builders' list: *four warm browns, five muted tones, four greens.*",
  'stats': [('4', 'Warm browns'), ('5', 'Muted tones'), ('4', 'Greens')],
  'focus': (0.6, 0.5),
  'fb_hook': 'Thirteen brands named their 2027 colors. Not one picked a cool gray.',
  'caption': 'Gray is out of the group chat. The National Association of Home Builders rounded up 13 color picks for '
             '2027, and Aunt counted them: four warm browns, five muted tones, four greens. No stark white and no '
             'cool gray.\n'
             '\n'
             'How to mix them: one color from each family, each with its own job. A brown as the anchor, a smoky '
             'blue as the quiet second, a green on cabinets or trim. Look at your samples at night, under your own '
             'bulbs, before you buy gallons.\n'
             '\n'
             'Is brown the new gray, or are you keeping your gray walls?\n'
             '\n'
             'Full story from Casa Aunt: link in bio.\n'
             '\n'
             '#paintcolors #2027trends #homedecor #interiordesign #casaaunt'}]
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
            base = s.get("url_slug") or slugify(s.get("headline", s.get("id", "")))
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
# Posts the morning run through Meta's Graph API (owner's call, Dec. 18, 2026), in this order:
#   1. @uncs_group: ONE carousel (the cover, then each paper's card), fetched by Instagram from www.uncsgroup.com/ig/,
#      so commit and push first;
#   2. each paper's .og Instagram: its Reel (out/reels/<DATE>-<paper>-reel.mp4, uploaded straight to Meta);
#   3. each paper's own Facebook Page: the same Reel, "link in bio" replaced by the story URL;
#   4. the Uncs Group Facebook Page: nine photo posts (the -fb.jpg card and the hook), published now, then each
#      one's "Read more: <story URL>" first comment.
# The .og Stories with the "Read the story" link sticker stay in Business Suite (Chrome): the API can't add the sticker.
#
# No token lives in this file or the repo. In the cloud environment a network secret signs every request to
# graph.facebook.com as the owner; the script asks Meta for each Page's own token (me/accounts), keeps it in memory
# only, and needs it for Page posts and for the video uploads to rupload.facebook.com. GRAPH_TOKEN (a user token)
# may stand in where no network secret is set. Tokens are never printed: errors pass through redact().
#
# Everything that goes up is written to captions/published.json at once, so a run that stops halfway picks up where
# it left off, and the backup task (runbooks/facebook-comments.md) runs `--publish --comments --go`.
# Before posting each item the script also looks at the account's newest posts and records a match instead of
# posting again (No duplicates).
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

SITE_IG = "https://www.uncsgroup.com/ig/"
PUBLISHED = HERE / "captions" / "published.json"  # what has gone out, so nothing posts twice
REELS = HERE / "out" / "reels"
GRAPH_VERSION = os.environ.get("GRAPH_VERSION", "v23.0")
UNCS_PAGE = "1582530668268112"  # Uncs Group Facebook Page; its Instagram is @uncs_group
FB_PAGES = {  # each paper's own Facebook Page; its linked Instagram is the paper's .og account
    "outdoor": "1537455382780486", "fun": "1474560679078307", "sports": "1501775046355230",
    "news": "1505773432619242", "game": "1489923114205895", "finance": "1520607797802345",
    "drip": "1501853666341005", "fashion": "1400196829854688", "casa": "1498420503353005",
}
UA = "uncsgroup-make-posts"
_SECRETS = []


class GraphError(Exception):
    pass


def redact(text):
    text = str(text)
    for s in _SECRETS:
        text = text.replace(s, "<token>")
    return re.sub(r"(access_token=|OAuth\s+|Bearer\s+)[A-Za-z0-9._-]{20,}", r"\1<token>", text)


def _send(req, what, timeout=120):
    req.add_header("User-Agent", UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code >= 500 and attempt < 2 and req.get_method() == "GET":
                time.sleep(5 * (attempt + 1))
                continue
            raise GraphError(redact(f"{what}: HTTP {e.code} {body[:600]}")) from None
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 2 and req.get_method() == "GET":
                time.sleep(5 * (attempt + 1))
                continue
            raise GraphError(redact(f"{what}: {e}")) from None


def graph(method, path, token=None, files=None, **params):
    """One Graph API call. token=None lets the environment's network secret sign it (the owner's user token)."""
    token = token or os.environ.get("GRAPH_TOKEN", "").strip() or None
    if token:
        params["access_token"] = token
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{urllib.parse.urlencode(params)}")
    elif files:  # multipart: fields + one file
        boundary = uuid.uuid4().hex
        parts = []
        for k, v in params.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, f in files.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{Path(f).name}"\r\n'
                         f'Content-Type: image/jpeg\r\n\r\n'.encode() + Path(f).read_bytes() + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        req = urllib.request.Request(url, data=b"".join(parts), method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(), method=method)
    return _send(req, f"{method} {path}")


def rupload(url, token, path):
    """Upload a video file to Meta's upload host (Instagram Reels and Facebook Reels both use it)."""
    data = Path(path).read_bytes()
    req = urllib.request.Request(url, data=data, method="POST", headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data)),
        "Content-Type": "application/octet-stream"})
    return _send(req, f"upload {Path(path).name}", timeout=600)


def page_accounts():
    """{page id: {name, token, ig, handle}} for every Page the owner manages. Tokens stay in memory only."""
    out, after = {}, None
    while True:
        params = {"fields": "id,name,access_token,instagram_business_account{id,username}", "limit": 100}
        if after:
            params["after"] = after
        res = graph("GET", "me/accounts", **params)
        for pg in res.get("data", []):
            if pg.get("access_token"):
                _SECRETS.append(pg["access_token"])
            ig = pg.get("instagram_business_account") or {}
            out[pg["id"]] = {"name": pg.get("name"), "token": pg.get("access_token"),
                             "ig": ig.get("id"), "handle": ig.get("username")}
        after = (res.get("paging") or {}).get("cursors", {}).get("after") if (res.get("paging") or {}).get("next") else None
        if not after:
            return out


def wait_ig(container, token, minutes=10):
    deadline = time.time() + minutes * 60
    while True:
        st = graph("GET", container, token, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise GraphError(f"Instagram could not process {container}: {st.get('status')}")
        if time.time() > deadline:
            raise GraphError(f"Instagram still processing {container} after {minutes} min")
        time.sleep(6)


def wait_fb_video(video_id, token, minutes=10):
    deadline = time.time() + minutes * 60
    while True:
        st = (graph("GET", video_id, token, fields="status") or {}).get("status") or {}
        if st.get("video_status") == "error" or (st.get("processing_phase") or {}).get("status") == "error":
            raise GraphError(f"Facebook could not process video {video_id}: {json.dumps(st)[:300]}")
        if st.get("video_status") in ("ready", "upload_complete") or \
                (st.get("processing_phase") or {}).get("status") == "complete":
            return st
        if time.time() > deadline:
            raise GraphError(f"Facebook still processing video {video_id} after {minutes} min")
        time.sleep(6)


def _same(a, b):
    norm = lambda s: re.sub(r"\s+", " ", (s or "")).strip()[:90]
    return norm(a) and norm(a) == norm(b)


def _recent(path, token, text_field, since_hours=20):
    """Newest items on an account, for the no-duplicates check: [(id, text)] from the last ~day."""
    fields = f"id,{text_field},{'timestamp' if text_field == 'caption' else 'created_time'}"
    items = graph("GET", path, token, fields=fields, limit=25).get("data", [])
    cutoff = time.time() - since_hours * 3600
    out = []
    for it in items:
        ts = it.get("timestamp") or it.get("created_time") or ""
        try:
            from datetime import datetime
            t = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z").timestamp()
        except ValueError:
            t = time.time()
        if t >= cutoff:
            out.append((it["id"], it.get(text_field) or ""))
    return out


def la_now():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%H:%M")


def page_reel_caption(post, story):
    return re.sub(r"link in bio", story["_url"], full_caption(post, story), flags=re.I)


def publish(go=False, only=None, comments_only=False, rehearse=False, hold=None):
    """Post (or, without go, show) the morning run. hold: papers whose .og Reel and Facebook Page Reel wait for a
    later run (Sports Unc posts at midday from its calendar: runbooks/sports-midday.md). rehearse: upload everything for real but publish nothing
    (Instagram containers are left to expire; the Facebook drafts and unpublished photos are deleted)."""
    posts = [p for p in POSTS if not only or p["paper"] in only]
    items = [(p, load_story(p)) for p in posts]
    done = json.loads(PUBLISHED.read_text(encoding="utf-8")) if PUBLISHED.exists() else {}
    day = {} if rehearse else done.setdefault(DATE, {})  # a rehearsal tries every step and records nothing
    for p, _ in items:  # entries written by a Chrome run (or a "skipped" note) count as done: never post twice
        r = day.get(post_key(p))
        if isinstance(r, str):
            day[post_key(p)] = r = {"posted": r, "ig_reel": "chrome", "page_reel": "chrome", "fb_post": "chrome",
                                    "fb_comment": "n/a"}
        elif isinstance(r, dict) and r.get("posted") and r.get("via") != "api":
            r.setdefault("ig_reel", "chrome" if "reel" in r["posted"] else None)
            r.setdefault("page_reel", "chrome" if "Facebook Page" in r["posted"] else None)
            r.setdefault("fb_post", "chrome" if r.get("fb_time") else None)

    def rec(p):
        r = day.setdefault(post_key(p), {})
        r["via"] = "api"
        return r

    def save():
        if rehearse:
            return
        for p, s in items:
            r = day.get(post_key(p))
            if isinstance(r, dict) and r.get("via") == "api":
                parts = []
                if r.get("ig_reel"):
                    parts.append(f"reel via Graph API to @{r.get('handle', HANDLE.get(p['paper'], '').lstrip('@'))}")
                if r.get("story"):
                    parts.append(f"story {r['story']}")
                if r.get("page_reel"):
                    parts.append(f"reel to the {PAPERS[p['paper']]['name']} Facebook Page via Graph API")
                if r.get("fb_post"):
                    parts.append(f"Facebook published {r.get('fb_time')} via Graph API")
                r["posted"] = "; ".join(parts)
                r.setdefault("fb_url", s["_url"])
        PUBLISHED.write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # what's left to do, in order
    carousel_todo = not only and not comments_only and "uncs_group" not in day
    todo = {"ig_reel": [], "page_reel": [], "fb_post": [], "fb_comment": []}
    for p, s in items:
        r = day.get(post_key(p)) or {}
        for k in todo:
            if comments_only and k != "fb_comment":
                continue
            if hold and p["paper"] in hold and k in ("ig_reel", "page_reel"):
                continue
            if not r.get(k):
                todo[k].append((p, s))
        if not comments_only:
            reel = REELS / f"{DATE}-{post_key(p)}-reel.mp4"
            fb = OUT / f"{DATE}-{post_key(p)}-fb.jpg"
            for f, k in ((reel, "ig_reel"), (fb, "fb_post")):
                if k == "ig_reel" and hold and p["paper"] in hold:
                    continue
                if not r.get(k) and not f.exists():
                    sys.exit(f"Missing {f.relative_to(HERE)}: run make_posts.py and tools/make_reels.py first.")

    print(f"  {DATE}: {'REHEARSAL (nothing will be published)' if rehearse else 'posting' if go else 'dry run'}")
    if carousel_todo:
        print(f"   - @uncs_group carousel: cover + {len(items)} cards")
    for k, label in (("ig_reel", ".og Instagram Reel"), ("page_reel", "paper Facebook Page Reel"),
                     ("fb_post", "Uncs Group Facebook post"), ("fb_comment", "first comment")):
        if todo[k]:
            print(f"   - {label}: {', '.join(post_key(p) for p, _ in todo[k])}")
    if not carousel_todo and not any(todo.values()):
        print("  Nothing to post: everything for this date is already in captions/published.json.")
        return 0
    if not (go or rehearse):
        print("  Dry run: nothing posted. Add --go to post for real (or --rehearse to test without publishing).")
        return 0

    accts = page_accounts()
    for pid in [UNCS_PAGE] + [FB_PAGES[p["paper"]] for p, _ in items]:
        if pid not in accts or not accts[pid]["token"] or not accts[pid]["ig"]:
            sys.exit(f"Page {pid} is missing from me/accounts or has no linked Instagram; check the owner's access.")
    uncs = accts[UNCS_PAGE]
    failures = []

    def attempt(label, fn):
        try:
            fn()
        except GraphError as e:
            failures.append(label)
            print(f"  FAILED {label}: {redact(e)}")

    # 1. @uncs_group carousel
    if carousel_todo:
        def carousel():
            names = [f"{DATE}-cover.jpg"] + [f"{DATE}-{post_key(p)}.jpg" for p, _ in items]
            for n in names:  # Instagram fetches the images from the site: they must be live and current
                req = urllib.request.Request(SITE_IG + n, method="HEAD", headers={"User-Agent": "Mozilla/5.0 (compatible; uncsgroup-make-posts)"})
                try:
                    with urllib.request.urlopen(req, timeout=30) as r:
                        live = int(r.headers.get("Content-Length") or -1)
                except urllib.error.URLError as e:
                    raise GraphError(f"{SITE_IG + n} is not live ({e}); commit and push first.")
                if live not in (-1, (OUT / n).stat().st_size):
                    raise GraphError(f"{SITE_IG + n} differs from public/ig/{n}; push the latest images first.")
            caption = carousel_caption(items)
            if not rehearse:
                for mid, cap in _recent(f"{uncs['ig']}/media", uncs["token"], "caption"):
                    if _same(cap, caption):
                        day["uncs_group"] = f"carousel via Graph API, {len(names)} slides, media {mid} (found already up)"
                        save()
                        return
            kids = []
            for n in names:
                c = graph("POST", f"{uncs['ig']}/media", uncs["token"], image_url=SITE_IG + n, is_carousel_item="true")["id"]
                kids.append(c)
            for c in kids:
                wait_ig(c, uncs["token"], 3)
            c = graph("POST", f"{uncs['ig']}/media", uncs["token"], media_type="CAROUSEL", children=",".join(kids),
                      caption=caption)["id"]
            wait_ig(c, uncs["token"], 3)
            if rehearse:
                print(f"  rehearsal: @uncs_group carousel container {c} ready ({len(names)} slides); not published")
                return
            media = graph("POST", f"{uncs['ig']}/media_publish", uncs["token"], creation_id=c)["id"]
            day["uncs_group"] = f"carousel via Graph API, {len(names)} slides, media {media}, published {la_now()}"
            save()
            print(f"  @uncs_group carousel: media {media}")
        attempt("@uncs_group carousel", carousel)

    # 2. each .og account's Reel
    for p, s in todo["ig_reel"]:
        def ig_reel(p=p, s=s):
            a = accts[FB_PAGES[p["paper"]]]
            caption = full_caption(p, s)
            if not rehearse:
                for mid, cap in _recent(f"{a['ig']}/media", a["token"], "caption"):
                    if _same(cap, caption):
                        rec(p).update(ig_reel=mid, handle=a["handle"])
                        save()
                        print(f"  {post_key(p)}: Reel already on @{a['handle']} (media {mid}); recorded")
                        return
            c = graph("POST", f"{a['ig']}/media", a["token"], media_type="REELS", upload_type="resumable",
                      caption=caption, share_to_feed="true")["id"]
            rupload(f"https://rupload.facebook.com/ig-api-upload/{GRAPH_VERSION}/{c}", a["token"],
                    REELS / f"{DATE}-{post_key(p)}-reel.mp4")
            wait_ig(c, a["token"])
            if rehearse:
                print(f"  rehearsal: {post_key(p)} Reel container {c} for @{a['handle']} processed; not published")
                return
            media = graph("POST", f"{a['ig']}/media_publish", a["token"], creation_id=c)["id"]
            rec(p).update(ig_reel=media, handle=a["handle"])
            save()
            print(f"  {post_key(p)}: Reel on @{a['handle']} (media {media})")
            if p.get("question"):  # the day's question as the account's own first comment (Sports Unc calendar)
                graph("POST", f"{media}/comments", a["token"], message=p["question"])
                rec(p)["ig_comment"] = f"done {la_now()}"
                save()
                print(f"  {post_key(p)}: question comment on @{a['handle']}")
        attempt(f"{post_key(p)} Instagram Reel", ig_reel)

    # 3. each paper's Facebook Page Reel (after every Instagram post)
    for p, s in todo["page_reel"]:
        def page_reel(p=p, s=s):
            pid = FB_PAGES[p["paper"]]
            a = accts[pid]
            desc = page_reel_caption(p, s)
            if not rehearse:
                for vid, d in _recent(f"{pid}/video_reels", a["token"], "description"):
                    if _same(d, desc):
                        rec(p)["page_reel"] = vid
                        save()
                        print(f"  {post_key(p)}: Reel already on the {a['name']} Page (video {vid}); recorded")
                        return
            start = graph("POST", f"{pid}/video_reels", a["token"], upload_phase="start")
            vid = start["video_id"]
            rupload(start.get("upload_url") or f"https://rupload.facebook.com/video-upload/{GRAPH_VERSION}/{vid}",
                    a["token"], REELS / f"{DATE}-{post_key(p)}-reel.mp4")
            graph("POST", f"{pid}/video_reels", a["token"], upload_phase="finish", video_id=vid,
                  video_state="DRAFT" if rehearse else "PUBLISHED", description=desc)
            if rehearse:
                wait_fb_video(vid, a["token"])
                graph("DELETE", vid, a["token"])
                print(f"  rehearsal: {post_key(p)} Page Reel uploaded to {a['name']} as a draft, processed, deleted")
                return
            rec(p)["page_reel"] = vid
            save()
            print(f"  {post_key(p)}: Reel on the {a['name']} Page (video {vid})")
        attempt(f"{post_key(p)} Facebook Page Reel", page_reel)

    # 4. the Uncs Group Facebook Page: all nine now, then the first comments
    for p, s in todo["fb_post"]:
        def fb_post(p=p, s=s):
            hook = fb_caption(p, s)
            if not rehearse:
                for pid_, msg in _recent(f"{UNCS_PAGE}/posts", uncs["token"], "message"):
                    if _same(msg, hook):
                        rec(p).update(fb_post=pid_, fb_time=la_now(), fb_url=s["_url"])
                        save()
                        print(f"  {post_key(p)}: Uncs Group post already up ({pid_}); recorded")
                        return
            res = graph("POST", f"{UNCS_PAGE}/photos", uncs["token"], files={"source": OUT / f"{DATE}-{post_key(p)}-fb.jpg"},
                        message=hook, published="false" if rehearse else "true")
            if rehearse:
                try:
                    cm = graph("POST", f"{res['id']}/comments", uncs["token"], message=fb_comment(s))
                    graph("DELETE", cm["id"], uncs["token"])
                    note = "comment added and deleted"
                except GraphError as e:
                    note = f"comment test refused on an unpublished photo ({str(e)[:120]})"
                graph("DELETE", res["id"], uncs["token"])
                print(f"  rehearsal: {post_key(p)} Uncs Group photo uploaded unpublished, {note}, photo deleted")
                return
            rec(p).update(fb_post=res.get("post_id") or res["id"], fb_time=la_now(), fb_url=s["_url"])
            save()
            print(f"  {post_key(p)}: Uncs Group post {rec(p)['fb_post']}")
        attempt(f"{post_key(p)} Uncs Group Facebook post", fb_post)

    if not rehearse:
        for p, s in items:  # first comments, once the posts are up
            r = day.get(post_key(p)) or {}
            if r.get("fb_comment") or not r.get("fb_post") or r["fb_post"] == "chrome":
                continue
            def comment(p=p, s=s, r=r):
                text = fb_comment(s)
                got = graph("GET", f"{r['fb_post']}/comments", uncs["token"], fields="message,from{id}", limit=50, filter="stream")
                if any((c.get("from") or {}).get("id") == UNCS_PAGE and (c.get("message") or "").startswith("Read more:")
                       for c in got.get("data", [])):
                    r["fb_comment"] = f"done {la_now()} (found already up)"
                else:
                    graph("POST", f"{r['fb_post']}/comments", uncs["token"], message=text)
                    r["fb_comment"] = f"done {la_now()}"
                save()
                print(f"  {post_key(p)}: first comment {r['fb_comment']}")
            attempt(f"{post_key(p)} first comment", comment)

    if not rehearse:
        day.setdefault("computer", "cloud session (Graph API)")
        save()
    print(f"  {'Rehearsal' if rehearse else 'Run'} finished: {len(failures)} failed" + (f" ({'; '.join(failures)})" if failures else ""))
    return 1 if failures else 0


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
                    help="post the morning run through Meta's Graph API (a dry run unless --go or --rehearse)")
    ap.add_argument("--go", action="store_true", help="with --publish: really post")
    ap.add_argument("--rehearse", action="store_true",
                    help="with --publish: upload everything to Meta but publish nothing (a test)")
    ap.add_argument("--comments", action="store_true", help="with --publish: only the missing first comments")
    ap.add_argument("--only", nargs="+", metavar="PAPER", help="with --publish: just these papers (no carousel)")
    ap.add_argument("--hold", nargs="+", metavar="PAPER",
                    help="with --publish: leave these papers' .og Reel and Page Reel for a later run")
    ap.add_argument("--extras", metavar="FILE", help="add a slot's extra posts (captions/extras/<date>-<slot>.json)")
    args = ap.parse_args()
    if args.extras:
        main_extras(args.extras)
    elif args.publish:
        sys.exit(publish(args.go, args.only, args.comments, args.rehearse, args.hold))
    else:
        main()
