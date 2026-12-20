# Sports Unc midday post (from the 30-day calendar)

Owner's call, Dec. 18, 2026: Sports Unc's own accounts (@sportsunc.og and the Sports Unc Facebook Page) post at
midday Pacific, not at dawn, and follow the calendar in `plans/sports-calendar.json` (Dec. 19, 2026 to Jan. 17,
2027). Why: in the week of Dec. 12-18, Sports reels posted 8:30 a.m.-8 p.m. PT averaged ~95 views; reels before
7:30 a.m. PT averaged 6. The playbook doc: https://claude.ai/artifact/QALUpwj9HDjPAiu6a5xP3B

The morning run (CLAUDE.md) still puts Sports on the @uncs_group carousel and the Uncs Group Facebook Page at dawn.
It picks the Sports story to fit the calendar day, writes its hook, caption and question by the rules below, and
HOLDS Sports' .og Reel, Page Reel and Story (`--hold sports`). This run posts them.

Follow CLAUDE.md for setup (Steps 1), git identity, browsers, tokens, Rules and Recording. Today = the Los
Angeles date.

## 1. Read the day
- First: if captions/published.json already shows today's `sports` `ig_reel` (or `sports-cal` `ig_post`), stop
  with one line (e.g. Dec. 18, posted at dawn before this change).
- `python3 -c "import json;d=json.load(open('plans/sports-calendar.json'));print([x for x in d['days'] if x['date']=='<DATE>'])"`
- No entry after Jan. 17, 2027 (the calendar ended): post the held Reel as on a reel day, and tell the owner in the
  report that the calendar has run out and needs a new month.
- `confirm: true`: check the event and its date on the league's or Sports Unc's schedule before building. If it
  moved or isn't happening, keep the format and swap in the closest real event; say so in the report.

## 2. Writing rules (hooks, caption, question)
**On-screen hook (`hook`, under 10 words):** start from the calendar's hook, fill every [blank] with a real fact
from the story, and never claim more than the story's facts support. When the day's hook doesn't fit the news,
use the playbook's top-ranked hook frames, best first:
1. "A 41-game streak just died. Blame one number." (a big number plus something ending)
2. "Would you pay him $76 million? Look closer." (money question)
3. "The scoreboard lied. Here's who actually won."
4. "Best team in football? It's not who you think."
5. "You missed this. Nobody else posted it." (for the under-covered sports)
Don't open a reel with "Circle ___": previews hooked that way flopped as reels (fine inside carousels).

**Caption (`caption`):** the opening is under 20 words and puts the stakes first, in the style of the playbook's
top-ranked caption: "Win tonight, get Georgia. Lose, season over. No. 9 Indiana at No. 8 BYU, 8 ET, ESPN."
Loss-framed stakes or the surprising number first, then who, when, where. Then, each on its own line: the
question, "Full story: link in bio.", 3-5 hashtags. The photo credit is added after it automatically
(full_caption). No long paragraphs.

**Question (`question`):** open-ended, answerable in a few seconds, never yes/no (e.g. "Does Tech win without
him?" is fine as a pick; "Did you watch?" is not). It shows on the Reel's end card and is posted as the account's
own first comment.

## 3. Reel day
1. `python3 tools/make_reels.py out/reels sports` (out/ is not in git, so re-render from POSTS).
2. Check two frames: one at ~0.3 s (the hook, big, with the logo and photo credit readable) and one at ~9 s (the
   question on the end card), e.g. with `--stills`, then `python3 tools/peek.py`.
3. If the morning's hook, caption or question can be made better with news since dawn (a result, an injury
   update), edit only those fields of the Sports entry in make_posts.py, re-render, and commit. Keep the same story.
4. `python -X utf8 make_posts.py --publish --only sports` (dry run: it should list the Sports .og Reel and Page
   Reel only), then `python -X utf8 make_posts.py --publish --only sports --go`. It posts the question comment.
5. The Sports .og Story in Chrome (CLAUDE.md Posting 2, Story), with `out/reels/<DATE>-sports-story.jpg`.

**If the Graph API gets no token** (error code 2500 "An active access token must be used", or 190), post in
Business Suite in Chrome on the desktop FalconNW-Arc (CLAUDE.md "Which browser posts"; owner's call, Dec. 20,
2026): the .og Reel (Posting 2, Reel part, caption `make_posts.full_caption`), then the Sports Unc Page Reel
(Posting 3), then the Story. Record them as Chrome posts and tell the owner the Graph API token isn't reaching Meta.

## 4. Carousel or image day
1. Use `plans/carousels/<DATE>-*.json` if it exists; otherwise write it (format in tools/sports_cards.py):
   - carousel: slide 1 the hook, 6-8 value slides (one fact each), last slide the call to action ("Save this...");
     the slide about two-thirds through carries `"tag": "Save this for game night"` (or a fitting save cue).
   - image: one slide (the day's hook as the title, the content in the body).
   - Facts only from Sports Unc stories, league or team sites, or official schedules. Times in ET and PT.
   - caption and question by the rules above; "link in bio" only when the post points to a story or tool.
2. `python3 tools/sports_cards.py render <spec>`, check all slides on one peek sheet, commit and push, wait until
   https://www.uncsgroup.com/ig/sports/cal-<DATE>-1.jpg is live.
3. `python3 tools/sports_cards.py publish <spec>` (dry run), then add `--go`. If the Graph API gets no token
   (step 3), post in Business Suite in Chrome on the desktop instead: `latest/composer/?asset_id=<Sports Page
   id>&business_id=3120713961605285` with the .og account and the Sports Unc Page ticked, all slides in order and
   the spec's caption ("sportsunc.com" for "link in bio" on Facebook); record them under `sports-cal`.
4. Don't post the held morning Reel today. In captions/published.json set the `sports` entry's `ig_reel` and
   `page_reel` to `"held: calendar <type> day"` so no later run posts it.
5. Still post the Sports .og Story for the morning's story (render it with step 3.1, then post it as in step 3.5),
   so the link sticker sends readers to the site.

## 5. Second reel days (`second_reel: true`)
The 5:20 p.m. extra-Reels run makes Sports' pm Reel follow this day's theme (CLAUDE.md, Extra Reels), with a
hook and question by the rules above. Nothing to do here.

## 6. Finish
Record (CLAUDE.md Recording), commit, push, and send the owner a short push notification: the day's format and
theme, what went up where (and times), the hook used, and anything skipped or swapped.
