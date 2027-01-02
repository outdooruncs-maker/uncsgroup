# Sports Unc: the 30-day calendar and the writing rules

Owner's call, Dec. 18, 2026: Sports Unc's posts follow `plans/sports-calendar.json` (Dec. 19, 2026 to Jan. 17, 2027). The day's
main entry is the noon release, its second reel the 5 p.m. one (runbooks/daily-releases.md). The playbook doc:
https://claude.ai/artifact/QALUpwj9HDjPAiu6a5xP3B

## 1. Read the day
- `python3 -c "import json;d=json.load(open('plans/sports-calendar.json'));print([x for x in d['days'] if x['date']=='<DATE>'])"`
- No entry after Jan. 17, 2027 (the calendar ended): pick by CLAUDE.md Steps 3, and tell the owner in the
  report that the calendar has run out and needs a new month.
- `confirm: true`: check the event and its date on the league's or Sports Unc's schedule before building. If it
  moved or isn't happening, keep the format and swap in the closest real event; say so in the report.

- **Huge story (owner's rule):** a huge Sports story bumps the day's theme, on any format. Huge means news most
  sports fans will be talking about today: a blockbuster trade or signing, a championship result or major upset, a
  star's season-ending injury or retirement, a record falling, a major scandal or ruling. Ordinary results, routine
  injuries and rumors don't count; in doubt, keep the calendar.
  - It needs a story on Sports Unc (or a fresh one published first) with a usable photo, and it must not have been
    posted to Sports' accounts already.
  - It takes the next release. If it broke after the morning upload, that is 5 p.m.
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
him?" is fine as a pick; "Did you watch?" is not). It shows on the Reel's last beat.

## 3. Results and game days
A game that will be decided before the release can't be the noon story as a preview; use the angle that stays true, or put the
result in the 5 p.m. release. `second_reel: true` days: 5 p.m. follows the theme the entry describes. Other days: 5 p.m. is the
strongest fresh Sports story. No carousels (they reached 12 views against ~80 for Reels); tools/sports_cards.py stays for an
owner-requested one.
