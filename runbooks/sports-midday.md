# Sports Unc midday post (from the 30-day calendar)

Owner's call, Dec. 18, 2026: Sports Unc's own accounts (@sportsunc.og and the Sports Unc Facebook Page) post at
midday Pacific, not at dawn, and follow the calendar in `plans/sports-calendar.json` (Dec. 19, 2026 to Jan. 17,
2027). Why: in the week of Dec. 12-18, Sports reels posted 8:30 a.m.-8 p.m. PT averaged ~95 views; reels before
7:30 a.m. PT averaged 6. The playbook doc: https://claude.ai/artifact/QALUpwj9HDjPAiu6a5xP3B

The morning run (CLAUDE.md) puts Sports on the @uncs_group carousel and the Uncs Group Facebook post at dawn, and
posts a dawn Reel of Sports' SECOND-best story. It picks the main Sports story to fit the calendar day, writes its
hook, caption and question by the rules below, and holds its Reel and Page Reel for this run, in hand runs too.
From Jan. 1, 2027 every calendar day is a Reel day, and .og Stories are paused (owner's call, Dec. 31, 2026).

Follow CLAUDE.md for setup (Steps 1), git identity, browsers, tokens, Rules and Recording. Today = the Los
Angeles date.

## 1. Read the day
- First, read today's entries in captions/published.json: `sports` `ig_reel` (or `sports-cal`) done means today's
  main Sports post is up: stop with one line.
- `python3 -c "import json;d=json.load(open('plans/sports-calendar.json'));print([x for x in d['days'] if x['date']=='<DATE>'])"`
- No entry after Jan. 17, 2027 (the calendar ended): post the held Reel as on a reel day, and tell the owner in the
  report that the calendar has run out and needs a new month.
- `confirm: true`: check the event and its date on the league's or Sports Unc's schedule before building. If it
  moved or isn't happening, keep the format and swap in the closest real event; say so in the report.

- **Huge story (owner's rule):** a huge Sports story bumps the day's theme, on any format. Huge means news most
  sports fans will be talking about today: a blockbuster trade or signing, a championship result or major upset, a
  star's season-ending injury or retirement, a record falling, a major scandal or ruling. Ordinary results, routine
  injuries and rumors don't count; in doubt, keep the calendar.
  - It needs a story on Sports Unc (or a fresh one published first) with a usable photo, and it must not have been
    posted to Sports' accounts already.
  - Treat the day as a reel day (3) with the huge story. If it broke after the morning run, make its Reel and Story
    now, and use `captions/extras/<DATE>-sports-breaking.json` so the morning's entry stays as it was.
  - If the bumped calendar post is still useful, run it in the next free Sports slot; if it's tied to a date (a
    viewing guide), run it the same day as well. Otherwise drop it. Don't shift the rest of the calendar.
  - The report says what bumped what, and why.

## 2. Writing rules (hooks, caption, question)
**On-screen hook (`hook`, under 10 words):** start from the calendar's hook, fill every [blank] with a real fact
from the story, and never claim more than the story's facts support. When the day's hook doesn't fit the news,
use the playbook's top-ranked hook frames, best first:
1. "A 41-game streak just died. Blame one number." (a big number plus something ending)
2. "Would you pay him $76 million? Look closer." (money question)
3. "The scoreboard lied. Here's who actually won."
4. "Best team in football? It's not who you think."
5. "You missed this. Nobody else posted it." (for the under-covered sports)
Don't open a reel with "Circle ___": previews hooked that way flopped as reels.
Also give the post a `payoff` (the key fact that answers the hook) and mark the hook's and payoff's key words with
`*asterisks*`, as in CLAUDE.md Steps 4.

**Caption (`caption`):** the opening is under 20 words and puts the stakes first, in the style of the playbook's
top-ranked caption: "Win tonight, get Georgia. Lose, season over. No. 9 Indiana at No. 8 BYU, 8 ET, ESPN."
Loss-framed stakes or the surprising number first, then who, when, where. Then, each on its own line: the
question, "Full story: link in bio.", 3-5 hashtags. The photo credit is added after it automatically
(full_caption). No long paragraphs.

**Question (`question`):** open-ended, answerable in a few seconds, never yes/no (e.g. "Does Tech win without
him?" is fine as a pick; "Did you watch?" is not). It shows on the Reel's last beat and is posted as the account's
own first comment.

## 3. Reel day
1. `python3 tools/make_reels.py out/reels sports` (out/ is not in git, so re-render from POSTS).
2. Check two frames: one at ~0.3 s (the hook, big, with the logo and photo credit readable) and one at ~8.5 s (the
   question on the last beat), e.g. with `--stills`, then `python3 tools/peek.py`.
3. If the morning's hook, caption or question can be made better with news since dawn (a result, an injury
   update), edit only those fields of the Sports entry in make_posts.py, re-render, and commit. Keep the same story.
4. Post in Business Suite in Chrome while Chrome is the default (CLAUDE.md "Which browser posts"): the
   @sportsunc.og Reel (CLAUDE.md Posting 2, Reel, caption out/cap/sports-ig.txt, @uncs_group as collaborator where
   the composer offers it), then the Sports Unc Page Reel (Posting 3, out/cap/sports-fb.txt). No Story (paused
   until @sportsunc.og has 100 followers). Once the owner switches back to the Graph API,
   `python -X utf8 make_posts.py --publish --only sports --go` posts both, adds @uncs_group as collaborator and
   posts the question as the account's first comment. Record them.

## 4. Carousels and images
None from Jan. 1, 2027: calendar carousels reached 12 views against ~80 for Reels. tools/sports_cards.py stays for
an owner-requested carousel.

## 5. Second reel days (`second_reel: true`)
Sports' second Reel that day follows this theme, with a hook and question by the rules above: the voiced Reel through
Jan. 6, 2027 (runbooks/voiced-reels.md), after that the "pm" extra (CLAUDE.md, Extra Reels). Nothing to do here.

## 6. Finish
Record (CLAUDE.md Recording), commit, push, and send the owner a short push notification: the day's format and
theme, what went up where (and times), the hook used, and anything skipped or swapped.
