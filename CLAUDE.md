# Daily Instagram run for @uncs_group ("run today's")

The workspace folder holds ten repos from GitHub `outdooruncs-maker`: outdoor-unc,
fununc, sportsunc, financeunc, newsunc, gameunc, dripunc, fashionaunt, casaaunt, and
uncsgroup (this one, uncsgroup.com). Each day has one post per paper on @uncs_group, six in all
(outdoor, fun, sports, news, game, finance). Drip Unc, Fashion Aunt and Casa Aunt get their own
Instagram accounts; see "New papers" below.

## Steps
1. `git pull` all the repos. The sportsunc and financeunc pulls can be slow, so run them in the background.
2. List the candidate stories: `python tools/ig_candidates.py <workspace> <YYYY-MM-DD>`.
   Read the bodies of the stories you're considering with `tools/ig_bodies.py <workspace> <date> <ids...>`.
3. Pick the best story for each paper. Avoid repeating a topic from recent days
   (check `captions/` and `public/ig/posts.json`). Every link must return 200.
4. Edit `DATE` and `POSTS` in `make_posts.py`. Each post can set these keys:
   - `paper`, `story`, `kicker`, `stats` (three entries: value and label)
   - optional `headline`, `edition` (another day's file), `focus` (crop center)
   - optional `key` for a paper's second post that day (e.g. `"finance-buffett"`): it replaces
     the paper in the image name (`<DATE>-<key>.jpg`) and in `captions/published.json`
   - `photo: {"file": "assets/ig-photos/x.jpg", "credit": ...}`
5. Run `python -X utf8 make_posts.py` with Pillow and resvg-py installed. It renders
   the images to `public/ig/<DATE>-<paper>.jpg` and writes the captions to `captions/<DATE>.md`
   and the /ig link page. Check every image before going on.
6. Commit and push. Then confirm that https://www.uncsgroup.com/ig/ shows the new
   files. Cloudflare Pages deploys automatically.
7. Show the user the six picks and wait for an explicit **go**.
8. Post through Meta Business Suite in the user's Chrome (Claude in Chrome):
   - Open `https://business.facebook.com/latest/composer/?asset_id=1418864637979933&business_id=1452046756500758`.
   - Upload the image and paste the full caption. The caption is
     `make_posts.full_caption(post, make_posts.load_story(post))`, which ends with the image credit.
   - Check the preview, then Publish. When the ad prompt appears, always click **"Maybe later"**.
   - Upload trick: before clicking "Add photo/video", patch `HTMLInputElement.prototype.click`
     so file inputs get `aria-label="claude-file-input"` and aren't opened. Then `find` that label
     and pass the ref you get back (it changes) to `file_upload`.
   - Paste the caption with a synthetic `ClipboardEvent('paste')` into the focused contenteditable.
   - If a reload of the composer is blocked by a "Leave site?" dialog after Maybe later, the post is already
     published: open a new tab for the next post (and check the Planner for duplicates) instead of forcing it.
   - Click by element ref, not by screen position: the window size changes between runs. After the
     upload, wait ~3 s, then click the "Write into the dialogue box" combobox ref, "Publish" and "Maybe later" refs from `find`.
9. Mark the day as done in `captions/published.json` with
   `json.dumps(d, ensure_ascii=False, indent=1)+"\n"`. Use indent **1**.
   Each paper gets `"posted via Business Suite (Chrome)"`.
   Running `make_posts.py --publish` should then print "Nothing to post". Commit and push.

## New papers: Drip Unc, Fashion Aunt, Casa Aunt (added Dec. 5, 2026)
- **On hold (owner's call, Dec. 5):** no Instagram posts for these three until the owner says to start.
  "Run today's" means the six @uncs_group papers only.
- They are in `make_posts.PAPERS` as `drip`, `fashion` and `casa`, with logos from each paper's own
  `assets/brand/` folder (the Dec. 6 wordmarks; `PAPERS[...]["logo"]`) and colors from the cards on www.uncsgroup.com. `make_posts.stories_for(paper, date)` reads all
  papers the same way, so `ig_candidates.py`, `ig_bodies.py` and `POSTS` work for them unchanged.
  `python tools/ig_candidates.py .. <date> drip fashion casa` lists just these three.
- How each stores stories: Drip Unc uses `content/editions/<date>.json` (page links numbered the
  way its build.py does); Fashion Aunt uses `_source/content/editions/<date>.json` (link = section
  slug + story id); Casa Aunt has no dated editions, only `_build/content.py`, so its candidates
  are its 15 newest articles. Casa stories without a credit show "Photo: Unsplash", as the site does.
- Drip Unc hot-links most photos from other sites (Hypebeast, Engadget...). Those don't count as
  usable; don't download them. Use a story with a local photo or a freely licensed one.
- Each posts to its OWN Instagram account, not @uncs_group. `PAPERS[<paper>]["ig"]` is that
  account's Business Suite `asset_id`; open the composer with that asset_id instead of
  1418864637979933. Until it is set (the user creates the account and links it in Business Suite
  under Settings > Instagram accounts), don't post for that paper.
- Check that the photo matches its alt text: Casa Aunt's own "earthy 2027 paint colors" story
  shows a window photo under a Dunn-Edwards living-room credit (reported Dec. 5).

## Rules
- Keep the photo credit on the image. Never use screenshots from creators' videos (YouTube).
- No usable photo for a paper? Don't skip it. Find a freely licensed photo, for example
  from Wikimedia Commons, save it in `assets/ig-photos/`, and use the `photo` override.
  For an old photo, write "File photo, <year>: ..." in the credit, and tell the user before they say go.
- Nothing is published without the user's go for that day's batch.
- Never put the Instagram token in chat or in the repo. It lives only in the `IG_ACCESS_TOKEN` env var, and posting is done through Chrome.
- Never create ads. Leave logins and accepting terms to the user.

## Status
The last day posted was 2026-12-06 (all six). Next is 2026-12-07.
