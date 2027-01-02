#!/usr/bin/env python3
"""Builds the store's pages from tools/products.json.  Run from the project folder:  python3 tools/build.py"""
import json, html, os, re, shutil
from PIL import Image
from widen import widen
LIVE = False                     # True at launch: lets Google list the site
BASE = 'https://jrmclothing.in'
STORE, SHORT = 'Kitex Exclusive Store, Chalakudy', 'Kitex Exclusive Store'
ADDRESS = 'Ground Floor, Swarnam Gateway Building, Old NH Road, Chalakudy, Kerala 680307'
PHONE, WA = '+91 91881 13804', '919188113804'
HOURS = 'Every day, 10 AM to 9 PM'
MAPS = 'https://www.google.com/maps/dir/?api=1&destination=Kitex+Exclusive+Store,+Chalakudy&destination_place_id=ChIJe6l22HIDCDsRiMbbc8MIVUc'
PLACE = 'https://www.google.com/maps/search/?api=1&query=Kitex+Exclusive+Store,+Chalakudy&query_place_id=ChIJe6l22HIDCDsRiMbbc8MIVUc'
MAP_EMBED = 'https://www.google.com/maps?cid=5140024185268717192&z=17&output=embed'
INSTA = 'https://www.instagram.com/kitex_ebo_chalakudy/'
FB = 'https://www.facebook.com/profile.php?id=61596904438294'
LOGO = '/static/kitex-logo.png'
P = json.load(open('tools/products.json', encoding='utf-8'))
e = lambda s: html.escape(str(s), quote=True)
rs = lambda n: '₹' + (f'{n:,}')
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower().replace("'", '')).strip('-')
for p in P: p['slug'] = slug(p['name']); p['url'] = f"/products/{p['slug']}/"
assert len({p['slug'] for p in P}) == len(P)
N = {p['no']: p for p in P}
# Home page and link previews use bedsheet photos without the size written on them
PLAIN = {89: '089-1.jpg', 106: '106-1.jpg', 118: '118-plain-v3.jpg'}
plain = lambda n: PLAIN.get(n, N[n]['photos'][0])
# page slug, name, collections, parent group, text for Google
C = lambda *c: set(c)
PAGES = [
 ('bedsheets', 'Bedsheets', C('Bedsheets'), None, 'Kitex cotton and satin bedsheets for double, king and super king beds, each with 2 pillow covers.'),
 ('dhothi-lungi', 'Dhothi & Lungi', C('Lungis', 'Dhothis', "Men's Wraps"), None, 'Kitex cotton dhothis, checked lungis and Kerala festival wraps.'),
 ('lungis', 'Lungis', C('Lungis'), 'dhothi-lungi', 'Kitex checked lungis in 100% cotton, 127 x 200 cm.'),
 ('dhothis', 'Dhothis', C('Dhothis'), 'dhothi-lungi', 'Kitex Rainbow, Black, Kavi and Samrat Plus dhothis in 100% cotton.'),
 ('mens-wraps', "Men's Wraps", C("Men's Wraps"), 'dhothi-lungi', 'Kitex Keralam Heritage wraps with a Thrissur festival design, in 100% cotton.'),
 ('innerwear', 'Innerwear', C("Men's Briefs", 'Trunks and Boxers', "Women's Innerwear"), None, 'Kitex briefs, trunks, boxers and bras, with the sizes in stock.'),
 ('mens-briefs', "Men's Briefs", C("Men's Briefs"), 'innerwear', 'Kitex men’s inner and outer elastic briefs, 75 to 105 cm.'),
 ('trunks-and-boxers', 'Trunks & Boxers', C('Trunks and Boxers'), 'innerwear', 'Kitex men’s outer elastic trunks and boxers.'),
 ('womens-innerwear', "Women's Innerwear", C("Women's Innerwear"), 'innerwear', 'Kitex Trisha and Zara B bras, with the sizes in stock.'),
 ('bags', 'Bags', C('Backpacks', 'Trolley Bags'), None, 'Scoobee Day school bags, TraWellDay backpacks and trolley bags, and ladies backpacks by Kitex.'),
 ('backpacks', 'Backpacks', C('Backpacks'), 'bags', 'Scoobee Day school bags, TraWellDay and Dezire backpacks, and ladies backpacks by Kitex.'),
 ('trolley-bags', 'Trolley Bags', C('Trolley Bags'), 'bags', 'Kitex TraWellDay Spectra and Galaxo trolley bags with a 1 year warranty.'),
]
PG = {x[0]: x for x in PAGES}; TOP = [x for x in PAGES if not x[3]]
LEAF = {}
for s, n, c, par, d in PAGES:
    if len(c) == 1: LEAF[next(iter(c))] = s
os.makedirs('catalogue-small', exist_ok=True)
def small(f):
    o = 'catalogue-small/' + f.replace('.jpg', '.webp')
    if not os.path.exists(o): Image.open('catalogue/' + f).convert('RGB').resize((540, 540), Image.LANCZOS).save(o, quality=80)
    return '/' + o
ic = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'
# Delivery, returns and other information pages. DAYS and the return rules were confirmed by Dani on 31 Dec 2026, and changed on 2 Jan 2027 to follow Kitex's own policy (no innerwear returns).
DAYS = 5
# Disclaimers asked for by Dani on 2 Jan 2027, shown on every product page and in the terms.
LOOK = 'The colour or look of the product may vary slightly because of lighting and your screen settings.'
LABEL = 'The label or pack may have more details than this page, or different ones. Please read it before you use the product.'
INFO = [('delivery-and-payment', 'Delivery and payment'), ('returns', 'Returns and exchanges'), ('terms', 'Terms'), ('privacy', 'Privacy'), ('contact', 'About and contact')]
urls = []
def page(path, title, desc, body, active='', ld=None, img=None, index=True):
    nav = ''.join(f'<a href="/shop/{x[0]}/"{" aria-current=page" if active == x[0] else ""}>{e(x[1])}</a>' for x in TOP)
    mob = ''.join(f'<a href="/shop/{x[0]}/">{e(x[1])}</a>' + ''.join(f'<a class="sub" href="/shop/{y[0]}/">{e(y[1])}</a>' for y in PAGES if y[3] == x[0]) for x in TOP)
    robots = '' if LIVE and index else '<meta name="robots" content="noindex">'
    t = f'''<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/static/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="{BASE}{path}"><meta property="og:site_name" content="{e(STORE)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{BASE}{img or '/catalogue/' + plain(89)}">
<link rel="preload" href="/static/fonts/instrument-serif.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/static/site.css">
{''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>' for x in (ld or []))}</head><body>
<a class="skip" href="#main">Skip to content</a>
<header><div class="wrap bar"><details class="menu"><summary class="icon" aria-label="Menu">{ic('<path d="M3 6h18M3 12h18M3 18h18"/>')}</summary><nav aria-label="Menu">{mob}<a href="/shop/">All products</a><a href="/#store">Our store</a></nav></details>
<a class="logo" href="/"><img src="{LOGO}" alt="Kitex" width="112" height="36"><span>Exclusive Store</span></a>
<nav class="nav cap" aria-label="Main">{nav}<a href="/#store">Our store</a></nav>
<div class="icons"><a class="icon" href="/shop/#search" aria-label="Search">{ic('<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>')}</a><a class="icon" id="bag-link" href="/bag/" aria-label="Your bag">{ic('<path d="M5 8h14l-1 13H6L5 8z"/><path d="M9 8a3 3 0 0 1 6 0"/>')}<span class="badge" hidden></span></a></div></div></header>
<main id="main">{body}</main>
<footer><div class="wrap cols"><div><a class="logo" href="/"><img src="{LOGO}" alt="Kitex" width="112" height="36"><span>Exclusive Store</span></a><p class="muted">{e(ADDRESS)}</p></div>
<div><strong>Shop</strong>{''.join(f'<a href="/shop/{x[0]}/">{e(x[1])}</a>' for x in TOP)}<a href="/shop/">All products</a></div>
<div><strong>Help</strong>{"".join(f'<a href="/{x[0]}/">{e(x[1])}</a>' for x in INFO)}</div>
<div><strong>Contact</strong><a href="https://wa.me/{WA}">WhatsApp</a><a href="tel:+{WA}">{PHONE}</a><a href="{e(MAPS)}">Directions</a></div>
<div><strong>Follow</strong><a href="{INSTA}">Instagram</a><a href="{FB}">Facebook</a></div></div>
<div class="wrap end">{e(STORE)} is run by JRM Enterprise.</div></footer>
<script src="/static/site.js" defer></script></body></html>'''
    d = path.strip('/'); os.makedirs(d or '.', exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(t)
    if index: urls.append(path)
def price(p): return f'<span class="price">{rs(p["price"])}' + (f'<s>{rs(p["mrp"])}</s>' if p['price'] < p['mrp'] else '') + '</span>'
# Filter buttons on the Bedsheets, Dhothis, innerwear and Backpacks pages. Bed size comes from the size printed on the pack.
BED = {'175 x 225': 'Double cot', '177 x 274': 'Double cot', '225 x 250': 'King', '280 x 250': 'Super king'}
def bed(p): return BED[re.search(r'1 bedsheet \((\d+ x \d+) cm\)', p['details'][0])[1]] if p['collection'] == 'Bedsheets' else ''
def dhothi(p):   # a dhothi can be under two buttons, for example Single and Kavi
    if p['collection'] != 'Dhothis': return []
    n = p['name']
    if 'Pocket' in n: return ['Pocket']
    if 'Double' in n: return ['Double']
    return ['Single'] + [k for k in ('Kavi', 'Black', 'Rainbow') if n.startswith(k)]
# Backpack size goes by the height in cm. No height is recorded for 67 (its photos show a large travel bag) or 86 (left without a size until it is measured).
SMALL, MEDIUM, LARGE = 'Small, up to 38 cm', 'Medium, 40 cm', 'Large, 43 cm and up'
def bag(p):
    if p['no'] == 67: return [LARGE]
    m = re.search(r'([\d.]+) x [\d.]+ cm', ' '.join([p['lead']] + p['details']))
    if not m: return []
    h = float(m[1]); return [SMALL if h < 40 else MEDIUM if h < 43 else LARGE]
INNER = ("Men's Briefs", 'Trunks and Boxers', "Women's Innerwear")
def kinds(p):
    c = p['collection']
    return [bed(p)] if c == 'Bedsheets' else dhothi(p) if c == 'Dhothis' else bag(p) if c == 'Backpacks' else p['sizes'] if c in INNER else []
def buttons(key, label, every, items, names, count=True):
    k = [x for p in items for x in kinds(p)]; assert set(k) == set(names), (label, set(k) ^ set(names))
    return f'<div class="chips{" slide-x" if len(names) > 4 or key == "bag" else ""}" id="filter" data-key="{key}" role="group" aria-label="{label}"><button type="button" data-f="" aria-pressed="true">{every}</button>' + ''.join(f'<button type="button" data-f="{slug(z)}" aria-pressed="false">{z}{" dhothi" if z in ("Single", "Double", "Pocket") else ""}{f" ({k.count(z)})" if count else ""}</button>' for z in names) + '</div>'
def sizes(p): return f'<span class="sz">{"Sizes" if len(p["sizes"]) > 1 else "Size"}: {e(", ".join(z.replace(" ", chr(160)) for z in p["sizes"]))}</span>' if p['sizes'] else ''
def card(p, lazy=True):
    t = f"{p['name']} {p['collection']} {p['lead']} {p['code']}".lower()
    return f'<article class="card" data-p="{p["price"]}" data-t="{e(t)}"{f' data-f="{" ".join(slug(x) for x in kinds(p))}"' if kinds(p) else ''}><a href="{p["url"]}"><img src="{small(p["photos"][0])}" alt="{e(p["name"])}" width="540" height="540"{" loading=lazy" if lazy else ""}><h3>{e(p["name"])}</h3>{sizes(p)}{price(p)}</a></article>'
def crumbs(items):
    h = ' / '.join(f'<a href="{u}">{e(n)}</a>' if u else f'<span aria-current="page">{e(n)}</span>' for n, u in items)
    ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, **({'item': BASE + u} if u else {})} for i, (n, u) in enumerate(items, 1)]}
    return f'<nav class="wrap crumbs" aria-label="You are here">{h}</nav>', ld
SORT = '<select id="sort" aria-label="Sort"><option value="">Our order</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select>'
def listing(path, name, desc, items, trail, chips='', active='', search=''):
    c, ld = crumbs(trail)
    page(path, f'{name} | {STORE}', desc, f'''{c}<section class="shop"><div class="wrap"><div class="head"><h1>{e(name)}</h1><span class="muted" id="count" aria-live="polite">{len(items)} products</span></div>{chips}<div class="tools">{search}{SORT}</div><div class="grid" id="grid">{''.join(card(p, i > 7) for i, p in enumerate(items))}</div></div></section>''', active, [ld], '/catalogue/' + items[0]['photos'][0])
for d in ('shop', 'products', 'bag', *(x[0] for x in INFO)): shutil.rmtree(d, ignore_errors=True)
listing('/shop/', 'All products', 'Every Kitex product in our Chalakudy store: bedsheets, dhothis, lungis, innerwear and bags.', P, [('Home', '/'), ('All products', None)], search='<input id="q" type="search" placeholder="Search, for example: king bedsheet" aria-label="Search products">')
for s, n, c, par, d in PAGES:
    g = par or s; subs = [x for x in PAGES if x[3] == g]
    chips = '<nav class="chips" aria-label="Types">' + f'<a href="/shop/{g}/"{" aria-current=page" if s == g else ""}>All {e(PG[g][1].lower())}</a>' + ''.join(f'<a href="/shop/{x[0]}/"{" aria-current=page" if x[0] == s else ""}>{e(x[1])}</a>' for x in subs) + '</nav>' if subs else ''
    items = [p for p in P if p['collection'] in c]
    if s == 'bedsheets': chips = buttons('size', 'Bed size', 'All sizes', items, ('Double cot', 'King', 'Super king'))
    if s == 'dhothis': chips += buttons('type', 'Type of dhothi', 'All types', items, ('Single', 'Double', 'Pocket', 'Kavi', 'Black', 'Rainbow'))
    if s == 'backpacks': chips += buttons('bag', 'Bag size', 'All sizes', items, (SMALL, MEDIUM, LARGE))
    if len(c) == 1 and c <= set(INNER): chips += buttons('size', 'Size', 'All sizes', items, sorted({z for p in items for z in p['sizes']}, key=lambda z: int(z.split()[0])), count=False)
    listing(f'/shop/{s}/', n, d, [p for p in P if p['collection'] in c], [('Home', '/')] + ([(PG[par][1], f'/shop/{par}/')] if par else []) + [(n, None)], chips, g)
for p in P:
    leaf = PG[LEAF[p['collection']]]; par = leaf[3]
    c, ld = crumbs([('Home', '/')] + ([(PG[par][1], f'/shop/{par}/')] if par else []) + [(leaf[1], f'/shop/{leaf[0]}/'), (p['name'], None)])
    kin = [q for q in P if q['family'] == p['family'] and q is not p]; rest = [q for q in P if q['collection'] == p['collection'] and q is not p and q not in kin]
    i = P.index(p); kin.sort(key=lambda q: (P.index(q) - i) % len(P)); more = (kin + rest)[:4]
    ph = p['photos']; alt = lambda k: p['name'] + ('' if k == 0 else f', photo {k + 1}')
    th = '<div class="thumbs">' + ''.join(f'<button type="button" data-full="/catalogue/{f}" data-alt="{e(alt(k))}" aria-label="Photo {k + 1}" aria-current="{str(k == 0).lower()}"><img src="{small(f)}" alt="" width="90" height="90"></button>' for k, f in enumerate(ph)) + '</div>' if len(ph) > 1 else ''
    one = len(p['sizes']) == 1
    sz = f'<fieldset class="pick"><legend>{"Size in stock" if one else "Choose a size"}</legend><div class="sizes">' + ''.join(f'<label><input type="radio" name="size" value="{e(s)}"{" checked" if one else ""}><span>{e(s)}</span></label>' for s in p['sizes']) + '</div></fieldset>' if p['sizes'] else ''
    who = 'The model and background are' if p['worn'] else 'The background is'
    off = f' <span class="muted">{round(100 - 100 * p["price"] / p["mrp"])}% off MRP</span>' if p['price'] < p['mrp'] else ''
    prod = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'], 'sku': p['code'], 'description': ' '.join([p['lead']] + p['details']), 'image': [f'{BASE}/catalogue/{f}' for f in ph], 'brand': {'@type': 'Brand', 'name': 'Kitex'}, 'offers': {'@type': 'Offer', 'url': BASE + p['url'], 'priceCurrency': 'INR', 'price': p['price'], 'availability': 'https://schema.org/InStock', 'itemCondition': 'https://schema.org/NewCondition', 'seller': {'@type': 'Organization', 'name': STORE}}}
    nm = p['name'] if 'Kitex' in p['name'] else 'Kitex ' + p['name']
    page(p['url'], f'{nm} | {rs(p["price"])}', f"{p['lead']} {p['details'][0] if p['details'] else ''} {rs(p['price'])} at {STORE}.", f'''{c}<div class="wrap prod"><div><img class="main" src="/catalogue/{ph[0]}" alt="{e(alt(0))}" width="1080" height="1080">{th}</div>
<div class="info"><h1>{e(p['name'])}</h1><div>{price(p)}{off}<div class="note">Inclusive of all taxes</div></div><p class="lead">{e(p['lead'])}</p>
<form id="buy" data-code="{p['code']}" class="info">{sz}<div><button class="btn">Add to bag</button></div><div class="msg" role="status"></div></form>
<div class="details"><h2>Details</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in p['details'])}<li>Made in India by Kitex</li><li>Product code: {p['code']}</li></ul></div>
<p class="note">{"For hygiene reasons, innerwear cannot be returned or exchanged." if p["collection"] in INNER else f"Returns and exchanges within {DAYS} days of delivery."} <a href="/returns/">See the rules</a></p>
<p class="note">{who} created with AI. The colour and design are matched to the real product.</p>
<p class="note">{LOOK}</p><p class="note">{LABEL}</p></div></div>
<section class="sec" style="border-top:1px solid var(--ink)"><div class="wrap"><div class="head"><h2>You may also like</h2><a class="cap" href="/shop/{leaf[0]}/">All {e(leaf[1].lower())}</a></div><div class="grid">{''.join(card(q) for q in more)}</div></div></section>''', par or leaf[0], [prod, ld], '/catalogue/' + ph[0])
page('/bag/', f'Your bag | {STORE}', 'The items in your bag.', '''<section class="shop" id="bag" style="padding-top:48px"><div class="wrap"><div class="head"><h1>Your bag</h1></div>
<div id="empty" hidden><p style="margin-bottom:24px">Your bag is empty.</p><a class="btn" href="/shop/">See all products</a></div>
<div class="bag" id="full" hidden><div id="lines"></div><div class="sum"><div><span>Subtotal</span><strong id="total"></strong></div><p class="note">Delivery charge is extra. We confirm stock and the delivery charge on WhatsApp before you pay. No cash on delivery. <a href="/delivery-and-payment/">Delivery and payment</a></p><div class="pin"><label for="pin">Delivery pincode (optional)</label><input id="pin" inputmode="numeric" autocomplete="postal-code" maxlength="7" aria-describedby="pin-msg"><p class="note" id="pin-msg" role="status">Helps us tell you the delivery charge faster.</p></div><a class="btn" id="order" target="_blank" rel="noopener" href="https://wa.me/919188113804">Order on WhatsApp</a></div></div></div></section>''', index=False)
MAIL = 'kitexebo.chalakudy@gmail.com'; EML = f'<a href="mailto:{MAIL}">{MAIL}</a>'; OFFICER = 'Joby Raphy Mechery'
WAL = f'<a href="https://wa.me/{WA}">WhatsApp</a>'; TEL = f'<a href="tel:+{WA}">{PHONE}</a>'
TEXT = {
 'delivery-and-payment': ('How we deliver across India, and how to pay.', [
  ('Where we deliver', ['We deliver all over India by India Post.', 'You can also buy at our store in Chalakudy.']),
  ('Delivery charge', ['The customer pays the delivery charge on every order. It depends on the weight of the parcel and the place.', 'We tell you the exact charge on WhatsApp before you pay.']),
  ('How an order works', ['1. Add products to your bag and tap “Order on WhatsApp”.', '2. We check the stock and tell you the total with delivery, and when to expect your parcel.', '3. You pay, and we pack and send your order.', '4. We share the India Post tracking number, so you can follow the parcel.']),
  ('Payment', ['You can pay by UPI.', 'We do not offer cash on delivery.', 'We never ask for your UPI PIN, card PIN or OTP.'])]),
 'returns': ('How to return or exchange something you bought from our website.', [
  ('Innerwear cannot be returned', ['For hygiene reasons, we strictly do not accept returns or exchanges of innerwear. This includes briefs, trunks, boxers and bras. Please check the size before you order.', f'If the innerwear you receive is damaged or is not what you ordered, do not use it. Send us photos on WhatsApp within {DAYS} days of delivery.']),
  ('Time limit for other products', [f'Ask for a return or an exchange within {DAYS} days of delivery. These rules are only for products bought on this website.']),
  ('If we made a mistake', ['If the product is damaged, faulty or not what you ordered, or we sent the wrong size, send us photos on WhatsApp.', 'We pay to get it back. You can choose a replacement, if it is in stock, or a full refund including the delivery charge.']),
  ('If you want another size, colour or product, or have changed your mind', ['You pay to send it back to our store. For an exchange, you also pay the delivery charge of the new parcel.', 'For a refund, we return the price of the product. The first delivery charge is not refunded.']),
  ('Condition of the product', ['You can try it on for fit, but it must be unused and unwashed, with no stains, marks, stitches or holes.', 'Send it back with all its tags, its original packing and the original bill.']),
  ('Offers and free products', ['Products sold under a special offer, and free products, can be returned only if they are damaged, faulty or not what you ordered.']),
  ('How to ask', [f'Message us on {WAL}, call {TEL} or email {EML} with your name and the product. Please wait for our reply before you send anything back.', f'Return address: {e(STORE)}, {e(ADDRESS)}']),
  ('Refunds', ['We check the product when it reaches us. If it meets these rules, we send the refund within 7 working days to the account you paid from. Your bank may take some more days to show it.', 'If it does not meet these rules, we tell you why and send the same product back to you.', 'We do not give refunds in cash or by cheque.']),
  ('Cancelling an order', ['You can cancel any time before we send the parcel, and get a full refund.'])]),
 'terms': ('The terms for buying from our website.', [
  ('Who we are', [f'{e(STORE)} is run by JRM Enterprise, {e(ADDRESS)}.']),
  ('Prices', ['Prices are in Indian rupees and include all taxes. The delivery charge is extra.', 'If a price on the website is wrong, we tell you before you pay, and you can cancel.']),
  ('Orders', ['Sending a WhatsApp message is a request to buy. The order is confirmed when we have checked the stock and received your payment.', 'If something is out of stock, we tell you. If you have already paid for it, we refund the full amount.']),
  ('Photos', ['The backgrounds in our photos, and the models, are created with AI. The colours and designs are matched to the real products.']),
  ('Product details and colours', [LOOK, LABEL]),
  ('Warranty', ['Where a product has a warranty, it is written on its page. Keep your bill to use it.']),
  ('Delivery and returns', ['See <a href="/delivery-and-payment/">Delivery and payment</a> and <a href="/returns/">Returns and exchanges</a>.']),
  ('Law', ['Indian law applies to these terms. Nothing here takes away the rights you have as a consumer.'])]),
 'privacy': ('What we do with your information.', [
  ('What we ask for', ['When you order on WhatsApp, we ask for your name, phone number, delivery address and what you want to buy.']),
  ('How we use it', ['Only to handle your order, deliver it, help with returns, and keep the bills and records the law asks for.', 'We do not sell your information.']),
  ('Who else sees it', ['India Post gets your name, address and phone number to deliver the parcel.', 'Your payment is handled by your bank or UPI app. We do not see your PIN or card number.', 'WhatsApp, and the Google map on our home page, follow their own privacy rules.']),
  ('On this website', ['Your bag is saved only on your own phone or computer. This website has no accounts and no advertising trackers.']),
  ('Your choice', [f'To see, correct or delete the information we have about you, message us on {WAL}, call {TEL} or email {EML}. We may have to keep some bills by law.'])]),
 'contact': ('Our store in Chalakudy, and how to reach us.', [
  ('About us', ['We are a Kitex Exclusive Store on Old NH Road, Chalakudy, run by JRM Enterprise. We sell Kitex bedsheets, dhothis, lungis, innerwear, backpacks and trolley bags.']),
  ('Talk to us', [f'WhatsApp or call: {TEL}', f'Email: {EML}', 'We are open every day, 10 AM to 9 PM.']),
  ('Visit us', [f'{e(ADDRESS)}', f'<a href="{e(MAPS)}">Get directions</a>']),
  ('Complaints', [f'If something went wrong with your order, please contact our grievance officer: {OFFICER}, {e(STORE)}.', f'WhatsApp or call {TEL}, or email {EML}.', 'We reply to every complaint within 48 hours, and settle it within one month.'])]),
}
for s_, n_ in INFO:
    c, ld = crumbs([('Home', '/'), (n_, None)]); d_, parts = TEXT[s_]
    page(f'/{s_}/', f'{n_} | {STORE}', d_, f'{c}<section class="shop"><div class="wrap info-page"><h1>{e(n_)}</h1><p class="lead">{e(d_)}</p>' + ''.join(f'<h2>{e(h)}</h2>' + ''.join(f'<p>{x}</p>' for x in ps) for h, ps in parts) + '</div></section>', '', [ld])
# Full width hero. Each photo is shown whole, and tools/widen.py extends its own background to fill the width behind the text.
# To use a wide photo (from Kitex or Flow): save it as static/hero/NAME.jpg, with a square NAME-phone.jpg, and write NAME in place of the product number. Its text sits in the middle.
HERO = [  # photo, small line, headline (the <em> word is in italics), button
 ('folded-cloth', 'Kitex Exclusive Store, Chalakudy', 'Everyday <br><em>Kitex</em>', ('Shop all products', '/shop/')),
 (16, 'Dhothis and lungis', 'Kerala <em>classics</em>', ('Shop dhothi & lungi', '/shop/dhothi-lungi/')),
 (36, 'Keralam Heritage wraps', 'Thrissur <em>festival</em>', ("Shop men's wraps", '/shop/mens-wraps/')),
 (106, 'Cotton and satin bedsheets', 'Soft <em>colours</em>', ('Shop bedsheets', '/shop/bedsheets/')),
 (66, 'Trolley bags and backpacks', 'Ready to <em>travel</em>', ('Shop bags', '/shop/bags/')),
]
def slide(i, pic, line, title, btn):
    h = 'h1' if i == 0 else 'h2'
    if isinstance(pic, str): big, phone, alt = f'/static/hero/{pic}.jpg', f'/static/hero/{pic}-phone.jpg', 'Folded dhothis, checked lungis and printed cotton on a wooden table'
    else:
        f = plain(pic); widen('catalogue/' + f, 'static/hero/' + f); big, phone, alt = '/static/hero/' + f, '/catalogue/' + f, N[pic]['name']
    return f'<div class="slide{" on" if i == 0 else ""}{" mid" if isinstance(pic, str) else ""}" role="group" aria-label="{i + 1} of {len(HERO)}"{"" if i == 0 else " inert"}><picture><source media="(max-width:700px)" srcset="{phone}"><img class="pic" src="{big}" alt="{e(alt)}"{"" if i == 0 else " fetchpriority=low"}></picture><div class="shade"></div><div class="wrap txt"><p>{e(line)}</p><{h}>{title}</{h}><a class="btn" href="{btn[1]}">{e(btn[0])}</a></div></div>'
S = [slide(i, *x) for i, x in enumerate(HERO)]
CATS = [('bedsheets', 118), ('dhothis', 69), ('lungis', 4), ('mens-wraps', 35), ('mens-briefs', 43), ('womens-innerwear', 130), ('backpacks', 82), ('trolley-bags', 64)]
site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': STORE, 'alternateName': ['Kitex EBO Chalakudy', 'jrmclothing.in'], 'url': BASE + '/'}
shop = {'@context': 'https://schema.org', '@type': 'ClothingStore', 'name': STORE, 'legalName': 'JRM Enterprise', 'url': BASE + '/', 'telephone': PHONE, 'address': {'@type': 'PostalAddress', 'streetAddress': 'Ground Floor, Swarnam Gateway Building, Old NH Road', 'addressLocality': 'Chalakudy', 'addressRegion': 'Kerala', 'postalCode': '680307', 'addressCountry': 'IN'}, 'openingHours': 'Mo-Su 10:00-21:00', 'sameAs': [INSTA, FB]}
page('/', f'{STORE} | Bedsheets, Dhothis, Lungis, Innerwear and Bags', 'Shop Kitex bedsheets, dhothis, lungis, innerwear, school bags and trolley bags from the Kitex Exclusive Store on Old NH Road, Chalakudy.', f'''<section class="hero" aria-label="Featured"><div class="slides">{''.join(S)}</div><div class="wrap ctrl"><div class="dots">{''.join(f'<button aria-label="Slide {i + 1}" aria-current="{str(i == 0).lower()}"><i></i></button>' for i in range(len(HERO)))}</div><button class="icon" id="pause" aria-label="Pause slides"></button></div></section>
<section class="sec types"><div class="wrap"><div class="head"><h2>Shop by type</h2><a class="cap" href="/shop/">All products</a></div><div class="cats">{''.join(f'<a href="/shop/{s}/"><img src="{small(plain(n))}" alt="" width="540" height="540" loading="lazy"><span class="cap">{e(PG[s][1])}</span></a>' for s, n in CATS)}</div></div></section>
<section class="sec"><div class="wrap"><div class="head"><h2>From our shelves</h2></div><div class="grid">{''.join(card(N[n]) for n in (36, 97, 75, 87, 78, 122, 3, 65))}</div></div></section>
<section class="sec"><div class="wrap"><div class="banner"><picture><source media="(max-width:700px)" srcset="/static/store-banner-small.jpg"><img src="/static/store-banner.jpg" alt="Folded printed bedsheets and cream dhothis on a wooden bench" width="2200" height="1238" loading="lazy"></picture><div class="about"><h2>Your Kitex store<br>in Chalakudy</h2><p>We sell only Kitex: bedsheets, dhothis, lungis, innerwear and bags. See it here, then come in and feel the cloth, or order from home.</p></div></div></div></section>
<section class="sec" id="store"><div class="wrap"><div class="visit"><img class="front" src="/static/shop-photos/front.jpg" alt="The front of Kitex Exclusive Store, Chalakudy, with its red signboard" width="1200" height="1362" loading="lazy"><div class="side"><h2>Visit the store</h2><dl class="facts" style="margin:0"><div><dt>Address</dt><dd><a href="{e(PLACE)}" target="_blank" rel="noopener">{e(ADDRESS)}</a></dd></div><div><dt>Hours</dt><dd>{HOURS}</dd></div><div><dt>Phone and WhatsApp</dt><dd><a href="https://wa.me/{WA}">{PHONE}</a></dd></div></dl><a class="btn" href="{e(MAPS)}">Get directions</a><div class="mapbox"><iframe class="map" src="{e(MAP_EMBED)}" title="Map" tabindex="-1" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe><a class="maplink" href="{e(PLACE)}" target="_blank" rel="noopener" aria-label="Open Kitex Exclusive Store, Chalakudy in Google Maps"></a></div></div></div><div class="inside">{''.join(f'<img src="/static/shop-photos/{n}.jpg" alt="{a}" width="1000" height="750" loading="lazy">' for n, a in (('dhothis', 'Shelves of folded dhothis and towels inside the store'), ('bedsheets', 'Baby wear and shelves of Kitex bedsheets inside the store'), ('bags', 'Trolley bags and school bags inside the store')))}</div></div></section>''', ld=[site, shop], img='/catalogue/' + N[106]['photos'][0])
json.dump({p['code']: dict(name=p['name'], price=p['price'], url=p['url'], img=small(p['photos'][0])) for p in P}, open('static/products.json', 'w', encoding='utf-8'), ensure_ascii=False)
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{BASE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
print(len(P), 'products,', len(urls) + 1, 'pages')
