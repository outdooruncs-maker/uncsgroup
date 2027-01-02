# How to make a voiced video

One narrated video per story, in two crops: `--ig` for the Instagram and Facebook Reel, the tall one for the YouTube Short. When
each goes out: runbooks/daily-releases.md.

## 1. Setup
`pip install kokoro-onnx soundfile`; download `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` into `../tts` from
https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/<file>. Each paper has its own voice in make_short.py.

## 2. Pick
- The story is already picked (daily-releases.md 1). It must answer a **why** or **how**
  question a viewer would ask out loud.
- War, disasters and major news with deaths can be voiced (owner's call, Jan. 2, 2027): a calm, plain script (what happened, who said it, what's
  next), attributed numbers, no jokes or hype, and a sober closing question. Silent when the story is mainly one person's death or a crime victim.
- It needs at least 3 different photos: `python3 tools/find_photos.py <paper> <word>` lists the paper's own published
  photos with credits, `--get <src>` copies them. Each must show the person, place or thing the line is about.
  Fewer than 3: make the silent Reel instead (daily-releases.md 2).

## 3. Write the spec
`plans/shorts/<DATE>-<paper>-<noon|pm>.json`, modeled on `plans/shorts/2026-12-30-eli-manning-hall.json`, `"key":
"<paper>-<noon|pm>"`, no `voice` (each paper has its own in make_short.py), `speed` 1.08.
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
- The tall Short: the same command without `--ig`. Each render takes about 80 seconds; run them in the background, two at a time.
- Open each `out/shorts/<DATE>-<paper>-<noon|pm>-ig-sheet.jpg` (one frame per beat): the right person or thing in every photo, no
  face under the captions (set `focus`, `zoom`), credits readable.
- If the voice can't be built, post the silent Reel (`python3 tools/make_reels.py --posts <file>`) and say so.
- Commit and push before posting, and check the story links.
