# wepayforjunk.com (repo: sellyourjunk)

Static site. Pages under donate/ and sell/ are generated: never hand-edit them.

## Build order (sell side)
python3 prep-sell-additions.py   # merges data/sell-additions.json into data/sell-outlets.json
python3 build-outlets.py         # assets/outlets-data.js
python3 build-sell.py            # /sell/<city> and /sell/ (rewrites the /sell block of sitemap.xml)
python3 build-topics.py          # /donate|sell/<city>/<item> and /sell/<item> hubs (must run after build-sell)
python3 ../portfolio-hq/tools/check_html_attrs.py .

## Deploy
Manual through the Netlify MCP (project sellyourjunk, site ID d1adf67f-e87e-4d71-bcdc-12f633e29427) from a clean `git archive HEAD` of a pushed commit. Delete from that folder: .claude, .gitignore, CLAUDE.md and every *.py (build tooling; netlify.toml also 404s the older ones). Netlify injects GA4/Clarity: never bake them in. Expect 21 redirect rules.

## Rules
- Every listing must be a real business checked on its own website, with a plain link (no tracking or redirect links) and a checked date.
- Sell car pages and hubs carry the listyourcar.ca box for working cars (sell_shared.py). listyourcar.ca is Dave's own site and the box says so.
- `featured: true` on a record sorts it first with a Featured label. Nothing is featured and nothing is paid. A paid placement or a listing form needs Dave's OK (a new Netlify form needs notification settings).

## Deploys
- 2026-12-12: deploy 6b1d64e3d2a3c5309dce8abc (commit 14616aa; first pass 6b1d6482e05494e1b64a8865 at 8c3223c). Added 80 city and 4 national buyers checked 2026-12-12, a watches category, 13 cross-city item hubs at /sell/<item>, how-to-sell steps, and the listyourcar.ca hand-off on every sell city page and car page. Live check at 1280 and 500 px on /sell/cars, /sell/toronto/watches, /sell/halifax. IndexNow could not be sent from the session (host blocked); the sitemap in robots.txt lists every new URL.
