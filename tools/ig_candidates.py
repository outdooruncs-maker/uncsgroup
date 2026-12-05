# List each paper's stories that have a usable photo:
#   python tools/ig_candidates.py <workspace> <date> [paper ...]
# With no papers named, lists every paper in make_posts.PAPERS. Casa Aunt has no dated editions,
# so it shows its 15 newest stories instead.
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import make_posts as m

root, date = sys.argv[1], sys.argv[2]
papers = sys.argv[3:] or list(m.PAPERS)
for site in papers:
    if not (m.WORKSPACE / m.PAPERS[site]["repo"]).exists():
        print(f"\n===== {site}: repo {m.PAPERS[site]['repo']} not cloned next to uncsgroup")
        continue
    st = m.stories_for(site, date)
    if m.PAPERS[site].get("source") == "casa":
        st = [s for s in st if any(isinstance(x, str) and x.strip() for x in s.get("body", []))][:15]
    print(f"\n===== {site} ({len(st)} stories)")
    if not st:
        print(f"  (no edition for {date})")
    offsite = video = nocredit = 0
    for s in st:
        im = s.get("image") or {}
        src = str(im.get("src") or "")
        if s.get("creator") or re.search(r"youtu|ytimg", src):
            video += 1; continue
        if src.startswith("http"):
            offsite += 1; continue  # photo hot-linked from another site; we don't download those
        if not src or not s.get("_photo"):
            continue
        if not im.get("credit") or not any(isinstance(x, str) and x.strip() for x in s.get("body", [])):
            nocredit += 1; continue
        w = sum(len(p.split()) for p in s.get("body", []) if isinstance(p, str))
        extra = f" {s['date']}" if s.get("date") else ""
        print(f"- {s['id']} [{s.get('kicker')}{'|' + s['slot'] if s.get('slot') else ''}]{extra} w={w}\n"
              f"    H: {s['headline']}\n    D: {s.get('deck')}\n    C: {im.get('credit')} | {str(im.get('alt', ''))[:110]}")
    if offsite or video or nocredit:
        print(f"  (skipped: {offsite} with an off-site photo, {video} creator videos, {nocredit} with no credit or no text)")
