# Uncs Group daily social posts ("run today's")

The workspace holds ten repos from GitHub `outdooruncs-maker`: uncsgroup (this one, uncsgroup.com), outdoor-unc,
fununc, sportsunc, financeunc, newsunc, gameunc, dripunc, fashionaunt, casaaunt. Nine papers a day, in this order:
outdoor, fun, sports, news, game, finance, drip, fashion, casa.

## Runbooks in this repo
- This file: the daily social posts (the morning posting run and the extra Reels).
- `runbooks/sports-midday.md`: Sports Unc's own accounts post at midday from the 30-day calendar
  (`plans/sports-calendar.json`, Dec. 19, 2026 - Jan. 17, 2027).
- `runbooks/facebook-comments.md`: the backup task that adds missed Facebook link comments.
- `runbooks/deal-sweep.md`: the nightly deal freshness sweep across the sites.
- Run times live only in the scheduled tasks.

## What goes up each day
1. **@uncs_group (Instagram):** ONE carousel. Slides: the cover, then each paper's card.
2. **Each paper's .og Instagram:** a Reel and a Story with a "Read the story" link sticker.
3. **Each paper's own Facebook Page:** the same Reel.
   **Sports Unc exception (owner's call, Dec. 18, 2026):** Sports' .og Reel, Story and Page Reel are held for the
   midday run (runbooks/sports-midday.md); Sports still goes on the carousel (1) and the Uncs Group Page (4) now.
4. **Uncs Group Facebook Page:** nine posts, one per paper, **ALL PUBLISHED TOGETHER IN THE MORNING** right after
   steps 1-3 (no scheduling, no spreading across the day). Then a "Read more: <story URL>" first comment goes on each.

How: **Chrome is the default** (owner's call, Dec. 20, 2026, while the Graph API token isn't reaching Meta).
Everything goes up in Meta Business Suite in Chrome, Instagram first (1, 2), then Facebook (3, 4), and the first
comments go on facebook.com, all posted by helper agents (Posting, below). The Graph API path is paused: don't run
`make_posts.py --publish` until the owner says the token is fixed and switches back.

## Who runs it
- The scheduled task "Uncs Group: daily Instagram and Facebook posts" runs at 5:04 a.m. Pacific. It needs no "go"
  from the owner.
- A run the owner starts by hand (e.g. "Kick off?") is different: show him the nine picks and wait for his **go**.
- "Uncs Group: Facebook first comments" runs at 7:05 and 9:05 a.m. as a backup. It only adds any link comment
  the morning run missed, on facebook.com in Chrome (runbooks/facebook-comments.md).
- "Sports Unc: midday Instagram post" runs at 11:41 a.m. and executes runbooks/sports-midday.md.
- "Uncs Group: paper accounts' extra Reels" runs at about 11:20 a.m. and 5:20 p.m. (see "Extra Reels" below).
- When the Claude desktop app is offline, scheduled tasks can't start. A chat session can still run everything
  through whichever Chrome is connected (desktop first, as below).

## Run trail, resume and stop reports (every run, scheduled or by hand)
- **Trail:** keep `captions/runlog/<DATE>.md`. At each stage append one line `HH:MM <stage>` and commit and push
  it right away (it's small): `started`, `cards ready` (built or reused), `reels ready`, `links checked`,
  `chrome ok (<computer>)`, `carousel`, `og reels+stories`, `page reels`, `uncs fb posts`, `comments`, `done`.
  A second run the same day appends below the first, starting with `started (run 2)`. If a run is cut off
  (usage limit, time), its last line shows where.
- **Stop report:** whenever a run stops before `done`, for any reason, append `HH:MM STOPPED: <exact reason>`
  (the error text, or which check failed), commit, push, and send the owner a push notification with that
  reason in one line.
- **Resume, don't redo:** at the start, read today's runlog, `captions/published.json` and the files on disk:
  - If today's cards and captions are already committed (`public/ig/<DATE>-cover.jpg`, `captions/<DATE>.md`
    and `DATE` in make_posts.py is today), skip Steps 2-5 and reuse them; still run Steps 1 and 6 (fetch the
    papers, make the Reels; out/ is not in git) and the Step 7 sheets.
  - Post only what published.json doesn't show as done, checking Business Suite first for anything a stopped
    run may have half-posted (No duplicates).
  - If published.json shows today complete, stop with one line.

## Graph API access (paused)
Not used while Chrome is the default; kept for when the owner switches back.
- The Default cloud environment holds a network secret for graph.facebook.com that signs every request as the
  owner (David Teng). The script asks Meta for each Page's own token (`me/accounts`) and keeps it in memory only.
  It needs graph.facebook.com, rupload.facebook.com (video uploads) and www.uncsgroup.com (the carousel check) on
  the environment's allowed hosts.
- Never print, log or commit any token: not the secret, not a Page token. Don't call `me/accounts` with
  `access_token` in the fields yourself; to list Pages, ask only for `name,id,instagram_business_account{username}`.
- If a call fails for access (HTTP 190 expired token, 10/200 permission), stop and tell the owner: the token or
  its permissions need renewing in Meta. Never try to log in.

## Which browser posts (everything, while Chrome is the default)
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
1. Clone or pull only uncsgroup in full, write `started` to today's runlog (Run trail, above), then fetch the nine papers with `python3 tools/fetch_papers.py <date>`.
   It takes about 20 seconds and pulls only their story files, logos, Trend Pulse and the photos of the last
   2 days, instead of several GB. Run it again to refresh. Never clone the papers in full for this job. In
   uncsgroup run `git config user.name OGUnc`, `git config user.email ogunc@uncsgroup.com` and
   `git config core.hooksPath tools/hooks` (its commit-msg hook strips Claude credit lines; never use --no-verify). Install
   Pillow and resvg-py (make_reels also needs opencv-python, numpy and ffmpeg). If resvg_py won't install,
   put a `resvg_py.py` shim on PYTHONPATH whose `svg_to_bytes(svg_string, height=None, font_dirs=None, **kw)`
   pipes through `rsvg-convert -f png -h <height>`, after copying tools/fonts/* to ~/.fonts and running
   `fc-cache -f`.
   - Never commit with an anthropic.com address or any Co-Authored-By/Claude-Session trailer.
   - Check with `git log -1 --format='%an <%ae>'`.
2. (Skip 2-5 when today's cards are already committed: Run trail, Resume.) List candidates with `python tools/ig_candidates.py <workspace> <date>`. Read bodies with
   `python tools/ig_bodies.py <workspace> <date> <ids...>`.
3. Pick one story per paper: **the one with the highest potential for excitement, views and debate** (owner's
   rule, for every social post and every paper). The site's lead is not the automatic pick.
   - Read every candidate from the last 2 days, shortlist the top 3 per paper, and compare them on:
     - **Excitement:** would a fan of this paper stop scrolling or send it to a friend? (big reveals and trailers,
       famous names, records, upsets, hyped drops, firsts, surprising numbers)
     - **Views:** how many people already care about it or are searching for it today, and what has done well on
       that paper's accounts (Top-viewed posts in Business Suite's Planner).
     - **Debate:** does it have two real sides people will argue in the comments?
   - Routine items (agency notices, minor rule changes, schedules, how-tos) go up only when nothing stronger is
     available. A tie goes to the fresher story, then to the better photo.
   - Before picking, run a quick web search for the day's biggest story on each beat. If a paper hasn't covered
     it, name it in the report to the owner; don't post it without a story on the site.
   - Exciting must stay true: the hook promises only what the story says, both sides of a dispute are given fairly,
     allegations are called allegations, and deaths and disasters are never played for excitement.
   - In the picks shown to the owner, and in the run's report, give one short reason per pick.
   - Only from the last 2 days.
   - No topic repeated from the last 7 days (check `captions/` and `public/ig/posts.json`), unless a big story has a
     real new development.
   - Every story link returns 200.
   - The photo matches the story and carries its credit. No old "File photo".
   - No fresh story with a usable photo: skip that paper today and say so.
   - **Fashion Aunt:** use `python tools/fashion_trend_pick.py <workspace> <date>` (hottest Trend Pulse trend not
     used in 7 days, else the lead story). After posting, run it again with `--record`.
   - **Drip Unc:** only stories with a local photo, not ones hot-linked from other sites.
   - **Sports Unc:** read today's entry in `plans/sports-calendar.json` and pick the most exciting, most debated
     story that fits its theme (else Sports' strongest story by the rule above). **A huge Sports story bumps the day's theme**: see
     "Huge story" in runbooks/sports-midday.md. Give the Sports post `hook`, `question` and a short `caption` written
     by the rules in runbooks/sports-midday.md ("Writing rules"); the question goes on the Reel's
     last beat. On carousel and image days the morning still needs a Sports story for the
     carousel and the Uncs Group Page.
   - Story storage:
     - Drip: `content/editions/<date>.json`.
     - Fashion: `_source/content/editions/<date>.json`.
     - Casa: `_build/content.py` (its 15 newest; no credit means "Photo: Unsplash").
     - If a paper has no edition for today yet, set `"edition"` to yesterday's file.
4. Edit `DATE` and `POSTS` in `make_posts.py`. Each post has:
   - `paper`, `story`, `kicker`, `headline`, `caption`, `fb_hook`, `hook`, `payoff`, and `stats` (three entries:
     value and label);
   - optionally `edition`, `focus` (crop center), `photo` and `key`.

   About `hook` and `payoff` (the Reel's text, tools/make_reels.py): `hook` is on screen from the first frame, a
   true, curiosity-making line under ~10 words, in plain spoken words rather than a headline ("Congress just changed
   *how IRS penalties work*"). `payoff` follows at 3.6 s with the key fact that answers it. Wrap the 2-4 words that
   matter in `*asterisks*` for the accent marker box; `~` keeps two words on one line (`*6~agree*`). Prefer a
   photo with a person's face when two stories are otherwise equal, and set `focus` on the face.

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
8. Commit and push. The shell can't reach the paper sites (proxy 403), so check every story link in Chrome with
   `performance.getEntriesByType('navigation')[0].responseStatus` (one site per browser_batch).
9. Hand run only: show the picks and wait for **go**.
10. Write the caption files to out/cap/ (below), then post in Chrome (Posting 1-5): the carousel, the .og Reels and
    Stories and the Page Reels for every paper except Sports (held for midday), the nine Uncs Group Facebook posts,
    then their first comments. Record, commit and push, and report to the owner.

Caption files (out/ is not in git): for each post, `out/cap/<paper>-ig.txt` = `make_posts.full_caption(post,
make_posts.load_story(post))`, `<paper>-fb.txt` = the same with "link in bio" replaced by its story URL (from
public/ig/posts.json, today's entries), `<paper>-fbhook.txt` = `make_posts.fb_caption(post, story)`; plus
`out/cap/carousel.txt` = `make_posts.carousel_caption(pairs)` and `out/cap/urls.json` (paper -> story URL). Turn a
file into a JS string for the paste helper with `python3 -c "import json;print(json.dumps(open(PATH).read()))"`.

## Keeping the posting run small
Every screenshot, zoom and page read stays in the session, and all of it is resent on every later step, so one
session posting 45 times costs far more per post at the end than at the start. So:
- The main session posts the carousel (Posting 1) itself; everything else goes through **fresh helper agents, one
  batch at a time, never in parallel** (one Chrome). Start each batch with the Agent tool (general-purpose,
  `run_in_background: false`) and wait for it before starting the next, in POSTS order:
  - .og Reel + Story (Posting 2): three papers per agent;
  - Page Reels (Posting 3): four papers per agent;
  - the nine Uncs Group Facebook posts (Posting 4): one agent;
  - the first comments (Posting 5): one agent.
- Give each agent a short brief file (out/cap/AGENT_<step>.md) so it reads nothing else: the date, which browser
  to `select_browser`, its papers with each one's ids from the table, the media paths, which out/cap caption file
  to paste, the story URLs, the rules (Post to check, no Boost/ads, no passwords/terms, never David's personal
  profile, stop on dialogs, never post twice), and to read only "Posting" > General, Helpers and its own section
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

## Posting
### Business Suite in Chrome (the default)
General:
- Work in a new tab.
- `file_upload` only accepts files under /home/claude.
- Refs from `find` are only valid in that page load: always `find` again after a load.
- Positions below are for a 1176x1019 window. The desktop's window is often about 1400x845 instead: then use
  `find` refs and small zoomed screenshots.
- Each browser_batch may act on one site only: a navigate to another site starts a new batch.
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

Positions for a 1465x812 screenshot frame (the desktop, Dec. 22, 2026; check the frame size first, and take one
screenshot before the first click):
- **Reel:** Post to (540,156), Page row (282,220), .og row (282,254), Add Video (310,269), Next and Share (1200,766),
  Done (923,322). Page Reels have a second Next. Paste the caption before uploading the video.
- **Story:** Share to (540,109), Page row (282,173), Add photo (543,347), Edit (662,236), More stickers (331,365),
  Link (573,229), URL (570,379), sticker text (550,451), Apply (673,492), resize JS once, dialog Apply (1159,632),
  wait 9 s, Share (1205,563). To confirm, open Planner about a minute later: it lists the Story as "Active".
- **Uncs Group composer:** Post to (300,180), Page row (96,245), Instagram row (96,277), Maybe later (897,523). Paste
  the text before adding the photo. "Post to" menus may list a Facebook Group: leave it unticked.

Positions for a 1568x618 screenshot frame (the desktop maximized on its wide monitor, Dec. 23, 2026):
- **Reel:** Post to (650,109), Page row (600,154), .og row (600,178), Escape, caption (600,270; on a Page Reel 600,320),
  Add Video (489,188), upload, wait 10-13 s, Next (1112,586), Share (1111,586), Done (918,227). Page Reels have a
  second Next (1117,565).
- **Story:** Share to (650,76), Page row (600,121), Escape, Add photo (652,242), Edit (735,165), More stickers (502,262),
  Link (673,167), URL (672,273), sticker text (650,323), Apply (743,352), no resize needed when the sticker already
  sits on the dark band, dialog Apply (1082,450), wait 9 s, Share (1115,394). Planner lists it about 40 s later.
- **Uncs Group composer:** Post to (210,125), Page row (67,171), Instagram row (67,194), text (200,310), Add
  photo/video (100,207), Publish (345,588), Maybe later (900,372). Paste the text before adding photos.

If that window is 2843x1065 (a 1568x587 frame; Dec. 24, 2026): Reel Next and Share are at y 555; in the Story dialog More
stickers y 252, Link 157, URL 262, sticker text 312, Apply 340, dialog Apply 438. Read the sticker's URL field back
before Apply. If pasted text is missing from the preview, type and delete a space.

"Unable to Publish to Instagram ... try again later" (seen Dec. 23): click Ok, confirm on instagram.com/<handle>/ that
nothing went up, then retry once. It worked on the second try.
Uploads are capped at 3.8 MB a call: re-encode a bigger Reel first (`ffmpeg -i IN -c:v libx264 -b:v 2500k -maxrate
3000k -bufsize 5000k -pix_fmt yuv420p -c:a copy -movflags +faststart OUT`).

### 1. @uncs_group carousel (main session)
1. Open `latest/composer/?asset_id=1582530668268112&business_id=3120713961605285`, wait ~6 s, apply the patch.
2. Post to: untick row 1 (the Uncs Group Page), press Escape; it must read "uncs_group" only.
3. Click Add photo/video, `find` the input, and `file_upload` the cover then each card in POSTS order, in one call
   (10 files, under 3.8 MB).
4. Click the text box and paste out/cap/carousel.txt.
5. Check: 10 rows read "1080 x 1350", the preview starts with the cover, "Set date and time" is off. Publish, then
   "Maybe later" on the ad prompt.

### 2. Each .og account: Reel, then Story
**Reel:**
1. Open `latest/reels_composer/?asset_id=<Facebook Page id>&business_id=3120713961605285`. Use the Page id; an
   Instagram id fails.
2. Wait 7 s, then apply the patch.
3. Post to (390,164): untick the Page row (114,232). Press Escape once, then zoom: it should read the handle only.
4. Click Add Video (142,284), `find` the input (ref_164), and `file_upload` the mp4.
5. Click the caption box (ref_46) and paste out/cap/<paper>-ig.txt (`make_posts.full_caption`).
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
4. In Description (ref_55), paste out/cap/<paper>-fb.txt (the full caption with the story URL for "link in bio").
5. Click Next (1082,971), then the Edit step's Next (1088,852), then Share (1082,971), then Done (788,416). Leave
   the "Share to Facebook story" toggle off.
6. If the Reel fails, post the fallback card from `latest/composer/?asset_id=<Page id>&...` with only the Page
   ticked.

### 4. Uncs Group Facebook Page: nine posts
Right after 1-3, all nine now, in POSTS order (Sports included), never scheduled.
1. Open `latest/composer/?asset_id=1582530668268112&business_id=3120713961605285`, wait ~6 s, apply the patch.
2. Post to: untick the uncs_group Instagram row so it reads "Uncs Group" only.
3. Add photo/video, `file_upload` public/ig/<DATE>-<paper>-fb.jpg, paste out/cap/<paper>-fbhook.txt.
4. "Set date and time" off, Publish, "Maybe later". Run the beforeunload stopper, reload, next paper.

### 5. First comments: "Read more: <story URL>" on each Uncs Group post
Business Suite has no comment box, so comment on facebook.com.
1. Switch the profile first: account menu (top right) > "Switch to Uncs Group". The Uncs Group Page is
   https://www.facebook.com/profile.php?id=61597373069948.
2. Find each of today's nine posts by its hook text, open its comment box and check it reads "Comment as Uncs
   Group". If it shows any other name (e.g. David Teng), stop.
3. Type `Read more: <story URL>` and press Enter. Skip a post that already has a "Read more:" comment.
4. Leave the profile on Uncs Group and tell the owner, so he can switch back.

## Recording (captions/published.json)
Write with `json.dumps(d, ensure_ascii=False, indent=1)+"\n"` (indent **1**). The main session writes each agent's
results as they come in (a post that failed or was skipped gets `"skipped: <why>"` instead of "done"):
```
"<DATE>": {
 "uncs_group": "carousel via Business Suite (Chrome), 10 slides, published <HH:MM>",
 "<paper>": {"ig_reel": "done <HH:MM> via Business Suite (Chrome)", "story": "done <HH:MM> via Business Suite (Chrome)",
             "page_reel": "done <HH:MM> via Business Suite (Chrome)", "fb_time": "<HH:MM>", "fb_url": "<story URL>",
             "fb_comment": "done <HH:MM> via facebook.com (Chrome) as Uncs Group"},
 "computer": "desktop FalconNW-Arc"
}
```
Entries without `"via": "api"` were posted in Chrome: the (paused) API script treats them as done.
Then commit, push, and add a one-line note under Status below. Replace the old note; keep only the latest.

## Extra Reels (about 11:20 a.m. "am" and 5:20 p.m. "pm")
- Each .og account gets 2 more of its paper's stories a day as Reels.
- **Sports Unc:** no "am" extra (its midday calendar post takes that place). Its "pm" Reel follows the calendar:
  on `second_reel: true` days it is the second reel the day's entry describes, with `hook` and `question` per
  runbooks/sports-midday.md; on other days its strongest fresh story, also with a hook and a question. A huge story
  (same runbook) bumps the theme here too.
- Pick per paper: its next strongest story by the rule in Steps 3 (excitement, views, debate), from today or
  yesterday, with a usable photo and credit. Not the story already posted that morning, and
  not posted in the last 7 days (check posts.json, captions/, captions/extras/). Fashion may use its 2nd-hottest
  trend. If a paper has nothing fresh, skip it for the slot.
- Write `captions/extras/<DATE>-<slot>.json` (format in make_posts.main_extras): key `<paper>-am`/`<paper>-pm`,
  kicker, `hook`, `payoff` (Steps 4), three stats, caption ending "Full story: link in bio."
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
- Never put any Meta token (the graph.facebook.com network secret, a Page token, `GRAPH_TOKEN`) in chat, logs or
  the repo.
- Never create ads. Logins and accepting terms are the owner's job.

## For the Dec. 27, 2026 morning run only (delete this section once posted)
- **Outdoor's pick is already chosen by the owner:** the St. Anthony Sand Dunes winter closure, story
  `s-st-anthony-sand-dunes-egin-hamer-winter-closure-jan-1-2027`, `"edition": "2026-12-26-outdoor.json"`. Copy its
  headline, stats, hook, payoff, photo, focus and caption from `captions/extras/2026-12-26-outdoor-dunes.json` into
  POSTS (paper `outdoor`, no `key`), add an `fb_hook`, and post it everywhere Outdoor normally goes. It has not been
  posted anywhere yet, so its posts.json entry doesn't count as a repeat.

## Status
2026-12-26: the owner's hand run posted everything through Business Suite in Chrome from the desktop FalconNW-Arc: carousel (10 slides) 05:53, 8 .og Reels + Stories 05:56-06:21 (Sports held), 8 Page Reels 06:24-06:34, 9 Uncs Group Facebook posts 06:38-06:44, link comments 06:46-06:48 as Uncs Group. Owner's extra: a Bills-Broncos Reel on @sportsunc.og (06:22) and the Sports Unc Page (06:35), recorded as `sports-bills`, plus its Story (07:40). Sports' midday posts went up early on his ask: World Juniors Story 07:42, carousel on @sportsunc.og 07:45 and the Sports Unc Page 07:46 (`sports-cal`), so nothing is left for the 11:41 run. Second hand run (pm extras, all nine papers, with Stories on the owner's ask): .og Reels + Stories 14:24-14:51, Page Reels 14:54-15:06, recorded as `<paper>-pm`, so the 5:20 p.m. slot is done. Owner's evening extra, Contact! WW1 Aces on Game Unc's accounts: Reel 19:42, Story 19:43 ("Play free" sticker to the game), Page Reel 19:45, recorded as `game-contact`. Nor'easter extra on News Unc's accounts: Reel 21:27, Story 21:28, Page Reel 21:30, recorded as `news-noreaster`. The 5:04 scheduled session had no Chrome tools, fifth day in a row.
