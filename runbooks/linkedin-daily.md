# LinkedIn: one post a day on the Uncs Group page

One post, live right away, then its link comment. Setup, run trail, Recording and Rules: CLAUDE.md. Today = the Los Angeles date. No "go" needed.

## 1. Is a post due?
- Two cases mean no new post today: runbooks/linkedin-comments.md has a row for today (that post was scheduled by hand for 8 a.m.), or the page's posts (section 4, step 1, without `?share=true`) show one from today. Then only add its link comment if it's missing, and finish. Never more than one post a day.

## 2. Pick
- Run `python3 tools/fetch_papers.py <date>`, then CLAUDE.md Step 2's candidate list. Only stories from the last 2 days, and nothing already on the LinkedIn page in the last 7 days.
- It must matter to people at work: pay, hiring, labor rules, tariffs, taxes, rates, AI and cybersecurity, company decisions, business regulation, the business of sport, fashion, games or travel. Usually Finance or News; Fashion (Kering, LVMH), Sports (money, media rights) and Game (studios, layoffs) when it's a business story.
- Choose the one most likely to start a discussion among professionals: a clear change, a number, and something they have to decide. Not for LinkedIn: scores, celebrity looks, product deals, recipes, memes, crimes, deaths and disasters.
- Nothing suitable: post nothing, and say so.

## 3. Make it
- **Text**, 80-150 words, plain and specific: line 1 is the news in under 12 words; 1-2 sentences of facts; 2-4 short "→" lines on what it means for a business or a worker; one open question; 2-3 hashtags. Every fact from the story; allegations are called allegations; both sides of a dispute. Finance stories add "News and education, not financial advice." No link (it goes in the comment), no "link in bio", no line about the voice.
- **Picture:** a card. Spec in `plans/linkedin/<DATE>-<slug>.json` ({"date","paper","footer":"<site>.com","type":"image","caption":"","slides":[{"role":"hook","title","body"}]}; see 2026-12-30-one-way-in.json), then `python3 tools/sports_cards.py render <spec>`; it writes `public/ig/sports/cal-<DATE>-<paper>-1.jpg`. Look at it once. If today's noon release already has a voiced video of the same story (`out/reels` or `out/shorts`, under 3.8 MB), use that instead.
- Commit and push the spec and card.

## 4. Post
Browser: the desktop's Chrome if LinkedIn is signed in there, otherwise the Omnibook laptop's (LinkedIn only; CLAUDE.md "Which browser posts" has the device ids). Signed in on neither: stop and push-notify the owner; signing in is his job. If a noon or 5 p.m. release is still uploading (today's runlog has neither `done` nor a "waiting for the release" line), wait for it, up to an hour.

1. New tab: `https://www.linkedin.com/company/144313236/admin/page-posts/published/?share=true`, wait 9 s. The composer opens; it must read "Uncs Group" and "Post to Anyone" (any other name: stop).
2. Apply CLAUDE.md's file-input patch, click the picture icon under the text, `find` "claude-file-input", `file_upload` the card, wait 5 s, Next.
3. Click the text box and use the `computer` `type` action (pasting doesn't work; line breaks do). If a hashtag list opens, type a space. Read the text back.
4. Post. Wait 8 s, reload without `?share=true`, and check it's the top post with its picture.
5. Link comment right away: runbooks/linkedin-comments.md steps 4-5, text `Read more: <story URL>` (check the URL returns 200 first).
6. Close the tab. Never boost, take a Premium offer, accept terms or type a password; on a login, verification or unknown dialog, stop.

## 5. Record
Under today in captions/published.json: `"linkedin": {"post": "done <HH:MM>", "comment": "done <HH:MM>", "story": "<id>", "computer": "<which>"}`. Add `linkedin` to today's runlog, commit, push, then one short push notification with the post's first line (or why nothing went up).
