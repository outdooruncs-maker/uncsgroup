# Voiced Reels: one-week test (Dec. 31, 2026 to Jan. 6, 2027)

One narrated Reel a day for **sports, news, finance, game**, on each one's .og Instagram and then its Facebook Page,
in place of that paper's silent "pm" extra Reel. It runs inside the "Uncs Group: pm Reels" scheduled run (CLAUDE.md,
Extra Reels). No Story, carousel or Uncs Group post. Follow CLAUDE.md for setup (Steps 1), run trail, browsers,
Posting, Recording and Rules. Today = the Los Angeles date.

**Outside Dec. 31, 2026 - Jan. 6, 2027:** no voiced Reels; those four papers post a normal "pm" Reel, and the test's
results go to the owner for a decision on voices (unless he has changed the dates above).

## 1. Start
- Runlog: `started (voiced Reels)`. Read today's published.json: a paper whose `<paper>-voice` is done is finished.
- If another run is posting right now (a runlog line under 15 minutes old with no `done` after it), wait for it to finish.
- `python3 tools/fetch_papers.py <DATE>`; `pip install kokoro-onnx soundfile`; download `kokoro-v1.0.int8.onnx` and
  `voices-v1.0.bin` into `../tts` from
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/<file>.

## 2. Pick
- By the rule in CLAUDE.md Steps 3 and its 7-day no-repeat check, and the story must answer a **why** or **how**
  question a viewer would ask out loud. Sports on a `second_reel: true` day uses the calendar's second reel.
- Not deaths, disasters or crimes with victims: a computer voice is wrong for them.
- It needs at least 3 different photos: `python3 tools/find_photos.py <paper> <word>` lists the paper's own published
  photos with credits, `--get <src>` copies them. Each must show the person, place or thing the line is about.
  Fewer than 3: take the next story. None works: skip the paper today and say so.

## 3. Write the spec
`plans/shorts/<DATE>-<paper>-voice.json`, modeled on `plans/shorts/2026-12-30-eli-manning-hall.json`, `"key":
"<paper>-voice"`, no `voice` (each paper has its own in make_short.py), `speed` 1.08.
- 60 to 80 words, 5 to 7 beats, 20 to 30 seconds. Beat 1 is the question, in under 10 words. Then the answer, one fact a
  beat. The last beat (`"end": true`) is an open question for the comments.
- Short spoken sentences a friend would say. No headline style, no "in this video", no greeting.
- Every fact comes from the story, with its hedges ("reportedly", "police say"). Finance explains; it never advises.
- `title`: the beat's point in under 7 words, key words in `*asterisks*`. It must not repeat the spoken line.
- Numbers, scores, dates and hard names: write how they sound in `speak` ("one seventeen", "seventy-nine ninety-nine"),
  with the same number of sentences as `say`.
- `credit`: "<month and year of the photo>: <photographer or source>, <license>".

## 4. Build and check
- `python3 tools/make_short.py <spec> --ig`. "TOO LONG" means cut words and run it again.
- `captions/extras/<DATE>-voice.json` (slot `voice`, format in make_posts.main_extras), key `<paper>-voice`, then
  `python -X utf8 make_posts.py --extras <file>`. The caption follows CLAUDE.md and also has the line "Computer-generated
  voice. More photos: <the other credits>."
- Open each `out/shorts/<DATE>-<paper>-voice-ig-sheet.jpg` (one frame per beat): the right person or thing in every photo, no
  face under the captions (set `focus`, `zoom`), credits readable.
- If the voice can't be built, post the silent Reel (`python3 tools/make_reels.py --posts <file>`) and say so.
- Commit and push before posting, and check the story links.

## 5. Post and record
- Through helper agents ("Keeping the posting run small"): Posting 2 (Reel only), two papers per agent, then Posting 3, one agent for all four. Files: `out/shorts/<DATE>-<paper>-voice-ig.mp4`.
- **YouTube Short (owner's call, Dec. 30, 2026):** also post each one to that paper's own YouTube channel (ids and how to
  switch: CLAUDE.md, YouTube channels), never to Uncs Group. Build the tall version
  from the same spec and photos: `python3 tools/make_short.py <spec>` (no `--ig`). If a photo is a team's, brand's or press
  image rather than Creative Commons or public domain, swap it for YouTube. Use YouTube Studio in the desktop's Chrome
  (ogunc@uncsgroup.com; CLAUDE.md "Which browser posts"). Title: the question. Description: two sentences, the story URL, photo
  credits, with no line about the voice, and leave "AI use" alone (owner's call). Not made for kids, Public, no link comment. Keep to the
  daily limit per channel (CLAUDE.md, Rules): at the limit, skip YouTube for that channel and say so; Instagram and Facebook go up
  as usual. Not signed in: skip YouTube and say so.
- **Jan. 1, 2027 only (owner's call):** a Sports Short (Draymond's No. 23) went public about 4 p.m., so set tonight's voiced Sports Short
  with Visibility > Schedule for 8:15 p.m. Pacific, not Public now. Still make the second Short for 9:00 a.m. Jan. 2, on another story.
- **Second Sports Short, YouTube only (owner's call, Jan. 1, 2027):** each run also makes a Short of a different Sports story
  (sections 2-4, tall version only, key `sports-short`) and uploads it to Sports Unc with Studio's Visibility > Schedule,
  set for 9:00 a.m. Pacific the next day. So Sports Unc gets one that morning and the voiced one in the evening. Pick a story that will
  still be true the next morning (no "tonight", no game that will have been played by then). Record it under the day it goes
  public: `"sports-short": {"youtube": "<URL>", "scheduled": "09:00", "story": "<id>"}`.
  If tomorrow's date already has a `sports-short` entry (even one marked RESERVED), skip this Short.
- published.json, under today: `"<paper>-voice": {"ig_reel": "done <HH:MM> ...", "page_reel": "done <HH:MM> ...", "youtube": "<URL>", "story": "<id>", "length": "<seconds>"}`.
- Runlog `done (voiced Reels)`, commit, push, then a short push notification: the four questions asked, and anything skipped.
