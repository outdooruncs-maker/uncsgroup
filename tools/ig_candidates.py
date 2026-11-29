# List each paper's stories that have a usable photo: python tools/ig_candidates.py <workspace> <date>
import json, sys, os, re
root, date = sys.argv[1], sys.argv[2]
eds = {"outdoor": f"outdoor-unc/content/editions/{date}-outdoor.json", "fun": f"fununc/content/editions/{date}.json",
       "sports": f"sportsunc/content/editions/{date}-sports.json", "news": f"newsunc/content/editions/{date}-news.json",
       "game": f"gameunc/content/editions/{date}.json", "finance": f"financeunc/content/editions/{date}-finance.json"}
for site, f in eds.items():
    st = json.load(open(os.path.join(root, f), encoding="utf-8"))["stories"]
    print(f"\n===== {site} ({len(st)} stories)")
    for s in st:
        im = s.get("image") or {}
        if not im.get("src") or s.get("creator") or re.search(r"youtu|ytimg", im["src"]): continue
        w = sum(len(p.split()) for p in s.get("body", []) if isinstance(p, str))
        print(f"- {s['id']} [{s.get('kicker')}{'|'+s['slot'] if s.get('slot') else ''}] w={w}\n    H: {s['headline']}\n    D: {s.get('deck')}\n    C: {im.get('credit')} | {im.get('alt','')[:110]}")
