# Uncs Group daily social posts ("run today's")

The workspace holds ten repos from GitHub `outdooruncs-maker`: uncsgroup (this one, uncsgroup.com), outdoor-unc,
fununc, sportsunc, financeunc, newsunc, gameunc, dripunc, fashionaunt, casaaunt. Nine papers a day, in this order:
outdoor, fun, sports, news, game, finance, drip, fashion, casa.

## Runbooks in this repo
- `runbooks/daily-releases.md`: **the plan.** What goes up, where and when; both daily posting tasks run it.
- This file: how to build and post (picks, cards, browser, ids, Posting, Recording, Rules).
- `runbooks/voiced-reels.md`: how to make a voiced video.
- `runbooks/sports-midday.md`: Sports Unc's 30-day calendar and its writing rules.
- `runbooks/facebook-comments.md`: the Uncs Group Facebook post's link comment.
- `runbooks/linkedin-daily.md`: the daily LinkedIn post on the Uncs Group page.
- `runbooks/linkedin-comments.md`: adds the story link to scheduled LinkedIn posts once they're live.
- `runbooks/deal-sweep.md`: the nightly deal freshness sweep across the sites.
- Run times live only in the scheduled tasks.

## What goes up each day
Two releases, noon and 5 p.m. Pacific, each paper's story on Instagram, Facebook and YouTube at the same minute:
runbooks/daily-releases.md.

**Every video** has an on-screen `hook` from the first frame, a `payoff`, and a `question` on its last beat (Steps 4), and no
collaborator invite (an invite waits for the owner to accept it in the app; everything here runs hands-off).

**Stories are paused** on every .og account until it passes 100 Instagram followers (all had 14-20 on Dec. 31,
2026; the owner checks). Then one a day, with the link sticker and a poll.

How: **everything posts from Chrome on the owner's DESKTOP** (FalconNW-Arc), fully hands-off: Meta Business Suite for Instagram
and Facebook, facebook.com for the link comment, YouTube Studio for Shorts, by helper agents (Posting, below). Never run
`make_posts.py --publish`. If the desktop is off or its Chrome isn't connected, the run stops, writes a stop report and
push-notifies the owner to turn it on (Run trail); it does not post from another computer.

## Who runs it
- Two scheduled tasks: "Uncs Group: noon release" and "Uncs Group: 5 p.m. release". They need no "go", and were created from a
  chat with all ten repos, so their sessions start with them.
- A run the owner starts by hand (e.g. "Kick off?") is different: show him the picks and wait for his **go**.
- One Chrome run at a time, nothing overlapping.

## Run trail, resume and stop reports (every run, scheduled or by hand)
- **Trail:** keep `captions/runlog/<DATE>.md`. At each stage append one line `HH:MM <stage>` and commit and push
  it right away (it's small): `started`, `cards ready` (built or reused), `reels ready`, `links checked`,
  `chrome ok (<computer>)`, `reels scheduled`, `shorts scheduled`, `carousel`, `uncs fb post`, `comment`, `done`.
  A second run the same day appends below the first, starting with `started (run 2)`. If a run is cut off
  (usage limit, time), its last line shows where.
- **Stop report:** whenever a run stops before `done`, for any reason, append `HH:MM STOPPED: <exact reason>`
  (the error text, or which check failed), commit, push, and send the owner a push notification with that
  reason in one line.
- **One run at a time:** if today's runlog shows a run whose last line isn't `done` or `STOPPED` and that line is under 60 minutes
  old, another session is posting: stop with one line. (A task held while its computer was off starts late, on top of a catch-up run.)
- **Resume, don't redo:** at the start, read today's runlog, `captions/published.json` and the files on disk:
  - If today's cards and captions are already committed (`public/ig/<DATE>-cover.jpg`, `captions/<DATE>.md`
    and `DATE` in make_posts.py is today), skip Steps 2-5 and reuse them; still run Steps 1 and 6 (fetch the
    papers, make the Reels; out/ is not in git) and the Step 7 sheets.
  - Post only what published.json doesn't show as `done`, `scheduled` or `skipped` (scheduled counts as posted), checking Business Suite first for anything a stopped
    run may have half-posted (No duplicates).
  - If published.json shows today complete, stop with one line.

## Graph API (not used)
Dropped on Jan. 1, 2027 (owner's call). make_posts.py's `--publish` code stays in the repo but is never run. Never put
any Meta token in chat, logs or the repo.

## Which browser posts: the desktop only
1. `list_connected_browsers`, then `select_browser` the DESKTOP, "FalconNW-Arc" (Chrome deviceId
   1d20dc55-d4c1-4f16-82b6-c92336762425), even when other browsers are listed. Check:
   - Business Suite loads, signed in as David Teng;
   - "Post to" lists the accounts.
2. If the desktop's Chrome isn't connected or fails those checks: stop, write the stop report, and push-notify the owner
   ("Your desktop's Chrome isn't connected; turn the desktop on and open Chrome, then the next run catches up"). Don't
   post from the Omnibook laptop (deviceId 24b0ddf3-56d2-4bb7-b69a-c5c053574267, "DT_Omnibook").
3. The next scheduled run resumes whatever was missed (Run trail, Resume), so nothing needs redoing by hand.

In reports, call it "your desktop (FalconNW-Arc)". Device ids change when Chrome or the extension is reinstalled:
update them here when they do.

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

## YouTube channels (Google account ogunc@uncsgroup.com)

| Channel | Handle | Channel id |
|---|---|---|
| Uncs Group | @uncs_group | UCHC493rGD35My8JQfMW0Ztw |
| outdoor | @outdoorunc_og | UCFb_GuPcnif9cnpZOamakTg |
| fun | @fununc_og | UCSVQ5TOXBM0Wzte_HuvR7TQ |
| sports | @sportsunc_og | UC0W6rH5yMDmi8Swr4k7BGvg |
| news | @newsunc_og | UC66n-D6nAVChlrK_0mzij5Q |
| game | @gameunc_og | UCOos-eMupZZeercPfnyamuA |
| finance | @financeunc_og | UCfekFT7F8Ku9Y6zrWai4iVg |
| drip | @dripunc_og | UCaYg8eqEsvVdhMkanQKR2qg |
| fashion | @fashionaunt_og | UCF9xC5gCufbdjOWMxe0jygQ |
| casa | @casaaunt_og | UCILppesziJE5HKhpHiVuFNA |

- **Switch inside Studio:** the account picture (top right) > Switch account > the channel. Switching on youtube.com
  doesn't move Studio. Then open `studio.youtube.com/channel/<id>`: it only loads for the channel you're switched to, so it
  proves you're on the right one ("you don't have permission" means you aren't). Check the name at the top left before
  every upload, and switch back to Sports Unc when done.
- Banners: `tools/make_yt_banner.py` (same letter size on every paper).

## Steps
1. Clone or pull only uncsgroup in full, write `started` to today's runlog (Run trail, above), then fetch the nine papers with `python3 tools/fetch_papers.py <date>`.
   It takes about 20 seconds and pulls only their story files, logos, Trend Pulse and the photos of the last
   2 days, instead of several GB. Run it again to refresh. Never clone the papers in full for this job.
   If a paper says "FAILED git clone ... could not read Username", this session wasn't given that repo: call the add_repo
   tool (owner `outdooruncs-maker`, access read) for each failed one, skip its clone command, and run fetch_papers.py
   again. Only if add_repo is refused or missing, write the stop report with its exact answer. In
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
   - **Each paper's proven angle** (December's data): News, a clash with real stakes; Sports, a star plus a milestone;
     Outdoor, a closure, limit or rule change with the place name first; Fun, a change to a trip people booked, park
     or ship name first; Game, something free, esports drama, a POV meme now and then; Finance, one plain question
     about the viewer's money, answered; Drip, the drop or collab name first, with date and price; Fashion, brand
     drama, a quote, a celebrity look (deals go in one weekly "sale of the week" Reel); Casa, "Check the ___" plus
     the risk, or one eye-candy room or product a week.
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
     last beat.
   - Story storage:
     - Drip: `content/editions/<date>.json`.
     - Fashion: `_source/content/editions/<date>.json`.
     - Casa: `_build/content.py` (its 15 newest; no credit means "Photo: Unsplash").
     - If a paper has no edition for today yet, set `"edition"` to yesterday's file.
4. Edit `DATE` and `POSTS` in `make_posts.py`. Each post has:
   - `paper`, `story`, `kicker`, `headline`, `caption`, `fb_hook`, `hook`, `payoff`, `question`, and `stats` (three
     entries: value and label);
   - optionally `edition`, `focus` (crop center), `photo` and `key`.

   About `hook` and `payoff` (the Reel's text, tools/make_reels.py): `hook` is on screen from the first frame, a
   true, curiosity-making line under ~10 words, in plain spoken words rather than a headline ("Congress just changed
   *how IRS penalties work*"). `payoff` follows at 3.6 s with the key fact that answers it. Wrap the 2-4 words that
   matter in `*asterisks*` for the accent marker box; `~` keeps two words on one line (`*6~agree*`). Prefer a
   photo with a person's face when two stories are otherwise equal, and set `focus` on the face.

   About `question`: one open question a viewer can answer in a few seconds, never yes/no. It shows on the Reel's
   last beat, and ends the caption.

   About `fb_hook`: one true, curiosity-making sentence under ~110 characters, with no hashtags, no link and at
   most one emoji. (`fb_time`/FB_SLOTS are no longer used.)
5. Run `python -X utf8 make_posts.py` (needs Pillow and resvg-py). It makes:
   - `public/ig/<DATE>-<paper>.jpg` (carousel cards), `<DATE>-<paper>-fb.jpg` (Facebook cards) and
     `<DATE>-cover.jpg`;
   - `captions/<DATE>.md` and the /ig/ link pages;
   - `assets/kits/<DATE>/`: the main stories, photos and logos, so a later session can rebuild the Reels. Commit it.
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
10. `python -X utf8 make_posts.py --caps` writes out/cap/ (below). Then upload with the release time, record, commit and push,
    and report (runbooks/daily-releases.md 3-5).

Caption files (out/ is not in git; `make_posts.py --caps` writes them): `out/cap/<paper>-ig.txt` (full_caption),
`<paper>-fb.txt` (the same with the story URL for "link in bio"), `<paper>-question.txt`, `carousel.txt`,
`uncs-fb.txt`, `uncs-fb-comment.txt` and `urls.json`. 5 p.m. stories: build their captions the same way from
their extras file. Turn a file into a JS string for the paste helper with
`python3 -c "import json;print(json.dumps(open(PATH).read()))"`.

## Keeping the posting run small
Every screenshot, zoom and page read stays in the session, and all of it is resent on every later step, so one
session posting 45 times costs far more per post at the end than at the start. So:
- The main session posts the carousel (Posting 1) itself; everything else goes through **fresh helper agents, one
  batch at a time, never in parallel** (one Chrome). Start each batch with the Agent tool (general-purpose) and wait for it
  before starting the next, in POSTS order:
  - Reels (Posting 2B), Instagram and Facebook: three papers per agent; after the release, the AI labels (2A): one agent;
  - YouTube Shorts (Posting 3): three papers per agent;
  - the Uncs Group Facebook post, and the link comment once it's live (Posting 4-5): one agent.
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
  second Next (1112,586) in the Feed preview, (1117,565) in the Reel preview.
- **Story:** Share to (650,76), Page row (600,121), Escape, Add photo (652,242), Edit (735,165), More stickers (502,262),
  Link (673,167), URL (672,273), sticker text (650,323), Apply (743,352), then resize JS once (step 6 of Story), dialog Apply (1082,450), wait 9 s, Share (1115,394). Planner lists it about 40 s later.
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
5. Check: 10 rows read "1080 x 1350" and the preview starts with the cover. Turn on "Set date and time" (the date is today), then set the
   hour, minutes and AM/PM one at a time, check them, then Schedule. Close any tip or "ad post" notice first; they shift the page. "Maybe later" on any ad prompt.

### 2A. A voiced Reel: schedule by 2B, then add Meta's AI label the minute it's live
Meta requires its AI label on a Reel with a realistic AI voiceover. Business Suite has no such switch, facebook.com/reels/create refuses
our uploads ("not authorized") and the .og Instagram accounts have no scheduling on instagram.com (tested Jan. 2, 2027). So:
1. Schedule it like a silent Reel (2B).
2. Book the label: right after the uploads, use `send_later` (Claude Code Remote) to bring this same session back 2 minutes after the
   release time, to add the labels and check the release. If that tool is missing, say so in the report.
3. After the release, add it on each live voiced Reel. Positions for the 1568x587 frame:
   - **Facebook** (as the paper's Page): account picture (1548,15) > See all profiles (1460,153) > the paper; read the names, the order
     changes. Find the Reel's id on the Page's Reels tab (`profile.php?id=<profile id>&sk=reels_tab`), open `facebook.com/reel/<id>`, "..." (900,560) >
     Edit reel (753,425) > scroll to **Add AI label** and turn it on (367,464; **Boost post** just below stays off) > Save (198,568), wait
     30 s. Outdoor's editor is a pop-up: Next (779,540), Add AI label (898,326), Save (784,443). On a "Hosting an event?" offer choose
     "Publish Original Post". Switch back to David Teng at the end.
   - **Instagram** (as the .og account): More (20,559) > Switch profiles (48,488) > the account, reading the row's name; open the Reel as
     `instagram.com/p/<code>/`, "..." (989,41) > Edit (998,94; Delete is just above it) > Add AI label (1078,285) > Done (1088,60). Switch back to uncs_group at the end.
   - In the 1568x618 frame: Facebook "..." (912,591), Edit reel (766,456), Add AI label (367,496), Save (198,599); Outdoor's pop-up Next (784,568),
     label (898,341), Save (784,458). Instagram More (20,589), Switch profiles (48,519), label (1081,298), Done (1090,73).
   - "Welcome to your new Page!" with settings to choose: the owner's; skip that Page and report it.
   - Reload each: it must show "AI content" under the name. After changing sites in a tab, make the first click a call of its own, then batch.

### 2B. A Reel: Instagram and Facebook in one upload, scheduled (Story paused; steps kept for later)
Tested Jan. 1, 2027; positions for the 1568x618 frame.
1. Open `latest/reels_composer/?asset_id=<Facebook Page id>&business_id=3120713961605285` (the Page id; an Instagram id fails),
   wait 8 s, apply the patch. Post to must read "<Paper> and <handle>.og": both, and nothing else.
2. Turn on "Customize post for Facebook and Instagram" (465,251). Click Add Video (489,188), `find` "claude-file-input",
   `file_upload` the mp4, wait 10 s. The page moves down: take a screenshot.
3. Facebook tab: click the Text box (620,430), paste out/cap/<paper>-fb.txt. Instagram tab (549,337): click the Caption box
   (620,382), paste out/cap/<paper>-ig.txt. Read both back. On the Instagram tab scroll down 10 ticks and pick the first suggested Thumbnail (477,505).
4. Next (1112,586), Next (1116,565), then Schedule (531,107) under Scheduling options. It shows one date and time for
   Facebook (y 167) and one for Instagram (y 209). The date is already today. Set each time: click the hour (673) and type it,
   click the minutes (687) and type 00, click AM/PM (700) and type P. Scheduling needs at least 20 minutes' notice.
   Zoom in and check both dates, both times and PM before going on. Leave "Share to Facebook story" and the poll off.
5. Schedule (1105,586); "Reel scheduled!", Done.
6. Check `latest/posts/scheduled_posts?asset_id=<Facebook Page id>&business_id=3120713961605285`: one Facebook and one
   Instagram row, each with the release time. To pull one: its "..." > hover Manage post > Move to Drafts, confirm, then reload (the list updates late).
- To post right away instead, leave "Share now" and click Share.
- If a Reel fails, schedule the fallback card `out/reels/<DATE>-<paper>-card.jpg` from
  `latest/composer/?asset_id=<Facebook Page id>&...` with the same captions.

**Story:**
1. Open `latest/story_composer/?asset_id=<Instagram id>&business_id=3120713961605285` and apply the patch.
2. Share to (390,114): untick the Page row (114,182).
3. Click Add photo/video (390,365), then `file_upload` the story jpg (ref_109).
4. Click Edit (514,248) > More stickers (220,475) > Link (419,331).
5. In the Link field (418,159), enter the story URL from public/ig/posts.json. In the sticker text (398,236), enter
   "Read the story". Click Apply (525,279).
6. Make the "Read the story" sticker a bit smaller than its default size (owner's call), pill and text together: run
   the resize JS below once, and a second time only if it barely changed. The text must stay easy to read. It must sit on the dark band below the
   photo's subject, not on the subject, headline or stats.
7. Click the dialog's Apply (1036,756), wait ~8 s, then Share (1085,593).
8. If no Link sticker is offered, skip that Story and say so.

Resize JS:
`const h=document.querySelector('[aria-label="resize"]');const r=h.getBoundingClientRect();let x=r.x+r.width/2,y=r.y+r.height/2;const o=(x,y,u)=>({bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:1,pointerType:'mouse',isPrimary:true,button:0,buttons:u?0:1,view:window});h.dispatchEvent(new PointerEvent('pointerdown',o(x,y)));h.dispatchEvent(new MouseEvent('mousedown',o(x,y)));for(let i=1;i<=12;i++){for(const t of [h,document,window]){t.dispatchEvent(new PointerEvent('pointermove',o(x-i*3,y+i)));t.dispatchEvent(new MouseEvent('mousemove',o(x-i*3,y+i)));}await new Promise(r=>setTimeout(r,30));}for(const t of [h,document,window]){t.dispatchEvent(new PointerEvent('pointerup',o(x-36,y+12,1)));t.dispatchEvent(new MouseEvent('mouseup',o(x-36,y+12,1)));}`

### 3. Each paper's YouTube Short, scheduled
Positions for the 1568x618 frame; about 3 minutes a Short.
1. Switch to the paper's channel (YouTube channels, above), open `https://studio.youtube.com/channel/<id>/videos/upload?d=ud`, wait
   6 s, and check the id in the address and the channel's name on the left. If the channel changes by itself, another chat is
   using YouTube: wait 2 minutes, check once more, then stop.
2. `find` the hidden file input, `file_upload` the mp4, wait 9 s. Title (690,163): ctrl+a, type it. Description (690,245): type it.
   Read both back.
3. "No, it's not made for kids"; leave "AI use" alone. Next three times (1018,572); the Checks step must show no issues.
4. Schedule (818,322): the date (it defaults to tomorrow: type today), then the time box (685,274): ctrl+a, type `12:00 PM` or `5:00 PM`, Enter. Check the date, the time
   and GMT-0800 (GMT-0700 in summer). Schedule (1010,572). Note the link.
   "Daily upload limit reached": stop the unverified channels for this release, still do the verified ones (order: runbooks/daily-releases.md 3), and tell the
   owner; the one-time verification (phone code, then Access features, per channel) is his job.
5. Check the channel's Shorts list: it shows once, as Scheduled. Switch back to Sports Unc after the last one.

### 4. Uncs Group Facebook Page: one daily post
1. Open `latest/composer/?asset_id=1582530668268112&business_id=3120713961605285`, wait ~6 s, apply the patch.
2. Post to: untick the uncs_group Instagram row so it reads "Uncs Group" only.
3. Paste out/cap/uncs-fb.txt, then Add photo/video and `file_upload` public/ig/<DATE>-cover.jpg.
4. Turn on "Set date and time" and set today and the release time; check both, then Schedule. "Maybe later" on any ad prompt.

### 5. Its first comment on facebook.com
Business Suite has no comment box, so comment on facebook.com.
1. Switch the profile first: account menu (top right) > "Switch to Uncs Group". The Uncs Group Page is
   https://www.facebook.com/profile.php?id=61597373069948.
2. Find today's post by its first line, "Today's 9 stories worth your scroll", open its comment box and check it
   reads "Comment as Uncs Group". If it shows any other name (e.g. David Teng), stop.
3. Paste out/cap/uncs-fb-comment.txt and press Enter, unless that comment is already there.
4. Switch the profile back to David Teng (account menu > "Switch to David Teng"), so the owner's Facebook is as he left it.

## Recording (captions/published.json)
Write with `json.dumps(d, ensure_ascii=False, indent=1)+"\n"` (indent **1**). The main session writes each agent's
results as they come in (a post that failed or was skipped gets `"skipped: <why>"`):
```
"<DATE>": {
 "uncs_group": "scheduled 12:00",
 "uncs_fb": {"post": "scheduled 12:00", "comment": "done <HH:MM> via facebook.com (Chrome) as Uncs Group"},
 "<paper>": {"ig_reel": "scheduled 12:00", "page_reel": "scheduled 12:00", "youtube": "<URL>", "story": "<id>", "voiced": true},
 "<paper>-pm": {... "scheduled 17:00" ...},
 "computer": "desktop FalconNW-Arc"
}
```
The next run changes "scheduled" to "done" once it has seen the post live. Then commit, push, and add a one-line note under
Status below. Replace the old note; keep only the latest.

## Rules
- Keep the photo credit on the image. Never use screenshots of creators' videos.
- No duplicates: never post the same thing twice to an account. When replacing a post, delete the old one first.
- Never put any Meta token (the graph.facebook.com network secret, a Page token, `GRAPH_TOKEN`) in chat, logs or
  the repo.
- Never create ads. Logins and accepting terms are the owner's job.
- **YouTube Shorts: at most 3 a day per channel**, all runs and hand-made ones together, never two public within 4 hours, and
  only between 8 a.m. and 9 p.m. Pacific. Before uploading, count today's Shorts on that channel in Studio's Content list.

## Status
2027-01-02: noon release live on all platforms (run from David's chat); Fun's Facebook Reel still needs its AI label (new-Page dialog is the owner's).
