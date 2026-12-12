#!/usr/bin/env python3
"""
Merge data/sell-additions.json into data/sell-outlets.json.

The first resale pass (prep-sell.py, September 2026) left the guides thin on
the four things people most often type next to a city name: watches,
appliances, electronics and furniture. The December 2026 pass researched only
those, and every record names the pages it was checked against (`sources`)
and the day (`checked`).

Records carry `cats`, the categories the researcher confirmed on the
business's own site. The builders union these with the free-text tagger, so
a watch buyer whose `buys` list says only "Rolex, Omega" still lands on the
watches page.

Records with metro "national" (mail-in and online buyers that serve every
city) go to a top-level `national` list. The category hubs show them; the
city pages do not, because a city page is about places in that city.

Idempotent: re-running replaces earlier merged copies by (metro, name).

  python prep-sell-additions.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SELL = os.path.join(ROOT, 'data', 'sell-outlets.json')
ADD = os.path.join(ROOT, 'data', 'sell-additions.json')

KINDS = {'watch-buyer', 'used-dealer', 'buyback', 'consignment', 'pawn', 'jeweller', 'auction'}
DEALS = {'sell-outright', 'quote-first', 'consignment-split', 'both', 'trade-credit'}
COLLECTS = {'conditional', 'no', 'unknown'}
CATS = {'watches', 'appliance', 'electronics', 'furniture'}
DASH = re.compile('[–—]')
KEEP = ['name', 'kind', 'url', 'buys', 'refuses', 'deal', 'dealNote', 'collects',
        'singleAddress', 'locationsNote', 'phone', 'caution', 'cats', 'checked', 'sources']


def check(r):
    errs = []
    if r.get('kind') not in KINDS:
        errs.append(f'kind {r.get("kind")!r}')
    if r.get('deal') not in DEALS:
        errs.append(f'deal {r.get("deal")!r}')
    if r.get('collects') not in COLLECTS:
        errs.append(f'collects {r.get("collects")!r}')
    u = r.get('url', '')
    if not u.startswith('https://') or 'google.' in u or '?' in u:
        errs.append(f'url {u!r} is not a plain https address')
    if not set(r.get('cats') or []) <= CATS or not r.get('cats'):
        errs.append(f'cats {r.get("cats")!r}')
    if DASH.search(json.dumps(r, ensure_ascii=False)):
        errs.append('contains an em or en dash')
    if not r.get('sources'):
        errs.append('no sources')
    return errs


def main():
    sell = json.load(open(SELL, encoding='utf-8'))
    add = json.load(open(ADD, encoding='utf-8'))['records']

    bad = [(r.get('name'), e) for r in add for e in check(r)]
    for n, e in bad:
        print(f'  !! {n}: {e}')
    if bad:
        raise SystemExit(f'{len(bad)} problems in sell-additions.json - refusing to merge.')

    by_slug = {m['slug']: m for m in sell['metros']}
    national = []
    merged = 0
    for r in add:
        rec = {k: r[k] for k in KEEP if r.get(k) not in (None, '', [])}
        rec.setdefault('refuses', [])
        rec['addedIn'] = '2026-12'
        if r['kind'] == 'pawn' or r['deal'] == 'both':
            rec['pawnWarning'] = True
        if r['metro'] == 'national':
            national.append(rec)
            continue
        m = by_slug.get(r['metro'])
        if not m:
            raise SystemExit(f'unknown metro {r["metro"]!r} for {r["name"]}')
        m['orgs'] = [o for o in m['orgs']
                     if not (o.get('addedIn') and o['name'].lower() == rec['name'].lower())]
        if any(o['name'].lower() == rec['name'].lower() for o in m['orgs']):
            print(f'  skip {r["metro"]}/{rec["name"]}: already in the first pass')
            continue
        m['orgs'].append(rec)
        merged += 1

    sell['national'] = national
    sell['additionsChecked'] = '2026-12-12'
    json.dump(sell, open(SELL, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'merged {merged} city records and {len(national)} national records')


if __name__ == '__main__':
    main()
