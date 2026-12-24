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
OUT = os.path.join(HERE, '..', '..', 'site', '')
CUR = ' aria-current="page"'
def save(name, text):
    os.makedirs(os.path.dirname(OUT + name), exist_ok=True)
    with open(OUT + name, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
def wa(t): return 'https://wa.me/916305814045?text=' + U.quote(t)
MAP = 'https://www.google.com/maps/search/?api=1&amp;query=LORDS+GYM+Alkapuri+Nagole+Hyderabad'
HELLO = "Hello Lord's Gym, "
USP = "Nagole's Transformation Centre"
UPDATED = '2026-12-24'  # shown to Google as the last change; set it when the text changes
PAGES = [('wellness', 'Wellness', 'magenta', 'wellness'), ('training', 'Training', 'charcoal', 'training'), ('plan', 'The plan', 'gold', 'plan'), ('learn', 'Learn', 'black', 'knowledge-hub'), ('results', 'Results', 'ivory', 'results'), ('visit', 'Visit', 'cyan', 'visit')]
SVN = {v['slug']: v for v in SV}
SHORT = {'personal-training': 'Personal training', 'gym-membership': 'Gym membership', 'weight-management': 'Weight management', 'strength-training': 'Strength and muscle', 'nutrition-coaching': 'Nutrition guidance', 'womens-health': "Women's fitness", 'beginner-fitness': 'Beginners', 'programmes': 'Transformation programmes'}
URLS = []
def plain(x): return html.unescape(re.sub('<[^>]+>', '', x))
def ld(o): return '\n<script type="application/ld+json">' + json.dumps(dict({'@context': 'https://schema.org'}, **o), ensure_ascii=False) + '</script>'
def faq_ld(qs): return ld({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in qs]})
def crumbs(*c): return ld({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': 'https://lordsgym.in/' + u} for i, (n, u) in enumerate(c)]})
LD = json.dumps({"@context": "https://schema.org", "@type": "ExerciseGym", "name": "Lord's Gym", "url": "https://lordsgym.in/", "logo": "https://lordsgym.in/img/logo.png", "image": "https://lordsgym.in/img/og.jpg", "slogan": USP, "alternateName": ["LORD'S GYM Nagole", "Lords Gym Nagole", USP],
  "telephone": "+91-6305814045", "address": {"@type": "PostalAddress", "streetAddress": "3rd Floor, Above Silver Plate Multi Cuisine Restaurant, Opposite Nakshatra Hospitals, Sainagar Road 1, Alkapuri, Nagole, LB Nagar", "addressLocality": "Hyderabad", "addressRegion": "Telangana", "postalCode": "500068", "addressCountry": "IN"},
  "areaServed": ["Nagole", "Alkapuri", "Sai Nagar", "LB Nagar", "Mansoorabad", "Rocktown Colony", "Kothapet", "Hyderabad"],
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "opens": "06:30", "closes": "11:30"}, {"@type": "OpeningHoursSpecification", "opens": "16:30", "closes": "22:00"}],
  "founder": {"@type": "Person", "name": "M. Vamshi Krishna", "jobTitle": "Certified Personal Trainer, Diploma in Dietetics"}, "sameAs": ["https://www.instagram.com/lords_gym/"]}, ensure_ascii=False)
def page(name, title, desc, first, body, robots='index, follow, max-image-preview:large', ld_=False, pid=None, extra=''):
    nested = '/' in name; path = '' if name == 'index' else name; pid = pid or next((i for i, _, _, f in PAGES if f == name), name)
    if robots.startswith('index'): URLS.append(path)
    items = ''.join(f'<li><a href="{f}.html"{CUR if i == pid else ""}>{t}</a></li>' for i, t, _, f in PAGES)
    menu = ''.join(f'<a href="{u}.html" data-field="{f}"{CUR if i == pid else ""}>{t}</a>' for i, t, f, u in PAGES)
    gym = '\n<script type="application/ld+json">' + LD + '</script>' if ld_ else ''
    doc = f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="https://lordsgym.in/{path}">
<meta name="theme-color" content="{dict(navy='#0b1233', magenta='#c2007a', black='#0a0a0c', charcoal='#1b1c21', gold='#c49e60', ivory='#f6efe1', cyan='#12d0f2')[first]}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Lord's Gym"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://lordsgym.in/{path}"><meta property="og:image" content="https://lordsgym.in/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/favicon.png" type="image/png">
<link rel="preload" href="fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/cursors.css"><link rel="stylesheet" href="css/site.css">
<script>document.documentElement.classList.add('js')</script>{gym}{extra}
</head>
<body data-page="{pid}" data-cursor="dumbbell">
<a class="skip" href="#main">Skip to content</a>
<header class="nav top" data-on="{first}">
  <a class="brand" href="index.html"><i class="mk"></i><span>Lord's Gym<small>{USP}</small></span></a>
  <nav aria-label="Pages"><ul>{items}</ul></nav>
  <a class="btn nav-wa" href="{wa("Hello Lord's Gym, I have a question about joining.")}" target="_blank" rel="noopener">WhatsApp</a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span>Menu</span></button>
</header>
<div id="menu" hidden><span></span>{menu}<a class="menu-call" href="tel:+916305814045">Call 63058 14045</a></div>
<main id="main">
{body.strip()}
</main>
<footer class="foot" data-field="black" data-cursor="plate">
  <div class="foot-brand"><img src="img/disc-hub.webp" alt="Lord's Gym logo: a fist lifting a dumbbell" width="618" height="618" loading="lazy"><p>Nagole's Transformation Centre</p></div>
  <div class="foot-grid">
    <div><h2>Lord's Gym, Nagole</h2><p>3rd Floor, above Silver Plate Multi Cuisine Restaurant, opposite Nakshatra Hospitals, Sainagar Road 1, Alkapuri, Nagole, LB Nagar, Hyderabad 500068</p><ul><li><a href="tel:+916305814045">63058 14045</a></li><li><a href="tel:+916301204045">63012 04045</a></li><li><a href="{MAP}" target="_blank" rel="noopener">Directions</a></li><li><a href="https://www.instagram.com/lords_gym/" target="_blank" rel="noopener">Instagram @lords_gym</a></li></ul></div>
    <div><h2>Train</h2><ul>{''.join(f'<li><a href="{k}.html">{v}</a></li>' for k, v in SHORT.items())}</ul></div>
    <div><h2>Read</h2><ul>{''.join(f'<li><a href="learn/{k}.html">{BY[k]["t"]}</a></li>' for k in ('can-you-eat-rice-during-weight-loss', 'reduce-belly-fat-naturally', 'exercise-for-type-2-diabetes', 'exercise-for-pcos', 'strength-training-for-women'))}<li><a href="knowledge-hub.html">All {len(A)} articles</a></li></ul></div>
    <div><h2>Strong body. Strong mind. Strong life.</h2><p class="soft">Lord's Gym is a fitness and nutrition coaching centre, not a medical clinic. We do not diagnose, treat or cure any condition. If you have one, check with your doctor before you start or change an exercise routine.</p></div>
  </div>
  <div class="foot-end small soft"><p>© Lord's Gym. One life, live fit.</p><p><a href="privacy.html">Privacy and credits</a></p></div>
</footer>
<script src="js/site.js" defer></script>
</body>
</html>
'''
    if nested: doc = re.sub(r'(\b(?:href|src)=")(?!https?:|tel:|#|mailto:|data:)([^"]+")', r'\1../\2', doc)
    save(name + '.html', doc)
ARROW = '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M6 20h26M22 9l11 11-11 11" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PEEK = dict(wellness='door-figure', training='stage-statue', plan='plate', learn='disc-food', results='plate', visit='disc')
FILE = {i: f for i, _, _, f in PAGES}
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
tabs = [('wellness', 'magenta', 'Wellness', 'Sugar, thyroid, weight, BP'), ('training', 'charcoal', 'Training', 'Fat loss, muscle, first steps'), ('plan', 'gold', 'The plan', 'Five steps, on repeat'), ('learn', 'black', 'Learn', f'{len(A)} straight answers'), ('results', 'ivory', 'Results', 'Members, before and after'), ('visit', 'cyan', 'Visit', 'Above Silver Plate, Nagole')]
ASK = ['can-you-eat-rice-during-weight-loss', 'weight-loss-not-happening', 'exercise-for-type-2-diabetes', 'how-to-start-going-to-the-gym', 'why-muscle-mass-matters-with-age']
page('index', f"Gym in Nagole, Hyderabad | LORD'S GYM, {USP}", "Looking for a gym in Nagole? Strength training, personal coaching, weight management and practical nutrition guidance at LORD'S GYM, Nagole's Transformation Centre, near Alkapuri and LB Nagar.", 'navy', f"""
<section class="home chapter" data-field="navy" data-cursor="dumbbell">
  <div class="home-copy">
    <h1 class="hero-h">{L("Nagole's", "Transformation", "Centre")}</h1>
    <p class="lead">It takes two plates: the one you lift and the one you eat from. At Lord's Gym, one coach plans both.</p>
    <div class="actions"><a class="btn btn-gold" href="{wa("Hello Lord's Gym, I would like to know more about joining.")}" target="_blank" rel="noopener">Ask on WhatsApp</a><a class="link" href="#start">Find your starting point</a></div>
  </div>
  <div class="disc" data-disc data-cursor="plate"><div class="disc-in">
    <img class="iron" src="img/disc-iron.webp" alt="A gold and black weight plate engraved Nagole's Transformation Centre. Half of it is replaced by a brass thali of rice, dal, paneer, potato and egg curry, with the Lord's Gym logo as the hub" width="1160" height="1160" fetchpriority="high">
    <div class="half"><img src="img/disc-food.webp" alt="" width="1299" height="1299" fetchpriority="high"></div>
    <img class="rod" src="img/disc-bar.webp" alt="" width="128" height="1493">
    <img class="hub" src="img/disc-hub.webp" alt="" width="618" height="618">
  </div></div>
  <nav class="tabs" aria-label="Start here">{''.join(f'<a href="{FILE[i]}.html" data-field="{f}"><b>{t}</b><span>{s}</span></a>' for i, f, t, s in tabs)}</nav>
</section>
<section id="start" data-field="ivory" data-cursor="heart">
  <div class="doors-head"><h2 class="head" data-in>What brings you here?</h2><p class="lead soft" data-in>Lord's Gym is a gym and a wellness centre in Nagole, Hyderabad. Two kinds of people climb our stairs. Both get the same coach.</p></div>
  <div class="doors">
    <a class="door" href="training.html" data-field="black" data-cursor="kettlebell"><img class="door-photo" src="img/gym-turf.webp" alt="The floor at Lord's Gym: wooden boards, a turf lane, machines and treadmills" width="1060" height="596" loading="lazy"><i class="shade"></i><h3 class="sub">I want to get stronger</h3><p>Fat loss, muscle, or your first day in any gym.</p><span class="link">Go to training</span></a>
    <a class="door" href="wellness.html" data-field="magenta" data-cursor="heart"><img class="door-body" src="img/door-figure.webp" alt="" width="800" height="1200" loading="lazy"><h3 class="sub">My report worried me</h3><p>Sugar, thyroid, blood pressure, PCOS, weight.</p><span class="link">Go to wellness</span></a>
  </div>
</section>
<section class="coach" id="coach" data-field="navy" data-cursor="plate">
  <div class="coach-plate l"><img src="img/plate.webp" data-roll="1" alt="" width="1160" height="1160" loading="lazy"></div>
  <div class="coach-plate r"><img src="img/disc-food.webp" data-roll="-1" alt="" width="1299" height="1299" loading="lazy"></div>
  <div class="coach-copy">
    <h2 class="head" data-in>{L("One coach,", "both plates")}</h2>
    <p class="lead" data-in>M. Vamshi Krishna plans your workout and talks through your meals, so the two never pull in different directions. Members call him Coach Krishna.</p>
    <dl class="two" data-in><div><dt>Certified personal trainer</dt><dd>The plate you lift</dd></div><div><dt>Diploma in dietetics</dt><dd>The plate you eat from</dd></div></dl>
    <p class="soft" style="margin-top:28px" data-in>Before Lord's, he was a fitness consultant with HealthifyMe.</p>
  </div>
</section>
<section class="motto pad" data-field="ivory" data-cursor="arm">
  <div><h2 class="head" data-in>{L("From destruction", "to direction")}</h2><p class="lead" data-in>That is what we mean by Nagole's Transformation Centre. No crash diets, no punishment workouts. A direction, and a coach who checks that you are still on it.</p><p data-in><a class="link" href="results.html">Meet the members</a></p></div>
  <figure data-in><div class="compare"><img class="c-before" src="img/t3-before.jpg" alt="A Lord's Gym member before coaching" width="480" height="1159" loading="lazy"><img class="c-after" src="img/t3-after.jpg" alt="The same member after coaching" width="480" height="1159" loading="lazy"><b>Before</b><b>After</b><i class="grip"></i><input type="range" min="4" max="96" value="50" aria-label="Slide between before and after"></div><figcaption class="small soft" style="margin-top:12px">A Lord's member. Results differ from person to person.</figcaption></figure>
</section>
<section class="also pad" data-field="black" data-cursor="apple">
  <div><h2 class="head" data-in>{L("Asked on", "the stairs")}</h2><p class="lead" style="margin-top:26px" data-in>The questions people bring up between the second floor and the third. We wrote the answers down.</p><p style="margin-top:30px" data-in><a class="link" href="knowledge-hub.html">All {len(A)} answers</a></p></div>
  <ul>{''.join(f'<li data-in><a href="learn/{k}.html">{BY[k]["t"]}</a></li>' for k in ASK)}</ul>
</section>""" + nxt('wellness', 'magenta', 'First plate: wellness', 'Your doctor gave you a report. Here is what we would do with it.'), ld_=True)

# -------------------------------------------------------------- wellness
C = [
 ('sugar', 'High sugar', 'Diabetes and prediabetes', 'quads glutes hams lats', 'thighs, glutes and back', 'Working muscle takes sugar out of the blood. These are the biggest muscles you own, so they take the most.', 'Rice stays. What changes is how much, and what sits beside it.', 'When do you take your tablets or insulin?', 'exercise-for-type-2-diabetes'),
 ('thyroid', 'Slow thyroid', 'Hypothyroidism', 'shoulders hips glutes quads', 'shoulders, hips and thighs', 'A slow thyroid weakens the muscles nearest the trunk first: the ones for stairs, chairs and high shelves. We start light and rest longer.', 'Regular meals with enough protein, fitted around your tablet the way your doctor told you.', 'When was your last thyroid test?', 'weight-loss-with-hypothyroidism'),
 ('weight', 'Weight', 'Overweight and obesity', 'quads glutes chest shoulders abs lats', 'every big muscle, front and back', 'Lifting tells your body to keep its muscle and spend the fat while the weight comes down. More muscle working means more used in every session.', 'No crash diet. Home food, looked at honestly.', 'What happened the last time you lost weight?', 'weight-loss-not-happening'),
 ('bp', 'Blood pressure', 'Hypertension', 'quads forearms calves', 'thighs, grip and calves', 'In a 2023 review of 270 trials, still holds like the wall sit lowered resting pressure the most. We add walking, and teach you never to hold your breath.', 'Salt first: pickles, papad and packets, before we touch anything else.', 'What was your last reading, and when?', 'exercise-with-high-blood-pressure'),
 ('pcos', 'PCOS', 'PCOS and PCOD', 'glutes hams quads abs sides', 'hips, thighs and waist', 'The international guideline asks for strength work on two separate days a week, plus walking or cardio. We spend those two days on the big lower-body lifts.', 'Protein and fibre in each meal, and no banned foods.', 'What have you already tried, and what made you stop?', 'exercise-for-pcos'),
 ('liver', 'Fatty liver', 'Fatty liver', 'calves hams glutes', 'the walking muscles: calves, hamstrings and glutes', 'About 150 minutes a week of brisk walking or cycling can bring liver fat down, even when the scale hardly moves. These muscles carry you through it.', 'Fewer sweet drinks and fried snacks, more dal and vegetables.', 'Do you have your latest scan or liver test?', 'exercise-for-fatty-liver'),
 ('menopause', 'Menopause', 'Menopause and midlife', 'hips glutes lowerback upperback', 'hips, glutes and the whole back', 'Bone gets stronger where it is loaded, and after menopause the hips and spine are where losing it matters most. So that is where the weight goes, slowly.', 'Enough protein, and calcium from curd, milk and ragi.', 'Have you ever broken a bone?', 'strength-training-for-women'),
 ('muscle', 'Weak muscles', 'Low muscle mass', 'quads glutes forearms', 'thighs, glutes and grip', 'Doctors check for muscle loss by timing how fast you rise from a chair and how hard you can grip. So we train exactly that.', 'Protein through the day: dal, eggs, curd, chicken or soya.', 'Can you stand up from a chair without using your hands?', 'why-muscle-mass-matters-with-age')]
tabsw = ''.join(f'<button class="chip" type="button" role="tab" id="tab-{i}" data-id="{i}" aria-controls="p-{i}" aria-selected="{"true" if k == 0 else "false"}">{b}</button>' for k, (i, b, *_ ) in enumerate(C))
panels = ''.join(f'''<article class="cond" role="tabpanel" id="p-{i}" aria-labelledby="tab-{i}" data-muscles="{m}"{"" if k == 0 else " hidden"}><h2 class="sub">{t}</h2><dl><div><dt>Muscles we would start with: {mn}</dt><dd>{why}</dd></div><div><dt>On the other plate</dt><dd>{food}</dd></div><div><dt>Coach Krishna will ask</dt><dd>“{q}”</dd></div></dl><a class="btn" href="{wa(f"Hello Coach Krishna, I would like to talk about training with {t.lower() if t not in ('PCOS and PCOD',) else t}.")}" target="_blank" rel="noopener">Give him your answer</a><p class="more"><a class="link" href="learn/{art}.html">Read more on this</a></p></article>''' for k, (i, b, t, m, mn, why, food, q, art) in enumerate(C))
also = [('Cholesterol', 'high cholesterol'), ('Insulin resistance', 'insulin resistance'), ('PMS', 'PMS'), ('Sleep and stress', 'sleep and stress'), ('Ten hours at a desk', 'sitting at a desk all day'), ('A long break from exercise', 'starting again after a long break')]
page('wellness', "Diabetes, Thyroid, PCOS, BP Fitness Support in Nagole | LORD'S GYM", "Fitness and lifestyle support in Nagole, Hyderabad for diabetes, thyroid conditions, PCOS, hypertension, obesity, fatty liver and metabolic health, alongside your doctor's care.", 'magenta', f'''
<section class="well picker chapter" data-field="magenta" data-cursor="heart">
  <div class="well-copy"><h1 class="hero-h">{L("Your report", "has a workout")}</h1><p class="lead">Pick what your doctor wrote down. We'll show you the muscles we would start with.</p><div class="chips" role="tablist" aria-label="Health concerns">{tabsw}</div></div>
  <div class="stage" data-stage="figure"><img src="img/fig-sugar.webp" alt="An anatomical figure in dark metal with the thighs, glutes and back muscles picked out in gold" width="640" height="980" fetchpriority="high"></div>
  <div class="well-panel">{panels}</div>
  <p class="well-note small">Training supports your doctor's treatment. It does not replace it, and what suits you depends on your own health.</p>
</section>
<section class="careful pad" data-field="ivory" data-cursor="heart">
  <h2 class="head" data-in>{L("Your doctor", "stays in charge")}</h2>
  <div data-in><h3 class="sub">What we do</h3><ul class="ticks"><li>Plan exercise inside the limits your doctor sets</li><li>Teach you what your own kitchen can do</li><li>Track strength, stamina and attendance, not only weight</li></ul></div>
  <div data-in><h3 class="sub">What we never do</h3><ul class="ticks nots"><li>Tell you to stop or change a medicine</li><li>Diagnose you, or read your reports for you</li><li>Promise a cure, or a number by a date</li></ul></div>
  <p class="soft wide" data-in>Tell your doctor you are planning to start, and tell us what they say. If you feel chest pain, dizziness or unusual breathlessness while training, stop and get medical help.</p>
</section>
<section class="also pad" id="also" data-field="navy" data-cursor="apple">
  <div><h2 class="head" data-in>{L("Not on", "the list?")}</h2><p class="lead" style="margin-top:26px" data-in>We coach for these too. Tap one to ask about it.</p><p class="soft" style="margin-top:22px;max-width:46ch" data-in>Physical activity supports metabolic health at any age, and it is a large part of healthy ageing. If yours is a sedentary lifestyle, starting small still counts. For obesity management, metabolic health and better body composition, the improvement comes from a fitness programme you can repeat.</p></div>
  <ul>{''.join(f'<li data-in><a href="{wa(HELLO + "I would like to ask about coaching for " + q + ".")}" target="_blank" rel="noopener">{t}</a></li>' for t, q in also)}</ul>
</section>''' + nxt('training', 'charcoal', 'Second plate: training', 'What the third floor looks like, and what you would do there.'))

# -------------------------------------------------------------- training
G = [('Start from zero', 'Never touched a barbell? Good. No bad habits to undo. You begin with the movements, not the weights.', 'start as a beginner'), ('Lose fat', 'Strength work for the big muscles, cardio you can keep up, and food you will not quit by Friday.', 'lose fat'), ('Build muscle', 'One more rep or a little more weight than last time, written down. Then dinner. Then sleep.', 'build muscle')]
page('training', "Gym & Fitness Services in Nagole | Strength, Cardio, Personal Training | LORD'S GYM", "Gym membership, personal training, weight management, strength and cardio training, functional fitness and nutrition guidance at LORD'S GYM in Alkapuri, Nagole.", 'charcoal', f'''
<section class="climb chapter" data-field="charcoal" data-cursor="kettlebell">
  <div class="climb-copy"><h1 class="hero-h">{L("Take the stairs.", "Then lift.")}</h1><p class="lead">We're on the third floor in Alkapuri: wooden boards, a turf lane, free weights, machines, and a coach who fixes your form before he adds weight.</p><div class="actions"><a class="btn btn-gold" href="{wa("Hello Lord's Gym, I would like to come and see the gym.")}" target="_blank" rel="noopener">Ask to see the floor</a></div></div>
  <div class="climb-photo"><img src="img/gym-turf.webp" alt="Inside Lord's Gym: a long wooden floor, green turf along the side, treadmills by the window and navy walls" width="1060" height="596" fetchpriority="high"></div>
</section>
<section class="goals" data-field="black" data-cursor="arm">
  <div class="goals-hold">
    <div class="goal-list"><p class="q">What are you training for?</p>{''.join(f'<article class="goal{" on" if k == 0 else ""}"><h2 class="head">{t}</h2><p class="lead">{p}</p><a class="link" href="{wa(HELLO + "I want to " + q + ". How do I start?")}" target="_blank" rel="noopener">Ask how to start</a></article>' for k, (t, p, q) in enumerate(G))}</div>
    <div class="stage" data-stage="statues" data-models="statue-front,statue-muscular,statue-biceps"><img src="img/stage-statue.webp" alt="A gold statue of an athlete that turns as you scroll" width="800" height="1000" loading="lazy"></div>
  </div>
</section>
<section class="levels pad" data-field="ivory" data-cursor="stopwatch">
  <div class="level-top"><h2 class="head" data-in>{L("How much", "coaching?")}</h2><p class="lead soft" data-in>Start small if you like. You can always add more.</p></div>
  <div class="level-row">{''.join(f'<div class="level" data-in><i><img src="img/{im}.webp" data-roll="{r}" alt="" width="900" height="900" loading="lazy"></i><h3>{t}</h3><p>{p}</p></div>' for t, p, im, r in (('Gym membership', 'The whole floor, at your own pace.', 'plate-s', .6), ('Alternate-day training', 'Coached every other day, practice in between.', 'plate-s', .8), ('Full-month training', "A trainer beside your routine all month.", 'plate-s', 1), ('One-to-one', 'All the attention, on your technique, your plan and your goal.', 'plate-s', 1.2)))}</div>
  <p data-in><a class="btn" href="{wa("Hello Lord's Gym, please send me your current membership and personal training plans.")}" target="_blank" rel="noopener">Ask for current plans</a></p>
</section>
<section class="also pad" id="services" data-field="navy" data-cursor="kettlebell">
  <div><h2 class="head" data-in>{L("Pick your", "reason")}</h2><p class="lead" style="margin-top:26px" data-in>Each one has its own page, with the honest version of what it involves.</p><p class="soft" style="margin-top:22px;max-width:46ch" data-in>On the floor you will also find cardiovascular training on treadmills and cycles, endurance and stamina workouts, functional training on the turf, core strengthening, mobility and flexibility exercises, and full body fitness conditioning. People come for it from Nagole, LB Nagar and across Hyderabad.</p></div>
  <ul>{''.join(f'<li data-in><a href="{k}.html">{v}</a></li>' for k, v in SHORT.items())}</ul>
</section>''' + nxt('plan', 'gold', 'Third plate: the plan', 'Lifting is the easy part. This is how you keep coming back.'))

# ------------------------------------------------------------------ plan
S = [('Assess', 'Your goal, your history, your reports, your week. We write down where you start.'), ('Plan', 'A routine and a way of eating that fit your job, your kitchen and your knees.'), ('Train', 'Technique first. Then weight, a little at a time.'), ('Track', 'Attendance, strength, measurements. The weighing scale gets one vote, not all of them.'), ('Improve', 'We keep what worked, change what did not, and go round again.')]
F = [('Rice', 'There are two heaps of rice on this plate. Keep one. Give the other heap\'s place to dal or a vegetable.', 62.6, 28.3, 27, 27), ('Dal', 'Protein you already cook. Ask for a second katori of this before a second helping of rice.', 82.2, 45.2, 25, 25), ('Egg curry', 'Three eggs, about 18 grams of protein. The eggs are fine. The oil floating on top is the part to watch.', 28.0, 72.6, 29, 29), ('Paneer', 'Good vegetarian protein, and rich with it. One small katori goes a long way.', 52.8, 82.6, 25, 25), ('Potato curry', 'Potato behaves more like rice than like a vegetable. Count it with the rice.', 75.6, 71.5, 25, 25), ('Cucumber', 'The smallest thing on the plate, and it should be the biggest. Vegetables and fruit are meant to cover about half.', 88.0, 61.3, 14, 15), ('Poori', 'Sunday food, and very good Sunday food. On other days, jowar or wheat roti does the same job without the oil.', 48.5, 52.0, 32, 28), ('Sweet', 'A festival is a festival. Have one, sit down, enjoy it. Not three, standing up.', 16.5, 46.1, 27, 27)]
page('plan', "How We Build Consistency: Workout and Diet Plan | LORD'S GYM, Nagole", "Assess, plan, train, track, improve. How Coach Krishna builds a routine you can keep, and why you do not have to give up rice.", 'gold', f'''
<section class="steady chapter" data-field="gold" data-cursor="plate">
  <div class="steady-plate"><img src="img/plate.webp" data-roll="1.4" alt="" width="1160" height="1160" fetchpriority="high"></div>
  <div><h1 class="hero-h">{L("How we build", "consistency")}</h1><p class="lead">Motivation gets you up the stairs once. This gets you up the stairs in March.</p></div>
</section>
<section class="dial" data-field="ivory" data-cursor="stopwatch">
  <div class="dial-hold">
    <h2 class="head">Five steps, on repeat</h2>
    <div class="dial-steps">{''.join(f'<article class="dial-step{" on" if k == 0 else ""}"><h3>{t}</h3><p>{p}</p></article>' for k, (t, p) in enumerate(S))}</div>
    <div class="dial-ring"><img src="img/plate.webp" alt="" width="1160" height="1160" loading="lazy">{''.join(f'<button type="button" class="dial-name{" on" if k == 0 else ""}" style="--i:{k}">{t}</button>' for k, (t, _) in enumerate(S))}</div>
  </div>
</section>
<section class="thali pad" id="food" data-field="navy" data-cursor="spoon">
  <div><h2 class="head" data-in>Keep the rice</h2><p class="lead" data-in>You don't have to give up the food you grew up on. Tap the thali.</p>
    <div class="notes" aria-live="polite">{''.join(f'<div class="note{" on" if k == 0 else ""}"><h3>{t}</h3><p>{p}</p></div>' for k, (t, p, *_ ) in enumerate(F))}</div>
    <p class="small soft">This is everyday food education, not a medical diet. If you have a diagnosed condition, follow your doctor or dietitian first. <a class="link" href="nutrition-coaching.html">How nutrition guidance works</a></p></div>
  <div class="plate-wrap" data-in><img src="img/disc-food.webp" alt="A brass thali seen from above with rice, dal, egg curry, paneer, potato curry, poori, cucumber and rasgulla" width="1299" height="1299" loading="lazy">{''.join(f'<button type="button" class="spot" aria-pressed="{"true" if k == 0 else "false"}" aria-label="{t}" style="--l:{l}%;--t:{tp}%;--w:{w}%;--h:{h or w}%"></button>' for k, (t, p, l, tp, w, h) in enumerate(F))}</div>
</section>''' + nxt('learn', 'black', 'Fourth plate: learn', 'Rice, belly fat, protein, sugar. Straight answers, no miracle claims.'))

# --------------------------------------------------------------- results
M = [('t3', 'Weight management'), ('t2', 'Weight management'), ('t5', 'Weight management'), ('t6', 'Muscle development'), ('t1', 'Lean muscle')]
V = [('A working IT professional', "Lord's member", 'My health took a hit from a hectic schedule. Coach Krishna guided me through stretching, strength training and a lean muscle-building plan.'), ('A homeopathy doctor', "Lord's member", 'A busy lifestyle made consistent workouts and a proper diet hard. Health Coach Krishna\'s guidance has been transformative.'), ('A medical professor', "Lord's member", 'His guidance in workouts and nutrition helped me sculpt my body exactly the way I envisioned. He was always available to clarify doubts.'), ('A businessman', "Lord's member", 'I wanted to look like myself, only fit. He made it wow.')]
chev = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M{"15 4 7 12l8 8" if d < 0 else "9 4l8 8-8 8"}" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
page('results', "Body Transformation Results in Nagole | LORD'S GYM Reviews", "Real members of Lord's Gym in Nagole, before and after coaching with M. Vamshi Krishna, and what they say about it.", 'ivory', f'''
<section class="motto-hero chapter" data-field="ivory" data-cursor="arm">
  <h1 class="hero-h">{L("From destruction", "to direction")}</h1>
  <div class="members">
    <div data-in><p class="lead">Nagole's Transformation Centre, in people. These members kept climbing the stairs. Drag the logo across each photo.</p><div class="thumbs">{''.join(f'<button type="button" class="thumb" data-id="{i}" data-cap="{c}" aria-pressed="{"true" if k == 0 else "false"}" aria-label="Member {k + 1}: {c}"><img src="img/{i}-after.jpg" alt="" width="480" height="1100" loading="lazy"></button>' for k, (i, c) in enumerate(M))}</div><p class="small soft">Results differ with health, routine and attendance.</p></div>
    <figure data-in><div class="compare"><img class="c-before" src="img/t3-before.jpg" alt="Member before coaching" width="480" height="1159"><img class="c-after" src="img/t3-after.jpg" alt="Member after coaching" width="480" height="1159"><b>Before</b><b>After</b><i class="grip"></i><input type="range" min="4" max="96" value="50" aria-label="Slide between before and after"></div><figcaption class="member-cap">Weight management</figcaption></figure>
  </div>
</section>
<section class="voices" data-field="navy" data-cursor="heart">
  <h2 class="vh">What members say</h2>
  {''.join(f'<article class="voice"{"" if k == 0 else " hidden"}><div class="who"><b>{n}</b><span>{r}</span></div><blockquote class="said"><p>“{q}”</p></blockquote></article>' for k, (n, r, q) in enumerate(V))}
  <div class="voice-nav"><button class="round" type="button" data-prev aria-label="Previous member">{chev(-1)}</button><button class="round" type="button" data-next aria-label="Next member">{chev(1)}</button><span data-count></span></div>
</section>
<section class="honest pad" data-field="gold" data-cursor="stopwatch">
  <h2 class="head" data-in>{L("We won't promise", "you a number")}</h2>
  <div data-in><p class="lead">Nobody can honestly tell you how many kilos you will lose by a date. Your health, sleep, food and attendance decide that. What we can give you is a plan, a coach and a straight answer.</p><p style="margin-top:26px"><a class="link" href="https://www.instagram.com/lords_gym/" target="_blank" rel="noopener">More members on Instagram</a></p></div>
</section>''' + nxt('visit', 'cyan', 'Last plate: the stairs', 'You have read enough. Come and see it.'))

# ----------------------------------------------------------------- visit
Q = [('What are the gym timings?', 'Mornings 6:30 to 11:30, evenings 4:30 to 10:00. If you are coming a long way, call first on 63058 14045.'), ('Where exactly is it?', 'Third floor, above Silver Plate Multi Cuisine Restaurant and opposite Nakshatra Hospitals, on Sainagar Road No. 1, Alkapuri, Nagole. From Nagole Metro Station, open the map link and follow it to Nakshatra Hospitals, then look up.'), ('What are the gym fees?', 'It depends on the length of the plan and how much coaching you want. Ask on WhatsApp for current gym membership fees, or come up and see the floor first. <a class="link" href="gym-membership.html">More on membership</a>.'), ('Do I need experience?', 'No. Beginners start with basic movements and learn the equipment step by step.'), ('Is it only for bodybuilders?', 'No. People come to get stronger, lose weight, look after a health condition or simply move more.'), ('Can women join?', 'Yes. Message us and we will go through timings and training preferences with you. It is not a women-only gym.'), ('I have diabetes or a thyroid condition. Can I join?', 'Many people with these conditions can exercise with the right plan. Ask your doctor first, then tell us what they said.'), ('How do I find the best gym in Nagole for me?', 'Visit two or three: the big fitness club, the small fitness studio and your local gym, affordable and not. Go at the hour you would really train. See how crowded it is, whether anyone corrects a beginner, and whether you would want to come back. Then choose. We are happy to be compared.'), ('Nagole lo best gym edi?', 'Meeru roju velle gym ye best gym. Okasari vachi chudandi, coach tho matladandi, taruvatha decide cheyyandi.')]
page('visit', "Contact LORD'S GYM | Gym in Nagole near Nakshatra Hospitals", "Contact LORD'S GYM in Nagole: gym timings, contact number, directions and first-visit booking. 3rd floor above Silver Plate, opposite Nakshatra Hospitals, Sainagar Road 1, Alkapuri.", 'cyan', f"""
<section class="above chapter" data-field="cyan" data-cursor="pin">
  <div><h1 class="hero-h">{L("Above", "Silver Plate")}</h1><p class="lead">Nagole's Transformation Centre is on the third floor, opposite Nakshatra Hospitals, Sainagar Road 1, Alkapuri. If you can smell lunch, you are close.</p><p class="status" data-status>Open mornings and evenings</p><p class="hours">6:30 to 11:30 am, 4:30 to 10:00 pm</p><div class="actions"><a class="btn" href="{MAP}" target="_blank" rel="noopener">Get directions</a><a class="link" href="tel:+916305814045">Call 63058 14045</a></div></div>
  <div class="disc" data-disc data-cursor="plate"><div class="disc-in"><img class="iron" src="img/disc-iron.webp" alt="" width="1160" height="1160"><div class="half"><img src="img/disc-food.webp" alt="" width="1299" height="1299"></div><img class="rod" src="img/disc-bar.webp" alt="" width="128" height="1493"><img class="hub" src="img/disc-hub.webp" alt="Lord's Gym logo" width="618" height="618"></div></div>
</section>
<section class="meet pad" data-field="ivory" data-cursor="dumbbell">
  <div><h2 class="head" data-in>{L("Your first", "visit")}</h2><p class="lead" data-in>You'll meet Coach Krishna, look around, and talk about what you want. Then you decide.</p><h3 class="sub" data-in>Bring</h3><ul class="ticks" style="margin-top:20px" data-in><li>Shoes you can move in</li><li>A bottle of water</li><li>Any report your doctor gave you</li></ul></div>
  <form class="book" id="book" novalidate data-in>
    <label><span>Your name</span><input id="book-name" name="name" autocomplete="given-name" required></label>
    <fieldset><legend>I want to</legend><div class="opts">{''.join(f'<label><input type="radio" name="goal" value="{v}"{" checked" if k == 0 else ""}><span>{t}</span></label>' for k, (v, t) in enumerate((('lose fat', 'Lose fat'), ('build muscle', 'Build muscle'), ('start as a beginner', 'Start from zero'), ('train with a health condition', 'Train with a health condition'), ('look around', 'Just look around'))))}</div></fieldset>
    <fieldset><legend>I can come in the</legend><div class="opts"><label><input type="radio" name="time" value="morning (6:30 to 11:30 am)" checked><span>Morning</span></label><label><input type="radio" name="time" value="evening (4:30 to 10:00 pm)"><span>Evening</span></label></div></fieldset>
    <div><button class="btn" type="submit">Write it on WhatsApp</button><p class="form-msg" role="status" style="margin-top:14px"></p><p class="small soft">This opens WhatsApp with your message ready. The website stores nothing.</p></div>
  </form>
</section>
<section class="faq pad" id="faq" data-field="navy" data-cursor="stopwatch">
  <div><h2 class="head" data-in>{L("Before", "you ask")}</h2><p class="soft" style="margin-top:28px;max-width:34ch" data-in>{AREA}</p></div>
  <div data-in>{faqs(Q)}</div>
</section>
<section class="next loaded" data-field="magenta" data-cursor="plate">
  <div class="next-link">
    <div class="next-top"><h2 class="head" data-loaded-title>Your bar is loaded</h2><p class="lead" data-loaded-text>All six plates are on. The only thing left is to come up and lift it.</p><p style="margin-top:34px">{wa_btn("Hello Lord's Gym, I have been through your website and I want to come and lift.", "Tell us you're coming")}</p></div><img class="peek peek-visit" src="img/disc.webp" alt="" width="1080" height="1080" loading="lazy">
    <div class="bar" data-bar="done"><div class="bar-plates"></div></div>
  </div>
</section>""", ld_=True, extra=faq_ld(Q))

# -------------------------------------------------------- knowledge hub
FIELD = dict(beginner='cyan', strength='black', food='gold', weight='navy', recovery='charcoal', health='magenta')
GN = dict(GROUPS)
def mins(a): return max(2, round(len(plain(a['short'] + ' '.join(b for _, b in a['body']) + ' '.join(q + x for q, x in a['qa'])).split()) / 190))
def pic(p, cls='', eager=False):
    if p == 'label': return LABEL
    w, h = {'fig': (640, 980), 'gym': (1060, 596), 'pla': (1160, 1160), 'sta': (640, 800)}.get(p[:3], (1211, 806))
    return f'<img src="img/{p}.webp" alt="" width="{w}" height="{h}"{" fetchpriority=" + chr(34) + "high" + chr(34) if eager else " loading=" + chr(34) + "lazy" + chr(34)}>'
def kind(p): return 'cut' if p.startswith(('fig', 'plate', 'stage')) else 'lab' if p == 'label' else 'photo'
HQ = [('What can I learn here?', 'How to start, how to get stronger, what to eat, why the scale lies, how to sleep, and how to train alongside common health conditions.'), ('Is it suitable for complete beginners?', 'Yes. Start with <a class="link" href="learn/how-to-start-going-to-the-gym.html">how to start going to the gym</a>.'), ('Does Lord\'s Gym give medical diet plans?', 'No. We give practical food education. Medical nutrition therapy belongs with a clinical dietitian or your doctor.'), ('Can I rely on these articles for my condition?', 'Use them to ask better questions. They are general education. They do not diagnose, treat or replace your doctor\'s advice.'), ('Can I send you a question?', 'Please do. The good ones become articles.')]
page('knowledge-hub', "Fitness & Nutrition Knowledge Hub | LORD'S GYM Nagole", "Practical fitness and nutrition education from LORD'S GYM, Nagole: Indian food, strength, weight management, sleep, beginner guides and exercise for health conditions.", 'black', f"""
<section class="kh chapter" data-field="black" data-cursor="apple">
  <div class="kh-side"><h1 class="hero-h">{L("Knowledge", "Hub")}</h1><p class="lead">Straight answers to what people ask on the stairs. No miracle claims, no one-size-fits-all shortcuts.</p>
    <label class="find"><span class="vh">Search the articles</span><input id="find" type="search" placeholder="Search: rice, belly fat, PCOS" autocomplete="off"></label>
    <div class="chips" role="group" aria-label="Topics"><button class="chip" type="button" data-g="" aria-pressed="true">Everything</button>{''.join(f'<button class="chip" type="button" data-g="{g}" aria-pressed="false">{n}</button>' for g, n in GROUPS)}</div>
    <p class="soft small" data-found role="status">{len(A)} articles</p></div>
  <ul class="kh-list">{''.join(f'<li data-g="{a["g"]}" data-k="{html.escape((a["t"] + " " + a["seo"] + " " + a["short"] + " " + GN[a["g"]]).lower(), True)}"><a href="learn/{a["slug"]}.html"><span class="th {kind(a["pic"])}">{pic(a["pic"]) if a["pic"] != "label" else "<img src=" + chr(34) + "img/a-snack.webp" + chr(34) + " alt=" + chr(34) + chr(34) + " width=" + chr(34) + "1211" + chr(34) + " height=" + chr(34) + "806" + chr(34) + " loading=" + chr(34) + "lazy" + chr(34) + ">"}</span><b>{a["t"]}</b><small>{GN[a["g"]]}, {mins(a)} min</small></a></li>' for a in A)}</ul>
</section>
<section class="careful pad" data-field="gold" data-cursor="stopwatch">
  <h2 class="head" data-in>{L("Reading is", "the warm-up")}</h2>
  <div data-in><h3 class="sub">Do this with it</h3><ul class="ticks"><li>Pick one goal, not five</li><li>Start with the smallest change on the page</li><li>Repeat it until it is boring</li><li>Review after four weeks, then add the next one</li></ul></div>
  <div data-in><h3 class="sub">Not this</h3><ul class="ticks nots"><li>Change your food, sleep and training on the same Monday</li><li>Use an article in place of your doctor</li><li>Read all {len(A)} and do none</li></ul></div>
</section>
<section class="faq pad" data-field="ivory" data-cursor="heart">
  <h2 class="head" data-in>{L("About", "the hub")}</h2><div data-in>{faqs(HQ)}</div>
</section>""" + nxt('results', 'ivory', 'Fifth plate: results', 'What happens to people who go round the loop a few times.').replace('data-field="ivory" data-cursor="plate" aria-label="Next page"', 'data-field="magenta" data-cursor="plate" aria-label="Next page"') , pid='learn', extra=faq_ld(HQ))

SRC = {'bp': ('Edwards and others, British Journal of Sports Medicine, 2023: exercise and resting blood pressure, 270 trials', 'https://bjsm.bmj.com/content/57/20/1317'), 'thy': ('Hypothyroid Myopathy, StatPearls', 'https://pubmed.ncbi.nlm.nih.gov/30137798/'), 'liv': ('Exercise in the management of fatty liver disease: expert consensus, Sports Medicine, 2023', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10687186'), 'pcos': ('Exercise in the management of PCOS: position statement built on the 2023 international guideline', 'https://vuir.vu.edu.au/48965/1/Exercise_in_the_management_of_polycystic_ovary_syndrome.pdf'), 'dm': ('Physical activity, exercise and diabetes: position statement of the American Diabetes Association, 2016', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6908414'), 'nin': ('Dietary Guidelines for Indians, ICMR-National Institute of Nutrition, Hyderabad, 2024', 'https://www.nin.res.in/dietaryguidelines/pdfjs/locale/DGI24thJune2024fin.pdf'), 'plate': ('My Plate for the Day, ICMR-National Institute of Nutrition', 'https://nin.res.in/downloads/My plate for the day-english-09-10-2023.pdf'), 'sar': ('Sarcopenia: revised European consensus, Age and Ageing, 2019', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6322506'), 'bone': ('LIFTMOR trial: resistance training and bone in postmenopausal women, 2018', 'https://pubmed.ncbi.nlm.nih.gov/28975661/')}
USES = {'exercise-with-high-blood-pressure': ['bp'], 'weight-loss-with-hypothyroidism': ['thy'], 'exercise-for-fatty-liver': ['liv'], 'exercise-for-pcos': ['pcos'], 'exercise-for-type-2-diabetes': ['dm'], 'indian-diet-plan-for-weight-loss': ['nin', 'plate'], 'protein-sources-in-indian-food': ['nin'], 'build-muscle-naturally': ['nin'], 'why-muscle-mass-matters-with-age': ['sar'], 'strength-training-after-40': ['sar'], 'strength-training-for-women': ['bone', 'pcos'], 'can-you-eat-rice-during-weight-loss': ['plate']}
def sheet(a, field, lead, crumb, aside, tail, h1):
    k = kind(a['pic']); body = ''.join(f'<h2>{h}</h2>{b}' for h, b in a['body'])
    return f"""
<section class="art chapter {k}" data-field="{field}" data-cursor="{a.get('cur', 'apple')}">
  <div class="art-copy">{crumb}<h1 class="head">{h1}</h1><p class="lead">{lead}</p></div>
  <div class="art-pic">{pic(a['pic'], eager=True)}</div>
</section>
<section class="read pad" data-field="ivory" data-cursor="dumbbell">
  <div class="prose">{body}<h2>Questions people ask</h2>{faqs(a['qa'])}{tail}</div>
  <aside>{aside}</aside>
</section>"""
def also(title, items, field): return f'<section class="also pad" data-field="{field}" data-cursor="kettlebell"><h2 class="head" data-in>{title}</h2><ul>' + ''.join(f'<li data-in><a href="{u}.html">{t}</a></li>' for u, t in items) + '</ul></section>'
for a in A:
    svc = a['svc']; sl, sn = (('wellness', 'Wellness coaching') if svc == 'wellness' else (svc, SHORT[svc]))
    src = USES.get(a['slug'], []); health = a['g'] == 'health'
    tail = (f'<h2>Where this comes from</h2><ul class="dots">' + ''.join(f'<li><a class="link" href="{html.escape(SRC[x][1].replace(" ", "%20"))}" target="_blank" rel="noopener">{SRC[x][0]}</a></li>' for x in src) + '</ul>' if src else '') + f'<p class="note-end small soft">General education from Lord\'s Gym, Nagole. It does not diagnose, treat or replace advice from your doctor{"" if health else ", and it is not a medical diet or prescription"}.</p>'
    aside = f'<div class="card"><h2 class="sub">Try this week</h2><ul class="ticks">{"".join(f"<li>{x}</li>" for x in a["tips"])}</ul></div><div class="card dark" data-field="navy"><p class="lead">Want a coach to look at yours?</p>{wa_btn(f"Hello Coach Krishna, I read your article: {plain(a[chr(116)])}. I have a question.", "Ask Coach Krishna", "btn btn-gold")}<p><a class="link" href="{sl}.html">{sn}</a></p></div>'
    crumb = f'<p class="crumb"><a href="knowledge-hub.html">Knowledge Hub</a> <span>{GN[a["g"]]}, {mins(a)} minute read</span></p>'
    u = 'learn/' + a['slug']
    page(u, a['seo'] + (" | LORD'S GYM" if len(a['seo']) < 50 else ''), a['d'], FIELD[a['g']], sheet(a, FIELD[a['g']], a['short'], crumb, aside, tail, a['t']) + also('Read next', [('learn/' + x, BY[x]['t']) for x in a['rel']], 'black' if FIELD[a['g']] != 'black' else 'navy'), pid='learn',
      extra=ld({'@type': 'Article', 'headline': a['t'], 'description': a['d'], 'image': 'https://lordsgym.in/img/' + ('og.jpg' if a['pic'] == 'label' else a['pic'] + '.webp'), 'datePublished': '2026-12-24', 'dateModified': '2026-12-24', 'inLanguage': 'en-IN', 'author': {'@type': 'Organization', 'name': "Lord's Gym", 'url': 'https://lordsgym.in/'}, 'publisher': {'@type': 'Organization', 'name': "Lord's Gym", 'logo': {'@type': 'ImageObject', 'url': 'https://lordsgym.in/img/logo.png'}}, 'mainEntityOfPage': 'https://lordsgym.in/' + u}) + faq_ld(a['qa']) + crumbs(('Home', ''), ('Knowledge Hub', 'knowledge-hub'), (a['t'], u)))
for v in SV:
    aside = f'<div class="card dark" data-field="navy"><p class="lead">Ask about {v["ask"]}.</p>{wa_btn(f"Hello Lord{chr(39)}s Gym, I would like to ask about {v[chr(97)+chr(115)+chr(107)]}.", "Ask on WhatsApp", "btn btn-gold")}<p><a class="link" href="tel:+916305814045">Call 63058 14045</a></p></div><div class="card"><h2 class="sub">Find us</h2><p>3rd floor, above Silver Plate restaurant, opposite Nakshatra Hospitals, Sainagar Road 1, Alkapuri, Nagole.</p><p style="margin-top:14px">Mornings 6:30 to 11:30. Evenings 4:30 to 10.</p><p style="margin-top:14px"><a class="link" href="visit.html">Plan a visit</a></p></div>'
    crumb = '<p class="crumb"><a href="training.html">Training</a></p>'
    page(v['slug'], v['seo'], v['d'], v['field'], sheet(v, v['field'], v['lead'], crumb, aside, f'<p class="note-end small soft">{AREA}</p>', v['t']) + also('Read more', [('learn/' + x, BY[x]['t']) for x in v['arts']], 'black' if v['field'] != 'black' else 'navy'), pid='training',
      extra=ld({'@type': 'Service', 'name': v['t'], 'description': v['d'], 'serviceType': SHORT[v['slug']], 'areaServed': ['Nagole', 'Alkapuri', 'LB Nagar', 'Hyderabad'], 'provider': {'@type': 'ExerciseGym', 'name': "Lord's Gym", 'url': 'https://lordsgym.in/', 'telephone': '+91-6305814045'}}) + faq_ld(v['qa']) + crumbs(('Home', ''), ('Training', 'training'), (v['t'], v['slug'])))

page('404', "Page not found | Lord's Gym", "This page does not exist.", 'navy', f'''<section class="plain chapter" data-field="navy"><h1 class="head">{L("Wrong floor")}</h1><p class="lead">This page isn't here. The gym is: third floor, above Silver Plate.</p><p style="margin-top:30px"><a class="btn btn-gold" href="index.html">Back to the start</a></p></section>''', 'noindex')
page('privacy', "Privacy and credits | Lord's Gym", "What this website does and does not do with your information.", 'ivory', '''<section class="plain chapter" data-field="ivory"><h1 class="head">Privacy</h1><p>This website has no accounts, no advertising trackers and no analytics. It does not store what you type.</p><p>The visit form writes a WhatsApp message on your own device. Nothing reaches us until you press send in WhatsApp. After that, WhatsApp's own privacy policy applies, and we use your message only to reply to you.</p><p>Your browser remembers which pages you have opened during this visit, so the barbell at the end of each page can load up. That note stays on your device and disappears when you close the tab.</p><p>Links to Google Maps, Instagram and WhatsApp open those services, which have their own policies.</p><p>Please do not send medical records or payment details by message. Questions: <a class="link" href="tel:+916305814045">63058 14045</a>.</p><h2 class="sub" id="credits" style="margin-top:56px">Credits</h2><p>Muscle figure: adapted from BodyParts3D, © The Database Center for Life Science, licensed under <a class="link" href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC Attribution 4.0 International</a>. Muscles were combined, simplified, slightly enlarged and recoloured.</p><p>Thali photograph: Subhrajyoti Paul, <a class="link" href="https://www.pexels.com/photo/traditional-indian-thali-with-various-dishes-36885763/" target="_blank" rel="noopener">Pexels</a>. Other food and equipment photographs in the Knowledge Hub are from Pexels and do not show Lord's Gym or its members.</p></section>''')
# ------------------------------------------------ sitemap and redirects
pr = lambda u: '1.0' if u == '' else '0.8' if '/' not in u else '0.6'
save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>https://lordsgym.in/{u}</loc><lastmod>{UPDATED}</lastmod><priority>{pr(u)}</priority></url>\n' for u in URLS if u != 'privacy') + '</urlset>\n')
OLD = {'about': '/plan', 'our-coach': '/#coach', 'services': '/training#services', 'one-to-one-personal-training': '/personal-training', 'alternate-day-personal-training': '/personal-training', 'full-month-personal-training': '/personal-training', 'muscle-building': '/strength-training', 'body-recomposition': '/learn/body-fat-percentage-vs-body-weight', 'fitness-basics': '/beginner-fitness', 'return-to-fitness': '/beginner-fitness', 'fat-loss': '/weight-management', 'fitness-assessments': '/plan', 'nutrition-habits': '/nutrition-coaching', 'food-basics': '/learn/indian-diet-plan-for-weight-loss', 'food-label-reading': '/learn/how-to-read-nutrition-labels', 'meal-planning': '/learn/indian-diet-plan-for-weight-loss', 'vegetarian-nutrition': '/learn/protein-sources-in-indian-food', 'non-vegetarian-nutrition': '/learn/protein-sources-in-indian-food', 'lifestyle-support': '/wellness', 'metabolic-health': '/wellness#also', 'diabetes-fitness-support': '/learn/exercise-for-type-2-diabetes', 'insulin-resistance-support': '/wellness#sugar', 'thyroid-fitness-support': '/learn/weight-loss-with-hypothyroidism', 'hypertension-fitness-support': '/learn/exercise-with-high-blood-pressure', 'weight-regain': '/learn/weight-loss-not-happening', 'obesity-support': '/wellness#weight', 'abdominal-fat': '/learn/reduce-belly-fat-naturally', 'pcos-fitness-support': '/learn/exercise-for-pcos', 'menopause-fitness': '/wellness#menopause', 'fatty-liver-fitness-support': '/learn/exercise-for-fatty-liver', 'cholesterol-fitness-support': '/wellness#also', 'low-muscle-mass': '/learn/why-muscle-mass-matters-with-age', 'sedentary-lifestyle': '/learn/fitness-routine-for-busy-professionals', 'sleep-stress-recovery': '/learn/sleep-and-weight-management', 'faq': '/visit#faq', 'faqs': '/visit#faq', 'contact': '/visit', 'privacy-policy': '/privacy', 'terms': '/privacy'}
save('_redirects', "# Old lordsgym.in addresses, each sent to its closest new page. Eight service pages and the Knowledge Hub keep their old address.\n# Read by both Cloudflare and Netlify.\n" + ''.join(f'/{k} {v} 301\n' for k, v in OLD.items()))
print(len(URLS), 'pages,', len(OLD), 'redirects')
