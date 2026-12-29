"""Crawls the running website the way an SEO spider does and lists what it finds wrong.

    npx wrangler dev            in one window
    python tools/crawl.py       in another      (or: python tools/crawl.py https://lordsgym.in)

Needs only Python. Checks: broken links and files, redirects, titles, descriptions, H1s, canonicals, language tags,
image descriptions and sizes, page anchors, structured data, the sitemap, and pages nothing links to."""
import collections, html, json, re, sys, unicodedata, urllib.error, urllib.parse as U, urllib.request as R
from html.parser import HTMLParser
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8787').rstrip('/'); LIVE = 'https://lordsgym.in'
class Stay(R.HTTPRedirectHandler):
    def redirect_request(s, *a): return None
opener = R.build_opener(Stay, R.ProxyHandler({} if '127.0.0.1' in BASE or 'localhost' in BASE else None))
def get(u):
    try: r = opener.open(R.Request(u, headers={'User-Agent': 'lords-gym-check'}), timeout=30); return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e: return e.code, e.headers, e.read()
class Doc(HTMLParser):
    def __init__(s): super().__init__(); s.links = []; s.files = []; s.meta = {}; s.title = []; s.h1 = []; s.ids = []; s.places = []; s.canon = []; s.alt = {}; s.imgs = []; s.ld = []; s.heads = []; s.words = []; s.on = None; s.skip = 0; s.lang = ''
    def handle_starttag(s, t, a):
        a = dict(a)
        if 'id' in a: s.ids.append(a['id'])
        if a.get('role') == 'tab' and 'data-id' in a: s.places.append(a['data-id'])   # /wellness#sugar opens that tab
        if t == 'html': s.lang = a.get('lang', '')
        if t == 'a' and a.get('href'): s.links.append(a['href'])
        if t == 'link' and a.get('rel') == 'canonical': s.canon.append(a['href'])
        elif t == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'): s.alt[a['hreflang']] = a['href']
        elif t == 'link' and a.get('href') and a.get('rel') in ('stylesheet', 'preload', 'icon', 'apple-touch-icon', 'manifest'): s.files.append(a['href'])
        if t == 'meta': s.meta[a.get('name') or a.get('property') or ''] = a.get('content', '')
        if t == 'script' and a.get('src'): s.files.append(a['src'])
        if t in ('img', 'source', 'video') and a.get('src'): s.files.append(a['src'])
        if t == 'img': s.imgs.append(a)
        if t == 'title' and not s.title: s.on = s.title
        if re.fullmatch('h[1-6]', t): s.heads.append(int(t[1]))
        if t == 'h1': s.h1.append([]); s.on = s.h1[-1]
        if t == 'script' and 'ld+json' in (a.get('type') or ''): s.ld.append([]); s.on = s.ld[-1]
        elif t in ('script', 'style'): s.skip += 1
    def handle_endtag(s, t):
        if t in ('title', 'h1'): s.on = None
        if t == 'script': s.on = None
        if t in ('script', 'style') and s.skip: s.skip -= 1
    def handle_data(s, d):
        if s.on is not None: s.on.append(d)
        if not s.skip and (not s.ld or s.on is not s.ld[-1]): s.words += d.split()
bad = collections.defaultdict(list); pages = {}; seen = {}; inlinks = collections.Counter(); outside = collections.Counter(); anchors = []
def load(u):
    if u not in seen:
        c, h, b = get(u); seen[u] = (c, h, len(b))
        if c == 200 and 'text/html' in h.get('Content-Type', ''): d = Doc(); d.feed(b.decode()); pages[u] = d; queue.append(u)
    return seen[u]
queue = []; load(BASE + '/')
while queue:
    u = queue.pop(0); d = pages[u]
    for l in d.links + [(f,) for f in d.files]:
        isfile = isinstance(l, tuple); l = l[0] if isfile else l
        if re.match(r'(tel|mailto|javascript|data):', l): continue
        a = U.urljoin(u, l); page, _, frag = a.partition('#')
        if not page.startswith(BASE): outside[page.split('?')[0]] += 1; continue
        c = load(page)[0]
        if not isfile and page != u: inlinks[page] += 1
        if 300 <= c < 400: bad['link goes through a redirect'].append(f'{u} -> {l}')
        if c >= 400: bad['broken link or file'].append(f'{u} -> {l} ({c})')
        if frag and not isfile: anchors.append((u, page, frag))
for u, p, f in anchors:
    if p in pages and U.unquote(f) not in pages[p].ids + pages[p].places: bad['link to a missing place on a page'].append(f'{u} -> #{f}')
size = lambda t: sum(not unicodedata.category(c).startswith(('M', 'Cf')) for c in t)   # vowel signs sit on their letter and take no room
live = lambda u: LIVE + u[len(BASE):]
text = lambda x: html.unescape(re.sub(r'\s+', ' ', ''.join(x))).strip()
titles = collections.defaultdict(list); descs = collections.defaultdict(list); h1s = collections.defaultdict(list)
for u, d in pages.items():
    en = d.lang.startswith('en'); t = text(d.title); m = d.meta.get('description', ''); robots = d.meta.get('robots', '')
    titles[t].append(u); descs[m].append(u); h1s[(d.lang, ' '.join(text(x) for x in d.h1))].append(u)
    if not t: bad['no title'].append(u)
    elif not 25 <= size(t) <= 65: bad['title too short or too long for Google (25-65)'].append(f'{size(t)} {u}: {t}')
    if not m: bad['no description'].append(u)
    elif not 70 <= size(m) <= 160: bad['description too short or too long (70-160)'].append(f'{size(m)} {u}: {m}')
    if len(d.h1) != 1: bad['not exactly one H1'].append(f'{len(d.h1)} {u}')
    for a, b in zip(d.heads, d.heads[1:]):
        if b > a + 1: bad['heading level skipped'].append(f'{u} h{a} then h{b}'); break
    if d.canon != [live(u)]: bad['canonical is not the page itself'].append(f'{u} {d.canon}')
    for i in d.imgs:
        if 'alt' not in i: bad['image without alt'].append(f"{u} {i.get('src')}")
        if not (i.get('width') and i.get('height')): bad['image without width and height'].append(f"{u} {i.get('src')}")
    for x, n in collections.Counter(d.ids).items():
        if n > 1: bad['same id twice'].append(f'{u} #{x}')
    for x in d.ld:
        try: json.loads(''.join(x))
        except ValueError as e: bad['structured data does not parse'].append(f'{u} {e}')
    if len(d.words) < 200: bad['thin page (under 200 words)'].append(f'{len(d.words)} {u}')
    for k in ('og:title', 'og:description', 'og:image', 'og:url', 'viewport'):
        if not d.meta.get(k): bad['missing ' + k].append(u)
    if d.alt:
        own = d.alt.get(d.lang)
        if own != live(u): bad['language tag does not point to itself'].append(f'{u} {own}')
        if 'x-default' not in d.alt: bad['no x-default language'].append(u)
        for c, a in d.alt.items():
            o = pages.get(BASE + a[len(LIVE):])
            if not o: bad['language tag points to a page that is not there'].append(f'{u} {a}')
            elif live(u) not in o.alt.values(): bad['language tag is not returned'].append(f'{u} {a}')
for n, g in (('title', titles), ('description', descs), ('H1', h1s)):
    for k, v in g.items():
        if len(v) > 1: bad[f'same {n} on several pages'].append(f'{k}: {[x[len(BASE):] for x in v]}')
c, h, b = get(BASE + '/sitemap.xml'); locs = re.findall(r'<loc>([^<]+)', b.decode()); known = {live(u) for u in pages}
for l in locs:
    if l not in known: bad['in the sitemap but not found by following links'].append(l)
for u, d in pages.items():
    if live(u) not in locs and not u.endswith('/privacy') and 'noindex' not in d.meta.get('robots', ''): bad['not in the sitemap'].append(u)
for u in pages:
    if not inlinks[u] and u != BASE + '/': bad['no page links here'].append(u)
for u, (c, h, n) in seen.items():
    if 'image/' in h.get('Content-Type', '') and n > 200000: bad['image over 200 KB'].append(f'{n // 1024} KB {u}')
h = seen[BASE + '/'][1]
for k in ('X-Content-Type-Options', 'Referrer-Policy', 'X-Frame-Options', 'Content-Security-Policy', 'Strict-Transport-Security'):
    if not h.get(k): bad['security header missing'].append(k)
if get(BASE + '/no/such/page')[0] != 404: bad['a missing page should answer 404'].append('')
r = get(BASE + '/robots.txt')
if r[0] != 200 or b'Sitemap: ' + LIVE.encode() not in r[2]: bad['robots.txt does not name the sitemap'].append('')
print(len(pages), 'pages,', len(seen) - len(pages), 'files,', sum(len(d.links) for d in pages.values()), 'links,', len(locs), 'addresses in the sitemap,', len(outside), 'outside addresses')
for k, v in bad.items(): print(f'\n{k}: {len(v)}'); [print('  ', x) for x in v[:12]]
if not bad: print('Nothing wrong.')
if '--outside' in sys.argv: [print(n, u) for u, n in outside.most_common()]
