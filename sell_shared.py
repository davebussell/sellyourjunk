"""
Pieces shared by build-sell.py and build-topics.py (December 2026).

- The listyourcar.ca hand-off for working cars. People selling a used car that
  still runs are pointed to listyourcar.ca, the owner's car-selling site. It is ours, so
  the box says so: the footer's "not affiliated with any organization listed"
  is about the directory, and this is not a directory entry.
- How-to-sell steps per category, generic and checkable: nothing here quotes a
  price, a percentage or a business.
- Featured listings: the data may mark a buyer `"featured": true`. Featured
  buyers sort first and carry a "Featured" label. Nothing is featured today and
  nobody pays for anything; the field exists so a paid placement can be added
  later without touching the page builders.
"""

LYC_BASE = 'https://listyourcar.ca'
# City slug here -> the matching page on listyourcar.ca, checked against its
# repo on 2026-12-12. Eight cities have a "Sell your car in X" page; the rest
# have a "Used car dealers in X" page.
LYC_SELL = {'toronto', 'vancouver', 'montreal', 'calgary', 'edmonton', 'ottawa',
            'winnipeg', 'halifax'}
LYC_DEALERS = {'hamilton': 'hamilton', 'london': 'london', 'quebec-city': 'quebec-city',
               'saskatoon': 'saskatoon', 'victoria': 'victoria',
               'kitchener-waterloo': 'kitchener-cambridge-waterloo'}


def lyc_link(slug, name):
    if slug in LYC_SELL:
        return f'{LYC_BASE}/sell-my-car/{slug}/', f'Sell your car in {name} on listyourcar.ca'
    if slug in LYC_DEALERS:
        return (f'{LYC_BASE}/used-car-dealers/{LYC_DEALERS[slug]}/',
                f'Used car dealers in {name} on listyourcar.ca')
    return f'{LYC_BASE}/sell-my-car/', 'Sell your car on listyourcar.ca'


def lyc_box(slug, name, E):
    url, label = lyc_link(slug, name) if slug else (f'{LYC_BASE}/sell-my-car/',
                                                    'Sell your car on listyourcar.ca')
    where = f' in {E(name)}' if name else ''
    return f'''    <div class="s-lyc">
      <h2>Selling a car that still runs{where}?</h2>
      <p>A scrap yard or auto wrecker pays for metal and parts, which is the right price for a car at
        the end of its life and the wrong one for a car somebody could drive. For a working car, list
        it on <a href="{url}">listyourcar.ca</a>: you set a reserve price and a closing time, and
        dealers and private buyers bid on it. Its free Smart Estimate shows the trade-in value and the
        auction range before you list.</p>
      <p class="s-lyc-note">listyourcar.ca is run by the same people as this site.</p>
      <a class="btn" href="{url}">{E(label)} &rarr;</a>
    </div>
'''



# page slug -> (heading noun, steps). Advice only: no prices, no percentages.
HOWTO = {
    'watches': ('a watch', [
        'Find the brand, the model and the reference number. On many watches the reference is on the case back or between the lugs, and the papers that came with it will show it too.',
        'Gather the box, the papers, receipts and any spare links, and bring them along.',
        'Do not polish it or open the case. Leave the condition as it is and let the buyer inspect it.',
        'Get at least two offers, and ask each buyer whether the number is a purchase price, a consignment estimate or a loan.',
        'Bring government photo ID. Many watch buyers say they cannot buy without it.',
    ]),
    'appliances': ('an appliance', [
        'Write down the brand, the model number and the age. The model number is on a label inside the door, on the back or under the lid.',
        'Make sure it works and is clean. Buyers pay for appliances that work. One that does not is scrap metal, and the scrap yards are on the city page.',
        'Measure it and check how it will leave the house. Ask whether the buyer collects, and whether disconnecting it is your job or theirs.',
        'Send photos and the model number first, so you know there is an offer before anyone drives anywhere.',
    ]),
    'electronics': ('electronics', [
        'Sign out of every account and erase the device. A phone, tablet or laptop still locked to an account is worth almost nothing to a buyer.',
        'Find the exact model and storage size, and charge it so it powers on at the counter.',
        'Bring the charger and the box if you have them.',
        'Ask whether you will be paid in cash or e-transfer, or in store credit. Some buyers pay store credit only.',
        'Bring government photo ID.',
    ]),
    'furniture': ('furniture', [
        'Photograph it from the front, the back and underneath, and note any maker label or stamp inside a drawer.',
        'Measure it. Buyers ask for the size before they agree to collect.',
        'Ask whether the offer is a purchase or a consignment. Consignment pays more and pays later, and only if it sells.',
        'Ask who moves it, and whether collection costs anything.',
    ]),
    'cars': ('a car', [
        'If the car still runs, compare what dealers will bid before you take a scrap price. A working car is worth more than its weight.',
        'If it does not run, ask each yard whether towing is free and what paperwork they need from you.',
        'Have the ownership and your photo ID ready, take your personal things out, and check your province\'s rules for the licence plates before it leaves.',
    ]),
}


# One plain note under the steps, where another page helps. loveyourpackage.com is ours, so the note says so.
HOWTO_NOTE = {
    'electronics': '\n      <p>Mailing it to a buyer? Keep the tracking number and the receipt until it arrives. '
                   '<a href="https://loveyourpackage.com/resources/how-package-tracking-works.html">Love Your Package explains what '
                   'each tracking status means and why updates stall</a>. It is run by the same people as this site.</p>',
}


def howto_box(pslug, cityname, E):
    if pslug not in HOWTO:
        return ''
    noun, steps = HOWTO[pslug]
    where = f' in {E(cityname)}' if cityname else ''
    items = ''.join(f'<li>{E(s)}</li>' for s in steps)
    note = HOWTO_NOTE.get(pslug, '')
    return f'''    <div class="s-howto">
      <h2>How to sell {E(noun)}{where}</h2>
      <ol>{items}</ol>{note}
    </div>
'''


def featured_first(orgs):
    return sorted(orgs, key=lambda o: (0 if o.get('featured') else 1))
