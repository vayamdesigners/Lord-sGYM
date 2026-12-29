"""Turns a finished English page into the same page in another language.

build.py writes each page in English first. For every language below, this file swaps each piece of
text for its translation from i18n/<code>.json and fixes the links, the search tags and the reading
direction. The JSON files are plain {"English text": "translation"}:

  <1>...</1>   marks a link or bold part inside a sentence. Keep the numbers, move them freely.
  |            separates the lines of a big heading.

Text with no translation stays in English, and build.py prints how many such pieces are left, so
changing an English sentence can never break a page: it only asks for a new translation."""
import html, json, os, re, urllib.parse as U
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
#        code   its own name   in English   direction
LANGS = [('en', 'English', 'English', 'ltr'), ('hi', 'हिन्दी', 'Hindi', 'ltr'), ('te', 'తెలుగు', 'Telugu', 'ltr'), ('ta', 'தமிழ்', 'Tamil', 'ltr'),
         ('ur', 'اردو', 'Urdu', 'rtl'), ('mr', 'मराठी', 'Marathi', 'ltr'), ('kn', 'ಕನ್ನಡ', 'Kannada', 'ltr')]
OTHERS = [l for l in LANGS if l[0] != 'en']
SITE = 'https://lordsgym.in/'

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path', 'circle', 'rect'}
INLINE = {'a', 'b', 'strong', 'em', 'i', 'span', 'small', 'br', 'bdi'}
SAME = {'WhatsApp', 'Instagram @lords_gym', "Lord's Gym"}   # names that are the same everywhere
ATTRS = ('alt', 'aria-label', 'placeholder', 'data-cap')
META = re.compile(r'<meta (?:name="description"|property="og:title"|property="og:description") ')


class Node:
    def __init__(s, tag, raw): s.tag, s.raw, s.kids, s.closed = tag, raw, [], False


class Tree(HTMLParser):
    def __init__(s, doc):
        super().__init__(convert_charrefs=False); s.root = Node(None, ''); s.at = [s.root]; s.feed(doc); s.close()
    def add(s, x): s.at[-1].kids.append(x)
    def handle_starttag(s, t, a):
        n = Node(t, s.get_starttag_text()); s.add(n)
        if t not in VOID and not n.raw.endswith('/>'): s.at.append(n)
    def handle_startendtag(s, t, a): s.add(Node(t, s.get_starttag_text()))
    def handle_endtag(s, t):
        if t in VOID: return
        assert s.at[-1].tag == t, f'badly nested <{t}> inside <{s.at[-1].tag}>'
        s.at.pop().closed = True
    def handle_data(s, d): s.add(d)
    def handle_entityref(s, d): s.add(f'&{d};')
    def handle_charref(s, d): s.add(f'&#{d};')
    def handle_decl(s, d): s.add(Node('!', f'<!{d}>'))
    def handle_comment(s, d): s.add(Node('!', f'<!--{d}-->'))


def out(n):
    if isinstance(n, str): return n
    return n.raw + ''.join(out(k) for k in n.kids) + (f'</{n.tag}>' if n.closed else '')

squash = lambda t: re.sub(r'\s+', ' ', html.unescape(t)).strip()
def plain(t): return squash(re.sub(r'</?\d+/?>', '', t).replace(' | ', ' '))
def has_text(n): return any(isinstance(k, str) and k.strip() for k in n.kids)
def inline_only(n): return all(isinstance(k, str) or (k.tag in INLINE and inline_only(k)) for k in n.kids)
def is_lines(n): return n.tag in ('h1', 'h2') and any(not isinstance(k, str) for k in n.kids) and all((isinstance(k, str) and not k.strip()) or (not isinstance(k, str) and k.tag == 'span') for k in n.kids)


class Page:
    """Walks one page. `tr` is called with every English piece and returns what to show instead."""
    def __init__(s, doc, tr): s.tr = tr; s.tree = Tree(doc).root; s.walk(s.tree)
    def html(s): return ''.join(out(k) for k in s.tree.kids)

    def walk(s, n):
        if n.tag in ('style', 'svg', '!') or 'translate="no"' in n.raw: return
        if n.tag == 'script':
            if 'ld+json' in n.raw: s.ldjson(n)
            return
        s.attrs(n)
        if is_lines(n):
            lines = [squash(''.join(out(c) for c in k.kids)) for k in n.kids if not isinstance(k, str)]
            t = s.tr(' | '.join(lines)); n.kids = [' '.join(f'<span>{html.escape(x.strip(), False)}</span>' for x in t.split('|'))]; return
        if has_text(n) and inline_only(n):
            slots = []; key = squash(s.key(n, slots)); t = s.tr(key)
            if t != key:
                t = s.fill(t, slots); n.kids = [f'<span>{t}</span>' if n.tag in ('h1', 'h2', 'h3') and re.search(r'class="[^"]*\bhead\b', n.raw) else t]   # css/lang.css sizes headings by their lines
            return
        for k in n.kids:
            if not isinstance(k, str): s.walk(k)

    def key(s, n, slots):
        o = ''
        for k in n.kids:
            if isinstance(k, str): o += k; continue
            slots.append(k); i = len(slots); s.attrs(k); o += f'<{i}/>' if not k.closed else f'<{i}>{s.key(k, slots)}</{i}>'
        return o

    def fill(s, t, slots):
        def tag(m):
            n = slots[int(m[2]) - 1]; return f'</{n.tag}>' if m[1] else n.raw
        return re.sub(r'<(/?)(\d+)/?>', tag, re.sub(r'&(?!\w+;|#\d+;)', '&amp;', re.sub(r'<(?!/?\d+/?>)', '&lt;', t)))

    def attrs(s, n):
        names = ('content',) if n.tag == 'meta' and META.match(n.raw) else ATTRS
        for a in names:
            m = re.search(rf'(\s{a}=")([^"]+)(")', n.raw)
            if m and re.search(r'[A-Za-z]{2}', m[2]): n.raw = n.raw[:m.start(2)] + html.escape(s.tr(squash(m[2])), True).replace('&#x27;', "'") + n.raw[m.end(2):]

    def ldjson(s, n):
        d = json.loads(n.kids[0])
        if d.get('@type') not in ('FAQPage', 'BreadcrumbList'): return
        def go(x):
            if isinstance(x, list): return [go(i) for i in x]
            if isinstance(x, dict): return {k: (s.tr(v, True) if k in ('name', 'text') and isinstance(v, str) else go(v)) for k, v in x.items()}
            return x
        n.kids = [json.dumps(go(d), ensure_ascii=False)]


def load(code):
    f = os.path.join(HERE, 'i18n', code + '.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}


def alternates(path):
    """The hreflang tags: they tell Google which page is the same page in another language."""
    return ''.join(f'<link rel="alternate" hreflang="{c}-IN" href="{SITE}{"" if c == "en" else c + "/"}{path}">' for c, *_ in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{path}">'


def localise(doc, name, code, pages, missing):
    d = load(code); flat = {plain(k): plain(v) for k, v in d.items()}; english, direction = next((l[2], l[3]) for l in LANGS if l[0] == code)
    def tr(t, flat_text=False):
        v = flat.get(squash(t)) if flat_text else d.get(t)
        if v is None and not flat_text: v = flat.get(plain(t)) if '<' not in t and '|' not in t else None
        if v is None and t in SAME: return t
        if v is None:
            if re.search(r'[A-Za-z]{2}', re.sub(r'</?\d+/?>', '', t)): missing.setdefault(t, name)
            return t
        return v
    o = Page(doc, tr).html()
    path = '' if name == 'index' else name
    o = o.replace('<html lang="en-IN"', f'<html lang="{code}-IN" dir="{direction}"', 1).replace('data-root=""', 'data-root="../"', 1).replace('content="en_IN"', f'content="{code}_IN"', 1)
    o = o.replace(f'rel="canonical" href="{SITE}{path}"', f'rel="canonical" href="{SITE}{code}/{path}"').replace(f'property="og:url" content="{SITE}{path}"', f'property="og:url" content="{SITE}{code}/{path}"')
    # the coach reads English, so WhatsApp messages stay in English and say which language to answer in
    o = re.sub(r'(https://wa\.me/\d+\?text=[^"]+)"', lambda m: m[1] + U.quote(f' (I prefer {english}.)') + '"', o)
    o = o.replace('<link rel="stylesheet" href="css/site.css">', '<link rel="stylesheet" href="css/site.css"><link rel="stylesheet" href="css/lang.css">', 1)
    codes = [l[0] for l in LANGS]
    def link(m):
        u = m[2]; f = re.split(r'[#?]', u)[0]
        if not f.endswith('.html') or f.split('/')[0] in codes: return m[1] + '../' + u + '"'
        return m[1] + u + '"' if f[:-5] in pages else m[1] + '../' + u + '" hreflang="en-IN" data-en'   # data-en: this page is in English
    o = re.sub(r'(\b(?:href|src)=")(?!https?:|tel:|#|mailto:|data:)([^"]+)"', link, o)
    if direction == 'rtl': o = re.sub(r'(>[^<]*)', lambda m: re.sub(r'(?<!\d)(\d{5} \d{5})(?!\d)', '\u2066\\1\u2069', m[1]), o)
    return o


def strings(doc):
    """Every English piece on a page, in reading order."""
    seen = []
    def tr(t, flat_text=False):
        if not flat_text and t not in seen and re.search(r'[A-Za-z]{2}', re.sub(r'</?\d+/?>', '', t)): seen.append(t)
        return t
    Page(doc, tr); return seen
