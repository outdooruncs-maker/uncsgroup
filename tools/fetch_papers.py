#!/usr/bin/env python3
"""Fetch only what the social posts need from the nine paper repos, next to uncsgroup.

    python3 tools/fetch_papers.py <date YYYY-MM-DD>

A full clone of every paper is several GB (fununc alone is ~4 GB). This makes a shallow,
blob-less, sparse clone of each paper with just its story files, logos and Trend Pulse, then
checks out only the photo files of stories from <date> and the day before. Run it again to
refresh: it pulls and re-adds that window's photos. Prints one line per paper.
"""
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
WORKSPACE = HERE.parent
sys.path.insert(0, str(HERE))
import make_posts as m  # noqa: E402

BASE = ["/content/editions/", "/assets/brand/", "/site.json",
        "/_source/content/editions/", "/_source/content/hubs/pulse.json", "/_source/site.json",
        "/_source/assets/brand/", "/_source/*.py", "/_build/"]


def git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], check=check, capture_output=True, text=True).stdout


def ensure(repo_name):
    repo = WORKSPACE / repo_name
    if not (repo / ".git").exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout",
                        f"https://github.com/outdooruncs-maker/{repo_name}", str(repo)], check=True)
        git(repo, "sparse-checkout", "set", "--no-cone", *BASE)
        git(repo, "checkout", "-q")
    else:
        if git(repo, "config", "core.sparseCheckout", check=False).strip() == "true":
            git(repo, "sparse-checkout", "add", *BASE)
        git(repo, "pull", "-q", "--rebase", check=False)
    return repo


def photo_paths(paper, repo, dates, tree):
    want = set()
    stories = []
    if m.PAPERS[paper].get("source") == "casa":
        stories = m.stories_casa()[:15]  # the pick list is its 15 newest
        for s in stories:
            src = str(s["image"]["src"])
            if src:
                want.update(p for p in tree if p.startswith("assets/media/") and Path(p).stem == src)
        return want
    for d in dates:
        for f in m.edition_files(paper, d):
            stories += json.loads(f.read_text(encoding="utf-8"))["stories"]
    for s in stories:
        im = s.get("image")
        src = (im if isinstance(im, str) else (im or {}).get("src") or "")
        src = str(src).lstrip("/")
        if not src or src.startswith("http"):
            continue
        for cand in (src, f"assets/{src}", f"public/assets/{src}", f"public/{src}"):
            if cand in tree:
                want.add(cand)
                break
    return want


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else dt.date.today().isoformat()
    day = dt.date.fromisoformat(date)
    dates = [date, (day - dt.timedelta(days=1)).isoformat()]
    for paper, p in m.PAPERS.items():
        try:
            repo = ensure(p["repo"])
            sparse = git(repo, "config", "core.sparseCheckout", check=False).strip() == "true"
            if not sparse:
                git(repo, "checkout", "-q", "main", check=False)
                git(repo, "pull", "-q", "--rebase", check=False)
                behind = git(repo, "rev-list", "--count", "HEAD..origin/main", check=False).strip()
                print(f"{paper}: full clone, updated" if behind == "0" else f"{paper}: FAILED full clone is {behind} commits behind main")
                continue
            tree = set(git(repo, "ls-tree", "-r", "--name-only", "HEAD").splitlines())
            want = photo_paths(paper, repo, dates, tree)
            if want:
                git(repo, "sparse-checkout", "add", *["/" + w for w in sorted(want)])
            print(f"{paper}: ok, {len(want)} photos for {dates[1]}..{dates[0]}")
        except subprocess.CalledProcessError as e:
            print(f"{paper}: FAILED {' '.join(e.cmd[:4])} -> {(e.stderr or '').strip()[:200]}")


if __name__ == "__main__":
    main()
