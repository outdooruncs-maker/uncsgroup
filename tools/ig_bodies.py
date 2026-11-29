# Print the full body of chosen stories: python tools/ig_bodies.py <workspace> <date> <story-id> [...]
import json, sys, os, glob
root, date = sys.argv[1], sys.argv[2]; ids = set(sys.argv[3:])
for f in glob.glob(os.path.join(root, f"*/content/editions/{date}*.json")):
    for s in json.load(open(f, encoding="utf-8"))["stories"]:
        if s["id"] in ids:
            ids.discard(s["id"])
            print(f"===== {s['id']}\nSTATUS: {json.dumps(s.get('status'), ensure_ascii=False)}")
            for p in s.get("body", []):
                print("  >", p if isinstance(p, str) else json.dumps(p, ensure_ascii=False)[:300])
