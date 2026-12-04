# Daily Instagram run for @uncs_group ("run today's")

The workspace folder holds seven repos from GitHub `outdooruncs-maker`: outdoor-unc,
fununc, sportsunc, financeunc, newsunc, gameunc, and uncsgroup (this one, uncsgroup.com).
Each day has one post per paper, six in all.

## Steps
1. `git pull` all seven repos. The sportsunc and financeunc pulls can be slow, so run them in the background.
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
   - Click by element ref, not by screen position: the window size changes between runs. After the
     upload, wait ~3 s, then click the "Write into the dialogue box" combobox ref, "Publish" and "Maybe later" refs from `find`.
9. Mark the day as done in `captions/published.json` with
   `json.dumps(d, ensure_ascii=False, indent=1)+"\n"`. Use indent **1**.
   Each paper gets `"posted via Business Suite (Chrome)"`.
   Running `make_posts.py --publish` should then print "Nothing to post". Commit and push.

## Rules
- Keep the photo credit on the image. Never use screenshots from creators' videos (YouTube).
- No usable photo for a paper? Don't skip it. Find a freely licensed photo, for example
  from Wikimedia Commons, save it in `assets/ig-photos/`, and use the `photo` override.
  For an old photo, write "File photo, <year>: ..." in the credit, and tell the user before they say go.
- Nothing is published without the user's go for that day's batch.
- Never put the Instagram token in chat or in the repo. It lives only in the `IG_ACCESS_TOKEN` env var, and posting is done through Chrome.
- Never create ads. Leave logins and accepting terms to the user.

## Status
The last day posted was 2026-12-04 (all six). Next is 2026-12-05.
