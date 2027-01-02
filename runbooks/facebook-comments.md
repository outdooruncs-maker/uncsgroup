# Uncs Group Facebook post: the link comment

The Uncs Group Facebook post goes live at noon (runbooks/daily-releases.md). The afternoon task then adds its first comment,
`Read all of today's stories: https://www.uncsgroup.com/ig/` (`make_posts.fb_daily_comment()`). Post nothing else here: no other
posts, replies, likes or edits; never type a password, accept terms, or touch Boost or ads.

1. Today = the Los Angeles date. In captions/published.json, today's `uncs_fb` entry has `post` and, once done,
   `comment`. No entry, or `comment` done: stop with no notification.
2. Use the desktop's Chrome as CLAUDE.md "Which browser posts" says (not connected: stop and push-notify the owner). Follow CLAUDE.md Posting 5: switch the profile to Uncs Group, find today's post by its
   first line ("Today's 9 stories worth your scroll"), check the box reads "Comment as Uncs Group" (any other name:
   stop), and comment the text above unless a comment with that link is already there.
3. Record `"comment": "done <HH:MM> via facebook.com (Chrome) as Uncs Group"` under `uncs_fb`, commit ("Facebook
   first comment") as OGUnc <ogunc@uncsgroup.com>, rebase, push.

Then switch the Facebook profile back to David Teng (CLAUDE.md Posting 5, step 4). Finish with one line. Push
notification only if something failed.
