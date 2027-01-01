# LinkedIn first comments

Adds the story link as the first comment on a scheduled LinkedIn post of the Uncs Group page, once it is live. Post nothing else: no new posts, replies, likes or edits.

| Date | Post starts with | Comment |
|---|---|---|
| 2026-12-31 | "Eight money numbers change on Jan. 1." | Read more: https://www.financeunc.com |
| 2027-01-04 | "Two huge breaches in late 2026" | Read more: https://www.newsunc.com/science-tech/google-says-hacker-stole-code-from-two-gemini-4-models-over-christmas/ |
| 2027-01-05 | "Words matter, even in an internal conversation." | Read more: https://www.fashionaunt.com/news/gucci-ceo-bellettini-regrets-ripped-off-remark-corriere-interview/ |

1. Take today's row (Los Angeles date), plus any earlier row that captions/runlog/ doesn't show as `linkedin comment <row date>: done`. No row left: stop with one line.
2. Browser: the desktop's Chrome only (CLAUDE.md "Which browser posts"; owner's call, Jan. 1, 2027: all social posting from the desktop). Not connected, or LinkedIn not signed in there: stop and push-notify the owner (signing in is his job, once).
3. In a new tab open https://www.linkedin.com/company/144313236/admin/page-posts/published/ and wait 8 s. Find the post by its first words. If it isn't published yet, wait 5 minutes and reload, up to three times; still missing: stop and notify. Never publish it yourself.
4. If Uncs Group already commented "Read more:" on it, record it as done and skip it.
5. Click that post's Comment button. The box must read "Comment as Uncs Group…" (any other name: stop). Use the `computer` `type` action (pasting doesn't work there), then a trailing space. Read the box back with the javascript tool, check it's under the right post, click its Comment button, and confirm the comment shows with author Uncs Group.
6. Never type a password, accept terms, boost, or take a Premium offer ("No thanks"). A login, verification or unknown dialog: stop and notify.
7. Close the tab. Append `HH:MM linkedin comment <row date>: done` (or `STOPPED: <reason>`) to captions/runlog/<today>.md, commit as OGUnc <ogunc@uncsgroup.com>, rebase, push.

Finish with one line. Push notification only if something failed.
