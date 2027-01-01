# Main Reels: each paper's best story at its best hour

Owner's call, Dec. 31, 2026 (strategy doc "Uncs Group social strategy: January 2027",
https://claude.ai/artifact/Ut79eAsjiT1UL2aQEtXyNk): in December, Reels posted between 11 a.m. and 6 p.m. beat the
dawn ones on 8 of 9 papers, often by 1.5-4x. So each paper's main story (the morning run's pick in POSTS) is held
at dawn and posted here, at that paper's best hour:

| Slot (scheduled task) | Papers |
|---|---|
| midday: "Uncs Group: main Reels (midday)", 11:41 a.m. | sports (runbooks/sports-midday.md, first), then fun, game, finance, fashion, casa |
| afternoon: "Uncs Group: main Reels (afternoon)" | news, outdoor |
| evening: "Uncs Group: main Reels (evening)" | drip |

The midday run posts Sports first, by runbooks/sports-midday.md, then the other five. The scheduled prompt names
the slot. Follow CLAUDE.md
for setup (Steps 1), run trail (runlog stages `started (main <slot>)`, `reels ready`, `chrome ok`, `reels`,
`page reels`, `done`), browsers, Posting, Recording and Rules. Today = the Los Angeles date.

## 1. Start
- Midday slot only, first: if today's `uncs_fb` post is done but its `comment` isn't, add it now by
  runbooks/facebook-comments.md (this replaced the separate 7:05 a.m. backup task).
- Read today's published.json: a slot paper whose entry has `ig_reel` done is finished. All done: stop with one line.
- If today's POSTS (make_posts.py `DATE`) isn't today, the morning run didn't build: stop and report it.
- `python3 tools/make_reels.py out/reels <papers>` (out/ is not in git) and `python -X utf8 make_posts.py --caps`. The
  paper repos aren't needed: the morning build saved the day's stories, photos and logos in `assets/kits/<DATE>/`.
  Fetch a paper (CLAUDE.md Steps 1) only if its story has to be swapped.
- Check one frame of each Reel on a peek sheet (CLAUDE.md Steps 7): the hook big from the first frame, the question
  on the last beat, the credit readable.
- Since dawn the story may have moved on (a result, a correction). If so, edit only that post's hook, payoff, caption
  or question in make_posts.py, re-render and commit. Keep the same story; if it turned out wrong or stale, post the
  paper's next-strongest story instead (CLAUDE.md Steps 3) and say so in the report.

## 2. Post
In Chrome on the desktop (CLAUDE.md "Which browser posts"), through helper agents (CLAUDE.md "Keeping the posting
run small"):
1. Each paper's .og Reel (CLAUDE.md Posting 2, Reel), caption out/cap/<paper>-ig.txt. No collaborator invite, no
   Story (CLAUDE.md "What goes up").
2. Then each paper's Facebook Page Reel (Posting 3), caption out/cap/<paper>-fb.txt.

## 3. Finish
Record each post (CLAUDE.md Recording), commit and push, and send the owner one short push notification: the slot,
each paper's headline and where it went, and anything skipped or changed since dawn.
