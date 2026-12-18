# Uncs Group — www.uncsgroup.com

The parent company's site. It lists every Uncs Group paper (Outdoor Unc and
Finance Unc today) and is built to take more: sports, entertainment, hobbies,
news or anything else. Plain static HTML. No build step, no database, no API. 

```
public/index.html      the page (both logos are inlined in it)
public/404.html        not-found page
public/robots.txt      allows crawling, points at the sitemap
public/sitemap.xml     the one URL
public/_headers        security and cache headers for Cloudflare Pages
public/assets/         logos, favicon, share image (og.png)
```

To change the wording, edit `public/index.html` on GitHub and commit; Cloudflare
redeploys in under a minute.

## Instagram posts and the link-in-bio page (/ig)

`make_posts.py` makes the day's 1080x1350 posts for @uncs_group (one story per
paper: photo with its credit, kicker, headline, three stats, the paper's logo and
"Full story: link in bio"), the captions, and the page at www.uncsgroup.com/ig/
that lists every posted story, newest first, with the same images.

1. The six paper repos sit next to this one (`../outdoor-unc`, `../fununc`, ...).
2. Edit `DATE` and `POSTS` at the top of `make_posts.py`.
3. `pip install pillow resvg-py`, then `python make_posts.py`.
4. Post the images in `public/ig/` with the captions in `captions/<date>.md`,
   then commit and push so the /ig page updates.

Stories without a photo, and creator video stills, are refused. Fonts are in
`tools/fonts/` (SIL Open Font License).

### Posting through Meta's Graph API

After the push, `make_posts.py` posts the morning run itself: the @uncs_group
carousel, each paper's .og Reel, each paper's Facebook Page Reel, and the nine
Uncs Group Facebook posts with their "Read more" first comments.

```
python make_posts.py --publish                  # dry run: shows what would post
python make_posts.py --publish --rehearse       # uploads to Meta, publishes nothing (a test)
python make_posts.py --publish --go             # posts it all, Instagram first
python make_posts.py --publish --comments --go  # only the missing first comments
```

It records what went out in `captions/published.json`, so running it twice never
posts anything twice. The .og Stories (with their link sticker) still go up in
Business Suite. No token is kept in the repo: in the cloud environment a network
secret signs the requests to graph.facebook.com (see CLAUDE.md, "Graph API access").

## The logo

The Uncs Group mark is the stache: a single handlebar moustache drawn as one
continuous line ("On the wire", picked Dec 6, 2026). It is Unc, the one who reads
the fine print and tells it straight, and it belongs to no single subject, so it
can sit over any paper the group launches.

```
assets/brand/uncsgroup-wordmark.svg       stache + "uncs group", for light backgrounds
assets/brand/uncsgroup-wordmark-dark.svg  the same, for dark backgrounds
assets/favicon.svg          browser tab: the stache (switches colour in dark mode)
assets/icon-180.png         phone home screen (Apple touch icon)
assets/icon-512.png         app stores, social profiles, the logo in search results
assets/og.png               link preview image (rebuild: python3 tools/make_og.py)
```

Each paper's own logos live in its repo under `assets/brand/` (`logo-wire.svg`,
or `logo-drip.svg` / `logo-wordmark.svg` for Drip Unc, Fashion Aunt and Casa Aunt).
The home page inlines them; re-copy them there if a paper's logo changes.

## Adding a paper

1. In `public/index.html`, copy one `<a class="paper ...">` block inside
   `<main class="papers">`, change the link, logo, promise and beats.
2. In the `<style>` block, add a class for it next to `.outdoor` and `.finance`
   with its card colour, edge, accent and text colours.
3. Add it to the `subOrganization` list in the JSON-LD at the top, and to the
   footer.
The grid lays out any number of papers: one column on phones, two or three on
wider screens.

Setup is in `SETUP.md`.
