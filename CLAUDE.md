# Daily Instagram run for @uncs_group ("run today's")

The workspace folder holds ten repos from GitHub `outdooruncs-maker`: outdoor-unc,
fununc, sportsunc, financeunc, newsunc, gameunc, dripunc, fashionaunt, casaaunt, and
uncsgroup (this one, uncsgroup.com). Each day has one post per paper on @uncs_group, six in all
(outdoor, fun, sports, news, game, finance). Since Dec. 8, 2026 (owner's call, Dec. 7) a day has
nine papers and eleven posts:
- the six on @uncs_group, as before;
- the same Fun and Game posts again on @fununc.og and @gameunc.og (`PAPERS[...]["ig_also"]`);
- Drip Unc, Fashion Aunt and Casa Aunt on their own accounts only: @dripunc.og, @fashionaunt.og,
  @casaaunt.og (`PAPERS[...]["ig"]`). See "Other accounts" and "New papers" below.

## Steps
1. `git pull` all the repos. The sportsunc and financeunc pulls can be slow, so run them in the background.
2. List the candidate stories: `python tools/ig_candidates.py <workspace> <YYYY-MM-DD>`.
   Read the bodies of the stories you're considering with `tools/ig_bodies.py <workspace> <date> <ids...>`.
3. Pick the best story for each paper. **Fashion Aunt goes by the Trend Pulse** (owner's rule, Dec. 8, 2026):
   run `python tools/fashion_trend_pick.py <workspace> <YYYY-MM-DD>`. It ranks the live Trend Pulse rows by the
   site's own heat score and picks the hottest trend that has a story or deal with a photo and wasn't Fashion's
   post in the last 7 days, trying the 2nd and 3rd hottest if the 1st is a repeat; if none of the top 3 works,
   it falls back to the leading story. Use its pick (the story can be a few days old, since the trend is
   current; for a deal, confirm on the site that it's still live). After posting, run it again with `--record`. Avoid repeating a topic from recent days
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
7. Show the user the day's picks (nine papers) and wait for an explicit **go**.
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
   Each paper gets `"posted via Business Suite (Chrome)"`; for fun and game add which accounts,
   e.g. `"posted via Business Suite (Chrome) to @uncs_group and @fununc.og"`.
   Running `make_posts.py --publish` should then print "Nothing to post". Commit and push.

## Which browser posts (owner's call, Dec. 14, 2026)
Posting can run from EITHER computer's Chrome. Try the desktop first, then fall back to the laptop:
1. `list_connected_browsers`. First choice is the DESKTOP, named "FalconNW-Arc" (Windows; on Dec. 14 its Chrome was
   deviceId 1d20dc55-d4c1-4f16-82b6-c92336762425, listed as "Browser 1"). `select_browser` it, open Business Suite and
   check it's postable (signed in as David Teng, the composer loads, "Post to" lists the accounts).
   NAMES (owner, Dec. 14, 2026): the desktop is FalconNW-Arc. "DT_Omnibook" / "dt-omnibook" is NOT the desktop; older
   notes below that call the desktop DT_Omnibook, and that call deviceId 24b0ddf3-56d2-4bb7-b69a-c5c053574267 "the
   desktop's Chrome", are wrong. Treat 24b0ddf3-... as the other (laptop) Chrome unless the owner says otherwise.
2. If the desktop's Chrome isn't connected or isn't postable, fall back to the OMNIBOOK LAPTOP's Chrome (the other
   connected browser) and check it the same way. Say in the report which computer posted.
3. Only if neither is connected and postable: stop and notify the owner.
The old rule "never use the laptop" is withdrawn. Device ids change when Chrome or the extension is reinstalled, so
update the ids here when they change.
When the Claude desktop app is offline, the scheduled tasks can't start at all (fire_trigger: "The computer this routine
runs on isn't connected"); a chat session can still run the whole post itself through whichever Chrome is connected
(Dec. 14: the morning post was run that way from a chat at about 8:45 a.m.).

## Automatic morning run (owner's call, Dec. 8, 2026; starts Dec. 9)
The owner asked for the daily posts to go up every morning with no prompt and no "go" from him. A
scheduled task runs this file's steps on its own at 5:04 a.m. Pacific (moved from 6:40 on Dec. 10, 2026; the papers' morning updates now finish by about 4:45 a.m.; the check runs at 5:47, 6:47 and 7:47). For that run:
- **No go needed.** Skip step 7 (show picks, wait for go). Rule "Nothing is published without the user's
  go" does not apply to the scheduled run; it still applies to any run the owner starts by hand.
- **Where each post goes, in this order (owner's call, Dec. 8, 2026: all Instagram first, then Facebook):**
  1. Instagram, @uncs_group: **ONE carousel** (owner's call, Dec. 9, 2026; from Dec. 10), not nine posts.
     Composer asset_id 1582530668268112, business_id 3120713961605285; open "Post to" and **untick the Uncs Group
     Facebook Page**, so it reads "uncs_group" only. Slides, in order: `public/ig/<DATE>-cover.jpg` (made by
     make_posts.py: the Uncs Group wordmark, the date and one row per paper), then every paper's card in POSTS order
     (at most 10 slides in all, so at most 9 papers). Upload them all in one `file_upload` call with every path, in
     order, through Add photo > Upload from desktop. Check that the preview shows a carousel in the right order with
     the cover first. Caption = `make_posts.carousel_caption([(p, make_posts.load_story(p)) for p in POSTS])` (also
     in captions/<DATE>.md under "@uncs_group carousel"). If a paper is skipped that day, leave it out of POSTS, so it's
     not on the cover or in the carousel. In published.json record it as `"uncs_group": "carousel via Business Suite
     (Chrome), N slides"`, plus each paper's own-account and Facebook lines as before.
  2. Instagram, each paper's own .og account: **a Reel plus a Story with a link** (owner's call, Dec. 10, 2026; from
     Dec. 11), in place of the still card post. After make_posts.py, run `python3 tools/make_reels.py` (about 45 s per
     paper). It writes, in the gitignored out/reels/, `<DATE>-<paper>-reel.mp4` (10 s, 1080x1350) and
     `<DATE>-<paper>-story.jpg` (1080x1920). Look at a frame of each Reel and at each Story image before posting.
     - Reel (WORKING METHOD since Dec. 11, 2026; the post composer's Add video no longer attaches videos since each .og
       account got its own Facebook Page): use the REEL composer opened with the paper's **Facebook Page id**, not the
       Instagram id: `latest/reels_composer/?asset_id=<Page id>&business_id=3120713961605285`. Page ids: sports
       1501775046355230, outdoor 1537455382780486; for any other paper, open the post composer
       `composer/?asset_id=<Instagram id>&business_id=3120713961605285`, wait ~6 s, and read it with JS:
       `document.documentElement.innerHTML.match(/"page_ids":\["(\d+)"\]/)[1]` (then add it to this list). The reels
       composer with an Instagram id fails ("Your Request Couldn't be Processed"). In the Reel composer: apply the
       file-input patch, open "Post to" (it reads "<Paper> and <handle>"), untick the Page row so it reads the handle only,
       Escape, click **Add Video** (no menu), `find` claude-file-input, `file_upload` the mp4. The preview switches to
       "Instagram reel preview" and the bar reaches 100% in ~10 s; "Checking for copyrighted content" runs; then
       **Next** enables (Create > Edit > Share steps; tested to Next on Dec. 11, not yet published, so note the
       Share-step refs when you first publish). The video must be 4:5 (a 9:16 video showed "Wrong aspect ratio" on Dec. 10). Caption = the same full_caption as the card. Don't
       touch the Boost switch. If the Reel won't upload or publish, post the FALLBACK CARD instead and say so in the report:
       `out/reels/<DATE>-<key>-card.jpg` from tools/make_reels.py (build_story_image(card=True); owner's call, Dec. 12, 2026: same
       full-bleed look as the Story, 1080x1350, no sticker gap since a feed post can't carry a link), never the older
       public/ig card (that older card stays the format for the @uncs_group carousel slides; owner, Dec. 12). Post it from `composer/?asset_id=<Instagram id>&business_id=3120713961605285` (Page row unticked),
       Add photo > Upload from desktop, same caption. This applies to the extra Reels too (key = <paper>-am / <paper>-pm).
       REEL SAFE ZONE (owner's rule, Dec. 11, 2026: the 11:20 extras showed the headline cut off in the profile's Reels
       grid): Instagram crops a 4:5 Reel to 9:16 in the Reels grid and the full-screen Reels feed (only x ~160-920 of 1080
       stays), and the phone's caption, handle and buttons cover the bottom. tools/make_reels.py (build) keeps the logo,
       credit, kicker, headline, stats and end card inside x 175-905 and at least 260 px above the bottom (SAFE_X0/SAFE_X1/
       SAFE_BOTTOM); only the photo runs full frame. When you check a Reel frame, confirm no text sits outside that box.
     - Story: open `latest/story_composer/?asset_id=<Instagram id>&business_id=3120713961605285`, apply the patch, then
       Add photo/video, `file_upload` the story jpg, Edit > More stickers > Link. Link = the story's "url" in
       public/ig/posts.json; sticker text "Read the story". Apply, then Share. If the link sticker isn't offered,
       skip the Story for that paper and say so.
       STICKER PLACEMENT (owner's rules, Dec. 11, 2026: the sticker must never cover the photo's subject, as it hid the
       shoes on Drip; keep the morning's full-photo look, since a small photo panel "doesn't look as good"; make the sticker
       smaller): the story jpg from tools/make_reels.py (build_story_image) runs the photo edge to edge over the top half,
       fading into the dark by y ~930, and leaves the band y 880-1040 of 1920 free for the sticker; the stats end 110 px above the bottom (STORY_BOTTOM; owner, Dec. 11: no blank strip at the bottom, since on the phone the reply bar sits below the Story), which Business Suite
       drops in the center. In the editor, after Apply on the link popup, drag the sticker's "resize" handle toward the
       center so the sticker is about 60% of its default width, keep it centered in the band, then zoom on the preview:
       it must sit on the dark fade below the photo's subject, not on the subject, headline or stats.
       HOW TO SHRINK IT (worked on all nine, Dec. 11, 2026): a screen drag on the handle does nothing. Run this JS (pointer
       events on the handle), wait ~1 s, zoom on the preview; the FIRST run only selects the sticker, so run it a SECOND time,
       which shrinks it to ~60%. Never a third time. `const h=document.querySelector('[aria-label="resize"]');const r=h.getBoundingClientRect();
       let x=r.x+r.width/2,y=r.y+r.height/2;const o=(x,y,u)=>({bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:1,pointerType:'mouse',
       isPrimary:true,button:0,buttons:u?0:1,view:window});h.dispatchEvent(new PointerEvent('pointerdown',o(x,y)));h.dispatchEvent(new MouseEvent('mousedown',o(x,y)));
       for(let i=1;i<=12;i++){for(const t of [h,document,window]){t.dispatchEvent(new PointerEvent('pointermove',o(x-i*3,y+i)));t.dispatchEvent(new MouseEvent('mousemove',o(x-i*3,y+i)));}
       await new Promise(r=>setTimeout(r,30));}for(const t of [h,document,window]){t.dispatchEvent(new PointerEvent('pointerup',o(x-36,y+12,1)));t.dispatchEvent(new MouseEvent('mouseup',o(x-36,y+12,1)));}`
       NO REPEATS (owner, Dec. 11): when a Story is replaced, delete the old one on instagram.com (switch account, open
       /stories/<handle>/, pick the old one by age and look, pause-free: open "..." at once > Delete > Delete).
     - published.json: `"<paper>": "reel + story via Business Suite (Chrome) to @<handle>"` (or say what was left out).
  2b. Each paper's OWN Facebook Page: the same Reel, only after every Instagram post above is done. See "Paper
     Facebook Pages" below.
  3. Facebook, the Uncs Group Page: all 9 papers, published together right after the Instagram posts (owner, Dec. 17). **New format from
     Dec. 11, 2026** (owner's call, Dec. 10, after comparing with SFGATE's Page):
     - **Card:** `public/ig/<DATE>-<paper>-fb.jpg` (make_posts.render_fb: big photo, slim dark strip with a small
       logo and the headline, 1080x1350), not the Instagram card.
     - **Text:** one hook line only, `make_posts.fb_caption(post, story)` = the post's `"fb_hook"`. Write an
       `"fb_hook"` for every post in POSTS: one sentence, under ~110 characters, that makes people curious or feel
       something (local pride, money and deals, food, people vs. big companies, a first-person test). It must be true
       to the story: no made-up claims, no bait the story doesn't pay off, no hashtags, no link, at most one emoji.
       Examples of the style: "This Napa Valley winery wants you back so bad, it got rid of its tasting fee." /
       "Death Valley has a lake again, and you can drive right up to it."
     - **All nine at once, in the morning (owner's call, Dec. 17, 2026; replaces the Dec. 11 "spread across the day"
       slots):** publish, don't schedule. Right after 2b, post the nine one after another in POSTS order from the
       composer (asset_id 1582530668268112, "Post to" with **uncs_group unticked** so it reads "Uncs Group" only):
       card, hook line, leave "Set date and time" OFF, click **Publish**, "Maybe later" on the boost prompt. FB_SLOTS,
       make_posts.fb_time and "fb_time" slots are no longer used for timing. Never his personal Facebook profile;
       never Boost. (If posts are ever found still scheduled for later, select the row's checkbox in Content >
       Scheduled, then "Publish now" in the side panel > Publish; that's how Dec. 17's nine were moved up.)
     - **Link in the first comment, right away, in the same run:** the composer has no first-comment field, so after
       all nine are up, comment on each as the Page: `make_posts.fb_comment(story)` = "Read more: <story URL>". How
       (worked on all nine, Dec. 17): open Content > Posts & reels
       (`latest/posts/published_posts?asset_id=1582530668268112&business_id=3120713961605285`) and read the post ids
       with JS: `[...new Set([...document.documentElement.innerHTML.matchAll(/12210\d{13}/g)].map(m=>m[0]))]` gives,
       in table order (newest first), post id, photo id, post id, photo id... (or click a post's title: the URL gets
       `content_id=<id>`). Open `https://www.facebook.com/<post id>`, zoom to check it's the Uncs Group post with that
       hook, focus the box with `document.querySelector('[aria-label="Comment as Uncs Group"]').focus()` (if it says
       "Comment as" anyone else, stop), type the comment, press Enter, wait ~6 s. Confirm afterward on each post with
       `document.body.innerText.match(/Read more: \S+/g)`. The ids from the Scheduled list's side panel are NOT post
       ids ("This content isn't available"). The task "Uncs Group: Facebook first comments" now runs only as a
       morning backup and adds any comment that's missing.
     - published.json for a paper: `"... ; Facebook published <HH:MM> via Business Suite (Chrome)"`, with `"fb_time"`
       = the time it went up, `"fb_url"` = the story URL, and `"fb_comment": "done <HH:MM>"` once commented.
  - Check "Post to" before every Publish. If the right account isn't offered, skip that post and report it.
  - If the composer hangs on "Publishing your post", check Content > Posts & reels (published_posts) in a new
    tab before retrying; it has gone through every time so far.
- **Stricter picks, since nobody reviews them first:** only stories from the last 2 days (Fashion Aunt: the
  Trend Pulse pick from step 3, whatever its story date); no topic repeated
  from the last 7 days of captions/; every story link must return 200; the photo must match the story and
  carry its credit. No "File photo" from past years: if a paper has no fresh story with a usable photo,
  skip that paper for the day and say so in the report.
- **Stop instead of guessing** when Chrome or Business Suite isn't reachable, a login or verification is
  asked for, or anything looks off (wrong account, a dialog you don't recognize). Never type a password,
  never accept terms, never create or boost an ad: click "Maybe later" on ad prompts.
- Finish with step 9 (published.json, commit, push), then send the owner a short report: what went up
  where, anything skipped and why.

## Extra Reels through the day (owner's call, Dec. 10, 2026; from Dec. 11)
@uncs_group posts only each paper's lead (the morning carousel). Each paper's OWN Instagram (.og) posts **2 more
of its stories a day as Reels**, from the scheduled task "Uncs Group: paper accounts' extra Reels" at about
11:20 a.m. ("am") and 5:20 p.m. ("pm") Pacific, on the Omnibook.
- Pick per paper: its best story from today or yesterday with a usable photo and credit, NOT that day's lead and
  not posted in the last 7 days (check public/ig/posts.json, captions/, captions/extras/). Same stricter rules as
  the morning run; Fashion Aunt may use its 2nd-hottest Trend Pulse trend. No fresh story with a photo: skip
  that paper for the slot.
- Write `captions/extras/<DATE>-<slot>.json` (format in make_posts.main_extras; key `<paper>-am`/`<paper>-pm`,
  kicker, three stats, caption in the paper's usual Instagram style ending "Full story: link in bio."), then
  `python -X utf8 make_posts.py --extras <file>` (cards + /ig/ link pages) and
  `python3 tools/make_reels.py --posts <file>` (Reels in out/reels/). Check a frame of each Reel. Commit and push
  BEFORE posting, so /ig/<paper>/ lists the story when someone taps the bio link.
- Post each Reel to its paper's own account exactly like the morning Reels ("Automatic morning run" item 2,
  Reel part; caption = make_posts.full_caption(post, story)). No Story, no carousel, no Uncs Group Facebook post for extras.
- After ALL the slot's Instagram Reels are up, post the same Reels to each paper's own Facebook Page ("Paper Facebook
  Pages" below).
- Record in captions/published.json under the date: `"<paper>-am": "extra reel via Business Suite (Chrome) to
  @<handle>; reel to the <Paper> Facebook Page"` (or `-pm`). Commit and push.

## Paper Facebook Pages (owner's call, Dec. 12, 2026; from the 5:20 p.m. extras that day)
Each paper has its own Facebook Page (Page ids in Status, Dec. 11). Every Reel that goes to a paper's .og Instagram
(the morning lead Reel and the 11:20 / 5:20 extras) also goes to that paper's Facebook Page, as a SEPARATE step that
starts only after every Instagram post of that run is done (owner: "after we finish posting Instagram posts").
Reels only: no Stories on the paper Pages, and the Uncs Group Page keeps its own nine scheduled posts as before.
- Composer: `latest/reels_composer/?asset_id=<Facebook Page id>&business_id=3120713961605285`, wait ~6 s, file-input
  patch. Open "Post to" and this time keep the Page row ticked and untick the .og Instagram row, so it reads the Page
  name only (e.g. "Sports Unc"). Escape once, Add Video, `find` claude-file-input, `file_upload` the same mp4.
- Caption: make_posts.full_caption(post, story) with "link in bio" swapped for the story URL (e.g. "Full story:
  <url>"), since a Facebook Page has no bio link. Then Next > Share > Done, as for Instagram. Never Boost; "Maybe later"
  on ad prompts. Publish now (no scheduling).
- If the Reel fails, post the fallback card (out/reels/<DATE>-<key>-card.jpg) from
  `composer/?asset_id=<Page id>&business_id=3120713961605285` with only the Page ticked, same caption.
- If the paper's Page isn't offered in "Post to", skip it and report it. Check Content > Posts & reels for that Page
  afterward.
- published.json: add `; reel to the <Paper> Facebook Page` (or `; card to the <Paper> Facebook Page`, or say what
  was skipped) to that paper's line for the run.

## Own accounts: the Facebook-login portfolio (works since Dec. 8, 2026, afternoon)
Chrome is now logged in to Business Suite with Facebook. That login sees a DIFFERENT portfolio, also named
"Uncs Group": business_id **3120713961605285**. Its composer posts as whichever account is selected, so
no profile switching is needed. (The old business_id 1452046756500758 and its asset_ids below now say
"content isn't available" / "No Facebook Pages or Instagram profiles" from this login.)
- uncs_group (with the Uncs Group Facebook Page): asset_id 1582530668268112. Its composer posts to the
  Facebook Page AND uncs_group together; untick the Page in "Post to" if only Instagram is wanted.
- Instagram asset_ids: outdoorunc.og 17841411540996996, sportsunc.og 17841445596757999,
  newsunc.og 17841456424813063, financeunc.og 17841457482394116, gameunc.og 17841447024690527,
  dripunc.og 17841421313225697, fashionaunt.og 17841423896536107, casaaunt.og 17841438427326248,
  fununc.og 17841471925883202 (added by the user Dec. 8).
- Opening `composer/?asset_id=<id>&business_id=3120713961605285` directly can keep the previous account.
  What worked every time: open the composer, click the avatar at the top left, click the portfolio name,
  type the handle in "Search for a business asset", click its row, wait ~6 s. Then check that "Post to"
  shows the right handle before publishing.
- The page reloads after switching, so re-apply the file-input patch each time. "Add photo" opens a menu:
  click "Upload from desktop" (by ref), then `find` claude-file-input and `file_upload` the card.
- After Publish the composer goes to the Planner by itself after ~15 s; no ad prompt came up on Dec. 8.
- Dec. 8: every paper's own account got that day's card (Fun's at 1:13 p.m., after fununc.og was added).
  Dec. 7's cards were never posted on the own accounts.

## Other accounts (found Dec. 7, 2026; old portfolio 1452046756500758, see above)
All seven Instagram accounts are in the Uncs Group business portfolio (Settings > Instagram accounts):
@uncs_group, @fununc.og, @gameunc.og, @dripunc.og, @fashionaunt.og, @casaaunt.og.
Business Suite page ids (the `asset_id` the asset selector puts in the URL): fununc.og 1459107967291413,
gameunc.og 1439437602595077, dripunc.og 1467518413116928, fashionaunt.og 1492071257321334,
casaaunt.og 1421150227757648 (uncs_group's composer link uses 1418864637979933).
- **The composer's "Post to" follows the Instagram profile you're logged in as, not the URL.** Opening the
  composer with another account's asset_id, or with that account chosen in the top-left asset selector,
  still says "Post to uncs_group", and its dropdown offers only uncs_group. Before each post, check
  that "Post to" shows the right handle; if it doesn't, don't publish.
- To post as another account, switch profile under "Your profiles" (the avatar, top right). On Dec. 7
  only uncs_group and casaaunt.og were saved there. Logging in to the other accounts ("Log in with
  another account") is the user's job; never type a password.
- Dec. 8: fashionaunt.og is saved too, but clicking a saved profile (radio or name) from Chrome automation
  does nothing, and its "..." menu only offers Remove (don't). The user has to switch profiles
  themselves, or log in with Facebook so the composer's "Post to" lists every account.
- Post order: the six @uncs_group posts first, then Fun and Game on their own accounts, then Drip,
  Fashion and Casa. Switch back to uncs_group at the end.

## New papers: Drip Unc, Fashion Aunt, Casa Aunt (added Dec. 5, 2026)
- On hold Dec. 5 to 7; the owner started them on Dec. 7. From Dec. 8 they are part of "run today's".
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
- Each posts to its OWN Instagram account, not @uncs_group: `PAPERS[<paper>]["ig"]` is the handle.
  See "Other accounts" for how to switch to it.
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
2026-12-17 (8:34-8:50 a.m., owner's call in chat: "no need to post throughout the day, can post all in the morning together"): the nine Uncs Group Facebook posts scheduled 9:00-17:00 were published at once (8:36-8:39 a.m.) from Content > Scheduled (row checkbox > Publish now > Publish), and each got its "Read more:" first comment right away (confirmed on all nine). From Dec. 18 the morning run publishes all nine at once and comments right after; see item 3.
2026-12-17 (hand run from a CHAT, owner's "Kick off?" and "Go as is"; the daily task was suspended as device_absent and didn't fire): everything went up from the DESKTOP FalconNW-Arc (deviceId 1d20dc55-..., "Browser 1", the only browser connected; window 1176x1019). Carousel 6:59 a.m. (10 slides); nine Reels + Stories; nine paper-Page Reels; nine Uncs Group Facebook posts scheduled 9:00-17:00 (slots 9:00, 9:30, 10:00, 10:30, 11:00, 12:00, 13:00, 15:00, 17:00; Scheduled list confirmed all nine). Positions in 1176x1019: post composer Post to ref_15, Uncs Group row (101,258), uncs_group row (101,291), Add photo/video (146,312), file input ref_312, text ref_33, Set date and time ref_57 (scroll_to first), hour (339,730), Schedule/Publish (514,973), Maybe later (782,643). Reel composer: Post to (390,164) (wait 7 s), Page row (114,232), .og row (114,266), Add Video (142,284), file input ref_164 (IG) / ref_184 (Page) (the very first load gave ref_180/ref_50: always find first), caption ref_46 / ref_55, Next and Share (1082,971), Page Edit-step Next (1088,852), Done (788,416). Story composer: Share to (390,114), Page row (114,182), Add photo/video (390,365), file input ref_109, Edit (514,248), More stickers (220,475), Link (419,331), Link field (418,159), sticker text (398,236), popup Apply (525,279), resize JS twice, dialog Apply (1036,756), Share (1085,593). Fashion: Trend Pulse top 3 were repeats, so it fell back to the lead (Armani stake sale).
2026-12-16 (morning run, fired 6:56 a.m.): everything went up from the DESKTOP FalconNW-Arc (select_browser 1d20dc55-..., listed as "Browser 2"; window 1399x868, same as Dec. 15's Reel positions). Carousel 7:09 a.m. (10 slides); nine Reels + Stories; nine paper-Page Reels; nine Uncs Group Facebook posts scheduled 9:30-17:00 (run started late, so slots 9:30, 10:00, 10:30, 11:00, 11:30, 12:00, 13:00, 15:00, 17:00; Scheduled list confirmed all nine). Positions that worked on every paper in 1399x868: Reel composer Post to (530,139) (wait ~7 s after load or the first click does nothing), Page row (300,197), .og row (300,225), Add Video (323,240) once, file input ref_164 (IG) / ref_184 (Page), caption ref_46 (IG) / ref_55 (Page), Next and Share (1117,827), Page Edit-step Next (1122,720), Done (868,330). Story composer: Share to (532,97), Page row (300,154), Add photo/video (532,309), file input ref_109, Edit (637,211), More stickers (387,381), Link sticker (557,259), Link field (555,393), sticker text (540,457), popup Apply (646,494), resize JS twice, dialog Apply (1079,619), Share (1121,501). Uncs Group Page composer: Post to ref_15, uncs_group row (85,247), Add photo/video (125,264), file input ref_310, text ref_33, Set date and time ref_57 (scroll_to first), hour (285,623), Schedule (434,830), Maybe later (862,521). The composer now shows a "Make this an ad post" switch under Post details: leave it off. Fun had no main Dec. 16 edition yet at 7 a.m. (only regional files), so its pick came from 2026-12-15.json via "edition". Fashion: the Trend Pulse top 3 were repeats, so it fell back to the lead (Shop the Look). Drip's lead was another Doctor Doom drop (Doom topics on Dec. 12, 14, 15), so it used the Lexus TZ verdict.
2026-12-15 (morning run, fired 6:38 a.m.): everything went up from the DESKTOP FalconNW-Arc (select_browser 1d20dc55-..., listed as "Browser 2"; the window was 1399x868 at first and became 1418x840 partway through the Stories, so refs/positions below are for 1418x840 unless noted). Carousel 6:43 a.m. (10 slides); nine Reels (1399x868: Post to (530,139), Page row (367,197), Add Video (323,240), file input ref_164, caption ref_46, Next/Share (1117,827), Done (868,330)); nine Stories (1418x840: Share to (540,98), Page row (370,157), Add photo/video (539,313), file input ref_109 after a find, Edit (645,213), More stickers (345,371), Link sticker (565,247), Link field (563,382), sticker text (545,448), popup Apply (655,485), resize JS twice, dialog Apply (1093,612), Share (1136,508)); refs from find are only valid after a find in that same page load, and the More stickers/Link refs shift between loads, so use the positions. Nine paper-Page Reels (1418x840: Post to (540,141), .og row (375,228), Add Video (327,243), file input ref_184, Description ref_55, Next (1132,798), Edit-step Next (1137,730), Share (1130,798), Done (880,322)). Nine Uncs Group Facebook posts scheduled 8:00-17:00 (the run was done by ~7:20, so the 7:00 slot was skipped and the slots were 8, 9, 10, 11, 12, 13, 14, 15, 17); the browser's time zone is America/Los_Angeles, so the time field is Pacific (the Planner showed some items in another zone, ignore that). Composer: Post to ref_15, uncs_group row (155,250), Add photo/video (125,267), file input ref_310 (once ref_309), text ref_33, Set date and time ref_57 (scroll_to first), hour (290,591), Schedule (441,801), Maybe later (874,514). Fashion: the Trend Pulse tool's top 3 were all repeats, so it fell back to the lead (kitten heels).
2026-12-14 (extras "pm", fired 6:07 p.m.; the 11:20 "am" run never happened today): all nine Reels to the .og accounts (6:18-6:27 p.m.) and to each paper's own Facebook Page (6:28-6:38 p.m.), posted from the DESKTOP FalconNW-Arc (select_browser 1d20dc55-..., listed as "Browser 2"; window 1399x868). Positions identical on every paper: Post to (530,139), Page row (367,197), .og row (367,225), Add Video (323,240) once, file input ref_164 (IG) / ref_184 (Page), caption ref_46 (IG) / ref_55 (Page), Next and Share both (1117,827), Page Edit-step Next (1122,720), Done (868,330). Drip had a fresh local-photo story (Nissan Skyline), so no skip. Fashion's Trend Pulse top 3 were repeats and #4/#5 were recent or the lead, so it used a deal tied to trend #1 (Christmas party outfits).
2026-12-14 (morning post run from a CHAT at ~8:30-9:20 a.m.; the 5:04 task was paused as device_absent and fire_trigger kept failing with "computer isn't connected" because the Claude desktop app was offline, though the desktop's Chrome was connected): everything went up from the chat through Claude in Chrome on the desktop FalconNW-Arc (deviceId 1d20dc55-..., "Browser 1", window 1461x812): carousel (10 slides), nine Reels + Stories, nine paper-Page Reels, nine Uncs Group Facebook posts scheduled 10:00-17:00 (late start, so the slots were 10:00, 10:30, 11:00, 11:30, 12:00, 13:00, 14:00, 15:00, 17:00). Positions in that window: post composer Post to (258,157), uncs_group row (150,242), Add photo (122,258), file input ref_307 (FB) / ref_228 (carousel), text ref_121, Set date and time ref_166 then hour (282,571), Schedule (427,774), Maybe later (890,492). Reel composer: Post to (565,136), Page row (405,192), .og row (405,222), Add Video (362,236) once, file input ref_164 (IG) / ref_184 (Page), caption ref_46 (IG) / ref_55 (Page), Next (1140,771), Page-only Edit-step Next (1146,706), Share (1138,770), Done (896,308). Story composer: Share to (567,95), Page row (405,151), Add photo/video (567,302), file input ref_109, Edit (669,206), More stickers (378,355), Link (592,235), Link field (592,367), sticker text (580,430), popup Apply (679,465), resize JS twice, dialog Apply (1103,587), Share ref_30. Sparse clones lacked media files; /home/claude/fetchphotos.py <date> <papers> extracts them with git show. Fashion: the Trend Pulse tool fell back to a stand-in-photo lead, so the run used trend #5 (holiday hauls: SKIMS cashmere deal).
2026-12-13 (extras "pm", 5:20 p.m. run): all eight Reels to the .og accounts (5:30-5:42 p.m.) and to each paper's own Facebook Page (5:43-5:55 p.m.); drip skipped (no fresh story with a local photo besides the lead). select_browser on 24b0ddf3-... worked at once (now labelled "Browser 1"). Window 1496x812, same positions as the am run: Post to (530, 180), Page row (320, 255), .og row (320, 293), Add Video (256, 311) once, Next/Share (1290, 758), Done (968, 338). Note: posts.json reuses keys like "outdoor-pm" across days, so filter by date when looking up a key's URL.
2026-12-13 (extras "am", 11:20 a.m. run): all eight Reels to the .og accounts (11:27-11:38 a.m.) and to each paper's own Facebook Page (11:39-11:45 a.m.); drip skipped (no fresh story with a local photo besides the lead). select_browser on 24b0ddf3-... ("Browser 2") worked at once. Window 1496x812, positions identical on every paper: Post to (530, 180), first row (Page) (320, 255), second row (.og) (320, 293), Add Video (256, 311) once was enough, Next and Share both (1290, 758), Done (968, 338). Refs: IG-only file input ref_164 / caption ref_46; Page-only file input ref_184 / Description ref_55.
2026-12-13 (morning run, 5:04 a.m.): everything went up with no failures. Carousel 5:13 a.m. (10 slides); nine Reels + Stories (5:15-~5:35); nine paper-Page Reels (first morning run with item 2b); nine Uncs Group Facebook posts scheduled 7:00-17:00 (Planner > Scheduled shows all nine). select_browser on deviceId 24b0ddf3-... ("Browser 2") worked at once. Window 1500x812; positions that worked every time: REEL composer Post to combobox (525, 186), Page row (500, 263), Instagram row (500, 303), Add Video (245, 321) clicked twice, Next and Share both (1311, 757), Reel-processing Done (978, 340); caption box ref_46 (IG-only) / ref_55 (Page-only, labelled Description), file input ref_164 / ref_184. Once the click on Add Video landed on the still-open dropdown and unticked the .og row (Post to went blank): always zoom on Post to after Escape before Add Video. STORY composer: Share to (525, 129), Page row (500, 207), Add photo/video (525, 412), file input ref_109, Edit (667, 282), More stickers (333, 375), Link sticker (558, 212), Link field (558, 390), sticker text (535, 476), popup Apply (680, 524), resize JS twice, dialog Apply (1260, 693), Share (1315, 671). Uncs Group Page composer: Post to (360, 214), uncs_group row (208, 331), Add photo/video (167, 353) opens the file input directly (ref_307), text ref_121, Set date and time ref_166 (scroll_to first), hour (382, 518), Schedule (583, 762), boost prompt Maybe later (968, 582). Story links checked in Chrome (performance responseStatus 200 for all nine).
2026-12-12 (extras "pm", fired late at 7:29 p.m.): all eight Reels to the .og accounts (7:42-7:49 p.m.) and then to each paper's own Facebook Page (7:51-7:58 p.m.); drip skipped. list_connected_browsers showed deviceId 24b0ddf3-... labelled "Browser 1" (not "Browser 2"); select_browser on that deviceId worked. Window 1541x784: Instagram Reel flow as before (Page row to untick at (290, 262), Add Video clicked twice, Next and Share both at (1330, 728), Done at (999, 330)). FACEBOOK PAGE REEL FLOW (first real run): same reels composer with the Page id; in Post to untick the SECOND row (the .og Instagram, at (290, 301)) so it reads the Page name only; Escape; Add Video twice; the caption box is labelled "Description" (same ref_50). Facebook adds an EDIT step (music/timeline; leave it): Next (1330, 728) twice, then the Share step shows Scheduling options with "Share now" preselected and a "Share to: <Page> Facebook story" toggle that is OFF (leave it off), then Share (1327, 728) > "Reel processing" > Done. In the Page's Content > Posts & reels, both the Facebook and the Instagram Reel are listed.
2026-12-12 (extras "am", 11:04 a.m. run, reusing the 9:14 picks): all eight Reels published 11:20-11:50 a.m. (drip skipped). switch_browser timed out
once, then on the 2nd try picked a browser named "FalconNW-Arc" (window 1267x952). Same Reel flow as Dec. 11; in that window: Page row to untick at
(230, 231), Add Video needed TWO clicks every time before claude-file-input appeared (click it twice in one batch), Next and Share both at
(1125/1120, 903), Done = ref_247. Each was confirmed in Content > Posts & reels for its account afterward. The repo clones here were left on a
detached HEAD; `git checkout main && git reset --hard origin/main` before committing.
2026-12-12 (extras "am", fired early at 9:14 a.m.): picks, cards, link pages and Reels were built and pushed
(captions/extras/2026-12-12-am.json: outdoor steelhead, fun Disney World storms, sports Kumstat, news Punch, game Spyro,
finance stopgap, fashion Tibi sweater, casa skincare chair; drip skipped, no fresh story with a local photo). NOTHING POSTED:
two Chromes ("Browser 1", "Browser 2", both Windows) were connected with none selected, and switch_browser timed out twice
(no one clicked Connect). The 11:20 run can reuse that JSON: rerun make_reels.py --posts on it (out/ is gitignored), then post.
2026-12-12 (morning run, fired 5:41 a.m.): two Chromes again connected with none selected; switch_browser got "DT_OMNIBOOK" at once.
Carousel 5:47 a.m. (10 slides), then all nine Reels + Stories (5:49-6:08) and nine Facebook posts scheduled 7:00-17:00; no failures.
Notes: the Reel composer has a new "Add a poll" section on the Share step and the footer Next/Share refs sometimes change; clicking
by position (Next and Share both at about (1272, 775) in a 1376x834 window) worked every time. In the Story editor, refs from earlier
papers don't carry over (one run's ref click opened Crop or Mention instead); positions worked on every paper: Edit (597, 299), More
stickers (240, 390), Link sticker (484, 215), Link field (484, 406), sticker text (460, 496), popup Apply (613, 549), dialog Apply
(1229, 729). Facebook composer refs were identical for all nine (Add photo/video ref_22, file input ref_307, text ref_36, Set date and
time ref_81; hour at (408, 537) after scroll_to ref_81; Schedule (619, 781); Maybe later (920, 611)). shell can't reach the papers'
sites (proxy 403), so links were checked in Chrome (performance navigation responseStatus = 200 for all nine).
2026-12-11 (12:00-12:45 p.m., hand session): owner disliked the band Story look; Story image is back to the full-bleed photo,
smaller link sticker (see STICKER PLACEMENT), all nine Stories reposted and the earlier ones deleted. The eight 11:20 extra Reels
were deleted on instagram.com (profile > Reels tab > open > More options > Delete > Delete) and reposted in the safe-zone
layout. Owner's rule: NO DUPLICATES. When replacing a post, delete the old one (old first for Reels/posts, so two copies are
never up at once) and check the profile afterward. Business Suite file_upload only accepts files under /home/claude (not /tmp).
2026-12-11 (11:20 a.m. extras run): **Reels PUBLISH now** (first real ones: outdoorunc.og 11:32 a.m., sportsunc.og, fununc.og).
Exact steps: `latest/reels_composer/?asset_id=<Facebook Page id>&business_id=3120713961605285`, wait ~6 s, file-input patch, click the
"Post to" combobox (find "Post to combobox"; its y moves: ~297 with the "All videos ... are now reels" banner, ~197 without), untick
the first row (the Page; the row sits ~82 px below the combobox), Escape, check the combobox label reads "Post to <handle>", click
"Add Video" by ref, `find` claude-file-input, `file_upload` the mp4 (100% in ~8 s, "Instagram reel preview"), click the caption textbox
by ref, ClipboardEvent paste, Next (bottom right) goes straight to the Share step ("Share now" is preselected; Who-can-see radios are
disabled, leave them), click the "Share" button by ref, "Reel processing" dialog > Done. It shows in Content > Posts & reels within a
minute as type "Reel". Facebook Page ids (from the post composer's page_ids): sports 1501775046355230, outdoor 1537455382780486,
fun 1474560679078307, news 1505773432619242, game 1489923114205895, finance 1520607797802345, fashion 1400196829854688,
casa 1498420503353005, drip 1501853666341005 (found Dec. 11, 5:20 p.m. run). The 5:20 p.m. extras on Dec. 11 published all nine
Reels this way with no failures; after a fresh composer load the refs were the same every time (Post to ref_26, Add Video ref_34,
caption ref_50, Next ref_81, Share ref_238, Done ref_247; the Page row to untick at about (320, 262)). Press Escape only once after
unticking, or the Add Video click is swallowed and no claude-file-input appears (click Add Video again). Two Chromes were again connected with none selected; switch_browser got
"DT_OMNIBOOK" right away.
2026-12-11 (6:45 a.m., hand session): **Reel fix found** (see "Automatic morning run" item 2, Reel): the Reel
composer opened with the paper's Facebook Page id, Page unticked in "Post to", Add Video, file_upload: the 4:5 mp4 attached,
reached 100%, Instagram reel preview, Next enabled (sportsunc.og, cancelled, nothing posted). The extra-posts task falls back to
the still card if a Reel still fails.
2026-12-11 (morning run, 5:04 a.m.): two Chromes were connected and none selected, so the run waited for the owner's Connect
(switch_browser, picked "DT_OMNIBOOK") at about 5:20. Carousel on @uncs_group (10 slides) at 5:13 a.m. **Reels failed on every
own account:** in `composer/?asset_id=<Instagram id>`, Add video > Upload from desktop takes the mp4 (Facebook's input handler
sees `video/mp4`, ~1 MB, 1080x1350 H.264) but nothing is attached and no error shows; with the paper's Facebook Page still ticked,
opening Add video shows "Your Request Couldn't be Processed"; the console once said "composerConfig cannot be null in business
composer". A copy with a silent AAC track (out/reels/a/) failed the same way. "Bulk upload reels" in the Planner's Create menu
is for the Facebook Page, not Instagram, and an Instagram account's home page has no Create reel button. So each own account got
the still card (fallback) + a Story. Photos upload fine in the same composer. Still open: a working Reel path.
Own-account composers now open with BOTH the paper's Facebook Page and its .og Instagram ticked ("Outdoor Unc and
outdoorunc.og"): open "Post to" and untick the first row (the Page) so it reads the handle only; same in the Story composer's
"Share to". Story flow that worked 9 times: story_composer URL, patch, untick Page, Add photo/video (no menu, the input appears at
once), `file_upload` the story jpg, `find` "Edit" and click it by ref, `find` "More stickers" and click by ref, click the Link
sticker at the top of the sticker list, type the URL in "Link", "Read the story" in "Custom sticker text", Apply (popup), Apply
(dialog), wait ~8 s for "Uploading media", Share. Clicking Edit by screen position once landed on Crop > Horizontal; if the
editor preview turns wide, open Crop and pick Original. Facebook Page composer (asset 1582530668268112): the refs were the same
for all nine posts (file input ref_314, text ref_128, "Set date and time" ref_173); time field hour at about (408, 536) after
scroll_to ref_173; Schedule at the bottom right; then "Maybe later" on the boost prompt.
2026-12-10 (midday): per-paper link pages are live at uncsgroup.com/ig/<paper>/ (outdoor, fun, sports, news, game, finance,
drip, fashion, casa), rebuilt by make_posts.py with /ig/. Each .og account's bio link should point there; Business Suite
can't edit bios ("Verify account to edit profile"), so the owner changes them in the Instagram app. Instagram Stories with a
clickable link work in Business Suite (tested on sportsunc.og, cancelled, nothing posted):
`latest/story_composer/?asset_id=<Instagram id>&business_id=3120713961605285`, Add photo/video (file-input patch, then
`file_upload`), Edit > More stickers > Link: a "Link" URL field plus optional sticker text (e.g. "Read the story"), Apply,
then Share. Stories are not part of the daily run yet (offered to the owner). A Story image should be 1080x1920.
tools/make_reels.py renders the Reels and Story images; from Dec. 11 they are part of the morning run (see step 2 above).
2026-12-10: first carousel day. All went up from the morning run: the @uncs_group carousel (10 slides), all nine own accounts
(6:51-6:58 a.m., each opened directly with `composer/?asset_id=<Instagram id>&business_id=3120713961605285`, Add photo >
Upload from desktop; the refs were the same every time: file input ref_148, text ref_35, Publish ref_60), then all nine on the
Facebook Page (6:59-7:06 a.m.). Owner's call, Dec. 10: the cover line now reads "<DATE> · TODAY'S TOP STORY FROM EACH PAPER" and
the carousel caption opens "Today's top story from each of our N papers, one swipe.", because each paper runs many more stories
than the one card. The 6:50 a.m. carousel with the old "9 STORIES TODAY" cover was deleted at the owner's request (Content >
Posts & reels > search the caption > ... > Manage post > Delete post) and reposted at 7:09 a.m.
Facebook composer tips: after "Maybe later", run the beforeunload stopper and navigate the same tab back to the composer. In "Post
to", uncs_group is the second row (untick it for Facebook-only), and the Uncs Group Page is the first row (untick it for the
Instagram-only carousel). Add photo/video sometimes takes a second to create the file input: if `find` shows no
claude-file-input, click Add photo/video again.
2026-12-09 (afternoon): from Dec. 10, @uncs_group on Instagram gets one daily carousel (cover + 9 cards), not 9 posts.
The own accounts and the Facebook Page are unchanged (each paper's card; Facebook keeps 9 posts with story links).
2026-12-09: all nine cards on @uncs_group (6:49-7:15 a.m.) and on the Uncs Group Facebook Page (7:25-7:35 a.m.,
"link in bio" replaced with the story URL); own accounts done for Outdoor, Fun, Sports, News (morning run) and Drip,
Fashion, Casa (owner's "restart", 7:21-7:24 a.m.). Game on gameunc.og and Finance on financeunc.og went up later that morning
from a Claude session using a different upload/post method that worked (owner, 9:19 a.m.); that session didn't write
the method down. The first tries failed: Both fail every way: the asset selector sends them to old page ids (1439437602595077, 1490356317500247) and shows
"Sorry, this content isn't available right now"; opening `composer/?asset_id=<Instagram id>` shows the right
"Post to" but the upload throws "Your Request Couldn't be Processed". The selector labels financeunc.og "Owned by
Finance Unc", so these two look tied to their own Pages/portfolios; the owner needs to fix them in Business Settings.
FIXED Dec. 9, 12:05 p.m.: "Browser 1" (Windows Chrome; the owner says this IS the Omnibook, the same computer as "DT_OMNIBOOK", so there is one posting computer) Business Suite is now switched to the owner's Facebook profile
("David Teng" under Your profiles). With it, Settings open, and in portfolio 3120713961605285 all 10 Instagram profiles are
"Owned by: Uncs Group" with David on full access and no partners. Opening `composer/?asset_id=17841447024690527&business_id=3120713961605285`
shows "Post to gameunc.og" right away. Tested at 12:10 p.m. for Game and for Finance (17841457482394116): the image
uploaded, the preview was right, and Publish was enabled (cancelled, nothing posted). So for every own account, open
`composer/?asset_id=<Instagram id>&business_id=3120713961605285` directly. The upload patch must also attach the detached
input: `HTMLInputElement.prototype.click=function(){if(this.type==='file'){this.setAttribute('aria-label','claude-file-input');
if(!this.isConnected){this.style.display='none';document.body.appendChild(this);}return;}return orig.call(this)}`.
Then Add photo > Upload from desktop, `find` claude-file-input, and `file_upload`. If a tab refuses scripts ("a saved password may have
been filled"), open a new tab. The owner's login sees only two portfolios: Uncs Group (3120713961605285) and an empty
"Game Unc" (1157159560625210) that is already scheduled for deletion (owner's choice; never click "Don't Delete Business").
The old portfolio 1452046756500758 is gone. If Business Suite shows an Instagram profile (uncs_group) instead of David Teng,
switch back under Your profiles. Settings are blocked under the Instagram profile.
Earlier finding: What the 9:19 note probably means (checked 11:55 a.m.): Game's and Finance's own-account posts are dated 8:28 and 8:29 a.m.
in Business Suite, and they show up when `latest/home?asset_id=<Instagram id>&business_id=3120713961605285` is opened
in "Browser 1" (Windows Chrome). That browser is signed in to Business Suite as an Instagram user, not with Facebook,
and its Settings are blocked ("Your request is pending": full-control access was requested Dec. 9). So for Game
and Finance, open that home URL directly and post from its Create post button, and don't use the asset selector.
In the selector, financeunc.og says "Owned by Finance Unc": a separate business portfolio owns it and only shares it with Uncs
Group. Game and Drip have no such label. Drip's Instagram login on instagram.com fails ("Login failed"), even
though Business Suite can post to it. If they fail this way again, try another way to upload and post (one or two tries per account, not endless
retries); if nothing works, skip them and say so in the report. WHEN A WORKAROUND WORKS, write the exact steps into
this file right away, so later runs can reuse it. Dripunc, fashionaunt and casaaunt switch fine via the selector
(they land on page ids 1467518413116928, 1492071257321334, 1421150227757648). Dec. 9 notes: two Chrome browsers were connected and
none selected, so the run needed the owner to click Connect (switch_browser). A "Leave site?" guard after Publish can
be skipped by running `window.addEventListener('beforeunload',e=>e.stopImmediatePropagation(),true)` before navigating.
Dec. 8: all nine on @uncs_group, every own account, and the Facebook Page (6:27-7:00 p.m., "link in bio" replaced
with the story URL). Not posted: the Dec. 7 cards on the own accounts (the user hasn't asked for those). The cards
are in public/ig/ and the captions in captions/<date>.md.
