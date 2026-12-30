"""Writes every page of the website into site/, plus sitemap.xml and _redirects.

    python tools/pages/build.py

Page text and the shared header and footer live in this file. Knowledge Hub
articles are in articles.py, service pages in services.py. Edit here, not in
site/*.html: the next run overwrites those. Needs Python 3.9 or newer, nothing else."""
import html, urllib.parse as U, json, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from articles import A, BY, GROUPS, LABEL
from services import V as SV, AREA
from tips import tips, TIPS
import faq as FAQ
import i18n
import intro as INTRO
import base64, hashlib
OUT = os.path.join(HERE, '..', '..', 'site', '')
CUR = ' aria-current="page"'
# Pages link straight to their public addresses (/visit, not /visit.html), so no click and no crawler goes through a redirect.
# For a plain web host that cannot do that, or for reading the files without a server:  python tools/pages/build.py --html
HTML = '--html' in sys.argv
def addresses(t):
    if HTML: return re.sub('<html ', '<html data-html ', t, count=1)
    def link(m):
        folder, name = m[2], m[3]
        return m[1] + (folder + name if name != 'index' else folder or './') + m[4]
    return re.sub(r'(\bhref=")(?!https?:|tel:|#|mailto:|data:)(/?(?:[^"#?/]+/)*)([\w-]+)\.html(["#?])', link, t)
def save(name, text):
    if name.endswith('.html'): text = addresses(text)
    os.makedirs(os.path.dirname(OUT + name), exist_ok=True)
    with open(OUT + name, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
def wa(t): return 'https://wa.me/916305814045?text=' + U.quote(t)
MAP = 'https://www.google.com/maps/search/?api=1&amp;query=LORDS+GYM+Alkapuri+Nagole+Hyderabad'
HELLO = "Hello Lord's Gym, "
TAG = "One life. Live fit."           # the slogan: header, home headline, footer
USP = "Nagole's Transformation Centre"  # used for promotion
UPDATED = '2026-12-30'  # shown to Google as the last change; set it when the text changes
#         id          name        its colour  file
PAGES = [('wellness', 'Wellness', 'neon', 'wellness'), ('lifestyle', 'Lifestyle', 'mist', 'lifestyle'), ('training', 'Training', 'coal', 'training'), ('plan', 'The plan', 'gold', 'plan'), ('learn', 'Learn', 'black', 'knowledge-hub'), ('results', 'Results', 'ivory', 'results'), ('visit', 'Visit', 'cobalt', 'visit')]
# Every page stays inside one family of colours, and the header and footer are the same ink on all of them. The families are in css/site.css.
#               opening   reading   'read next'
FAMILY = dict(ice=('neon', 'ice', 'ice-2'), sand=('gold', 'sand', 'sand-2'), mist=('mist', 'mist-2', 'mist-3'), ivory=('ivory-3', 'ivory', 'ivory-2'))
SVN = {v['slug']: v for v in SV}
SHORT = {'personal-training': 'Personal training', 'gym-membership': 'Gym membership', 'weight-management': 'Weight management', 'strength-training': 'Strength and muscle', 'nutrition-coaching': 'Nutrition guidance', 'womens-health': "Women's fitness", 'beginner-fitness': 'Beginners', 'programmes': 'Transformation programmes'}
URLS, DOCS = [], {}
GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 0c2.6 2.4 3.9 5.4 3.9 9s-1.3 6.6-3.9 9c-2.6-2.4-3.9-5.4-3.9-9s1.3-6.6 3.9-9ZM3.6 9h16.8M3.6 15h16.8" fill="none" stroke="currentColor" stroke-width="1.9"/></svg>'
def plain(x): return html.unescape(re.sub('<[^>]+>', '', x))
def ld(o): return '\n<script type="application/ld+json">' + json.dumps(dict({'@context': 'https://schema.org'}, **o), ensure_ascii=False) + '</script>'
def faq_ld(qs): return ld({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in qs]})
def crumbs(*c): return ld({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': 'https://lordsgym.in/' + u} for i, (n, u) in enumerate(c)]})
LD = json.dumps({"@context": "https://schema.org", "@type": "ExerciseGym", "@id": "https://lordsgym.in/#gym", "name": "Lord's Gym", "url": "https://lordsgym.in/", "hasMap": html.unescape(MAP), "logo": "https://lordsgym.in/img/logo.png", "image": "https://lordsgym.in/img/og.jpg", "slogan": "One Life. Live Fit!", "alternateName": ["LORD'S GYM Nagole", "Lords Gym Nagole", USP],
  "telephone": "+91-6305814045", "address": {"@type": "PostalAddress", "streetAddress": "3rd Floor, Above Silver Plate Multi Cuisine Restaurant, Opposite Nakshatra Hospitals, Road No. 1, Sai Nagar, Alkapuri, Nagole, LB Nagar", "addressLocality": "Hyderabad", "addressRegion": "Telangana", "postalCode": "500068", "addressCountry": "IN"},
  "areaServed": ["Nagole", "Alkapuri", "Sai Nagar", "LB Nagar", "Mansoorabad", "Rocktown Colony", "Kothapet", "Hyderabad"],
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "opens": "06:30", "closes": "11:30"}, {"@type": "OpeningHoursSpecification", "opens": "16:30", "closes": "22:00"}],
  "founder": {"@type": "Person", "name": "M. Vamshi Krishna", "jobTitle": "Certified Personal Trainer, Diploma in Dietetics"}, "sameAs": ["https://www.instagram.com/lords_gym/"]}, ensure_ascii=False)
def page(name, title, desc, body, robots='index, follow, max-image-preview:large', ld_=False, pid=None, extra=''):
    nested = '/' in name; path = '' if name == 'index' else name; pid = pid or next((i for i, _, _, f in PAGES if f == name), name)
    if robots.startswith('index'): URLS.append(path)
    items = ''.join(f'<li><a href="{f}.html"{CUR if i == pid else ""}>{t}</a></li>' for i, t, _, f in PAGES)
    menu = ''.join(f'<a href="{u}.html"{CUR if i == pid else ""}>{t}</a>' for i, t, _, u in PAGES)
    gym = '\n<script type="application/ld+json">' + LD + '</script>' if ld_ else ''
    doc = f'''<!DOCTYPE html>
<html lang="en-IN" data-root=""%%NAME%%>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="https://lordsgym.in/{path}">%%ALT%%
<meta name="theme-color" content="#070b20">
<meta property="og:type" content="website"><meta property="og:site_name" content="Lord's Gym"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://lordsgym.in/{path}"><meta property="og:image" content="https://lordsgym.in/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/favicon.png" type="image/png">
<link rel="preload" href="fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/cursors.css"><link rel="stylesheet" href="css/site.css">
<script>{INTRO.SCRIPT}</script>{gym}{extra}
</head>
<body data-page="{pid}" data-cursor="dumbbell">
<a class="skip" href="#main">Skip to content</a>{INTRO.HTML if name == 'index' else ''}
<header class="nav">
  <a class="brand" href="index.html" translate="no"><i class="mk"></i><span>Lord's Gym<small>{TAG}</small></span></a>
  <nav aria-label="Pages"><ul>{items}</ul></nav>
  <a class="btn nav-wa" href="{wa("Hello Lord's Gym, I have a question about joining.")}" target="_blank" rel="noopener">WhatsApp</a>
  <button class="lang-btn" type="button" data-lang-open aria-haspopup="dialog" aria-label="Change language">{GLOBE}<span translate="no" data-lang-now>English</span></button>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span>Menu</span></button>
</header>
<div id="menu" hidden><span></span>{menu}<p class="menu-more"><a href="why-lords-gym.html">Why us</a><a href="faq.html">FAQ</a><a href="tel:+916305814045">Call</a></p></div>
<main id="main">
{body.strip()}
</main>
{tips(name)}<footer class="foot" data-field="frame" data-cursor="plate">
  <div class="foot-brand"><img src="img/disc-hub.webp" alt="Lord's Gym logo: a fist lifting a dumbbell" width="618" height="618" loading="lazy"><p class="foot-say">{L("One life.", "Live fit.")}</p>
    <div class="foot-about"><h2>About</h2><h3>Strong body. Strong mind. Strong life.</h3><p class="soft">Lord's Gym is a fitness and nutrition coaching centre, not a medical clinic. We do not diagnose, treat or cure any condition. If you have one, check with your doctor before you start or change an exercise routine.</p></div></div>
  <div class="foot-links">
    <div><h2>Train</h2><ul>{''.join(f'<li><a href="{k}.html">{SHORT[k]}</a></li>' for k in ('personal-training', 'weight-management', 'strength-training', 'womens-health'))}</ul></div>
    <div><h2>Read</h2><ul>{''.join(f'<li><a href="learn/{k}.html">{t}</a></li>' for k, t in (('can-you-eat-rice-during-weight-loss', 'Rice and weight loss'), ('reduce-belly-fat-naturally', 'Belly fat'), ('exercise-for-type-2-diabetes', 'Type 2 diabetes')))}<li><a href="knowledge-hub.html">All {len(A)} articles</a></li></ul></div>
    <div><h2>FAQ</h2><ul><li><a href="faq.html">Questions and answers</a></li><li><a href="why-lords-gym.html">Why Lord's Gym</a></li></ul></div>
  </div>
  <div class="foot-at"><h2>Lord's Gym, Nagole</h2><p>3rd Floor, above Silver Plate Multi Cuisine Restaurant, opposite Nakshatra Hospitals, Road No. 1, Sai Nagar, Alkapuri, Nagole, LB Nagar, Hyderabad 500068</p><ul><li><a href="tel:+916305814045">63058 14045</a></li><li><a href="tel:+916301204045">63012 04045</a></li><li><a href="{MAP}" target="_blank" rel="noopener">Directions</a></li><li><a href="https://www.instagram.com/lords_gym/" target="_blank" rel="noopener">Instagram @lords_gym</a></li></ul></div>
  <nav class="foot-langs" aria-label="Languages">{''.join(f'<a href="{c + "/" if c != "en" else ""}%%FILE%%" hreflang="{c}-IN" lang="{c}" data-lang="{c}" translate="no">{n}</a>' for c, n, *_ in i18n.LANGS)}</nav>
  <div class="foot-end small soft"><p>© Lord's Gym, Nagole's Transformation Centre</p><p><a href="privacy.html">Privacy and credits</a></p></div>
</footer>
%%WORDS%%<script src="js/site.js" defer></script>{'<script src="js/intro.js" defer></script>' if name == 'index' else ''}<script src="js/lang.js" defer></script><script src="js/chat.js" defer></script>
</body>
</html>
'''
    DOCS[name] = doc
ARROW = '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M6 20h26M22 9l11 11-11 11" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PEEK = dict(wellness='body-door', lifestyle='day-ring', training='stage-statue', plan='plate', learn='disc-lunch', results='plate', visit='disc-both')
FILE = {i: f for i, _, _, f in PAGES}; COLOUR = {i: c for i, _, c, _ in PAGES}
def nxt(pid, field, title, line):
    return f'''
<section class="next" data-field="{field}" data-cursor="plate" aria-label="Next page">
  <a class="next-link" href="{FILE[pid]}.html">
    <div class="next-top"><h2 class="head">{title}</h2><p class="lead">{line}</p><span class="go">{ARROW}</span></div>
    <img class="peek peek-{pid}" src="img/{PEEK[pid]}.webp" alt="" width="900" height="900" loading="lazy">
    <div class="bar" data-bar="{pid}" aria-hidden="true"><div class="bar-plates"></div></div>
  </a>
</section>'''
def wa_btn(t, label, cls='btn'): return f'<a class="{cls}" href="{wa(t)}" target="_blank" rel="noopener">{label}</a>'
def faqs(qs, first=True): return ''.join(f'<details{" open" if k == 0 and first else ""}><summary>{q}</summary><p>{a}</p></details>' for k, (q, a) in enumerate(qs))
def L(*lines): return ''.join(f'<span>{x}</span> ' for x in lines).strip()

# ------------------------------------------------------------------ home
WHY = [('Training', 'A coach fixes your form before he adds weight. Train on your own, every other day with him, or one-to-one.'),
 ('Nutrition', 'The same coach holds a diploma in dietetics. He starts from your own kitchen: rice, dal, eggs, curd.'),
 ('Health', 'Diabetes, thyroid, blood pressure, PCOS, fatty liver, menopause. We train you inside the limits your doctor sets, and never touch your medicines.'),
 ('Wellbeing', 'Sleep, stress and energy are part of every review. A good month is not only a heavier bar.'),
 ('Company', 'Skip a video and nobody knows. Skip a week here and you get a message.'),
 ('Honesty', 'No kilos by a date, no miracle powder, no fee you hear about later. We tell you what we cannot promise before you pay.')]
tabs = [('wellness', 'Wellness', 'Diabetes, thyroid, weight, BP'), ('lifestyle', 'Lifestyle', 'Sleep, food, stress, habits'), ('training', 'Training', 'Fat loss, muscle, first steps'), ('plan', 'The plan', 'Five steps, on repeat'), ('learn', 'Learn', f'{len(A)} straight answers'), ('results', 'Results', 'Members, before and after'), ('visit', 'Visit', 'Timings and directions')]
ASK = ['can-you-eat-rice-during-weight-loss', 'weight-loss-not-happening', 'exercise-for-type-2-diabetes', 'how-to-start-going-to-the-gym', 'why-muscle-mass-matters-with-age']
page('index', "Gym in Nagole, Hyderabad | LORD'S GYM, One Life. Live Fit.", "Looking for a gym in Nagole? Strength training, personal coaching, weight management and practical nutrition guidance at LORD'S GYM, Sai Nagar, Alkapuri.", f"""
<section class="home chapter" data-field="navy" data-cursor="dumbbell">
  <div class="home-copy">
    <h1 class="hero-h">{L("One life.", "Live fit.")}</h1>
    <p class="lead">Lord's Gym is Nagole's Transformation Centre. It takes two plates, the one you lift and the one you eat from, and one coach plans both.</p>
    <div class="actions"><a class="btn btn-gold" href="{wa("Hello Lord's Gym, I would like to know more about joining.")}" target="_blank" rel="noopener">Ask on WhatsApp</a><a class="link" href="#start">Find your starting point</a></div>
  </div>
  <div class="disc" data-disc data-cursor="plate"><div class="disc-in">
    <img class="iron" src="img/disc-iron.webp" alt="A gold and black weight plate engraved Nagole's Transformation Centre. Half of it is replaced by a brass thali of paneer, salad, boiled eggs and curd, with the Lord's Gym logo as the hub" width="1160" height="1160" fetchpriority="high">
    <div class="half"><img src="img/disc-lunch.webp" alt="" width="1299" height="1299" fetchpriority="high"></div>
    <img class="rod" src="img/disc-bar.webp" alt="" width="128" height="1493">
    <img class="hub" src="img/disc-hub.webp" alt="" width="618" height="618">
  </div></div>
  <nav class="tabs" aria-label="Start here">{''.join(f'<a href="{FILE[i]}.html" data-field="{COLOUR[i]}"><b>{t}</b><span>{s}</span></a>' for i, t, s in tabs)}</nav>
</section>
<section id="start" data-field="navy-2" data-cursor="heart">
  <div class="doors-head"><h2 class="head" data-in>What brings you here?</h2><p class="lead soft" data-in>Lord's Gym is a gym and a wellness centre in Nagole, Hyderabad. Two kinds of people climb our stairs. Both get the same coach.</p></div>
  <div class="doors">
    <a class="door" href="training.html" data-field="black" data-cursor="kettlebell"><img class="door-photo" src="img/gym-turf.webp" alt="The floor at Lord's Gym: wooden boards, a turf lane, machines and treadmills" width="1060" height="596" loading="lazy"><i class="shade"></i><h3 class="sub">I want to get stronger</h3><p>Fat loss, muscle, or your first day in any gym.</p><span class="link">Go to training</span></a>
    <a class="door" href="wellness.html" data-field="navy-3" data-cursor="heart"><img class="door-body" src="img/body-door.webp" alt="" width="800" height="1200" loading="lazy"><h3 class="sub">My report worried me</h3><p>Diabetes, thyroid, blood pressure, PCOS, weight.</p><span class="link">Go to wellness</span></a>
  </div>
</section>
<section class="coach" id="coach" data-field="navy" data-cursor="plate">
  <div class="coach-plate l"><img src="img/plate.webp" data-roll="1" alt="" width="1160" height="1160" loading="lazy"></div>
  <div class="coach-plate r"><img src="img/disc-lunch.webp" data-roll="-1" alt="" width="1299" height="1299" loading="lazy"></div>
  <div class="coach-copy">
    <h2 class="head" data-in>{L("One coach,", "both plates")}</h2>
    <p class="lead" data-in>M. Vamshi Krishna plans your workout and talks through your meals, so the two never pull in different directions. Members call him Coach Krishna.</p>
    <dl class="two" data-in><div><dt>Certified personal trainer</dt><dd>The plate you lift</dd></div><div><dt>Diploma in dietetics</dt><dd>The plate you eat from</dd></div></dl>
    <p class="soft" style="margin-top:28px" data-in>Before Lord's, he was a fitness consultant with HealthifyMe.</p>
  </div>
</section>
<section class="why pad" data-field="navy-3" data-cursor="dumbbell">
  <div class="why-top"><h2 class="head" data-in>{L("Why a gym?", "Why this one?")}</h2><p class="lead" data-in>Muscle fades when you don't use it, and the bottle of water at home never gets heavier. A gym fixes that part. Here is what this one adds.</p></div>
  <dl class="why-list">{''.join(f'<div data-in><dt>{a}</dt><dd>{b}</dd></div>' for a, b in WHY[:4])}</dl>
  <p data-in><a class="btn" href="why-lords-gym.html">See all the reasons</a></p>
</section>
<section class="motto pad" data-field="navy-2" data-cursor="arm">
  <div><h2 class="head" data-in>{L("From destruction", "to direction")}</h2><p class="lead" data-in>That is what we mean by Nagole's Transformation Centre. No crash diets, no punishment workouts. A direction, and a coach who checks that you are still on it.</p><p data-in><a class="link" href="results.html">Meet the members</a></p></div>
  <figure data-in><div class="compare"><img class="c-before" src="img/t3-before.jpg" alt="A Lord's Gym member before coaching" width="480" height="1159" loading="lazy"><img class="c-after" src="img/t3-after.jpg" alt="The same member after coaching" width="480" height="1159" loading="lazy"><b>Before</b><b>After</b><i class="grip"></i><input type="range" min="4" max="96" value="50" aria-label="Slide between before and after"></div><figcaption class="small soft" style="margin-top:12px">A Lord's member. Results differ from person to person.</figcaption></figure>
</section>
<section class="also pad" data-field="navy" data-cursor="apple">
  <div><h2 class="head" data-in>{L("Asked on", "the stairs")}</h2><p class="lead" style="margin-top:26px" data-in>The questions people bring up between the second floor and the third. We wrote the answers down.</p><p style="margin-top:30px" data-in><a class="link" href="knowledge-hub.html">All {len(A)} answers</a></p></div>
  <ul>{''.join(f'<li data-in><a href="learn/{k}.html">{BY[k]["t"]}</a></li>' for k in ASK)}</ul>
</section>
<section class="faq pad" id="faq" data-field="navy-2" data-cursor="stopwatch">
  <div><h2 class="head" data-in>{L("Quick", "answers")}</h2><p class="lead" style="margin-top:26px" data-in>Tap a question. If yours isn't here, ask the assistant in the corner, or call us.</p><p style="margin-top:30px" data-in><a class="link" href="faq.html">All {len(FAQ.ALL)} questions</a></p></div>
  <div data-in>{faqs(FAQ.pick(*FAQ.HOME))}</div>
</section>""" + nxt('wellness', 'navy-3', 'First plate: wellness', 'Your doctor gave you a report. Here is what we would do with it.'), ld_=True)

# -------------------------------------------------------------- wellness
# Kept short on purpose: what it is and why training matters here, then what can only be worked out in person.
# How much, how often and which exercises stay with the coach; the general reading is in the Knowledge Hub.
C = [
 ('sugar', 'Diabetes', 'Diabetes and prediabetes', 'quads glutes hams lats', 'Working muscle takes sugar out of the blood, so the biggest muscles come first.', 'How hard, how often, and how to time it around your tablets and meals.', 'When do you take your tablets or insulin?'),
 ('thyroid', 'Thyroid', 'Hypothyroidism', 'shoulders hips glutes quads', 'An underactive thyroid weakens the muscles for stairs, chairs and high shelves first.', 'Where to start so it does not exhaust you, and when to add weight.', 'When was your last thyroid test?'),
 ('weight', 'Weight', 'Overweight and obesity', 'quads glutes chest shoulders abs lats', 'Strength work helps you keep your muscle while the weight comes down.', 'Which lifts suit your knees and back, and what to change on your plate first.', 'What happened the last time you lost weight?'),
 ('bp', 'Blood pressure', 'Hypertension', 'quads forearms calves', 'Exercise can help bring resting pressure down. Holding your breath under a weight pushes it up.', 'Which lifts are safe at your reading, and how to breathe through them.', 'What was your last reading, and when?'),
 ('pcos', 'PCOS', 'PCOS and PCOD', 'glutes hams quads abs sides', 'Strength work and regular movement help, even before the scale changes.', 'Which days, which lifts, and a way of eating you can keep up.', 'What have you already tried, and what made you stop?'),
 ('liver', 'Fatty liver', 'Fatty liver', 'calves hams glutes', 'Regular brisk movement can bring liver fat down, even when the scale hardly moves.', 'How much, how fast, and what to swap on your plate.', 'Do you have your latest scan or liver test?'),
 ('menopause', 'Menopause', 'Menopause and midlife', 'hips glutes lowerback upperback', 'Bone gets stronger where it is loaded, so the hips and back matter most now.', 'How much load is right for your bones, and how slowly to build it.', 'Have you ever broken a bone?'),
 ('muscle', 'Weak muscles', 'Low muscle mass', 'quads glutes forearms', 'How fast you rise from a chair says a lot about your strength. We train exactly that.', 'Your starting strength, and the steps up from there.', 'Can you stand up from a chair without using your hands?')]
tabsw = ''.join(f'<button class="chip" type="button" role="tab" id="tab-{i}" data-id="{i}" aria-controls="p-{i}" aria-selected="{"true" if k == 0 else "false"}">{b}</button>' for k, (i, b, *_ ) in enumerate(C))
panels = ''.join(f'''<div class="cond" role="tabpanel" id="p-{i}" aria-labelledby="tab-{i}" data-muscles="{m}"{"" if k == 0 else " hidden"}><h2 class="sub">{t}</h2><p class="why">{why}</p><dl><div><dt>What we work out with you in person</dt><dd>{plan}</dd></div><div><dt>Coach Krishna will ask</dt><dd>“{q}”</dd></div></dl><a class="btn" href="{wa(f"Hello Coach Krishna, I would like to talk about training with {t.lower() if t not in ('PCOS and PCOD',) else t}.")}" target="_blank" rel="noopener">Give him your answer</a></div>''' for k, (i, b, t, m, why, plan, q) in enumerate(C))
also = [('Cholesterol', 'high cholesterol'), ('Insulin resistance', 'insulin resistance'), ('PMS', 'PMS'), ('Sleep and stress', 'sleep and stress'), ('Ten hours at a desk', 'sitting at a desk all day'), ('A long break from exercise', 'starting again after a long break')]
page('wellness', "Diabetes, Thyroid, PCOS, BP Fitness in Nagole | LORD'S GYM", "Fitness and lifestyle support in Nagole, Hyderabad for diabetes, thyroid, PCOS, hypertension, obesity and fatty liver, alongside your doctor's care.", f'''
<section class="well picker chapter" data-field="neon" data-cursor="heart">
  <div class="well-copy"><h1 class="hero-h">{L("Your report", "has a workout")}</h1><p class="lead">Pick what your doctor wrote down and see the muscles we would start with. The plan itself we make with you, in person.</p><div class="chips" role="tablist" aria-label="Health concerns">{tabsw}</div></div>
  <div class="stage" data-stage="figure"><img src="img/body-sugar.webp" alt="An anatomical figure in dark metal with the thighs, glutes and back muscles shown in red" width="640" height="980" fetchpriority="high"></div>
  <div class="well-panel">{panels}</div>
  <p class="well-note small">Training supports your doctor's treatment. It does not replace it, and what suits you depends on your own health.</p>
</section>
<section class="careful pad" data-field="ice" data-cursor="heart">
  <h2 class="head" data-in>{L("Your doctor", "stays in charge")}</h2>
  <div data-in><h3 class="sub">What we do</h3><ul class="ticks"><li>Plan exercise inside the limits your doctor sets</li><li>Teach you what your own kitchen can do</li><li>Track strength, stamina and attendance, not only weight</li></ul></div>
  <div data-in><h3 class="sub">What we never do</h3><ul class="ticks nots"><li>Tell you to stop or change a medicine</li><li>Diagnose you, or read your reports for you</li><li>Promise a cure, or a number by a date</li></ul></div>
  <p class="soft wide" data-in>Tell your doctor you are planning to start, and tell us what they say. If you feel chest pain, dizziness or unusual breathlessness while training, stop and get medical help.</p>
</section>
<section class="also pad" id="also" data-field="ice-2" data-cursor="apple">
  <div><h2 class="head" data-in>{L("Not on", "the list?")}</h2><p class="lead" style="margin-top:26px" data-in>We coach for these too. Tap one to ask about it.</p><p class="soft" style="margin-top:22px;max-width:46ch" data-in>For obesity management, metabolic health, healthy ageing or a sedentary lifestyle, physical activity helps at any age. What works is a fitness programme you can repeat, and that is the part we build with you.</p></div>
  <ul>{''.join(f'<li data-in><a href="{wa(HELLO + "I would like to ask about coaching for " + q + ".")}" target="_blank" rel="noopener">{t}</a></li>' for t, q in also)}</ul>
</section>''' + nxt('lifestyle', 'neon', 'Second plate: lifestyle', 'You train for one hour. The other 23 decide what it does.'))

# ------------------------------------------------------------- lifestyle
# The idea: you train for one hour, and the other 23 decide what it does. Topics come from the old site's lifestyle page.
#      hour  shown    title            one line                                                                        picture
DAY = [(7, '7 am', 'Breakfast', 'Put protein on the plate first: eggs, curd, sprouts or a pesarattu.', 'eggs'),
 (11, '11 am', 'At the desk', 'Stand up once an hour. The walk to the water filter counts.', 'desk'),
 (13, '1 pm', 'Lunch', 'Keep the rice. Give half the plate to vegetables.', 'lunch'),
 (16, '4 pm', 'Tea time', 'The tea is fine. It is the plate beside it that adds up.', 'snack'),
 (18, '6 pm', 'Your hour with us', 'Strength, cardio and mobility, built up a little at a time.', 'floor'),
 (21, '9 pm', 'Dinner', 'Eat a little earlier and a little lighter. You will sleep better on it.', 'dinner'),
 (23, '11 pm', 'Sleep', 'Seven hours or more. Rest is part of the programme.', 'bed')]
def ring():
    import math
    pt = lambda r, a: f'{500 + r * math.sin(math.radians(a)):.1f} {500 - r * math.cos(math.radians(a)):.1f}'   # noon at the top, midnight at the bottom
    def seg(h):
        a, b = (h - 12) * 15 - 6.6, (h - 12) * 15 + 6.6; kind = 'gym' if h == 18 else 'night' if h >= 23 or h < 6 else 'day'
        return f'<path class="{kind}" style="--k:{(h - 6) % 24}" d="M{pt(496, a)}A496 496 0 0 1 {pt(496, b)}L{pt(404, b)}A404 404 0 0 0 {pt(404, a)}Z"/>'
    return '<svg viewBox="0 0 1000 1000" aria-hidden="true">' + ''.join(seg(h) for h in range(24)) + '</svg>'
PILLARS = [('Movement', 'Strength, cardio, mobility, and fewer hours sitting. You start at your level and build up slowly.'), ('Food', 'Portions, protein and the Indian meals you already cook. No extreme diets.'), ('Recovery', 'Sleep, rest days, and a training load your body can take. Rest is part of the plan, not a break from it.'), ('Consistency', 'An ordinary week, repeated, beats one heroic month and a long gap.')]
SMALL = [('We look at your real week', 'Work hours, family, sleep, and what gets cooked at home. The routine has to fit those, not the other way round.'), ('We pick one or two changes', 'Small enough to do on a bad day. Which ones, and in what order, is what we work out with you in person.'), ('We review and adjust', 'Attendance, energy, strength, how your clothes fit. What works stays. What does not work goes.')]
WHO = [('beginner-fitness', 'New to exercise'), ('learn/stay-consistent-with-exercise', 'Back after a long break'), ('learn/fitness-routine-for-busy-professionals', 'At a desk all day'), ('weight-management', 'Managing my weight'), ('wellness', 'Living with a health condition'), ('learn/sleep-and-weight-management', 'Sleeping badly'), ('learn/stress-eating-and-weight-gain', 'Eating when stressed'), ('learn/why-muscle-mass-matters-with-age', 'Getting older, staying strong')]
LQ = [('What is lifestyle management at Lord\'s Gym?', 'It means looking past the workout. One coach plans your exercise, everyday food, daily movement, sleep and consistency together, so they stop working against each other.'),
 ('Do I need to follow a strict diet?', 'Usually not. We start with portions and protein in the food you already eat. If you need a medical diet, that has to come from your doctor or a clinical dietitian.'),
 ('Can I do this with diabetes, thyroid or PCOS?', 'Many people can, inside the limits their doctor sets. Ask your doctor first and bring us what they say. This supports your treatment and does not replace it.'),
 ('I work night shifts. Will this still work?', 'Yes. The clock moves, the order stays: sleep, protein, movement, training. We plan around your roster.'),
 ('How do I start?', 'Call or message us before you join. We will talk about your goals, your week, and what stopped you last time.')]
page('lifestyle', "Lifestyle Management & Fitness Support in Nagole | LORD'S GYM", "Healthy lifestyle coaching in Nagole, Hyderabad: movement, everyday Indian food, sleep, stress and consistency, planned around your real week.", f"""
<section class="day chapter" data-field="mist" data-cursor="stopwatch">
  <div class="day-copy"><h1 class="hero-h">{L("The other", "23 hours")}</h1><p class="lead">You train for one hour. Sleep, food, work and stress decide what the rest of the day does with it. We coach that part too.</p><p class="day-hint">Tap an hour. The gold one is ours.</p><div class="actions"><a class="btn" href="{wa(HELLO + "I would like to talk about my daily routine and lifestyle.")}" target="_blank" rel="noopener">Talk about your routine</a></div></div>
  <div class="clock">{ring()}
    {''.join(f'<button type="button" class="hour{" gym" if h == 18 else ""}" aria-pressed="{"true" if h == 18 else "false"}" aria-label="{t}: {n}" style="--h:{(h - 12) * 15}deg">{t}</button>' for h, t, n, _, _ in DAY)}
    <div class="face" aria-live="polite">{''.join(f'<div class="moment{" on" if h == 18 else ""}"><img src="img/day-{im}.webp" alt="" width="720" height="720"{" fetchpriority=" + chr(34) + "high" + chr(34) if h == 18 else " loading=" + chr(34) + "lazy" + chr(34)}><i class="shade"></i><div><b>{t}</b><h2>{n}</h2><p>{x}</p></div></div>' for h, t, n, x, im in DAY)}</div>
  </div>
</section>
<section class="why pad" data-field="mist-2" data-cursor="heart">
  <div class="why-top"><h2 class="head" data-in>{L("Fitness should", "fit real life")}</h2><p class="lead" data-in>You have a job, a family and a favourite biryani place. A routine that ignores them lasts two weeks.</p></div>
  <dl class="why-list">{''.join(f'<div data-in><dt>{a}</dt><dd>{b}</dd></div>' for a, b in PILLARS)}</dl>
</section>
<section class="ledger pad" data-field="mist-3" data-cursor="stopwatch">
  <h2 class="head" data-in>{L("Small habits,", "real change")}</h2>
  <div class="ledger-rows">{''.join(f'<div data-in><h3>{a}</h3><p>{b}</p></div>' for a, b in SMALL)}</div>
</section>
<section class="also pad" data-field="mist" data-cursor="apple">
  <div><h2 class="head" data-in>{L("Which one", "is you?")}</h2><p class="lead" style="margin-top:26px" data-in>Tap yours. Each one opens the page we would send you first.</p><p class="soft" style="margin-top:22px;max-width:46ch" data-in>Healthy lifestyle coaching for people in Nagole, Alkapuri, Sai Nagar and LB Nagar. It is general fitness education, not medical care.</p></div>
  <ul>{''.join(f'<li data-in><a href="{u}.html">{t}</a></li>' for u, t in WHO)}</ul>
</section>
<section class="faq pad" id="faq" data-field="mist-2" data-cursor="heart">
  <h2 class="head" data-in>{L("Good", "to know")}</h2><div data-in>{faqs(LQ)}</div>
</section>""" + nxt('training', 'mist-3', 'Third plate: training', 'What the third floor looks like, and what you would do there.'), extra=faq_ld(LQ) + crumbs(('Home', ''), ('Lifestyle', 'lifestyle')))

# -------------------------------------------------------------- training
GZ = [('coal-2', 'Scroll after, not before', 'In one small trial, half an hour of social media before squats left people lifting less. Save it for the ride home.'),
 ('gold', 'Rest on a timer', 'About 90 seconds between sets is plenty for muscle. Two reels is five minutes.'),
 ('coal-2', 'One plan, eight weeks', 'Fifty saved workouts is not a programme. Repeat five lifts and write down the numbers.'),
 ('gold', 'Film your form', 'Not your abs. One set from the side, again next month. That is the clip worth keeping.'),
 ('coal-2', 'All-nighters cost muscle', 'One night without sleep cut muscle building by about 18 percent in a small study of young adults.'),
 ('gold', 'Exam week? Go once', 'One hard session a week can hold your strength for months. Shrink the week, do not cancel it.'),
 ('coal-2', 'Eggs before powder', 'Two eggs, dal, curd and a handful of roasted chana. Cheaper than the tub, and it is dinner.'),
 ('gold', 'Skip the shortcuts', 'Steroids, SARMs and dry-scooping are not hacks. They can hurt your heart, liver and hormones.')]
G = [('Start from zero', 'Never touched a barbell? Good. No bad habits to undo. You begin with the movements, not the weights.', 'start as a beginner'), ('Lose fat', 'Strength work for the big muscles, cardio you can keep up, and food you will not quit by Friday.', 'lose fat'), ('Build muscle', 'One more rep or a little more weight than last time, written down. Then dinner. Then sleep.', 'build muscle')]
page('training', "Gym, Fitness & Personal Training in Nagole | LORD'S GYM", "Gym membership, personal training, weight management, strength and cardio training, and nutrition guidance at LORD'S GYM, Sai Nagar, Alkapuri, Nagole.", f'''
<section class="climb chapter" data-field="coal" data-cursor="kettlebell">
  <div class="climb-copy"><h1 class="hero-h">{L("Take the stairs.", "Then lift.")}</h1><p class="lead">We're on the third floor in Sai Nagar, Alkapuri: wooden boards, a turf lane, free weights, machines, and a coach who fixes your form before he adds weight.</p><div class="actions"><a class="btn btn-gold" href="{wa("Hello Lord's Gym, I would like to come and see the gym.")}" target="_blank" rel="noopener">Ask to see the floor</a></div></div>
  <div class="climb-photo"><img src="img/gym-turf.webp" alt="Inside Lord's Gym: a long wooden floor, green turf along the side, treadmills by the window and navy walls" width="1060" height="596" fetchpriority="high"></div>
</section>
<section class="goals" data-field="coal-2" data-cursor="arm">
  <div class="goals-hold">
    <div class="goal-list"><h2 class="q">What are you training for?</h2>{''.join(f'<article class="goal{" on" if k == 0 else ""}"><h3 class="head">{t}</h3><p class="lead">{p}</p><a class="link" href="{wa(HELLO + "I want to " + q + ". How do I start?")}" target="_blank" rel="noopener">Ask how to start</a></article>' for k, (t, p, q) in enumerate(G))}</div>
    <div class="stage" data-stage="statues" data-models="statue-front,statue-muscular,statue-biceps"><img src="img/stage-statue.webp" alt="A gold statue of an athlete that turns as you scroll" width="800" height="1000" loading="lazy"></div>
  </div>
</section>
<section class="stories-sec" id="genz" data-field="coal-3" data-cursor="stopwatch">
  <div class="stories-top"><h2 class="head" data-in>{L("Gym tips your", "feed skipped")}</h2><p class="lead" data-in>For Gen Z, and anyone who has saved more workouts than they have done. Swipe through.</p></div>
  <ul class="stories" tabindex="0" aria-label="Muscle training tips">{''.join(f'<li data-field="{f}"><h3>{t}</h3><p>{x}</p></li>' for f, t, x in GZ)}</ul>
  <p class="stories-end"><a class="btn" href="learn/muscle-training-tips-for-gen-z.html">Read the full guide</a></p>
</section>
<section class="levels pad" data-field="coal" data-cursor="stopwatch">
  <div class="level-top"><h2 class="head" data-in>{L("How much", "coaching?")}</h2><p class="lead soft" data-in>Start small if you like. You can always add more.</p></div>
  <div class="level-row">{''.join(f'<div class="level" data-in><i><img src="img/{im}.webp" data-roll="{r}" alt="" width="900" height="900" loading="lazy"></i><h3>{t}</h3><p>{p}</p></div>' for t, p, im, r in (('Gym membership', 'The whole floor, at your own pace.', 'plate-s', .6), ('Alternate-day training', 'Coached every other day, practice in between.', 'plate-s', .8), ('Full-month training', "A trainer beside your routine all month.", 'plate-s', 1), ('One-to-one', 'All the attention, on your technique, your plan and your goal.', 'plate-s', 1.2)))}</div>
  <p data-in><a class="btn" href="{wa("Hello Lord's Gym, please send me your current membership and personal training plans.")}" target="_blank" rel="noopener">Ask for current plans</a></p>
</section>
<section class="also pad" id="services" data-field="coal-3" data-cursor="kettlebell">
  <div><h2 class="head" data-in>{L("Pick your", "reason")}</h2><p class="lead" style="margin-top:26px" data-in>Each one has its own page, with the honest version of what it involves.</p><p class="soft" style="margin-top:22px;max-width:46ch" data-in>On the floor you will also find cardiovascular training on treadmills and cycles, endurance and stamina workouts, functional training on the turf, core strengthening, mobility and flexibility exercises, and full body fitness conditioning. People come for it from Nagole, LB Nagar and across Hyderabad.</p></div>
  <ul>{''.join(f'<li data-in><a href="{k}.html">{v}</a></li>' for k, v in SHORT.items())}</ul>
</section>''' + nxt('plan', 'coal', 'Fourth plate: the plan', 'Lifting is the easy part. This is how you keep coming back.'))

# ------------------------------------------------------------------ plan
S = [('Assess', 'Your goal, your history, your reports, your week. We write down where you start.'), ('Plan', 'A routine and a way of eating that fit your job, your kitchen and your knees.'), ('Train', 'Technique first. Then weight, a little at a time.'), ('Track', 'Attendance, strength, measurements. The weighing scale gets one vote, not all of them.'), ('Improve', 'We keep what worked, change what did not, and go round again.')]
F = [('Rice', 'One heap, not two. If you are still hungry, the second helping is dal or a vegetable.', 63, 28.3, 27, 27), ('Dal', 'Protein you already cook. Ask for a second katori of this before a second helping of rice.', 82.2, 45.2, 25, 25), ('Boiled eggs', 'Two eggs, about 12 grams of protein, and not a drop of oil. The easiest thing on this plate to get right.', 16.5, 46.1, 27, 27), ('Curd', 'Protein and calcium with nothing to cook. Keep it plain and skip the sugar.', 36, 26.3, 25.5, 25.5), ('Salad', 'Cucumber, tomato and onion. Vegetables and fruit are meant to cover about half the plate, so this is the bowl to fill again.', 28.0, 72.6, 29, 29), ('Paneer', 'Good vegetarian protein, and rich with it. One small katori goes a long way.', 52.8, 82.6, 25, 25), ('Potato curry', 'Potato behaves more like rice than like a vegetable. Count it with the rice.', 75.6, 71.5, 25, 25), ('Chapati', 'Whole wheat, made dry on the tawa, so there is no oil to count. It is still a grain, so when you take chapati, take less rice.', 49.8, 53, 34, 30), ('Vada', 'One small vada with a meal, once in a while, is fine. Nobody has to ban it. A plate of them every evening is another matter.', 49.6, 14.7, 15, 15)]
page('plan', "Workout and Diet Plan: How We Build Consistency | LORD'S GYM", "Assess, plan, train, track, improve. How Coach Krishna builds a routine you can keep, and why you do not have to give up rice.", f'''
<section class="steady chapter" data-field="gold" data-cursor="plate">
  <div class="steady-plate"><img src="img/plate.webp" data-roll="1.4" alt="" width="1160" height="1160" fetchpriority="high"></div>
  <div><h1 class="hero-h">{L("How we build", "consistency")}</h1><p class="lead">Motivation gets you up the stairs once. This gets you up the stairs in March.</p></div>
</section>
<section class="dial" data-field="sand" data-cursor="stopwatch">
  <div class="dial-hold">
    <h2 class="head">Five steps, on repeat</h2>
    <div class="dial-steps">{''.join(f'<article class="dial-step{" on" if k == 0 else ""}"><h3>{t}</h3><p>{p}</p></article>' for k, (t, p) in enumerate(S))}</div>
    <div class="dial-ring"><img src="img/plate.webp" alt="" width="1160" height="1160" loading="lazy">{''.join(f'<button type="button" class="dial-name{" on" if k == 0 else ""}" style="--i:{k}">{t}</button>' for k, (t, _) in enumerate(S))}</div>
  </div>
</section>
<section class="thali pad" id="food" data-field="sand-2" data-cursor="spoon">
  <div><h2 class="head" data-in>Keep the rice</h2><p class="lead" data-in>You don't have to give up the food you grew up on. Tap the thali.</p>
    <div class="notes" aria-live="polite">{''.join(f'<div class="note{" on" if k == 0 else ""}"><h3>{t}</h3><p>{p}</p></div>' for k, (t, p, *_ ) in enumerate(F))}</div>
    <p class="small soft">This is everyday food education, not a medical diet. If you have a diagnosed condition, follow your doctor or dietitian first. <a class="link" href="nutrition-coaching.html">How nutrition guidance works</a></p></div>
  <div class="plate-wrap" data-in><img src="img/disc-lunch.webp" alt="A brass thali seen from above with rice, dal, boiled eggs, curd, salad, paneer, potato curry, chapati and one small vada" width="1299" height="1299" loading="lazy">{''.join(f'<button type="button" class="spot" aria-pressed="{"true" if k == 0 else "false"}" aria-label="{t}" style="--l:{l}%;--t:{tp}%;--w:{w}%;--h:{h or w}%"></button>' for k, (t, p, l, tp, w, h) in enumerate(F))}</div>
</section>''' + nxt('learn', 'gold', 'Fifth plate: learn', 'Rice, belly fat, protein, sugar. Straight answers, no miracle claims.'))

# --------------------------------------------------------------- results
M = [('t3', 'Weight management'), ('t2', 'Weight management'), ('t5', 'Weight management'), ('t6', 'Muscle development'), ('t1', 'Lean muscle')]
V = [('A working IT professional', "Lord's member", 'My health took a hit from a hectic schedule. Coach Krishna guided me through stretching, strength training and a lean muscle-building plan.'), ('A homeopathy doctor', "Lord's member", 'A busy lifestyle made consistent workouts and a proper diet hard. Health Coach Krishna\'s guidance has been transformative.'), ('A medical professor', "Lord's member", 'His guidance in workouts and nutrition helped me sculpt my body exactly the way I envisioned. He was always available to clarify doubts.'), ('A businessman', "Lord's member", 'I wanted to look like myself, only fit. He made it wow.')]
chev = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M{"15 4 7 12l8 8" if d < 0 else "9 4l8 8-8 8"}" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
page('results', "Body Transformation Results in Nagole | LORD'S GYM Reviews", "Real members of Lord's Gym in Nagole, before and after coaching with M. Vamshi Krishna, and what they say about it.", f'''
<section class="motto-hero chapter" data-field="ivory" data-cursor="arm">
  <h1 class="hero-h">{L("From destruction", "to direction")}</h1>
  <div class="members">
    <div data-in><p class="lead">Nagole's Transformation Centre, in people. These members kept climbing the stairs. Drag the logo across each photo.</p><div class="thumbs">{''.join(f'<button type="button" class="thumb" data-id="{i}" data-cap="{c}" aria-pressed="{"true" if k == 0 else "false"}" aria-label="Member {k + 1}: {c}"><img src="img/{i}-after.jpg" alt="" width="480" height="1100" loading="lazy"></button>' for k, (i, c) in enumerate(M))}</div><p class="small soft">Results differ with health, routine and attendance.</p></div>
    <figure data-in><div class="compare"><img class="c-before" src="img/t3-before.jpg" alt="Member before coaching" width="480" height="1159"><img class="c-after" src="img/t3-after.jpg" alt="Member after coaching" width="480" height="1159"><b>Before</b><b>After</b><i class="grip"></i><input type="range" min="4" max="96" value="50" aria-label="Slide between before and after"></div><figcaption class="member-cap">Weight management</figcaption></figure>
  </div>
</section>
<section class="voices" data-field="ivory-2" data-cursor="heart">
  <h2 class="vh">What members say</h2>
  {''.join(f'<div class="voice"{"" if k == 0 else " hidden"}><div class="who"><b>{n}</b><span>{r}</span></div><blockquote class="said"><p>“{q}”</p></blockquote></div>' for k, (n, r, q) in enumerate(V))}
  <div class="voice-nav"><button class="round" type="button" data-prev aria-label="Previous member">{chev(-1)}</button><button class="round" type="button" data-next aria-label="Next member">{chev(1)}</button><span data-count></span></div>
</section>
<section class="honest pad" data-field="ivory-3" data-cursor="stopwatch">
  <h2 class="head" data-in>{L("We won't promise", "you a number")}</h2>
  <div data-in><p class="lead">Nobody can honestly tell you how many kilos you will lose by a date. Your health, sleep, food and attendance decide that. What we can give you is a plan, a coach and a straight answer.</p><p style="margin-top:26px"><a class="link" href="https://www.instagram.com/lords_gym/" target="_blank" rel="noopener">More members on Instagram</a></p></div>
</section>''' + nxt('visit', 'ivory-2', 'Last plate: the stairs', 'You have read enough. Come and see it.'))

# ----------------------------------------------------------------- visit
#        what the coach reads on WhatsApp    what the visitor taps
WHICH = [('diabetes', 'Diabetes'), ('thyroid', 'Thyroid'), ('high blood pressure', 'Blood pressure'), ('PCOS', 'PCOS'), ('fatty liver', 'Fatty liver'), ('high cholesterol', 'Cholesterol'), ('a heart condition', 'Heart'), ('knee, back or joint pain', 'Knee, back or joints'), ('I will tell you in person', 'I will tell you in person')]
Q = FAQ.pick(*FAQ.VISIT) + [('How do I find the best gym in Nagole for me?', 'Visit two or three: the big fitness club, the small fitness studio and your local gym, affordable and not. Go at the hour you would really train. See how crowded it is, whether anyone corrects a beginner, and whether you would want to come back. Then choose. We are happy to be compared.'), ('Nagole lo best gym edi?', 'Meeru roju velle gym ye best gym. Okasari vachi chudandi, coach tho matladandi, taruvatha decide cheyyandi.')]
page('visit', "Contact LORD'S GYM | Gym in Nagole near Nakshatra Hospitals", "LORD'S GYM, Nagole: gym timings, contact number, directions and your first visit. Above Silver Plate, opposite Nakshatra Hospitals, Sai Nagar, Alkapuri.", f"""
<section class="above chapter" data-field="cobalt" data-cursor="pin">
  <div><h1 class="hero-h">{L("Lord's Gym")}</h1><p class="lead">3rd floor, above Silver Plate, opposite Nakshatra Hospitals. Road No. 1, Sai Nagar, Alkapuri, Nagole.</p><p class="status" data-status>Open mornings and evenings</p><p class="hours">6:30 to 11:30 am, 4:30 to 10:00 pm</p><div class="actions"><a class="btn" href="{MAP}" target="_blank" rel="noopener">Get directions</a><a class="link" href="tel:+916305814045">Call 63058 14045</a></div></div>
  <div class="disc" data-disc data-cursor="plate"><div class="disc-in"><img class="iron" src="img/disc-iron.webp" alt="" width="1160" height="1160"><div class="half"><img src="img/disc-lunch.webp" alt="" width="1299" height="1299"></div><img class="rod" src="img/disc-bar.webp" alt="" width="128" height="1493"><img class="hub" src="img/disc-hub.webp" alt="Lord's Gym logo" width="618" height="618"></div></div>
</section>
<section class="meet pad" data-field="cobalt-2" data-cursor="dumbbell">
  <div><h2 class="head" data-in>{L("Your first", "visit")}</h2><p class="lead" data-in>You'll meet Coach Krishna, look around, and talk about what you want. Then you decide.</p><h3 class="sub" data-in>Bring</h3><ul class="ticks" style="margin-top:20px" data-in><li>Shoes with a good grip</li><li>A small bottle of water. Sip it, don't gulp it</li><li>Your medical report, only if you have a health problem</li></ul></div>
  <form class="book" id="book" novalidate data-in>
    <label><span>Your name</span><input id="book-name" name="name" autocomplete="given-name" required></label>
    <fieldset><legend>I want to</legend><div class="opts">{''.join(f'<label><input type="radio" name="goal" value="{v}"{" checked" if k == 0 else ""}><span>{t}</span></label>' for k, (v, t) in enumerate((('lose fat', 'Lose fat'), ('build muscle', 'Build muscle'), ('start as a beginner', 'Start from zero'), ('train with a health condition', 'Train with a health condition'), ('look around', 'Just look around'))))}</div></fieldset>
    <fieldset class="which" data-which hidden><legend>Which health condition?</legend><div class="opts">{''.join(f'<label><input type="checkbox" name="condition" value="{v}"><span>{t}</span></label>' for v, t in WHICH)}</div>
      <label class="type"><span>Not here? Type it</span><input name="other" maxlength="120" autocomplete="off" placeholder="For example: asthma, slipped disc"></label></fieldset>
    <fieldset><legend>I can come in the</legend><div class="opts"><label><input type="radio" name="time" value="morning (6:30 to 11:30 am)" checked><span>Morning</span></label><label><input type="radio" name="time" value="evening (4:30 to 10:00 pm)"><span>Evening</span></label></div></fieldset>
    <div><button class="btn" type="submit">Write it on WhatsApp</button><p class="form-msg" role="status" style="margin-top:14px"></p><p class="small soft">This opens WhatsApp with your message ready. The website stores nothing.</p></div>
  </form>
</section>
<section class="faq pad" id="faq" data-field="cobalt-3" data-cursor="stopwatch">
  <div><h2 class="head" data-in>{L("Before", "you ask")}</h2><p class="soft" style="margin-top:28px;max-width:34ch" data-in>{AREA}</p><p style="margin-top:22px" data-in><a class="link" href="faq.html">All questions and answers</a></p></div>
  <div data-in>{faqs(Q)}</div>
</section>
<section class="next loaded" data-field="cobalt-2" data-cursor="plate">
  <div class="next-link">
    <div class="next-top"><h2 class="head" data-loaded-title>Your bar is loaded</h2><p class="lead" data-loaded-text>All seven plates are on. The only thing left is to come up and lift it.</p><p style="margin-top:34px">{wa_btn("Hello Lord's Gym, I have been through your website and I want to come and lift.", "Tell us you're coming")}</p></div><img class="peek peek-visit" src="img/disc-both.webp" alt="" width="1080" height="1080" loading="lazy">
    <div class="bar" data-bar="done"><div class="bar-plates"></div></div>
  </div>
</section>""", ld_=True)

# ------------------------------------------------------------ why Lord's Gym
FIVE = [('Who will correct my form?', 'Coach Krishna, a certified personal trainer. Ask to watch a session before you decide.'), ('Who helps me with food, and are they trained in it?', 'The same coach. He holds a diploma in dietetics. It is food education, not a medical diet.'), ('What if I have a health condition?', 'Bring what your doctor said. We plan inside it. If something needs a doctor and not a coach, we tell you.'), ('What is the full amount I will pay?', 'We send it before you decide, admission fee included, on WhatsApp so that you have it in writing.'), ('What happens when I stop coming?', 'You get a message, not a lecture. Then we look at the plan, because a plan you cannot follow is our problem too.')]
BASICS = [('Muscle is use it or lose it', 'Adults lose muscle slowly as they age unless they train it. That is the muscle that climbs stairs, lifts the gas cylinder and catches you when you slip.'), ('Weights have to grow with you', 'Home workouts are a fine start. After a few weeks your body needs more, and a bedroom does not have more.'), ('The gains you cannot see', 'The World Health Organization asks adults to work their muscles at least two days a week. Regular training is good for blood sugar, blood pressure, bones, sleep and mood.'), ('It is a place with one purpose', 'No sofa, no fridge, no family WhatsApp group. For one hour, everybody around you is doing the same hard thing.')]
page('why-lords-gym', "Why Join a Gym, and Why LORD'S GYM in Nagole", "Why join a gym, and why Lord's Gym in Nagole: one coach for training and nutrition, health support beside your doctor, and five questions for any gym.", f'''
<section class="reasons chapter" data-field="navy" data-cursor="dumbbell">
  <div><h1 class="hero-h">{L("Why us,", "honestly")}</h1><p class="lead">You can lift a weight anywhere. What you can't get everywhere is one coach who looks at your training, your food and your health together.</p><div class="actions" style="margin-top:34px"><a class="btn" href="{wa("Hello Lord's Gym, I read why I should join. I would like to visit and compare.")}" target="_blank" rel="noopener">Come and compare</a></div></div>
  <div class="reasons-plate"><img src="img/disc-both.webp" alt="Half a gold weight plate and half a thali of paneer, salad, boiled eggs and curd, joined by a steel bar" width="1080" height="1080" fetchpriority="high"></div>
</section>
<section class="ledger pad" data-field="navy-2" data-cursor="arm">
  <h2 class="head" data-in>{L("Why join", "a gym at all?")}</h2>
  <div class="ledger-rows">{''.join(f'<div data-in><h3>{a}</h3><p>{b}</p></div>' for a, b in BASICS)}</div>
</section>
<section class="why pad" data-field="navy-3" data-cursor="plate">
  <div class="why-top"><h2 class="head" data-in>{L("Why Lord's,", "not others?")}</h2><p class="lead" data-in>A membership buys you a room. These six things are what you are really joining for.</p></div>
  <dl class="why-list six">{''.join(f'<div data-in><dt>{a}</dt><dd>{b}</dd></div>' for a, b in WHY)}</dl>
  <p class="actions" data-in><a class="link" href="training.html">Training</a><a class="link" href="nutrition-coaching.html">Nutrition</a><a class="link" href="wellness.html">Health</a><a class="link" href="results.html">Members</a></p>
</section>
<section class="faq pad" data-field="navy-2" data-cursor="stopwatch">
  <div><h2 class="head" data-in>{L("Ask any gym", "these five")}</h2><p class="lead" style="margin-top:26px" data-in>Ask us, and ask the next gym too. These are our answers.</p></div>
  <div data-in>{faqs(FIVE)}</div>
</section>''' + nxt('visit', 'navy', 'Come and compare', 'Look at the floor, meet the coach, then visit another gym if you like.'), extra=crumbs(('Home', ''), ("Why Lord's Gym", 'why-lords-gym')))

# ---------------------------------------------------------------------- FAQ
page('faq', "Gym FAQ: Timings, Fees, Training, Diet | LORD'S GYM Nagole", f"{len(FAQ.ALL)} straight answers from Lord's Gym in Nagole: timings, fees, address, personal training, food, women, beginners, diabetes, thyroid, BP and PCOS.", f'''
<section class="faqp chapter" data-field="mist-3" data-cursor="stopwatch">
  <div><h1 class="hero-h">{L("Ask us", "anything")}</h1><p class="lead">{len(FAQ.ALL)} questions people really ask, answered in a line or two. Type yours and the list gets shorter.</p>
  <label class="find"><span class="vh">Search the questions</span><input id="faq-find" type="search" placeholder="Search: fees, rice, thyroid, women" autocomplete="off"></label><p class="small" data-faq-found role="status"></p></div>
  <div class="faqp-side"><p class="sub">Still stuck?</p><p>Ask the assistant in the corner, or a person.</p><div class="actions"><a class="btn" href="{wa("Hello Lord's Gym, I have a question.")}" target="_blank" rel="noopener">WhatsApp</a><a class="link" href="tel:+916305814045">Call 63058 14045</a></div></div>
</section>
<section class="faq-all pad" data-field="mist-2" data-cursor="heart">{''.join(f'<div class="faq faq-g" id="{g}"><h2 class="sub">{t}</h2><div>{"".join(f"<details data-k={chr(34)}{html.escape(k, True)}{chr(34)}><summary>{q}</summary><p>{a}</p></details>" for _, q, a, k in qs)}</div></div>' for g, t, qs in FAQ.GROUPS)}</section>''' + nxt('visit', 'mist', 'Or ask in person', 'Third floor, above Silver Plate, Sai Nagar, Alkapuri.'), extra=faq_ld([(q, a) for _, _, q, a, _ in FAQ.ALL]) + crumbs(('Home', ''), ('Questions and answers', 'faq')))

# -------------------------------------------------------- knowledge hub
FIELD = dict(beginner='ivory', strength='mist', food='sand', weight='ivory', recovery='mist', health='ice')
GN = dict(GROUPS)
def mins(a): return max(2, round(len(plain(a['short'] + ' '.join(b for _, b in a['body']) + ' '.join(q + x for q, x in a['qa'])).split()) / 190))
def pic(p, cls='', eager=False):
    if p == 'label': return LABEL
    w, h = {'fig': (640, 980), 'gym': (1060, 596), 'pla': (1160, 1160), 'sta': (640, 800)}.get(p[:3], (1211, 806))
    return f'<img src="img/{p}.webp" alt="" width="{w}" height="{h}"{" fetchpriority=" + chr(34) + "high" + chr(34) if eager else " loading=" + chr(34) + "lazy" + chr(34)}>'
def kind(p): return 'cut' if p.startswith(('fig', 'plate', 'stage')) else 'lab' if p == 'label' else 'photo'
HQ = [('What can I learn here?', 'How to start, how to get stronger, what to eat, why the scale lies, how to sleep, and how to train alongside common health conditions.'), ('Is it suitable for complete beginners?', 'Yes. Start with <a class="link" href="learn/how-to-start-going-to-the-gym.html">how to start going to the gym</a>.'), ('Does Lord\'s Gym give medical diet plans?', 'No. We give practical food education. Medical nutrition therapy belongs with a clinical dietitian or your doctor.'), ('Can I rely on these articles for my condition?', 'Use them to ask better questions. They are general education. They do not diagnose, treat or replace your doctor\'s advice.'), ('Can I send you a question?', 'Please do. The good ones become articles.')]
page('knowledge-hub', "Fitness & Nutrition Knowledge Hub | LORD'S GYM Nagole", "Practical fitness and nutrition education from LORD'S GYM, Nagole: Indian food, strength, weight, sleep, beginner guides and health conditions.", f"""
<section class="kh chapter" data-field="black" data-cursor="apple">
  <div class="kh-side"><h1 class="hero-h">{L("Knowledge", "Hub")}</h1><p class="lead">Straight answers to what people ask on the stairs. No miracle claims, no one-size-fits-all shortcuts.</p>
    <label class="find"><span class="vh">Search the articles</span><input id="find" type="search" placeholder="Search: rice, belly fat, PCOS" autocomplete="off"></label>
    <div class="chips" role="group" aria-label="Topics"><button class="chip" type="button" data-g="" aria-pressed="true">Everything</button>{''.join(f'<button class="chip" type="button" data-g="{g}" aria-pressed="false">{n}</button>' for g, n in GROUPS)}</div>
    <p class="soft small" data-found role="status">{len(A)} articles</p></div>
  <ul class="kh-list">{''.join(f'<li data-g="{a["g"]}" data-k="{html.escape((a["t"] + " " + a["seo"] + " " + a["short"] + " " + GN[a["g"]]).lower(), True)}"><a href="learn/{a["slug"]}.html"><span class="th {kind(a["pic"])}">{pic(a["pic"]) if a["pic"] != "label" else "<img src=" + chr(34) + "img/a-snack.webp" + chr(34) + " alt=" + chr(34) + chr(34) + " width=" + chr(34) + "1211" + chr(34) + " height=" + chr(34) + "806" + chr(34) + " loading=" + chr(34) + "lazy" + chr(34) + ">"}</span><b>{a["t"]}</b><small>{GN[a["g"]]}, {mins(a)} min</small></a></li>' for a in A)}</ul>
</section>
<section class="careful pad" data-field="black-2" data-cursor="stopwatch">
  <h2 class="head" data-in>{L("Reading is", "the warm-up")}</h2>
  <div data-in><h3 class="sub">Do this with it</h3><ul class="ticks"><li>Pick one goal, not five</li><li>Start with the smallest change on the page</li><li>Repeat it until it is boring</li><li>Review after four weeks, then add the next one</li></ul></div>
  <div data-in><h3 class="sub">Not this</h3><ul class="ticks nots"><li>Change your food, sleep and training on the same Monday</li><li>Use an article in place of your doctor</li><li>Read all {len(A)} and do none</li></ul></div>
</section>
<section class="faq pad" data-field="black-3" data-cursor="heart">
  <h2 class="head" data-in>{L("About", "the hub")}</h2><div data-in>{faqs(HQ)}</div>
</section>""" + nxt('results', 'black-2', 'Sixth plate: results', 'What happens to people who go round the loop a few times.'), pid='learn', extra=faq_ld(HQ))

SRC = {'bp': ('Edwards and others, British Journal of Sports Medicine, 2023: exercise and resting blood pressure, 270 trials', 'https://bjsm.bmj.com/content/57/20/1317'), 'thy': ('Hypothyroid Myopathy, StatPearls', 'https://pubmed.ncbi.nlm.nih.gov/30137798/'), 'liv': ('Exercise in the management of fatty liver disease: expert consensus, Sports Medicine, 2023', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10687186'), 'pcos': ('Exercise in the management of PCOS: position statement built on the 2023 international guideline', 'https://vuir.vu.edu.au/48965/1/Exercise_in_the_management_of_polycystic_ovary_syndrome.pdf'), 'dm': ('Physical activity, exercise and diabetes: position statement of the American Diabetes Association, 2016', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6908414'), 'nin': ('Dietary Guidelines for Indians, ICMR-National Institute of Nutrition, Hyderabad, 2024', 'https://www.nin.res.in/dietaryguidelines/pdfjs/locale/DGI24thJune2024fin.pdf'), 'plate': ('My Plate for the Day, ICMR-National Institute of Nutrition', 'https://nin.res.in/downloads/My plate for the day-english-09-10-2023.pdf'), 'sar': ('Sarcopenia: revised European consensus, Age and Ageing, 2019', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6322506'), 'phone': ('Mental fatigue from smartphone use reduces volume-load in resistance training, Perceptual and Motor Skills, 2021', 'https://pubmed.ncbi.nlm.nih.gov/34000894/'), 'rest': ('Give it a rest: review of rest between sets and muscle growth, Frontiers in Sports and Active Living, 2024', 'https://pubmed.ncbi.nlm.nih.gov/39205815/'), 'night': ('One night without sleep and muscle protein synthesis, Physiological Reports, 2021', 'https://pubmed.ncbi.nlm.nih.gov/33400856/'), 'keep': ('Maintaining physical performance: the minimal dose of exercise, Journal of Strength and Conditioning Research, 2021', 'https://pubmed.ncbi.nlm.nih.gov/33629972/'), 'bone': ('LIFTMOR trial: resistance training and bone in postmenopausal women, 2018', 'https://pubmed.ncbi.nlm.nih.gov/28975661/')}
USES = {'exercise-with-high-blood-pressure': ['bp'], 'weight-loss-with-hypothyroidism': ['thy'], 'exercise-for-fatty-liver': ['liv'], 'exercise-for-pcos': ['pcos'], 'exercise-for-type-2-diabetes': ['dm'], 'indian-diet-plan-for-weight-loss': ['nin', 'plate'], 'protein-sources-in-indian-food': ['nin'], 'build-muscle-naturally': ['nin'], 'muscle-training-tips-for-gen-z': ['phone', 'rest', 'night', 'keep', 'nin'], 'why-muscle-mass-matters-with-age': ['sar'], 'strength-training-after-40': ['sar'], 'strength-training-for-women': ['bone', 'pcos'], 'can-you-eat-rice-during-weight-loss': ['plate']}
def sheet(a, field, lead, crumb, aside, tail, h1):
    k = kind(a['pic']); body = ''.join(f'<h2>{h}</h2>{b}' for h, b in a['body'])
    return f"""
<section class="art chapter {k}" data-field="{FAMILY[field][0]}" data-cursor="{a.get('cur', 'apple')}">
  <div class="art-copy">{crumb}<h1 class="head">{h1}</h1><p class="lead">{lead}</p></div>
  <div class="art-pic">{pic(a['pic'], eager=True)}</div>
</section>
<section class="read pad" data-field="{FAMILY[field][1]}" data-cursor="dumbbell">
  <div class="prose">{body}<h2>Questions people ask</h2>{faqs(a['qa'])}{tail}</div>
  <aside>{aside}</aside>
</section>"""
def also(title, items, field): return f'<section class="also pad" data-field="{FAMILY[field][2]}" data-cursor="kettlebell"><h2 class="head" data-in>{title}</h2><ul>' + ''.join(f'<li data-in><a href="{u}.html">{t}</a></li>' for u, t in items) + '</ul></section>'
for a in A:
    svc = a['svc']; sl, sn = (('wellness', 'Wellness coaching') if svc == 'wellness' else (svc, SHORT[svc]))
    src = USES.get(a['slug'], []); health = a['g'] == 'health'
    tail = (f'<h2>Where this comes from</h2><ul class="dots">' + ''.join(f'<li><a class="link" href="{html.escape(SRC[x][1].replace(" ", "%20"))}" target="_blank" rel="noopener">{SRC[x][0]}</a></li>' for x in src) + '</ul>' if src else '') + f'<p class="note-end small soft">General education from Lord\'s Gym, Nagole. It does not diagnose, treat or replace advice from your doctor{"" if health else ", and it is not a medical diet or prescription"}.</p>'
    aside = f'<div class="card"><h2 class="sub">Try this week</h2><ul class="ticks">{"".join(f"<li>{x}</li>" for x in a["tips"])}</ul></div><div class="card dark" data-field="navy"><p class="lead">Want a coach to look at yours?</p>{wa_btn(f"Hello Coach Krishna, I read your article: {plain(a[chr(116)])}. I have a question.", "Ask Coach Krishna", "btn btn-gold")}<p><a class="link" href="{sl}.html">{sn}</a></p></div>'
    crumb = f'<p class="crumb"><a href="knowledge-hub.html">Knowledge Hub</a> <span>{GN[a["g"]]}, {mins(a)} minute read</span></p>'
    u = 'learn/' + a['slug']
    page(u, a['seo'] + (" | LORD'S GYM" if len(a['seo']) < 50 else ''), a['d'], sheet(a, FIELD[a['g']], a['short'], crumb, aside, tail, a['t']) + also('Read next', [('learn/' + x, BY[x]['t']) for x in a['rel']], FIELD[a['g']]), pid='learn',
      extra=ld({'@type': 'Article', 'headline': a['t'], 'description': a['d'], 'image': 'https://lordsgym.in/img/' + ('og.jpg' if a['pic'] == 'label' else a['pic'] + '.webp'), 'datePublished': '2026-12-24', 'dateModified': '2026-12-24', 'inLanguage': 'en-IN', 'author': {'@type': 'Organization', 'name': "Lord's Gym", 'url': 'https://lordsgym.in/'}, 'publisher': {'@type': 'Organization', 'name': "Lord's Gym", 'logo': {'@type': 'ImageObject', 'url': 'https://lordsgym.in/img/logo.png'}}, 'mainEntityOfPage': 'https://lordsgym.in/' + u}) + faq_ld(a['qa']) + crumbs(('Home', ''), ('Knowledge Hub', 'knowledge-hub'), (a['t'], u)))
for v in SV:
    aside = f'<div class="card dark" data-field="navy"><p class="lead">Ask about {v["ask"]}.</p>{wa_btn(f"Hello Lord{chr(39)}s Gym, I would like to ask about {v[chr(97)+chr(115)+chr(107)]}.", "Ask on WhatsApp", "btn btn-gold")}<p><a class="link" href="tel:+916305814045">Call 63058 14045</a></p></div><div class="card"><h2 class="sub">Find us</h2><p>3rd floor, above Silver Plate restaurant, opposite Nakshatra Hospitals, Road No. 1, Sai Nagar, Alkapuri, Nagole.</p><p style="margin-top:14px">Mornings 6:30 to 11:30. Evenings 4:30 to 10.</p><p style="margin-top:14px"><a class="link" href="visit.html">Plan a visit</a></p></div>'
    crumb = '<p class="crumb"><a href="training.html">Training</a></p>'
    page(v['slug'], v['seo'], v['d'], sheet(v, v['field'], v['lead'], crumb, aside, f'<p class="note-end small soft">{AREA}</p>', v['t']) + also('Read more', [('learn/' + x, BY[x]['t']) for x in v['arts']], v['field']), pid='training',
      extra=ld({'@type': 'Service', 'name': v['t'], 'description': v['d'], 'serviceType': SHORT[v['slug']], 'areaServed': ['Nagole', 'Alkapuri', 'LB Nagar', 'Hyderabad'], 'provider': {'@type': 'ExerciseGym', 'name': "Lord's Gym", 'url': 'https://lordsgym.in/', 'telephone': '+91-6305814045'}}) + faq_ld(v['qa']) + crumbs(('Home', ''), ('Training', 'training'), (v['t'], v['slug'])))

page('404', "Page not found | Lord's Gym", "This page does not exist.", f'''<section class="plain chapter" data-field="navy"><h1 class="head">{L("Wrong floor")}</h1><p class="lead">This page isn't here. The gym is: third floor, above Silver Plate.</p><p style="margin-top:30px"><a class="btn btn-gold" href="index.html">Back to the start</a></p></section>''', 'noindex')
page('privacy', "Privacy and credits | Lord's Gym", "What this website does and does not do with your information, how the AI assistant works, and who took the photographs.", '''<section class="plain chapter" data-field="ivory"><h1 class="head">Privacy</h1><p>This website has no accounts, no advertising trackers and no analytics.</p><h2 class="sub" style="margin-top:44px">The assistant</h2><p>When you type a question to the assistant, your last few messages go through our server to Claude, an AI service from Anthropic, which writes the reply. Our website keeps no copy of the conversation. Anthropic handles it under <a class="link" href="https://www.anthropic.com/legal/privacy" target="_blank" rel="noopener">its own policy</a>. The questions you can tap are answered from the website itself and are not sent anywhere.</p><p>The assistant is an AI, not a doctor, and it can be wrong. Please do not type medical reports, phone numbers or payment details into it.</p><h2 class="sub" style="margin-top:44px">On your device</h2><p>Your browser remembers the language you chose. The conversation stays in your browser until you close the tab.</p><p>The visit form writes a WhatsApp message on your own device. Nothing reaches us until you press send in WhatsApp. After that, WhatsApp's own privacy policy applies, and we use your message only to reply to you.</p><p>Your browser remembers which pages you have opened during this visit, so the barbell at the end of each page can load up and we do not suggest a page you have already read. That note stays on your device and disappears when you close the tab.</p><p>Links to Google Maps, Instagram and WhatsApp open those services, which have their own policies.</p><p>Please do not send medical records or payment details by message. Questions: <a class="link" href="tel:+916305814045">63058 14045</a>.</p><h2 class="sub" id="credits" style="margin-top:56px">Credits</h2><p>Muscle figure: adapted from BodyParts3D, © The Database Center for Life Science, licensed under <a class="link" href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC Attribution 4.0 International</a>. Muscles were combined, simplified, slightly enlarged and recoloured.</p><p>Thali photograph: Subhrajyoti Paul, edited with boiled eggs by <a class="link" href="https://www.pexels.com/photo/cut-eggs-on-white-background-4397261/" target="_blank" rel="noopener">Antoni Shkraba</a>, salad by <a class="link" href="https://www.pexels.com/photo/healthy-vegetable-salad-in-bowl-on-table-12959342/" target="_blank" rel="noopener">Angela Khebou</a>, chapati by <a class="link" href="https://www.pexels.com/photo/fresh-flatbread-in-baskets-12427834/" target="_blank" rel="noopener">Rathaphon Nanthapreecha</a>, curd by <a class="link" href="https://www.pexels.com/photo/top-view-of-a-creamy-dish-in-pots-standing-on-a-kitchen-cloth-10809146/" target="_blank" rel="noopener">elif tekkaya</a> and vada by <a class="link" href="https://www.pexels.com/photo/food-on-a-plate-9619560/" target="_blank" rel="noopener">Saveurs Secretes</a>, all from <a class="link" href="https://www.pexels.com/photo/traditional-indian-thali-with-various-dishes-36885763/" target="_blank" rel="noopener">Pexels</a>. Other food and equipment photographs in the Knowledge Hub and on the Lifestyle page are from Pexels and do not show Lord's Gym or its members.</p><p>Typefaces: Jost, Anek and Noto Nastaliq Urdu, under the SIL Open Font Licence.</p></section>''')
# ------------------------------------------------ every page, in every language
# Articles, service pages, the 404 and the privacy page are in English only for now. To translate more pages, add their names here
# and their text to i18n/*.json.
ENGLISH_ONLY = lambda n: n.startswith('learn/') or n in ('404', 'privacy') or n in SHORT
TR = [n for n in DOCS if not ENGLISH_ONLY(n)]
words = {}   # language -> pieces of text still waiting for a translation
for name, doc in DOCS.items():
    path = '' if name == 'index' else name; tr = name in TR
    doc = doc.replace('%%NAME%%', f' data-name="{name}"' if tr else '').replace('<body ', '<body ' if tr else f'<body data-tr="{" ".join(TR)}" ', 1).replace('%%ALT%%', i18n.alternates(path) if tr else '')
    foot = name + '.html' if tr else 'index.html'
    en = doc.replace('%%FILE%%', foot).replace('%%WORDS%%', '')
    if '/' in name: en = re.sub(r'(\b(?:href|src)=")(?!https?:|tel:|#|mailto:|data:)([^"]+")', r'\1../\2', en).replace('data-root=""', 'data-root="../"')
    if name == '404': en = re.sub(r'(\b(?:href|src)=")(?!https?:|tel:|#|mailto:|data:|/)([^"]+")', r'\1/\2', en).replace('data-root=""', 'data-root="/"')   # shown at any address, so it cannot use relative links
    save(name + '.html', en)
    if tr:
        for code, *_ in i18n.OTHERS:
            o = i18n.localise(doc.replace('%%FILE%%', foot).replace('%%WORDS%%', f'<script src="js/i18n/{code}.js" defer></script>'), name, code, TR, words.setdefault(code, {}))
            for c, *_ in i18n.LANGS: o = o.replace(f'href="../{c}/{foot}" hreflang="{c}-IN"', f'href="{"" if c == code else "../" + c + "/"}{foot}" hreflang="{c}-IN"').replace(f'href="{foot}" hreflang="en-IN"', f'href="../{foot}" hreflang="en-IN"')
            save(f'{code}/{name}.html', o)

# ------------------------------------------------ words the scripts use, and what the assistant knows
JS = sorted({m.replace("\\'", "'") for f in ('site', 'chat', 'lang', 'stage3d') for m in (a or b for a, b in re.findall(r'''\bT\((?:'((?:[^'\\]|\\.)*)'|"([^"]*)")''', open(OUT + f'js/{f}.js', encoding='utf-8').read()))} | set(re.findall(r"id: '\w+', name: '([^']+)'", open(OUT + 'js/stage3d.js', encoding='utf-8').read())))
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
for code, *_ in i18n.LANGS:
    d = i18n.load(code) if code != 'en' else {}; t = lambda x: d.get(x, x)
    if code != 'en':
        for x in JS:
            if x not in d: words[code].setdefault(x, 'scripts')
        save(f'js/i18n/{code}.js', 'window.LG_WORDS = ' + js({x: d[x] for x in JS if x in d}) + ';\n')
    items = [{'i': i, 'q': t(q), 'a': t(a), 'k': k + ('' if code == 'en' else ' ' + q)} for _, i, q, a, k in FAQ.ALL]
    save(f'js/kb/{code}.js', 'window.LG_KB = ' + js({'start': FAQ.CHAT, 'items': items}) + ';\n')
know = '\n'.join(['FACTS'] + ['- ' + f for f in FAQ.FACTS] + ['', 'QUESTIONS AND APPROVED ANSWERS'] + [f'Q: {q}\nA: {a}' for _, _, q, a, _ in FAQ.ALL] + ['', 'PAGES']
  + [f'- lordsgym.in/{u}: {x}' for u, x in [('visit', 'timings, directions, first visit'), ('faq', 'all questions'), ('why-lords-gym', 'why join a gym, and why this one'), ('wellness', 'training with a health condition, and the muscles for each'), ('lifestyle', 'sleep, food, movement and habits outside the gym'), ('training', 'training options and Gen Z tips'), ('plan', 'the five steps, and food on an Indian thali'), ('results', 'members before and after'), ('knowledge-hub', 'all articles')]]
  + [f"- lordsgym.in/{v['slug']}: {v['t']}. {plain(v['lead'])}" for v in SV] + [f"- lordsgym.in/learn/{a['slug']}: {a['t']}. {plain(a['short'])}" for a in A])
with open(os.path.join(HERE, '..', '..', 'server', 'knowledge.mjs'), 'w', encoding='utf-8', newline='\n') as f: f.write('// Written by tools/pages/build.py from faq.py, services.py and articles.py. Edit those, not this.\nexport const KNOWLEDGE = ' + json.dumps(know, ensure_ascii=False) + ';\n')

# ------------------------------------------------ sitemap and redirects
pr = lambda u: '1.0' if u == '' else '0.8' if '/' not in u else '0.6'
LOCS = [(u, u, u or 'index') for u in URLS if u != 'privacy'] + [(f'{c}/{u}', u, u or 'index') for c, *_ in i18n.OTHERS for u in URLS if (u or 'index') in TR]
save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(f'  <url><loc>https://lordsgym.in/{loc}</loc>{i18n.alternates(u).replace("<link ", "<xhtml:link ").replace(chr(34) + ">", chr(34) + "/>") if n in TR else ""}<lastmod>{UPDATED}</lastmod><priority>{pr(u)}</priority></url>\n' for loc, u, n in LOCS) + '</urlset>\n')
OLD = {'about': '/plan', 'our-coach': '/#coach', 'services': '/training#services', 'one-to-one-personal-training': '/personal-training', 'alternate-day-personal-training': '/personal-training', 'full-month-personal-training': '/personal-training', 'muscle-building': '/strength-training', 'body-recomposition': '/learn/body-fat-percentage-vs-body-weight', 'fitness-basics': '/beginner-fitness', 'return-to-fitness': '/beginner-fitness', 'fat-loss': '/weight-management', 'fitness-assessments': '/plan', 'nutrition-habits': '/nutrition-coaching', 'food-basics': '/learn/indian-diet-plan-for-weight-loss', 'food-label-reading': '/learn/how-to-read-nutrition-labels', 'meal-planning': '/learn/indian-diet-plan-for-weight-loss', 'vegetarian-nutrition': '/learn/protein-sources-in-indian-food', 'non-vegetarian-nutrition': '/learn/protein-sources-in-indian-food', 'lifestyle-management': '/lifestyle', 'lifestyle-support': '/lifestyle', 'metabolic-health': '/wellness#also', 'diabetes-fitness-support': '/learn/exercise-for-type-2-diabetes', 'insulin-resistance-support': '/wellness#sugar', 'thyroid-fitness-support': '/learn/weight-loss-with-hypothyroidism', 'hypertension-fitness-support': '/learn/exercise-with-high-blood-pressure', 'weight-regain': '/learn/weight-loss-not-happening', 'obesity-support': '/wellness#weight', 'abdominal-fat': '/learn/reduce-belly-fat-naturally', 'pcos-fitness-support': '/learn/exercise-for-pcos', 'menopause-fitness': '/wellness#menopause', 'fatty-liver-fitness-support': '/learn/exercise-for-fatty-liver', 'cholesterol-fitness-support': '/wellness#also', 'low-muscle-mass': '/learn/why-muscle-mass-matters-with-age', 'sedentary-lifestyle': '/learn/fitness-routine-for-busy-professionals', 'sleep-stress-recovery': '/learn/sleep-and-weight-management', 'faqs': '/visit#faq', 'contact': '/visit', 'privacy-policy': '/privacy', 'terms': '/privacy'}
assert not [k for k in OLD if k in DOCS], 'an old address would hide a real page'
assert not [r[0] for rows in TIPS.values() for r in rows if r[0].split('#')[0][:-5] not in DOCS], 'a suggestion leads nowhere'
assert not [k for k in TIPS if k not in DOCS]
save('img/badge.svg', INTRO.badge())
with open(OUT + '_headers', encoding='utf-8') as f: _h = f.read()
save('_headers', re.sub(r"'sha256-[^']+'", "'sha256-" + base64.b64encode(hashlib.sha256(INTRO.SCRIPT.encode()).digest()).decode() + "'", _h))   # the browser runs only this one inline script
save('_redirects', "# Old lordsgym.in addresses, each sent to its closest new page. Eight service pages and the Knowledge Hub keep their old address.\n# Read by both Cloudflare and Netlify.\n" + ''.join(f'/{k} {v} 301\n' for k, v in OLD.items()))
print(len(URLS), 'English pages,', len(TR) * len(i18n.OTHERS), 'translated,', len(OLD), 'redirects')
for c, m in words.items():
    if m: print(f'  {c}: {len(m)} pieces of text not translated yet, for example: {next(iter(m))[:80]!r}')
