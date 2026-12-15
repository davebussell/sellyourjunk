#!/usr/bin/env python3
"""
Apply data/donation-updates.json over data/donations.json.

data/donations.json was generated from the September research by
prep-donations.py. Later re-checks live in donation-updates.json so they
survive a re-run: run this after prep-donations.py, before build-guides.py.
Each update sets fields on one record (matched by city slug and exact name)
and stamps it with the date it was checked and the pages read.

  python3 prep-donation-updates.py
"""
import json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data', 'donations.json')
UPD = os.path.join(ROOT, 'data', 'donation-updates.json')


def main():
    d = json.load(open(DATA, encoding='utf-8'))
    u = json.load(open(UPD, encoding='utf-8'))
    by = {(m['slug'], o['name']): o for m in d['metros'] for o in m['orgs']}
    missing = []
    for e in u['updates']:
        o = by.get((e['city'], e['name']))
        if not o:
            missing.append(f"{e['city']}: {e['name']}")
            continue
        o.update(e.get('set') or {})
        o['checked'] = e.get('checked', u['checked'])
        o['sources'] = e.get('sources', [])
    if missing:
        raise SystemExit('No record for: ' + '; '.join(missing))
    json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"applied {len(u['updates'])} updates checked {u['checked']}")


if __name__ == '__main__':
    main()
