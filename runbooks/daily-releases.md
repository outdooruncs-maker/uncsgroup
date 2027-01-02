# Daily releases: one story, three platforms, one release time

Owner's call, Jan. 1, 2027: each paper's story goes out on Instagram, Facebook and YouTube together, in two releases a day.
Everything is uploaded ahead and given a release time, so the desktop only has to be on for the two uploads.

| Release (Pacific) | Instagram | Facebook | YouTube | Uploaded by |
|---|---|---|---|---|
| **noon** | Reel on the nine .og accounts; the @uncs_group carousel | Reel on the nine paper Pages; the Uncs Group photo post | Short on the nine paper channels | the morning task |
| **5 p.m.** | Reel on the nine .og accounts | Reel on the nine paper Pages | Short, only where section 2's YouTube rule is met | the afternoon task |

Uncs Group's own YouTube channel stays quiet. No Stories, no collaborator invites, no ads, no other posts (LinkedIn: runbooks/linkedin-daily.md). The scheduled
prompt names the release. Follow CLAUDE.md for setup (Steps 1), run trail, browsers, ids, Posting, Recording and Rules.
Today = the Los Angeles date. A run needs no "go"; a run the owner starts by hand shows him the picks first, unless he says to go ahead.

## 1. Pick (nine papers)
- CLAUDE.md Steps 2-3 (excitement, views, debate; the last 2 days; nothing posted in the last 7 days). Noon is the paper's
  strongest story; 5 p.m. its next strongest, or a bigger one that broke since the morning. Nothing fresh: skip the paper and say so.
- **It must still be true at release time.** No game, vote, launch or sale that will be decided or over by then; say the day or
  clock time, not "tonight" or "in an hour". Scores, results and breaking news belong in the 5 p.m. release.
- Sports: the calendar, the huge-story rule and the writing rules in runbooks/sports-midday.md (1, 2 and 5). Noon takes the day's
  main entry, 5 p.m. its second reel.
- A question people argue about ("does he deserve it?") does best on YouTube: on Jan. 1, 2027 the channel's top Short by far
  was "Why isn't Eli Manning in the Hall of Fame?".

## 2. Make one video per story
- **Voiced** (the normal case): a spec in `plans/shorts/<DATE>-<paper>-<noon|pm>.json` by runbooks/voiced-reels.md sections 2-4
  (60-80 words, 5-7 beats, every fact from the story, at least 3 different photos). `make_short.py <spec> --ig` makes the
  Reel (Instagram and Facebook), `make_short.py <spec>` the Short. One render takes about 80 seconds: run them in the background.
- **YouTube rule:** every photo Creative Commons, public domain or the paper's own. Otherwise no Short for that story.
- **Silent** when it can't be voiced (too few photos after a real search, or a story mainly about one person's death or a crime victim): the Reel from
  `make_reels.py`, no Short.
- Noon stories are also `DATE` and `POSTS` in make_posts.py (it makes the carousel cards, the cover and the link pages:
  CLAUDE.md Steps 4-5). 5 p.m. stories are `captions/extras/<DATE>-pm.json` (`<paper>-pm`), run with `--extras`.
- Check every video on its frame sheet: right person or thing, no caption across a face (set `focus`, `zoom`), credits readable,
  each file under 3.8 MB. Check every story link returns 200. Commit and push before uploading.

## 3. Upload with the release time
Helper agents, one at a time (CLAUDE.md, Keeping the posting run small), in this order: Reels (Posting 2B; voiced ones get Meta's
AI label right after the release, 2A), YouTube (Posting 3), then, noon only, the @uncs_group carousel and the Uncs Group Facebook post
(Posting 1 and 4). Start the noon uploads by 7:30 a.m. and the 5 p.m. ones by 3:45 p.m.; finish 20 minutes before the release.
- **YouTube order** (unverified channels seem to share one upload limit, roughly 10 in 24 hours): a story that expires today
  first (a game not yet played), then sports, news, outdoor, drip, fun, fashion, game, finance, casa. Verified channels (so far: news, outdoor, finance) have
  their own room: upload them last, and upload them even when the others are blocked. At "Daily upload limit reached" stop the unverified ones, list
  them in the report, and don't hold a Short whose news will be old.
- YouTube title: the question. Description: two sentences, the story URL, photo credits; no line about the voice.
- Captions never mention the voice, on any platform (owner's call). A voiced video's Instagram and Facebook captions end with
  "More photos: <the other credits>."
- Every voiced Reel carries Meta's AI label on Instagram and Facebook (Meta requires it). YouTube's "AI use" stays alone.
- If a post can't be scheduled, hold it and post it at the release time. If the upload runs past the release time, publish the
  rest right away.
- Never upload twice: check Planner or the channel's Shorts list first.

## 4. Before release, and after
- The afternoon task starts with the noon release: check all of it went live (Planner, each channel's Shorts list), post
  anything that didn't, and add the Uncs Group Facebook post's link comment (runbooks/facebook-comments.md).
- The morning task does the same for yesterday's 5 p.m. release.
- If a story turned out wrong before its release, delete the scheduled posts and say so.

## 5. Record and report
published.json, under today: `"<paper>"` (noon) and `"<paper>-pm"`: `{"ig_reel": "scheduled 12:00", "page_reel": "scheduled 12:00",
"youtube": "<URL>", "story": "<id>", "voiced": true}`; change "scheduled" to "done" once the next run has seen it live.
Commit, push, then one short push notification: how many went up on each platform, anything skipped and why.
