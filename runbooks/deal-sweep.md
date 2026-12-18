# Nightly deal freshness sweep

Second check on every deal and price on Outdoor Unc, Sports Unc, Drip Unc, Game Unc and News Unc, so nothing stale stays up. Fashion Aunt, Fun Unc and Casa Aunt recheck their own deals every run, and Finance Unc has none: don't touch those repos. Sports Unc's and Drip Unc's deals pages get no other recheck between their refreshes, so do both every night.

The 3-day rule: the builds take down any price not rechecked in more than 3 days (each repo's docs say which date counts). This sweep rechecks everything older than 2 days and records the new check date ("checked", "shop_checked") on each item it confirms. Never move a check date you didn't make; skip items checked in the last 2 days.

Where deals live (read each repo's deals rules first and follow its format and push recipe):
- outdoor-unc: the Gear deals hub and story "shop" boxes.
- sportsunc: content/deals.json (/deals/ and /es/deals/), the buying guides and story "shop" boxes.
- dripunc: content/deals.json (/deals/ and /es/deals/), drops on the release calendar (status.date, product.price; stale after 7 days) and prices in recent stories. Keep 8 to 20 live deals; if removals leave fewer than 4, refill with strong confirmed markdowns per Drip's rules, notes and es in Drip's voice, and set "updated".
- gameunc: the deals hub, buying guides, Deals stories and "shop" boxes.
- newsunc: deals or prices in recent stories only. Never edit Classifieds; read it and report any ad checked more than 2 days ago or past its "ends".

Steps:
1. Clone each repo with `--depth 50`. Probes go in the repo of the site being checked, named tmp-probe-deal-sweep.yml with probe-deal-sweep/.
2. List every live price-bearing item with its check and end dates. Order: deals pages and front-page deals, then deal stories from the last 14 days, then other shop boxes from the last 30 days.
3. Recheck each stale item at the store's own page (or a deal report dated today). Right: check date now. Changed: update it. Ended, sold out, back to full price or unconfirmable today: take it off the page, or remove the row from a story's shop box, or, when the story is about that deal, add a dated "Update:" line saying it ended (in the Spanish too, re-stamped per that site). Keep Spanish pages and pictures in step; remove a picture entry only when nothing else uses it.
4. Don't add deals, except Drip's page below 4 and any page you emptied below about half its size.
5. Build each changed site per its docs (no errors, no new warnings). Commit ("Deal check: N rechecked, N fixed, N removed"), rebase, push. A site with nothing stale gets no commit.

Summary, by site: items checked, prices fixed (item, old, new, store), deals removed or marked ended, items not confirmed (and stores that blocked every check), the oldest check date still live, live counts on the Sports and Drip deals pages (Sports per group), and the Classifieds check-date status. Push notification only when a site had more than 3 stale items, a deals page fell below half its size (Drip below 4), or Classifieds is falling behind.
