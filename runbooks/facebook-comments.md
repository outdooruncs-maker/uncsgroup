# Facebook first comments (backup)

The morning posting run publishes the Uncs Group Facebook Page posts and adds each one's first comment, "Read more: <story URL>". This task only adds any first comment the morning run missed. Post nothing else: no new posts, replies, likes or edits; never type a password, accept terms, or touch Boost or ads.

Chrome is the default (CLAUDE.md "What goes up each day"): comment on facebook.com in Chrome, as the Uncs Group Page.

1. Today = the Los Angeles date. In captions/published.json, today's entry lists each paper with fb_time, fb_url and, once done, fb_comment. If there's no entry, or every paper with an fb_time has fb_comment "done ...", stop with no notification.
2. Pick the browser as CLAUDE.md "Which browser posts" says. If neither computer's Chrome is connected, stop and push-notify the owner.
3. Follow CLAUDE.md Posting 5 for the missing ones only: switch the profile to Uncs Group, match each post by its hook (make_posts.py POSTS, `fb_hook`), check the box reads "Comment as Uncs Group" (any other name: stop), comment `Read more: <fb_url>`, and skip any post that already has one. Use one helper agent if there are more than three.
4. Record `"fb_comment": "done <HH:MM> via facebook.com (Chrome) as Uncs Group"`, commit ("Facebook first comments: <papers>") as OGUnc <ogunc@uncsgroup.com>, rebase, push.

Finish with one line. Push notification only if something failed, and mention that Facebook in that Chrome is left on the Uncs Group profile.
