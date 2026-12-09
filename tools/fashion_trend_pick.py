"""Pick Fashion Aunt's daily Instagram story from the Trend Pulse (owner's rule, Dec. 8, 2026).

The owner: "For the Fashion Aunt Instagram post each day, pull what is trending the highest each day,
and if it's the same thing, the second highest trending item; if a repeat, then the third; and then
fall back on leading stories."

How it works:
  1. Read fashionaunt/_source/content/hubs/pulse.json and score every live row (seen in the last 10
     days) with the site's own trend_heat() from fashionaunt/_source/build.py, the same number the
     front page uses ("heat_override" wins when set). Highest first.
  2. Take the top 3 rows. A row counts only if its "story" links a Fashion Aunt story or deal that
     exists and has an image (the post needs a story to link and a photo). A row is a REPEAT if its
     trend or its story was Fashion's Instagram post in the last 7 days (captions/fashion-trends.json
     and public/ig/posts.json). The first of the top 3 that counts and isn't a repeat is the pick.
  3. If none of the top 3 works, fall back to the leading stories: today's lead, then yesterday's,
     skipping repeats and stories without an image.

Usage:
  python tools/fashion_trend_pick.py <workspace> <YYYY-MM-DD>            # show the ranking and the pick
  python tools/fashion_trend_pick.py <workspace> <YYYY-MM-DD> --record   # also log the pick's trend
Run --record after the post goes up (step 9), so tomorrow's check knows what was used.
"""
import datetime as dt
import glob
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LOG = os.path.join(REPO, "captions", "fashion-trends.json")


def load_heat(fa):
    spec = importlib.util.spec_from_file_location("fa_build", os.path.join(fa, "_source", "build.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.join(fa, "_source"))
    spec.loader.exec_module(mod)
    return mod.trend_heat


def stories(fa):
    out = {}
    for f in sorted(glob.glob(os.path.join(fa, "_source", "content", "editions", "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        for s in d.get("stories", []):
            out[s["id"]] = dict(s, _file=os.path.basename(f), _date=d.get("date"))
    return out


def recent_posts(day, days=7):
    since = (day - dt.timedelta(days=days)).isoformat()
    used_stories, used_trends = set(), set()
    pj = os.path.join(REPO, "public", "ig", "posts.json")
    if os.path.exists(pj):
        for p in json.load(open(pj, encoding="utf-8")):
            if p.get("paper") == "fashion" and since <= p.get("date", "") < day.isoformat():
                used_stories.add(p.get("story"))
    if os.path.exists(LOG):
        for d, e in json.load(open(LOG, encoding="utf-8")).items():
            if since <= d < day.isoformat():
                used_trends.add((e.get("trend") or "").lower())
                used_stories.add(e.get("story"))
    return used_stories, used_trends


def main():
    ws, day = sys.argv[1], dt.date.fromisoformat(sys.argv[2])
    record = "--record" in sys.argv
    fa = os.path.join(ws, "fashionaunt")
    heat = load_heat(fa)
    st = stories(fa)
    used_stories, used_trends = recent_posts(day)
    pulse = json.load(open(os.path.join(fa, "_source", "content", "hubs", "pulse.json"), encoding="utf-8"))

    rows = []
    for r in pulse.get("rows", []):
        seen = dt.date.fromisoformat(r["seen"]) if r.get("seen") else None
        if seen and (day - seen).days > 10:
            continue
        score, label = heat(r.get("signal", ""), seen, day)
        if r.get("heat_override"):
            score = r["heat_override"]
        rows.append((score, label, r))
    rows.sort(key=lambda x: -x[0])

    print("Trend Pulse, hottest first:")
    pick = None
    for i, (score, label, r) in enumerate(rows):
        sid = r.get("story")
        s = st.get(sid) if sid else None
        why = ""
        if i < 3 and not pick:
            if not s:
                why = "no story linked" if not sid else f"story {sid} not found"
            elif not s.get("image"):
                why = "story has no image"
            elif s.get("active") is False or (s.get("deal") and (s["deal"].get("ends") or "9999") < day.isoformat()):
                why = "deal has ended"
            elif sid in used_stories or r["trend"].lower() in used_trends:
                why = "repeat (posted in the last 7 days)"
            else:
                pick = ("trend", r, s)
                why = "<- PICK"
        print(f"  {i+1:2d}. {score:5.1f} {label:>16s}  {r['trend'][:60]}  [{sid or '-'}] {why}")

    if not pick:
        for back in (0, 1):
            d = (day - dt.timedelta(days=back)).isoformat()
            leads = [s for s in st.values() if s.get("_date") == d and s.get("slot") == "lead"]
            for s in leads:
                if s.get("image") and s["id"] not in used_stories:
                    pick = ("lead", None, s)
                    break
            if pick:
                break
        print("\nNone of the top 3 trends works; falling back to the leading story.")

    if not pick:
        print("\nNO PICK: no trend or lead story qualifies. Choose by hand from ig_candidates.py.")
        return
    kind, r, s = pick
    print(f"\nPICK ({kind}): {s['id']}  ({s.get('_file')})")
    print(f"  {s.get('headline')}")
    if r:
        print(f"  trend: {r['trend']}  |  {r.get('signal')}")
    if record:
        log = json.load(open(LOG, encoding="utf-8")) if os.path.exists(LOG) else {}
        log[day.isoformat()] = {"kind": kind, "trend": r["trend"] if r else "", "story": s["id"]}
        open(LOG, "w", encoding="utf-8").write(json.dumps(log, ensure_ascii=False, indent=1) + "\n")
        print(f"  recorded in {os.path.relpath(LOG, REPO)}")


if __name__ == "__main__":
    main()
