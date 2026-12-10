# AZBJJL website (2027)

Static site, direction A "Main Event", hosted on SiteGround at azbjjl.com. No database; the only server-side code is the small contact form handler.

## What is here
- `dist/` is the finished site, as it is published (see Publishing below). It is rebuilt on every publish and is not kept in the repository.
- `build.py` rebuilds `dist/` and `preview/` from the sources. Needs Python 3 and Pillow (`pip install pillow`). Run `python3 build.py`.
- `content.py` holds the events, the weight tables and the pages written for the new site.
- `legacy_md/` is the text carried over from the old WordPress pages. `content.py` restructures it (headings, tables, call-outs) without rewording it, apart from a short list of spelling fixes in `md.py`.
- `src/` has the homepage markup (`home.html`), the stylesheets (`base.css` for the homepage and shared pieces, `site.css` for everything else) and the script (`site.js`).
- `static/` has images (`assets/`) and video (`media/`).
- `preview/` is the whole site as one file, with pages switched in script. It exists only so the site can be viewed inside a Claude artifact; do not host it.

## Changing things
- Events: edit `EVENTS` at the top of `content.py` (name, date, emblem, `reg='open'` when registration opens). The ticker, countdowns, schedule, event pages and "next up" on the homepage all follow from it. Correction deadline (Sunday before) and bracket release (Thursday before) are calculated from the date.
- Weight classes: `GI`, `NOGI` and `KIDS` in `content.py`. `KIDS_SEASON` and the birth years need rolling forward each season.
- Navigation and footer: `NAV` and `footer()` in `build.py`.
- Text on a carried-over page: edit the matching file in `legacy_md/`, then rebuild.

## Addresses
Every page keeps its old WordPress address (`/rules/`, `/faqs/`, `/uniform-weight-list/`, `/changes/`, `/coaches-id-program-details/` and so on), so existing links and search results keep working. New: `/events/`, `/events/<event>/`, `/competitors/`, `/academies/`. Old pages that were merged or empty redirect (see `REDIRECTS` in `build.py`; each has a small forwarding page in `dist/`, and the server's `.htaccess` carries the same list as permanent redirects). `dist/404.html` is the not-found page and expects the site at the domain root.

## Contact form
The form on `/contact-us/` posts to `/contact.php` (source: `server/contact.php`), which emails the message to support@azbjjl.com with the visitor's address as the reply-to. It checks the fields, ignores bots that fill the hidden field, and allows five messages an hour per visitor. If the request fails, the page tells the visitor to email support@azbjjl.com directly. To send somewhere else, change `AZ_TO` in `server/contact.php`, then update the server files as described under Publishing.

## Registration
All registration, rankings and academy applications link out to Smoothcomp. The links are constants at the top of `content.py`.

## Publishing
Every change pushed to the `main` branch is built and published to azbjjl.com by `.github/workflows/deploy.yml`
(about a minute). There are no passwords or keys anywhere:

1. The workflow builds with `python build.py` and puts the finished files on this repository's `live` branch.
2. It then calls `https://azbjjl.com/_publish.php`. That publisher (source: `server/publish.php`) lives on the SiteGround
   server; it downloads the `live` branch from this repository and copies it into the public folder
   (`~/www/azbjjl.com/public_html`). It can only fetch from this repository, so anyone calling it only brings the site
   up to date. `https://azbjjl.com/_publish.php?status` says which build is live.

SiteGround's bot protection usually turns away the call in step 2 when it comes from GitHub's servers. The build is
still on the `live` branch; the site updates as soon as `https://azbjjl.com/_publish.php` is opened from an ordinary
connection (a browser will do), which Claude does after every change it pushes.

Only ordinary site files (pages, styles, script, images, video) are ever taken from a build. The three files that run
on the server travel in the build as text under `_server/` and are **not** installed by a normal publish:

- `.htaccess` (written by `htaccess()` in `build.py`): secure address, not-found page, redirects for retired addresses, caching.
- `contact.php` (`server/contact.php`): receives the contact form and emails it to support@azbjjl.com.
- `_publish.php` (`server/publish.php`): the publisher itself.

To update those three: push the change, then in SiteGround's File Manager create an empty file named
`allow-server-files` in the site folder (beside `public_html`), then run the workflow again or open `/_publish.php`.
The publisher installs them once and deletes that file.

The first publish moved the old WordPress site, whole, to `~/www/azbjjl.com/wordpress-archive-<date>` (outside the
public folder). The old media folder `wp-content/uploads` was left in place so existing image links keep working.
Pages are never held in SiteGround's cache, so an edit shows as soon as it is published.
