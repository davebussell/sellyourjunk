# wepayforjunk.com (repo: sellyourjunk)

Static site. Pages under donate/ and sell/ are generated: never hand-edit them.

## Build order
python3 prep-donation-updates.py # applies dated re-checks in data/donation-updates.json to data/donations.json
python3 build-guides.py          # /donate/<city> and /donate/ (rewrites the /donate block of sitemap.xml)
python3 prep-sell-additions.py   # merges data/sell-additions.json into data/sell-outlets.json
python3 build-outlets.py         # assets/outlets-data.js
python3 build-sell.py            # /sell/<city> and /sell/ (rewrites the /sell block of sitemap.xml)
python3 build-topics.py          # /donate|sell/<city>/<item> and /sell/<item> hubs (must run after build-sell)
python3 build-special.py         # /donate/mattresses, /donate/goodwill, /sell/pawn-shops (must run last)
python3 ../portfolio-hq/tools/check_html_attrs.py .

## Deploy
Manual through the Netlify MCP (project sellyourjunk, site ID d1adf67f-e87e-4d71-bcdc-12f633e29427) from a clean `git archive HEAD` of a pushed commit. Delete from that folder: .claude, .gitignore, CLAUDE.md and every *.py (build tooling; netlify.toml also 404s the older ones). Netlify injects GA4/Clarity: never bake them in. Expect 21 redirect rules.

## Rules
- Every listing must be a real business checked on its own website, with a plain link (no tracking or redirect links) and a checked date.
- Sell car pages and hubs carry the listyourcar.ca box for working cars (sell_shared.py). listyourcar.ca is Dave's own site and the box says so.
- `featured: true` on a record sorts it first with a Featured label. Nothing is featured and nothing is paid. A paid placement or a listing form needs Dave's OK (a new Netlify form needs notification settings).

## Deploys
- 2026-12-23: deploy 6b2c01f97b2d0c342b72927a (commit 10db1ff; first pass 6b2bfa0a1703ed57ee9d04b2 at 4ddc7b8). Every "See what it's worth" link in 265 guides went to the /whats-it-worth demo, and nothing linked to the real form; they now go to /#real. The form takes one photo plus one optional photo (Netlify keeps one file per field), from the camera or the gallery, and assets/real-form.js shrinks big photos before sending. 141 notes written to a page author were showing to visitors: reworded in data/*.json. Privacy page names Google Analytics and Clarity. One labelled test entry sent through the live form at 16:43 UTC (area TEST; delete it). Baseline: 0 verified valuation requests before today; Search Console 28 days: 216 pages with impressions, mostly positions 6 to 11. Next reading 2027-01-06.
- 2026-12-15: added /llms.txt (deploy 6b21d621c684efbfaf3f7d1d, commit b63f835; 21 redirect rules, 2 header rules, 1 function).
- 2026-12-15: deploy 6b20bc2864642bd5f24c02d3 (commit 9bda047). New /donate/mattresses, /donate/goodwill and /sell/pawn-shops (build-special.py), linked from hubs, donate furniture and sell tools/electronics pages and in the sitemap. Re-checked 15 donation records (data/donation-updates.json, prep-donation-updates.py). Live check in Chrome at 1280 and 375 px.
- 2026-12-15: deploy 6b20b525b9c3712674f45ef5 (commit 2112aad). Fixes from the Dec 15 review, each checked on the buyer's or government's own page: Kenny U-Pull Hamilton and Ottawa phones, Buck's Winnipeg hours, Canada Gold Calgary NW address, Instant Comptant Quebec City branch, Pawn Buy Sell hours, Prestige pawn terms, WatchCash terms, Erik's range, London yard prices, Saskatoon Bylaw 9746, Vancouver register timing, AB/QC/ON vehicle paperwork, /sell/ tile counts match hubs, singular labels. Live check by fetch on /sell/hamilton/cars and /sell/.
- 2026-12-12: deploy 6b1d64e3d2a3c5309dce8abc (commit 14616aa; first pass 6b1d6482e05494e1b64a8865 at 8c3223c). Added 80 city and 4 national buyers checked 2026-12-12, a watches category, 13 cross-city item hubs at /sell/<item>, how-to-sell steps, and the listyourcar.ca hand-off on every sell city page and car page. Live check at 1280 and 500 px on /sell/cars, /sell/toronto/watches, /sell/halifax. IndexNow could not be sent from the session (host blocked); the sitemap in robots.txt lists every new URL.
