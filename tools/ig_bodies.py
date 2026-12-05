# Print the full body of chosen stories: python tools/ig_bodies.py <workspace> <date> <story-id> [...]
# Looks in every edition file for that date (morning and -pm) of every paper, plus Casa Aunt's stories.
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import make_posts as m

root, date = sys.argv[1], sys.argv[2]
ids = set(sys.argv[3:])
for paper, p in m.PAPERS.items():
    if not ids or not (m.WORKSPACE / p["repo"]).exists():
        continue
    if p.get("source") == "casa":
        pools = [m.stories_casa()]
    else:
        pools = [m.stories_from_edition(paper, f) for f in m.edition_files(paper, date)]
    for stories in pools:
        for s in stories:
            if s["id"] in ids:
                ids.discard(s["id"])
                print(f"===== {s['id']} ({paper})\nURL: {s['_url']}\nSTATUS: {json.dumps(s.get('status'), ensure_ascii=False)}")
                for para in s.get("body", []):
                    print("  >", para if isinstance(para, str) else json.dumps(para, ensure_ascii=False)[:300])
for i in ids:
    print(f"===== {i}: not found")
