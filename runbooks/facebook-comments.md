# Facebook first comments (backup)

The morning posting run publishes the Uncs Group Facebook Page posts and adds each one's first comment, "Read more: <story URL>", through Meta's Graph API. This task only adds any first comment the morning run missed. Post nothing else: no new posts, replies, likes or edits; never type a password, accept terms, or touch Boost or ads. Never print any token (CLAUDE.md "Graph API access").

1. Today = the Los Angeles date. In captions/published.json, today's entry lists each paper with fb_post, fb_url and, once done, fb_comment. If there's no entry, or every paper with an fb_post has fb_comment, stop with no notification.
2. Set `DATE` in make_posts.py to today if it isn't already (POSTS for today is in the latest commit), and fetch the papers with `python3 tools/fetch_papers.py <today>` so the story URLs load.
3. Run `python -X utf8 make_posts.py --publish --comments --go`. For each post that has an fb_post id and no fb_comment, it checks whether an Uncs Group "Read more:" comment is already there (then records it) and otherwise adds it as the Page, and writes `"fb_comment": "done <HH:MM>"`.
4. Entries without `"via": "api"` were posted in Chrome; the script skips their comments. If one of those is missing its comment, report it rather than opening Chrome.
5. Commit ("Facebook first comments: <papers>") as OGUnc <ogunc@uncsgroup.com>, rebase, push.

Finish with one line. Push notification only if something failed (the script prints `FAILED ...` and exits 1).
