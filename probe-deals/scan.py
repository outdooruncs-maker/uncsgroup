"""Temporary probe: scan partner stores' public Shopify product lists for real markdowns.
Writes probe-deals/res/<store>.json (items 25%+ off with stock) and probe-deals/res/summary.txt."""
import json, os, sys, time, urllib.request

STORES = sys.argv[1].split(",")
OUT = "probe-deals/res"
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (compatible; deal-check/1.0)", "Accept": "application/json"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.geturl(), json.loads(r.read().decode("utf-8", "replace"))


summary = []
for store in STORES:
    base = "https://" + store
    items, final, err = [], base, ""
    try:
        for page in range(1, 9):
            final, data = get(f"{base}/products.json?limit=250&page={page}")
            prods = data.get("products") or []
            if not prods:
                break
            items.extend(prods)
            time.sleep(0.6)
    except Exception as e:
        err = str(e)[:120]
    host = final.split("/")[2] if "//" in final else store
    deals = []
    for p in items:
        for v in p.get("variants") or []:
            try:
                price, was = float(v.get("price") or 0), float(v.get("compare_at_price") or 0)
            except ValueError:
                continue
            if not v.get("available") or not price or was <= price:
                continue
            off = round(100 * (1 - price / was))
            if off < 25:
                continue
            img = ((p.get("images") or [{}])[0] or {}).get("src", "")
            deals.append({"off": off, "price": price, "was": was, "title": p.get("title"), "variant": v.get("title"),
                          "type": p.get("product_type"), "vendor": p.get("vendor"),
                          "url": f"https://{host}/products/{p.get('handle')}", "img": img,
                          "updated": (p.get("updated_at") or "")[:10]})
            break  # one variant per product (the first in-stock markdown)
    deals.sort(key=lambda d: -d["off"])
    with open(f"{OUT}/{store}.json", "w") as f:
        json.dump(deals[:60], f, indent=1)
    summary.append(f"{store}\t{host}\tproducts={len(items)}\tdeals25+={len(deals)}\t{err}")
with open(f"{OUT}/summary.txt", "w") as f:
    f.write("\n".join(summary) + "\n")
print("\n".join(summary))
