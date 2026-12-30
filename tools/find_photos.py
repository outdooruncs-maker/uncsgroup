#!/usr/bin/env python3
"""Find photos a paper has already published, with their credits, for a voiced Reel (tools/make_short.py).

    python3 tools/find_photos.py <paper> <word> [word...]     list photos whose file name, alt or caption has every word
    python3 tools/find_photos.py <paper> --get <src> [src...] copy them to assets/photos/shorts/

Run tools/fetch_papers.py first. Creator video stills, hot-linked images and photos with no credit are left out.
"""
import re
import shutil
import subprocess
import sys

import make_reels  # noqa: F401  (puts the repo root on sys.path)
import make_posts as m

paper, args = sys.argv[1], sys.argv[2:]
repo = m.WORKSPACE / m.PAPERS[paper]["repo"]

if args[0] == "--get":
    out = m.HERE / "assets/photos/shorts"
    out.mkdir(parents=True, exist_ok=True)
    tree = set(subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", "HEAD"], check=True, capture_output=True, text=True).stdout.splitlines())
    for src in args[1:]:
        s = src.lstrip("/")
        path = next((c for c in (s, f"assets/{s}", f"public/assets/{s}", f"public/{s}") if c in tree), None)
        if not path:
            sys.exit(f"not in the repo: {src}")
        if not (repo / path).exists():
            subprocess.run(["git", "-C", str(repo), "sparse-checkout", "add", "/" + path], check=True, capture_output=True)
        shutil.copy(repo / path, out / (repo / path).name)
        print((out / (repo / path).name).relative_to(m.HERE))
    sys.exit()

seen, words = set(), [w.lower() for w in args]
for f in sorted(m.edition_dir(paper).glob("*.json"), reverse=True):
    for s in m.stories_from_edition(paper, f):
        im = s["image"]
        src, credit = str(im.get("src") or ""), im.get("credit") or ""
        text = " ".join([src, str(im.get("alt")), str(im.get("caption"))])
        if not src or src in seen or not credit or s.get("creator") or re.search(r"^http|youtu|ytimg|tiktok|instagram|vimeo", src, re.I):
            continue
        if all(w in text.lower() for w in words):
            seen.add(src)
            print(f"{src}\n    {str(im.get('alt'))[:150]}\n    {str(im.get('caption') or '')[:150]}\n    {credit}")
        if len(seen) >= 25:
            sys.exit()
