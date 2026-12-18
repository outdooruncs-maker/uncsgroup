# Uncs Group daily social posts ("run today's")

The workspace holds ten repos from GitHub `outdooruncs-maker`: uncsgroup (this one, uncsgroup.com), outdoor-unc,
fununc, sportsunc, financeunc, newsunc, gameunc, dripunc, fashionaunt, casaaunt. Nine papers a day, in this order:
outdoor, fun, sports, news, game, finance, drip, fashion, casa.

## Runbooks in this repo
- This file: the daily social posts (the morning posting run and the extra Reels).
- `runbooks/facebook-comments.md`: the backup task that adds missed Facebook link comments.
- `runbooks/deal-sweep.md`: the nightly deal freshness sweep across the sites.
- Run times live only in the scheduled tasks.

## What goes up each day
1. **@uncs_group (Instagram):** ONE carousel. Slides: the cover, then each paper's card.
2. **Each paper's .og Instagram:** a Reel and a Story with a "Read the story" link sticker.
3. **Each paper's own Facebook Page:** the same Reel.
4. **Uncs Group Facebook Page:** nine posts, one per paper, **ALL PUBLISHED TOGETHER IN THE MORNING** right after
   steps 1-3 (no scheduling, no spreading across the day). Then a "Read more: <story URL>" first comment goes on each.

Instagram always comes first (1, 2), then Facebook (3, 4).

## Who runs it
- The scheduled task "Uncs Group: daily Instagram and Facebook posts" runs at 5:04 a.m. Pacific. It needs no "go"
  from the owner.
- A run the owner starts by hand (e.g. "Kick off?") is different: show him the nine picks and wait for his **go**.
- "Uncs Group: Facebook first comments" runs at 7:05 and 9:05 a.m. as a backup. It only adds any link comment
  the morning run missed.
- "Uncs Group: paper accounts' extra Reels" runs at about 11:20 a.m. and 5:20 p.m. (see "Extra Reels" below).
- When the Claude desktop app is offline, scheduled tasks can't start. A chat session can still run everything
  through whichever Chrome is connected.

## Which browser posts
1. `list_connected_browsers`. First choice is the DESKTOP, "FalconNW-Arc" (Chrome deviceId
   1d20dc55-d4c1-4f16-82b6-c92336762425). `select_browser` it and check:
   - Business Suite loads, signed in as David Teng;
   - "Post to" lists the accounts.
2. Fallback: the OMNIBOOK LAPTOP's Chrome (deviceId 24b0ddf3-56d2-4bb7-b69a-c5c053574267), checked the same way.
   "DT_Omnibook" is the laptop, not the desktop.
3. If neither works, stop and notify the owner.

In reports, call the computers "your desktop (FalconNW-Arc)" and "your Omnibook laptop", and say which one posted.
Device ids change when Chrome or the extension is reinstalled: update them here when they do.

## Business Suite ids (portfolio business_id 3120713961605285)
- **Uncs Group** (Facebook Page + @uncs_group): asset_id 1582530668268112. "Post to" has two rows: row 1 is the
  Uncs Group Page, row 2 is uncs_group.

| Paper | .og Instagram id | Facebook Page id |
|---|---|---|
| outdoor | 17841411540996996 | 1537455382780486 |
| fun | 17841471925883202 | 1474560679078307 |
| sports | 17841445596757999 | 1501775046355230 |
| news | 17841456424813063 | 1505773432619242 |
| game | 17841447024690527 | 1489923114205895 |
| finance | 17841457482394116 | 1520607797802345 |
| drip | 17841421313225697 | 1501853666341005 |
| fashion | 17841423896536107 | 1400196829854688 |
| casa | 17841438427326248 | 1498420503353005 |

## Steps
1. Clone or pull only uncsgroup in full, then fetch the nine papers with `python3 tools/fetch_papers.py <date>`.
   It takes about 20 seconds and pulls only their story files, logos, Trend Pulse and the photos of the last
   2 days, instead of several GB. Run it again to refresh. Never clone the papers in full for this job. In
   uncsgroup run `git config user.name OGUnc` and `git config user.email ogunc@uncsgroup.com`. Install
   Pillow and resvg-py (make_reels also needs opencv-python, numpy and ffmpeg). If resvg_py won't install,
   put a `resvg_py.py` shim on PYTHONPATH whose `svg_to_bytes(svg_string, height=None, font_dirs=None, **kw)`
   pipes through `rsvg-convert -f png -h <height>`, after copying tools/fonts/* to ~/.fonts and running
   `fc-cache -f`.
   - Never commit with an anthropic.com address or any Co-Authored-By/Claude-Session trailer.
   - Check with `git log -1 --format='%an <%ae>'`.
2. List candidates with `python tools/ig_candidates.py <workspace> <date>`. Read bodies with
   `python tools/ig_bodies.py <workspace> <date> <ids...>`.
3. Pick one story per paper:
   - Only from the last 2 days.
   - No topic repeated from the last 7 days (check `captions/` and `public/ig/posts.json`).
   - Every story link returns 200.
   - The photo matches the story and carries its credit. No old "File photo".
   - No fresh story with a usable photo: skip that paper today and say so.
   - **Fashion Aunt:** use `python tools/fashion_trend_pick.py <workspace> <date>` (hottest Trend Pulse trend not
     used in 7 days, else the lead story). After posting, run it again with `--record`.
   - **Drip Unc:** only stories with a local photo, not ones hot-linked from other sites.
   - Story storage:
     - Drip: `content/editions/<date>.json`.
     - Fashion: `_source/content/editions/<date>.json`.
     - Casa: `_build/content.py` (its 15 newest; no credit means "Photo: Unsplash").
     - If a paper has no edition for today yet, set `"edition"` to yesterday's file.
4. Edit `DATE` and `POSTS` in `make_posts.py`. Each post has:
   - `paper`, `story`, `kicker`, `headline`, `caption`, `fb_hook`, and `stats` (three entries: value and label);
   - optionally `edition`, `focus` (crop center), `photo` and `key`.

   About `fb_hook`: one true, curiosity-making sentence under ~110 characters, with no hashtags, no link and at
   most one emoji. (`fb_time`/FB_SLOTS are no longer used.)
5. Run `python -X utf8 make_posts.py` (needs Pillow and resvg-py). It makes:
   - `public/ig/<DATE>-<paper>.jpg` (carousel cards), `<DATE>-<paper>-fb.jpg` (Facebook cards) and
     `<DATE>-cover.jpg`;
   - `captions/<DATE>.md` and the /ig/ link pages.
6. Run `python3 tools/make_reels.py`. It writes, in out/reels/: `<DATE>-<paper>-reel.mp4` (4:5),
   `-story.jpg` (1080x1920) and `-card.jpg` (the fallback).
7. Check every card, Facebook card, the cover, one frame of each Reel and each Story image on contact sheets, not
   one by one. Make three sheets:
   - `python3 tools/peek.py public/ig/<DATE>-cover.jpg public/ig/<DATE>-<each paper>.jpg --out /tmp/cards.jpg`
   - the same with the `-fb.jpg` files, `--out /tmp/fb.jpg`
   - `python3 tools/peek.py out/reels/<DATE>-*-reel.mp4 out/reels/<DATE>-*-story.jpg --box 175,905,260 --out /tmp/reels.jpg`
   
   The magenta box marks where Reel text may sit (x 175-905, at least 260 px above the bottom). Open a single
   file full size only when a sheet leaves a real doubt.
8. Commit, push, and confirm https://www.uncsgroup.com/ig/ shows today's cards. The shell can't reach the sites
   (proxy 403), so check links and /ig/ in Chrome with
   `performance.getEntriesByType('navigation')[0].responseStatus`.
9. Hand run only: show the picks and wait for **go**.
10. Post (below), then record in published.json, commit and push, and report to the owner.

## Keeping the posting run small
Every screenshot, zoom and page read stays in the session, and all of it is resent on every later step, so one
session posting 45 times costs far more per post at the end than at the start. So:
- **Post through fresh helper agents, one batch at a time, never in parallel** (one Chrome). The main session
  builds everything (Steps 1-8), then starts each batch with the Agent tool (general-purpose,
  `run_in_background: false`) and waits for it before starting the next:
  1. the @uncs_group carousel (Posting 1);
  2. the .og Reels and Stories (Posting 2), three papers per agent, in POSTS order;
  3. the paper Facebook Page Reels (Posting 3), three papers per agent;
  4. the nine Uncs Group Facebook posts (Posting 4), one agent;
  5. the first comments, one agent.
- Give each agent everything it needs in its prompt, so it reads nothing else: the date, its papers with each
  one's ids from the table, file paths, caption text (or the make_posts call that prints it), the story URL, which
  browser to `select_browser`, and the instruction to read only "Posting" > General, Helpers and its own section
  of this file. Tell it to reply with one line per paper (done, the time, or what failed) and nothing else.
- After each agent, the main session writes the result into captions/published.json (Recording) before starting
  the next batch. If an agent says a post failed, don't repeat it blind: check Business Suite first (No
  duplicates).
- If the Agent tool isn't available, or an agent can't reach Chrome, post in the main session, following the same
  rules.
- In Chrome:
  - Confirm with the javascript tool (an element's `innerText`, `value` or `aria-checked`) wherever that settles
    it.
  - Screenshots only for what text can't show. Zoom to the small area in question rather than taking a
    full-window shot, and take at most one per check.
  - Never `read_page` or `get_page_text` a Business Suite or Facebook page (the pages are huge), and keep `find`
    queries narrow.
  - Don't print whole page HTML in javascript results; return only the short string you need.

## Posting (Meta Business Suite in Chrome)
General:
- Work in a new tab.
- `file_upload` only accepts files under /home/claude.
- Refs from `find` are only valid in that page load: always `find` again after a load.
- Positions below are for a 1176x1019 window. If the window differs, use `find` refs and screenshots.
- Check "Post to" before every Publish/Share: read its text with the javascript tool, or zoom in on just that box.
- Never Boost, never turn on "Make this an ad post", always "Maybe later" on ad prompts.
- Never type a password, accept terms, or post to David's personal profile.
- Stop if a login, verification or unknown dialog appears.

Helpers (run with the javascript tool):
- File-input patch (after every page load, before Add photo/video):
  `if(!window.__p){const orig=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){this.setAttribute('aria-label','claude-file-input');if(!this.isConnected){this.style.display='none';document.body.appendChild(this);}return;}return orig.call(this)};window.__p=1;}`
  then `find` "claude-file-input" and `file_upload` to that ref.
- Caption paste (click the caption box first):
  `const dt=new DataTransfer();dt.setData('text/plain',TEXT);document.activeElement.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}))`
- Before navigating away from a composer: `window.addEventListener('beforeunload',e=>e.stopImmediatePropagation(),true)`

### 1. @uncs_group carousel
1. Open `latest/composer/?asset_id=1582530668268112&business_id=3120713961605285` and apply the patch.
2. In Post to (ref_15), untick the Uncs Group row (101,258) so it reads "uncs_group".
3. Click Add photo/video (146,312), then `file_upload` the cover plus every card, in POSTS order, in ONE call.
4. Paste `make_posts.carousel_caption([(p, make_posts.load_story(p)) for p in POSTS])`.
5. Check the preview: the cover is first and every slide is there.
6. Publish (518,973), then Maybe later (782,643).

### 2. Each .og account: Reel, then Story
**Reel:**
1. Open `latest/reels_composer/?asset_id=<Facebook Page id>&business_id=3120713961605285`. Use the Page id; an
   Instagram id fails.
2. Wait 7 s, then apply the patch.
3. Post to (390,164): untick the Page row (114,232). Press Escape once, then zoom: it should read the handle only.
4. Click Add Video (142,284), `find` the input (ref_164), and `file_upload` the mp4.
5. Click the caption box (ref_46) and paste `make_posts.full_caption(post, make_posts.load_story(post))`.
6. Click Next, then Share (both at (1082,971)), then Done (788,416) on "Reel processing".
7. If the Reel won't post: post `out/reels/<DATE>-<paper>-card.jpg` from
   `latest/composer/?asset_id=<Instagram id>&business_id=3120713961605285` (Page unticked) with the same caption.

**Story:**
1. Open `latest/story_composer/?asset_id=<Instagram id>&business_id=3120713961605285` and apply the patch.
2. Share to (390,114): untick the Page row (114,182).
3. Click Add photo/video (390,365), then `file_upload` the story jpg (ref_109).
4. Click Edit (514,248) > More stickers (220,475) > Link (419,331).
5. In the Link field (418,159), enter the story URL from public/ig/posts.json. In the sticker text (398,236), enter
   "Read the story". Click Apply (525,279).
6. Shrink the sticker: run the resize JS below twice (never a third time). It must sit on the dark band below the
   photo's subject, not on the subject, headline or stats.
7. Click the dialog's Apply (1036,756), wait ~8 s, then Share (1085,593).
8. If no Link sticker is offered, skip that Story and say so.

Resize JS:
`const h=document.querySelector('[aria-label="resize"]');const r=h.getBoundingClientRect();let x=r.x+r.width/2,y=r.y+r.height/2;const o=(x,y,u)=>({bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:1,pointerType:'mouse',isPrimary:true,button:0,buttons:u?0:1,view:window});h.dispatchEvent(new PointerEvent('pointerdown',o(x,y)));h.dispatchEvent(new MouseEvent('mousedown',o(x,y)));for(let i=1;i<=12;i++){for(const t of [h,document,window]){t.dispatchEvent(new PointerEvent('pointermove',o(x-i*3,y+i)));t.dispatchEvent(new MouseEvent('mousemove',o(x-i*3,y+i)));}await new Promise(r=>setTimeout(r,30));}for(const t of [h,document,window]){t.dispatchEvent(new PointerEvent('pointerup',o(x-36,y+12,1)));t.dispatchEvent(new MouseEvent('mouseup',o(x-36,y+12,1)));}`

### 3. Each paper's Facebook Page: Reel
Start only after every Instagram post is done.
1. Open the same reels composer with the Page id.
2. In Post to, keep the Page ticked and untick the .og row (114,266), so it reads the Page name only.
3. Click Add Video (142,284) and `file_upload` the same mp4 (ref_184).
4. In Description (ref_55), paste the full caption with "link in bio" replaced by the story URL.
5. Click Next (1082,971), then the Edit step's Next (1088,852), then Share (1082,971), then Done (788,416). Leave
   the "Share to Facebook story" toggle off.
6. If the Reel fails, post the fallback card from `latest/composer/?asset_id=<Page id>&...` with only the Page
   ticked.

### 4. Uncs Group Facebook Page: all nine at once, then the link comments
Post the nine one after another, in POSTS order, as soon as step 3 is done. **Publish, don't schedule.**
1. Open `latest/composer/?asset_id=1582530668268112&business_id=3120713961605285` and apply the patch.
2. In Post to (ref_15), untick the uncs_group row (101,291) so it reads "Uncs Group".
3. Click Add photo/video (146,312) and `file_upload` `public/ig/<DATE>-<paper>-fb.jpg` (ref_312).
4. Click the text box (ref_33) and paste `make_posts.fb_caption(post, story)`, which is the hook only.
5. Leave "Set date and time" OFF.
6. Publish (514,973), then Maybe later (782,643). Run the beforeunload stopper, reload the composer, and do the
   next paper.

If posts are ever found scheduled for later, move them up from Content > Scheduled: tick the row's checkbox, then
"Publish now" in the side panel, then Publish.

**First comments**, once all nine are up:
1. Open `latest/posts/published_posts?asset_id=1582530668268112&business_id=3120713961605285`.
2. Read the ids with `[...new Set([...document.documentElement.innerHTML.matchAll(/12210\d{13}/g)].map(m=>m[0]))]`.
   Newest first, they alternate post id, photo id, post id, photo id...
3. For each post, open `https://www.facebook.com/<post id>` and zoom to check it's the Uncs Group post with that
   hook.
4. Run `document.querySelector('[aria-label="Comment as Uncs Group"]').focus()`. If the box says "Comment as"
   anyone else, stop.
5. Type `Read more: <story URL>`, press Enter, and wait ~6 s.
6. Afterward, confirm each post with `document.body.innerText.match(/Read more: \S+/g)`.

## Recording (captions/published.json)
Write with `json.dumps(d, ensure_ascii=False, indent=1)+"\n"` (indent **1**). Write the entry as soon as the first post
goes up and update it as you go, so a later run can tell what's done.
```
"<DATE>": {
 "uncs_group": "carousel via Business Suite (Chrome), 10 slides",
 "<paper>": {"posted": "reel + story via Business Suite (Chrome) to @<handle>; reel to the <Paper> Facebook Page; Facebook published <HH:MM> via Business Suite (Chrome)",
             "fb_time": "<HH:MM published>", "fb_url": "<story URL>", "fb_comment": "done <HH:MM>"},
 "computer": "desktop FalconNW-Arc"
}
```
Then commit, push, and add a one-line note under Status below. Replace the old note; keep only the latest.

## Extra Reels (about 11:20 a.m. "am" and 5:20 p.m. "pm")
- Each .og account gets 2 more of its paper's stories a day as Reels.
- Pick per paper: its best story from today or yesterday with a usable photo and credit. Not that day's lead, and
  not posted in the last 7 days (check posts.json, captions/, captions/extras/). Fashion may use its 2nd-hottest
  trend. If a paper has nothing fresh, skip it for the slot.
- Write `captions/extras/<DATE>-<slot>.json` (format in make_posts.main_extras): key `<paper>-am`/`<paper>-pm`,
  kicker, three stats, caption ending "Full story: link in bio."
- Fetch the papers with `python3 tools/fetch_papers.py <date>` (Steps 1). Then run `python -X utf8 make_posts.py --extras <file>` and `python3 tools/make_reels.py --posts <file>`. Check a frame
  of each Reel on one peek sheet (Steps 7), then commit and push BEFORE posting.
- Post each Reel to its .og account (2, Reel part), then, after all of them, to each paper's Facebook Page (3),
  through helper agents of three papers each ("Keeping the posting run small").
- No Story, no carousel, no Uncs Group Facebook post for extras.
- published.json: `"<paper>-am": "extra reel via Business Suite (Chrome) to @<handle>; reel to the <Paper> Facebook Page"`.
- posts.json reuses keys like "outdoor-pm" across days, so filter by date.

## Rules
- Keep the photo credit on the image. Never use screenshots of creators' videos.
- No duplicates: never post the same thing twice to an account. When replacing a post, delete the old one first.
- Never put the Instagram token (env var `IG_ACCESS_TOKEN`) in chat or in the repo.
- Never create ads. Logins and accepting terms are the owner's job.

## Status
2026-12-17 evening: owner's one-off second round (captions/extras/2026-12-17-eve.json, keys <paper>-eve), posted from the
desktop FalconNW-Arc: carousel, 8 Reels + Stories, 8 Page Reels, 8 Uncs Group Facebook posts with link comments;
Drip skipped (no fresh local-photo story). Window was 1568x722, not the 1176x1019 positions above.
