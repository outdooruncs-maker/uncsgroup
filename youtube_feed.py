#!/usr/bin/env python3
"""Pull the latest YouTube videos for every Uncs Group paper.

Reads youtube/channels.json and writes public/youtube/<paper>.json (served at
https://www.uncsgroup.com/youtube/<paper>.json) plus public/youtube/index.json.

Quota (the Uncs Group Google Cloud project allows 10,000 units and 100 searches a day,
and is never billed):
  - looking up a new @handle: 1 unit, once (cached in youtube/channel-cache.json)
  - latest uploads per channel: 1 unit
  - durations and views: 1 unit per 50 videos
  - a keyword search: 100 units. Searches run once per Pacific day, capped by
    max_searches_per_day in channels.json (default 20).

Needs the API key in the YOUTUBE_API_KEY environment variable (a GitHub Actions secret).
Standard library only.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "youtube" / "channels.json"
CACHE = ROOT / "youtube" / "channel-cache.json"
OUT = ROOT / "public" / "youtube"
API = "https://www.googleapis.com/youtube/v3/"
PACIFIC = ZoneInfo("America/Los_Angeles")
KEEP_DAYS = 30
MAX_PER_PAPER = 80
SEARCH_CAP_HARD = 90  # never go near Google's own 100-a-day search limit

units = 0


def call(endpoint, cost, **params):
    global units
    params["key"] = os.environ["YOUTUBE_API_KEY"]
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            units += cost
            return json.load(r)
    except urllib.error.HTTPError as e:
        units += cost
        body = e.read().decode("utf-8", "replace")
        if "quotaExceeded" in body or "dailyLimitExceeded" in body:
            raise SystemExit("YouTube quota used up for today; stopping without changes.")
        print(f"  {endpoint} failed ({e.code}): {body[:200]}", file=sys.stderr)
        return None


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def seconds(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def resolve(handle, cache):
    key = handle.lower()
    if key in cache:
        return cache[key]
    data = call("channels", 1, part="snippet,contentDetails", forHandle=handle.lstrip("@"))
    if data is None:  # a failed call: try again next run instead of caching a miss
        return None
    items = data.get("items") or []
    if not items:
        cache[key] = None
        return None
    c = items[0]
    cache[key] = {
        "id": c["id"],
        "title": c["snippet"]["title"],
        "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
        "thumb": c["snippet"]["thumbnails"].get("default", {}).get("url"),
    }
    return cache[key]


def video(snippet, vid, source, channel=None):
    thumbs = snippet.get("thumbnails", {})
    best = thumbs.get("maxres") or thumbs.get("high") or thumbs.get("medium") or thumbs.get("default") or {}
    return {
        "id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "title": snippet.get("title", ""),
        "channel": snippet.get("channelTitle") or (channel or {}).get("title", ""),
        "channelId": snippet.get("channelId") or (channel or {}).get("id", ""),
        "channelThumb": (channel or {}).get("thumb"),
        "published": snippet.get("publishedAt"),
        "thumb": best.get("url"),
        "description": (snippet.get("description") or "")[:400],
        "source": source,
    }


def main():
    if not os.environ.get("YOUTUBE_API_KEY"):
        raise SystemExit("YOUTUBE_API_KEY is not set.")
    config = load(CONFIG, {})
    cache = load(CACHE, {})
    index = load(OUT / "index.json", {})
    now = datetime.now(timezone.utc)
    today = now.astimezone(PACIFIC).date().isoformat()
    cutoff = now - timedelta(days=KEEP_DAYS)

    searches_used = index.get("searches_used", 0) if index.get("searches_day") == today else 0
    search_cap = min(int(config.get("max_searches_per_day", 20)), SEARCH_CAP_HARD)
    do_searches = searches_used == 0  # searches run in the first run of each Pacific day
    unresolved = []
    summary = {}

    for paper, spec in config.get("papers", {}).items():
        print(f"{paper}:")
        old = {v["id"]: v for v in load(OUT / f"{paper}.json", {}).get("videos", [])}
        found = {}
        for handle in spec.get("handles", []):
            ch = resolve(handle, cache)
            if not ch:
                unresolved.append(f"{paper} {handle}")
                continue
            data = call("playlistItems", 1, part="snippet", playlistId=ch["uploads"], maxResults=10)
            for it in (data or {}).get("items", []):
                vid = it["snippet"].get("resourceId", {}).get("videoId")
                if vid:
                    found[vid] = video(it["snippet"], vid, handle, ch)
        if do_searches:
            since = (now - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
            for q in spec.get("searches", []):
                if searches_used >= search_cap:
                    break
                data = call("search", 100, part="snippet", q=q, type="video", order="relevance",
                            publishedAfter=since, maxResults=10, relevanceLanguage="en",
                            safeSearch="strict")
                searches_used += 1
                for it in (data or {}).get("items", []):
                    vid = it.get("id", {}).get("videoId")
                    if vid and vid not in found:
                        found[vid] = video(it["snippet"], vid, f"search: {q}")

        # Durations and view counts for anything new (1 unit per 50 videos).
        new_ids = [v for v in found if v not in old or "seconds" not in old[v]]
        for i in range(0, len(new_ids), 50):
            data = call("videos", 1, part="contentDetails,statistics", id=",".join(new_ids[i:i + 50]))
            for it in (data or {}).get("items", []):
                s = seconds(it["contentDetails"].get("duration"))
                found[it["id"]]["seconds"] = s
                found[it["id"]]["short"] = s is not None and s <= 60
                found[it["id"]]["views"] = int(it.get("statistics", {}).get("viewCount", 0))

        merged = dict(old)
        for vid, v in found.items():
            merged[vid] = {**old.get(vid, {}), **v}
        keep = [v for v in merged.values()
                if v.get("published") and datetime.fromisoformat(v["published"].replace("Z", "+00:00")) >= cutoff]
        keep.sort(key=lambda v: v["published"], reverse=True)
        keep = keep[:MAX_PER_PAPER]
        save(OUT / f"{paper}.json", {"paper": paper, "videos": keep})
        summary[paper] = len(keep)
        print(f"  {len(found)} fetched, {len(keep)} kept")

    save(CACHE, cache)
    index.update({
        "about": "Latest creator videos per paper, refreshed every 6 hours. One file per paper: /youtube/<paper>.json",
        "papers": summary,
        "unresolved": unresolved,
        "searches_day": today,
        "searches_used": searches_used,
    })
    save(OUT / "index.json", index)
    print(f"Done: about {units} quota units used this run; {searches_used} searches so far today (Pacific).")
    if unresolved:
        print("Handles that didn't resolve: " + ", ".join(unresolved))


if __name__ == "__main__":
    main()
