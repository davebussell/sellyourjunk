#!/usr/bin/env python3
"""
Build the three cross-city question pages (December 2026):

  /donate/mattresses   who takes used mattresses, city by city
  /donate/goodwill     Goodwill furniture, couches, mattresses and pickup in Canada
  /sell/pawn-shops     pawn shops that buy outright, city by city

Why these three: searches for Goodwill furniture and pickup, mattress
donation and pawn shops were reaching the site in December 2026 with no page
that answered them.

Nothing here invents an organization. Every card is a record from
data/donations.json or data/sell-outlets.json, each checked on that
organization's own website. The Goodwill facts below were read on
goodwillindustries.ca, goodwill.ab.ca and canadiangoodwill.ca on 2026-12-15.

Run after build-topics.py: build-guides.py and build-sell.py rewrite every
/donate and /sell line of sitemap.xml, and this script adds its own three back.

  python build-special.py
"""
import json, os, re, sys, importlib.util

ROOT = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('topics', os.path.join(ROOT, 'build-topics.py'))
_t = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_t)
head, FOOT, IC, E, tel, SITE = _t.head, _t.FOOT, _t.IC, _t.E, _t.tel, _t.SITE
PICK, DEAL, pl = _t.PICK, _t.DEAL, _t.pl

CHECKED = '2026-12-15'
MATTRESS = re.compile(r'mattress|box ?spring', re.I)
# The loan-only Toronto listing is left off because this page is about shops
# that buy outright. It is unchanged on the Toronto page.
PAWN_EXCLUDE = {'Williams Pawnbrokers'}
PAWN_DEALS = {'both', 'sell-outright', 'quote-first'}


def clean(s):
    """No em dashes in copy on these pages, including text quoted from the data."""
    s = str(s or '')
    s = re.sub(r'\s*—\s*(?=[a-z])', ': ', s, count=1) if re.match(r'^[A-Z][^—]{0,30}—', s) else s
    return s.replace(' — ', ', ').replace('—', ', ')


def row(k, v):
    return f'          <div class="g-row"><span class="k">{E(k)}</span><span class="v">{E(clean(v))}</span></div>'


def checked_line(o, fallback, what='Checked on their own website'):
    return f'<p class="g-checked">{what} on {E(o.get("checked") or fallback)}.</p>'


def foot(o):
    f = [f'<a class="btn sm" href="{E(o["url"])}" target="_blank" rel="noopener nofollow">Visit their site &rarr;</a>']
    if o.get('phone'):
        f.append(f'<a class="g-tel" href="tel:{E(tel(o["phone"]))}">{IC["phone"]}{E(o["phone"])}</a>')
    return ''.join(f)


def ld_tag(graph):
    return ('<script type="application/ld+json">\n'
            + json.dumps({'@context': 'https://schema.org', '@graph': graph}, indent=2, ensure_ascii=False)
            + '\n</script>')


def faq_block(faqs):
    return '    <div class="g-sec"><h2>Common questions</h2></div>\n' + ''.join(
        f'      <details class="g-faq"><summary>{E(q)}</summary><div class="a">{E(a)}</div></details>\n'
        for q, a in faqs)


def page_graph(canon, title, desc, crumbs, faqs, extra=()):
    g = [{'@type': 'WebPage', '@id': canon + '#webpage', 'url': canon, 'name': title,
          'description': desc, 'inLanguage': 'en-CA', 'dateModified': CHECKED},
         {'@type': 'BreadcrumbList', 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]},
         {'@type': 'FAQPage', '@id': canon + '#faq',
          'mainEntity': [{'@type': 'Question', 'name': q,
                          'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]}]
    return g + list(extra)


def wrap(title, desc, canon, graph, body):
    return head(title, desc, canon, ld_tag(graph)) + f'''
<section class="band" style="padding-bottom:0">
  <div class="g-wrap">
{body}
  </div>
</section>
''' + FOOT


# ------------------------------------------------------------ mattresses

def mattress_page(don):
    lastc = don.get('lastChecked', '')
    takers, refusers, covered = [], [], set()
    for m in sorted(don['metros'], key=lambda m: m['name']):
        for o in m['orgs']:
            if o.get('kind') == 'wishlist' or o.get('wishlist'):
                continue
            acc = [a for a in (o.get('accepts') or []) if MATTRESS.search(a)]
            ref = [r for r in (o.get('refuses') or []) if MATTRESS.search(r)]
            if acc:
                takers.append((m, o, acc, ref)); covered.add(m['slug'])
            elif ref:
                refusers.append((m, o))
    none_cities = [m for m in sorted(don['metros'], key=lambda m: m['name']) if m['slug'] not in covered]

    canon = f'{SITE}/donate/mattresses'
    title = 'Who takes used mattresses? Donation options by city'
    n, nc = len(takers), len(covered)
    desc = (f'{n} places in {nc} Canadian cities that take used mattresses, checked on their own sites, '
            f'and {len(refusers)} that say they will not.')

    def card(m, o, acc, ref):
        p = PICK.get(o.get('pickup', 'unknown'), PICK['unknown'])
        rows = [row('City', m['name']), row('Takes', '; '.join(acc))]
        if ref:
            rows.append(row("Won't take", '; '.join(ref)))
        if o.get('notCharity'):
            rows.append(row('Collection', 'You bring it to them. Their site listed mattresses at $16.25 each '
                            f'when we checked on {o.get("checked") or lastc}. Prices change, so check '
                            'their site before you load the car.'))
        elif o.get('pickupNote'):
            rows.append(row('Collection', o['pickupNote']))
        if o.get('singleAddress'):
            rows.append(row('Where', o['singleAddress']))
        flags = ''
        if o.get('notCharity'):
            flags = f'<div class="g-flag not-charity">{IC["info"]}<span>{E(clean(o["notCharity"]))}</span></div>'
        return f'''      <article class="g-org">
        <div class="g-org-top">
          <h3><a href="{E(o["url"])}" target="_blank" rel="noopener nofollow">{E(o["name"])}</a></h3>
          <span class="g-pick {p[0]}">{IC["truck"]}{p[1]}</span>
        </div>
        <div class="g-rows">
{chr(10).join(rows)}
        </div>
{flags}        {checked_line(o, lastc)}
        <div class="g-org-foot">{foot(o)}</div>
      </article>
'''

    by_city = {}
    for m, o in refusers:
        by_city.setdefault(m['name'], []).append(o['name'])
    refuse_rows = ''.join(
        f'<li><b>{E(c)}</b> <span>{E("; ".join(names))}</span></li>' for c, names in sorted(by_city.items()))
    none_links = ''.join(
        f'<a class="g-city" href="/donate/{m["slug"]}">{E(m["name"])}<small>Everything we list</small></a>'
        for m in none_cities)
    free = [o['name'] for _, o, _, _ in takers if o.get('pickup') == 'free']
    kings_no = [o['name'] for _, o, _, ref in takers if any(re.search(r'king', r, re.I) for r in ref)]
    kings_yes = [o['name'] for _, o, acc, _ in takers if any(re.search(r'(?<!not )\bking\b', a, re.I) for a in acc)]

    faqs = [
        ('Will a charity pick up my mattress for free?',
         f'Of the places on this page, {" and ".join(free)} list free pickup, each only within its own '
         'service area. Most others either charge for pickup or ask you to drop it off, and the card for each '
         'one says which.'),
        ('Do they take king-size mattresses?',
         f'Check before you book. {", ".join(kings_no)} say they do not take king mattresses. '
         + (f'{" and ".join(kings_yes)} lists king mattresses, with an age limit. ' if kings_yes else '')
         + 'The others do not publish a size rule.'),
        ('What condition does the mattress need to be in?',
         'The places that publish a rule ask for a clean mattress: stain-free, free of tears or like-new, '
         'depending on the place. Royal Furniture Bank wants it wrapped in plastic and Helping With Furniture '
         'wants it in a plastic bag. If yours is stained or torn, expect a charity to turn it away.'),
        ('Does Goodwill take mattresses?',
         'Canadian Goodwill Industries in Winnipeg takes clean mattresses and box springs. Goodwill, Ontario '
         'Great Lakes and Goodwill Industries of Alberta both say they do not. Our Goodwill guide has the details.'),
        ('What if nobody in my city takes it?',
         'A paid recycler is the other option where one exists, like TRY Recycling in London. Otherwise check '
         'your own city’s waste or bulky-item collection page. We have not listed city programs here.'),
    ]
    graph = page_graph(canon, title, desc,
                       [('Donate', f'{SITE}/donate/'), ('Mattresses', canon)], faqs,
                       [{'@type': 'ItemList', '@id': canon + '#list', 'name': title, 'numberOfItems': n,
                         'itemListElement': [{'@type': 'ListItem', 'position': i + 1,
                                              'item': {'@type': 'Organization', 'name': o['name'], 'url': o['url']}}
                                             for i, (_, o, _, _) in enumerate(takers)]}])
    body = f'''    <nav class="t-crumb">
      <a href="/donate/">Donate</a> ›
      <span>Mattresses</span>
    </nav>

    <div class="g-hero">
      <div class="kicker">Mattresses · Canada</div>
      <h1>Who takes used mattresses</h1>
      <p class="lede">Most thrift stores and ReStores we checked will not take a mattress. We found {pl(n, "place")} in
        {nc} Canadian cities that do, and {len(refusers)} that say on their own sites that they will not, so you
        know before you load the car.</p>
    </div>

    <div class="g-meta">
      {IC["info"]}
      <span><b>Each place that takes mattresses was checked on its own website on the date shown.</b> We are
      not affiliated with anyone listed, nobody pays to be included, and we receive nothing if you donate
      to them.</span>
    </div>

    <div class="g-sec">
      <h2>{pl(n, "place")} that {"takes" if n == 1 else "take"} used mattresses</h2>
    </div>
{''.join(card(*t) for t in takers)}
    <div class="t-box">
      <h2>Places that say no to mattresses</h2>
      <p>Counted from what each organization says on its own site, checked for our city guides on
        {E(lastc)}. Save yourself the trip.</p>
      <ul class="t-refuse">{refuse_rows}</ul>
    </div>

{f"""    <div class="g-sec"><h2>Cities where we found no one who takes mattresses</h2></div>
    <p>We did not find a charity in these cities that says it takes used mattresses. Each city guide lists
      who takes other furniture.</p>
    <div class="g-cities">{none_links}</div>
""" if none_links else ''}
    <div class="g-cta">
      <h2>Clearing out more than the bed?</h2>
      <p>Our city guides list who takes the rest of the furniture and who will come and collect it.</p>
      <a class="btn urgent" href="/donate/">Pick your city</a>
      <a class="btn ghost" href="/donate/goodwill">Goodwill furniture and pickup &rarr;</a>
    </div>

{faq_block(faqs)}'''
    return wrap(title, desc, canon, graph, body), n, nc


# ------------------------------------------------------------ goodwill

def goodwill_page(don, idx):
    lastc = don.get('lastChecked', '')
    gw = {}
    for m in don['metros']:
        for o in m['orgs']:
            if 'goodwill' in o['name'].lower():
                gw.setdefault(o['name'], []).append((m, o))
    cgi = gw['Canadian Goodwill Industries'][0][1]

    canon = f'{SITE}/donate/goodwill'
    title = 'Does Goodwill take furniture or pick up? Canada guide'
    desc = ('Which Goodwill in Canada picks up furniture for free, which takes couches and mattresses, '
            'and who collects furniture free where Goodwill does not.')

    orgs = [
        ('Canadian Goodwill Industries', 'Winnipeg and nearby Manitoba', 'free',
         [('Furniture', 'Yes, in clean condition with nothing ripped, stained or broken.'),
          ('Couches', 'Their list takes furniture and does not exclude sofas. Anything dirty, ripped or stained '
                      'is refused, and so is anything from a home with pest activity in the last 3 months.'),
          ('Mattresses', 'Yes, clean mattresses and box springs. A box spring on its own, without its '
                         'mattress, is refused.'),
          ('Pickup', 'Free home pickup in Winnipeg and a few nearby Manitoba communities. Book by phone at '
                     '(204) 943-6435, by email or with the online form, Monday to Friday 8am to 4pm.')],
         cgi['url'], cgi.get('phone'), ['https://canadiangoodwill.ca/schedule-a-free-pickup',
                                         'https://canadiangoodwill.ca/what-we-accept-1']),
        ('Goodwill, Ontario Great Lakes', 'Southern Ontario', 'none',
         [('Furniture', 'Small furniture under 50 lbs only. Large furniture and anything over 50 lbs is refused.'),
          ('Couches', 'Only furniture under 50 lbs is taken, so a couch has to be under that weight. '
                      'Damaged furniture is refused.'),
          ('Mattresses', 'No. Mattresses and box springs are refused.'),
          ('Pickup', 'Their donate page describes dropping off at a donation centre and does not describe '
                     'a pickup service.'),
          ('Where', 'Their region list includes Hamilton, Kitchener/Waterloo, London, Mississauga and Toronto, '
                    'among others. Use their donation centre locator for addresses.')],
         'https://www.goodwillindustries.ca/donate/', '', ['https://www.goodwillindustries.ca/donate/']),
        ('Goodwill Industries of Alberta', 'Calgary, Edmonton and the rest of Alberta', 'none',
         [('Furniture', 'Not at regular stores or donation centres. Furniture under 50 lbs goes to the Impact '
                        'Centre in Calgary (2731 57 Ave SE) or Edmonton.'),
          ('Couches', 'No. Upholstered furniture and hide-a-beds are refused.'),
          ('Mattresses', 'No.'),
          ('Pickup', 'Their FAQ says Goodwill does not have a donation pick-up service.'),
          ('Where', 'Use their donation centre finder for addresses and hours.')],
         'https://www.goodwill.ab.ca/donate/', '1-866-927-1414',
         ['https://www.goodwill.ab.ca/faq/do-you-have-a-donation-pick-up-service',
          'https://www.goodwill.ab.ca/what-to-donate/']),
    ]

    def gcard(name, area, pick, rows, url, phone, srcs):
        p = PICK.get(pick, PICK['unknown'])
        o = {'url': url, 'phone': phone}
        return f'''      <article class="g-org">
        <div class="g-org-top">
          <h3><a href="{E(url)}" target="_blank" rel="noopener nofollow">{E(name)}</a></h3>
          <span class="g-pick {p[0]}">{IC["truck"]}{p[1]}</span>
        </div>
        <div class="g-rows">
{row('Covers', area)}
{chr(10).join(row(k, v) for k, v in rows)}
        </div>
        <p class="g-checked">Checked on their own website on {CHECKED}.</p>
        <div class="g-org-foot">{foot(o)}</div>
      </article>
'''

    # Who collects furniture for free, city by city, from the same records as the city pages.
    tiles = []
    for slug in sorted(idx, key=lambda k: idx[k]['n']):
        furn = idx[slug]['donate'].get('furniture', [])
        if not furn:
            continue
        free = [o for o in furn if o.get('pickup') == 'free' and 'goodwill' not in o['name'].lower()]
        target = f'/donate/{slug}/furniture' if len(furn) >= _t.MIN_ORGS else f'/donate/{slug}'
        note = (f'{pl(len(free), "place")} that {"collects" if len(free) == 1 else "collect"} free'
                if free else 'Who takes it, and who collects')
        tiles.append(f'<a class="g-city" href="{target}">{E(idx[slug]["n"])}<small>{E(note)}</small></a>')

    faqs = [
        ('Does Goodwill pick up furniture for free?',
         'Of the three Goodwill organizations we checked, only Canadian Goodwill Industries in Winnipeg offers '
         'free home pickup. Goodwill, Ontario Great Lakes describes drop-off only, and Goodwill Industries of '
         'Alberta says it has no donation pick-up service.'),
        ('Can I donate a couch to Goodwill?',
         'In Winnipeg, Canadian Goodwill Industries takes furniture and does not exclude sofas, as long as it is '
         'clean and undamaged. In Southern Ontario, only if it weighs under 50 lbs. In Alberta, no: upholstered '
         'furniture is refused.'),
        ('Does Goodwill take mattresses?',
         'Canadian Goodwill Industries in Winnipeg takes clean mattresses and box springs. Goodwill, Ontario Great '
         'Lakes and Goodwill Industries of Alberta do not.'),
        ('Are the Goodwills in Canada one organization?',
         'No. Each one on this page is run separately and sets its own rules, which is why the answers differ '
         'so much between Winnipeg, Ontario and Alberta.'),
        ('Is this site part of Goodwill?',
         'No. We are not affiliated with Goodwill or any organization listed, and we receive nothing if you '
         'donate to them.'),
    ]
    graph = page_graph(canon, title, desc,
                       [('Donate', f'{SITE}/donate/'), ('Goodwill', canon)], faqs)
    body = f'''    <nav class="t-crumb">
      <a href="/donate/">Donate</a> ›
      <span>Goodwill</span>
    </nav>

    <div class="g-hero">
      <div class="kicker">Goodwill · Canada</div>
      <h1>Does Goodwill take furniture, and will it pick up?</h1>
      <p class="lede">It depends on which Goodwill. Of the three we checked, only the Winnipeg one picks up furniture for free and takes
        mattresses. In Southern Ontario it is small furniture under 50 lbs at a donation centre. In Alberta,
        furniture under 50 lbs goes to two Impact Centres, and couches and mattresses are refused.</p>
    </div>

    <div class="g-meta">
      {IC["info"]}
      <span><b>Read on each Goodwill&#39;s own website on {CHECKED}.</b> This site is not affiliated with
      Goodwill or anyone listed, and we receive nothing if you donate to them. Rules change, so check their
      site before you load the car.</span>
    </div>

    <div class="g-sec"><h2>The three Goodwills, side by side</h2></div>
{''.join(gcard(*g) for g in orgs)}
    <div class="g-sec"><h2>Who collects furniture for free in your city</h2></div>
    <p>If Goodwill will not take it or come for it, these city guides list who will, what each refuses and
      who collects. Counts are places that list free pickup, not counting Goodwill.</p>
    <div class="g-cities">{''.join(tiles)}</div>

    <div class="g-cta">
      <h2>Getting rid of a mattress?</h2>
      <p>Most thrift stores refuse them. We list the places that take them, city by city.</p>
      <a class="btn urgent" href="/donate/mattresses">Who takes mattresses</a>
      <a class="btn ghost" href="/donate/">All donation guides &rarr;</a>
    </div>

{faq_block(faqs)}'''
    return wrap(title, desc, canon, graph, body), len(tiles)


# ------------------------------------------------------------ pawn shops

def pawn_page(sell, idx):
    lastc = sell.get('lastChecked', '')
    groups = []
    for m in sorted(sell['metros'], key=lambda m: m['name']):
        shops = [o for o in m['orgs'] if o.get('kind') == 'pawn' and o.get('deal') in PAWN_DEALS
                 and o['name'] not in PAWN_EXCLUDE]
        if shops:
            groups.append((m, shops))
    n = sum(len(s) for _, s in groups)
    tools_n = sum(1 for _, s in groups for o in s if 'tools' in _t.cats_of(o, 'buys'))
    el_n = sum(1 for _, s in groups for o in s if 'electronics' in _t.cats_of(o, 'buys'))

    canon = f'{SITE}/sell/pawn-shops'
    title = 'Pawn shops that buy outright, by city in Canada'
    desc = (f'{n} pawn shops in {len(groups)} Canadian cities that will buy your item for cash, not just '
            f'lend against it. {tools_n} buy tools, {el_n} buy electronics.')

    def card(o):
        d = DEAL.get(o.get('deal'), DEAL['quote-first'])
        cats = _t.cats_of(o, 'buys')
        badges = ''.join(f'<span class="s-col">{lbl}</span>' for c, lbl in
                         (('tools', 'Buys tools'), ('electronics', 'Buys electronics')) if c in cats)
        rows = []
        if o.get('buys'):
            rows.append(row('Buys', ', '.join(clean(b) for b in o['buys'])))
        if o.get('singleAddress'):
            rows.append(row('Where', o['singleAddress']))
        elif o.get('locationsNote'):
            rows.append(row('Where', o['locationsNote']))
        return f'''      <article class="g-org">
        <div class="g-org-top">
          <h3><a href="{E(o["url"])}" target="_blank" rel="noopener nofollow">{E(o["name"])}</a></h3>
          <span class="s-deal {d[0]}">{d[1]}</span>{badges}
        </div>
        <div class="g-rows">
{chr(10).join(rows)}
        </div>
        {checked_line(o, lastc)}
        <div class="g-org-foot">{foot(o)}</div>
      </article>
'''

    jump = ''.join(f'<a class="g-city" href="#{m["slug"]}">{E(m["name"])}<small>{pl(len(s), "shop")}</small></a>'
                   for m, s in groups)
    sections = ''.join(
        f'''    <div class="g-sec" id="{m["slug"]}"><h2>Pawn shops in {E(m["name"])}</h2></div>
{"".join(card(o) for o in s)}    <p><a href="/sell/{m["slug"]}">Every buyer we list in {E(m["name"])} &rarr;</a></p>
''' for m, s in groups)

    faqs = [
        ('Can you sell something to a pawn shop instead of pawning it?',
         f'Yes. Every shop on this page says on its own site that it buys outright as well as, or instead of, '
         'lending. Say at the counter that you want to sell, because a loan and a sale are different deals.'),
        ('What is the difference between pawning and selling?',
         'A loan means you get the item back only if you repay the money plus interest and fees by the date on '
         'the ticket; miss it and the shop keeps and sells your item. An outright sale is final.'),
        ('Do pawn shops buy tools?',
         f'{tools_n} of the {n} shops here list tools among what they buy. The cards say which.'),
        ('Do pawn shops buy electronics and printers?',
         f'{el_n} of the {n} shops list electronics. None of them publishes a list of printer models, so call '
         'before you carry one in.'),
        ('Is there a pawn shop in Brampton?',
         'Pawn Kings lists a Brampton store at 73 Main Street N, phone 905-497-7296. It is on this page under '
         'Toronto.'),
    ]
    graph = page_graph(canon, title, desc,
                       [('Sell', f'{SITE}/sell/'), ('Pawn shops', canon)], faqs,
                       [{'@type': 'ItemList', '@id': canon + '#list', 'name': title, 'numberOfItems': n,
                         'itemListElement': [{'@type': 'ListItem', 'position': i + 1,
                                              'item': {'@type': 'Organization', 'name': o['name'], 'url': o['url']}}
                                             for i, o in enumerate(o for _, s in groups for o in s)]}])
    body = f'''    <nav class="t-crumb">
      <a href="/sell/">Sell</a> ›
      <span>Pawn shops</span>
    </nav>

    <div class="g-hero">
      <div class="kicker">Pawn shops · Canada</div>
      <h1>Pawn shops that buy outright, by city</h1>
      <p class="lede">{pl(n, "pawn shop")} in {len(groups)} Canadian cities that say on their own sites they will
        buy your item for cash, not only lend against it. {tools_n} buy tools and {el_n} buy electronics.</p>
    </div>

    <div class="g-meta">
      {IC["info"]}
      <span><b>Each shop was checked on its own website on the date shown.</b> Nobody here pays to be listed
      and we receive nothing if you sell to them. Ask for the offer in writing and compare at least two.</span>
    </div>

    <div class="t-box">
      <h2>Sale or loan: say which you want</h2>
      <p>Most of these shops do both. A loan means you get the item back only if you repay the money plus
        interest and fees by the date on the ticket; miss it and the shop keeps and sells your item. An
        outright sale is final, and the money is yours.</p>
    </div>

    <div class="g-sec"><h2>Jump to your city</h2></div>
    <div class="g-cities">{jump}</div>

{sections}
    <div class="g-cta">
      <h2>Not sure what you have got?</h2>
      <p>Photograph it and we will tell you what it is and what it is worth, including when the honest
        answer is that it is worth nothing.</p>
      <a class="btn urgent" href="/whats-it-worth">See what it&#39;s worth</a>
      <a class="btn ghost" href="/sell/tools">Tools in every city &rarr;</a>
      <a class="btn ghost" href="/sell/electronics">Electronics in every city &rarr;</a>
    </div>

{faq_block(faqs)}'''
    return wrap(title, desc, canon, graph, body), n, len(groups)


def main():
    don, sell = _t.load('data/donations.json'), _t.load('data/sell-outlets.json')
    idx = _t.collect_index()
    out = []
    html, n, nc = mattress_page(don)
    open(os.path.join(ROOT, 'donate', 'mattresses.html'), 'w', encoding='utf-8').write(html)
    out.append(f'donate/mattresses.html - {n} places in {nc} cities')
    html, nt = goodwill_page(don, idx)
    open(os.path.join(ROOT, 'donate', 'goodwill.html'), 'w', encoding='utf-8').write(html)
    out.append(f'donate/goodwill.html - {nt} city tiles')
    html, n, nc = pawn_page(sell, idx)
    open(os.path.join(ROOT, 'sell', 'pawn-shops.html'), 'w', encoding='utf-8').write(html)
    out.append(f'sell/pawn-shops.html - {n} shops in {nc} cities')
    _t.sync_sitemap([f'{SITE}/donate/mattresses', f'{SITE}/donate/goodwill', f'{SITE}/sell/pawn-shops'], CHECKED)
    print('\n'.join(out))


if __name__ == '__main__':
    main()
