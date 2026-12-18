# Facebook first comments (backup)

The morning posting run publishes the Uncs Group Facebook Page posts and adds each one's first comment, "Read more: <story URL>". This task only adds any first comment the morning run missed. Post nothing else: no new posts, replies, likes or edits; never type a password, accept terms, or touch Boost or ads.

1. Today = the Los Angeles date. Read CLAUDE.md "Posting" step 4 (Uncs Group Facebook Page), "Recording" and "Which browser posts". In captions/published.json, today's entry lists each paper with fb_time, fb_url and, once done, fb_comment. If there's no entry, or every paper with an fb_time has fb_comment, stop with no notification and no Chrome use. Story URLs come from published.json, else public/ig/posts.json or captions/<today>.md.
2. Due = papers with fb_time at or before now and no fb_comment.
3. Claude in Chrome: load its tools (with list_connected_browsers and select_browser) in one ToolSearch call. Use the desktop FalconNW-Arc first, the Omnibook laptop as fallback; check Business Suite loads as David Teng. If neither works, stop and push-notify: "Facebook link comments didn't go up: neither your desktop's nor your laptop's Chrome is connected."
4. For each due paper, find today's Uncs Group Page post with that paper's hook in Business Suite's published posts (asset 1582530668268112, business 3120713961605285), open https://www.facebook.com/<id>, and confirm it's the Page's post. If a "Read more:" comment from Uncs Group is already there, record it done. Otherwise use the box labeled "Comment as Uncs Group" (any other identity: stop and report), type exactly "Read more: <story URL>", press Enter and confirm it shows.
5. Set "fb_comment": "done <HH:MM>" on each finished paper (json.dumps(d, ensure_ascii=False, indent=1)+"\n"), commit ("Facebook first comments: <papers>"), rebase, push.

Finish with one line, saying which computer was used. Push notification only if something failed or looked wrong (wrong identity, post missing, comment wouldn't post).
