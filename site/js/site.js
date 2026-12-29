/* Lord's Gym: everything the pages do. No dependencies, no build step.
   Each block looks for its own markup and does nothing on pages that do not have it. */
(function () {
  'use strict';
  var root = document.documentElement;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var mq = function (q) { return !!(window.matchMedia && window.matchMedia(q).matches); };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var store = { get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} } };
  var reduced = mq('(prefers-reduced-motion: reduce)'), fine = mq('(pointer: fine)');
  /* pages in other languages sit one folder down; their words come from js/i18n/<code>.js */
  var ROOT = root.dataset.root || '', CODE = (root.lang || 'en').slice(0, 2), WORDS = window.LG_WORDS || {}, SPEAKS = { hi: 'Hindi', te: 'Telugu', ta: 'Tamil', ur: 'Urdu', mr: 'Marathi', kn: 'Kannada' };
  var T = function (s, v) { s = WORDS[s] || s; return v ? s.replace(/\{(\w+)\}/g, function (m, k) { return v[k]; }) : s; };
  /* the address of a page: /visit on the website, visit.html when the pages are opened as files */
  var FILES = root.hasAttribute('data-html') || location.protocol === 'file:';
  var page = function (name, folder) { return (folder || '') + (FILES ? name + '.html' : name === 'index' ? (folder ? '' : './') : name); };
  if (location.protocol === 'file:' && !root.hasAttribute('data-html')) $$('a[href]').forEach(function (a) {
    var m = a.getAttribute('href').match(/^(?![a-z]+:|#)([^#?]*)(.*)$/); if (m && m[1] && !/\.\w+$/.test(m[1])) a.setAttribute('href', (/(^|\/)\.?$/.test(m[1]) ? m[1] + 'index' : m[1]) + '.html' + m[2]);
  });
  var scrollFns = [], resizeFns = [], PHONE = '916305814045';
  var LG = window.LG = {
    $: $, $$: $$, T: T, root: ROOT, lang: CODE, page: page, clamp: clamp, reduced: reduced, fine: fine,
    onScroll: function (fn) { scrollFns.push(fn); fn(window.scrollY, window.innerHeight); }, onResize: function (fn) { resizeFns.push(fn); },
    wa: function (t) { return 'https://wa.me/' + PHONE + '?text=' + encodeURIComponent(t + (SPEAKS[CODE] ? ' (I prefer ' + SPEAKS[CODE] + '.)' : '')); },
    /* the plates remember how far they have turned, so they carry on from page to page */
    turn: function () { return turn0; }
  };
  var turn0 = parseFloat(store.get('lg-turn')) || 0;

  /* the opening is for people who arrive, not for people already walking around in here: a link to our own page leaves a note (read in tools/pages/intro.py) */
  if (store.get('lg-intro') === 'in') store.set('lg-intro', '1');
  document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href]'); if (a && a.host === location.host && a.protocol === location.protocol) store.set('lg-intro', 'in'); }, true);

  /* ---------- the path: seven plates, one per page ---------- */
  var PATH = [
    { id: 'wellness', name: T('Wellness') }, { id: 'lifestyle', name: T('Lifestyle') }, { id: 'training', name: T('Training') }, { id: 'plan', name: T('The plan') }, { id: 'learn', name: T('Learn'), file: 'knowledge-hub' }, { id: 'results', name: T('Results') }, { id: 'visit', name: T('Visit') }
  ];
  var here = document.body.dataset.page, seen = (store.get('lg-seen') || '').split(',').filter(Boolean);
  if (PATH.some(function (p) { return p.id === here; }) && seen.indexOf(here) < 0) { seen.push(here); store.set('lg-seen', seen.join(',')); }

  $$('[data-bar]').forEach(function (bar) {
    var next = bar.dataset.bar, html = '';
    PATH.forEach(function (p) {
      var on = seen.indexOf(p.id) > -1, isNext = p.id === next;
      if (!on && !isNext) { if (next !== 'done') return; }
      html += (on || isNext) ? '<span class="bp bp-' + p.id + (isNext && !on ? ' bp-next' : '') + '"><b>' + p.name + '</b></span>'
        : '<a class="bp bp-missing" href="' + page(p.file || p.id) + '"><b>' + p.name + '</b></a>';
    });
    $('.bar-plates', bar).innerHTML = html;
    if (next === 'done') {
      var left = PATH.filter(function (p) { return seen.indexOf(p.id) < 0; }), h = $('[data-loaded-title]'), t = $('[data-loaded-text]');
      if (left.length && h) { ($('span', h) || h).textContent = left.length === 1 ? T('One plate to go') : T('{n} plates to go', { n: left.length }); t.textContent = T('Not opened yet: {list}. Tap a plate to load it, or come up now and lift what you have.', { list: left.map(function (p) { return p.name; }).join(', ') }); }
    }
  });

  /* ---------- page to page: the coloured "next" field grows into the next page's opening ---------- */
  $$('.next a.next-link').forEach(function (a) {
    a.addEventListener('click', function () {
      var hero = $('.chapter'); if (hero) hero.style.viewTransitionName = 'none';
      a.closest('.next').style.viewTransitionName = 'chapter';
    });
  });
  window.addEventListener('pageshow', function () { var h = $('.chapter'), n = $('.next'); if (h) h.style.viewTransitionName = ''; if (n) n.style.viewTransitionName = ''; });
  window.addEventListener('pagehide', function () { store.set('lg-turn', String((turn0 - window.scrollY * 0.0022) % (Math.PI * 2))); });

  /* ---------- open now (Hyderabad time) ---------- */
  var SESSIONS = [[390, 690], [990, 1320]]; // 6:30–11:30 am, 4:30–10:00 pm. Change the hours here and in visit.html
  function clock(min) { var h = Math.floor(min / 60), m = min % 60; return (h % 12 || 12) + (m ? ':' + ('0' + m).slice(-2) : '') + (h >= 12 ? ' pm' : ' am'); }
  function hydTime() { var d = new Date(); return (d.getUTCHours() * 60 + d.getUTCMinutes() + 330) % 1440; }
  function status() {
    var now = hydTime(), cur = SESSIONS.filter(function (s) { return now >= s[0] && now < s[1]; })[0], nx = SESSIONS.filter(function (s) { return s[0] > now; })[0];
    var text = cur ? T('Open now, until {t}', { t: clock(cur[1]) }) : nx ? T('Closed now, opens at {t}', { t: clock(nx[0]) }) : T('Closed now, opens tomorrow at {t}', { t: clock(SESSIONS[0][0]) });
    $$('[data-status]').forEach(function (el) { el.textContent = text; el.classList.toggle('open', !!cur); });
  }
  status(); setInterval(status, 60000);

  /* ---------- the menu on small screens. The header itself never moves or changes colour ---------- */
  var menu = $('#menu'), menuBtn = $('.menu-btn');
  if (menu) {
    var setMenu = function (open) {
      menu.hidden = !open; menuBtn.setAttribute('aria-expanded', String(open)); menuBtn.firstElementChild.textContent = open ? T('Close') : T('Menu'); root.classList.toggle('menu-open', open);
    };
    menuBtn.addEventListener('click', function () { setMenu(menu.hidden); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { setMenu(false); menuBtn.focus(); } });
  }

  /* ---------- plates drawn as pictures: they roll with the scroll ---------- */
  var rolls = $$('[data-roll]').map(function (el) { return { el: el, k: parseFloat(el.dataset.roll) || 1, on: true }; });
  if (rolls.length) {
    if ('IntersectionObserver' in window) { var rio = new IntersectionObserver(function (es) { es.forEach(function (e) { rolls.forEach(function (r) { if (r.el === e.target) r.on = e.isIntersecting; }); }); }, { rootMargin: '20% 0px' }); rolls.forEach(function (r) { rio.observe(r.el); }); }
    LG.onScroll(function (y, vh) {
      rolls.forEach(function (r) { if (!r.on) return; var b = r.el.parentElement.getBoundingClientRect(); r.el.style.transform = 'rotate(' + ((b.top + b.height / 2 - vh / 2) * -0.13 * r.k + turn0 * 20).toFixed(2) + 'deg)'; });
    });
  }

  /* ---------- the disc: half weight plate, half thali. The bar turns with the scroll, or drag it ---------- */
  $$('[data-disc]').forEach(function (el) {
    var REST = 16, a = REST, shown = null, extra = 0, vel = 0, raf = 0, last = 0, on = true, t = 0, intro = reduced ? 1 : 0, tx = 0, ty = 0, sx = 0, sy = 0, drag = null, top0 = null;
    function draw() { var v = a.toFixed(2); if (v !== shown) { shown = v; el.style.setProperty('--a', v + 'deg'); } el.style.setProperty('--rx', (-sy * 9).toFixed(2) + 'deg'); el.style.setProperty('--ry', (sx * 11).toFixed(2) + 'deg'); }
    function scrolled() { var r = el.getBoundingClientRect(); if (top0 === null) top0 = Math.max(0, r.top + window.scrollY - innerHeight * 0.5); return (window.scrollY - (el.closest('.home') ? 0 : top0)) / innerHeight; }
    function step(now) {
      raf = 0; var dt = Math.min(0.05, (now - last) / 1000); last = now; t += dt;
      if (intro < 1) intro = Math.min(1, intro + dt / 1.7);
      if (!drag && Math.abs(vel) > 0.02) { extra += vel; vel *= 0.94; } else if (!drag) vel = 0;
      sx += (tx - sx) * Math.min(1, dt * 6); sy += (ty - sy) * Math.min(1, dt * 6);
      var e = 1 - Math.pow(1 - intro, 4);
      a = REST - (1 - e) * 340 + scrolled() * 165 + extra + (reduced ? 0 : Math.sin(t * 0.6) * 3.2 * e);
      draw(); if (on && (!reduced || vel || Math.abs(tx - sx) + Math.abs(ty - sy) > 0.004)) wake();
    }
    function wake() { if (!raf && !document.hidden) { last = last && performance.now() - last < 100 ? last : performance.now(); raf = requestAnimationFrame(step); } }
    function angle(ev) { var r = el.getBoundingClientRect(); return Math.atan2(ev.clientY - r.top - r.height / 2, ev.clientX - r.left - r.width / 2) * 180 / Math.PI; }
    el.addEventListener('pointerdown', function (ev) { drag = { id: ev.pointerId, at: angle(ev), x: ev.clientX, y: ev.clientY, go: ev.pointerType === 'mouse' }; if (drag.go) el.setPointerCapture(ev.pointerId); });
    el.addEventListener('pointermove', function (ev) {
      if (!drag || ev.pointerId !== drag.id) return;
      if (!drag.go) { var dx = Math.abs(ev.clientX - drag.x), dy = Math.abs(ev.clientY - drag.y); if (dy > 8 && dy > dx) { drag = null; return; } if (dx < 8) return; drag.go = true; el.setPointerCapture(ev.pointerId); }
      var n = angle(ev), d = ((n - drag.at + 540) % 360) - 180; drag.at = n; extra += d; vel = d; wake();
    });
    function up() { drag = null; wake(); } el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    if (fine) window.addEventListener('pointermove', function (ev) { tx = ev.clientX / innerWidth - 0.5; ty = ev.clientY / innerHeight - 0.5; if (on) wake(); }, { passive: true });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { on = es[0].isIntersecting; if (on) wake(); }, { rootMargin: '10% 0px' }).observe(el);
    LG.onScroll(function () { if (on) wake(); }); document.addEventListener('visibilitychange', wake); LG.onResize(function () { top0 = null; });
    wake();
  });

  /* ---------- knowledge hub: search and topics ---------- */
  var hub = $('.kh');
  if (hub) (function () {
    var items = $$('.kh-list li', hub), box = $('#find'), chips = $$('.chip', hub), out = $('[data-found]', hub), group = '';
    function show() {
      var words = box.value.toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      items.forEach(function (li) { var ok = (!group || li.dataset.g === group) && words.every(function (w) { return (li.dataset.k + ' ' + li.textContent.toLowerCase()).indexOf(w) > -1; }); li.classList.toggle('none', !ok); if (ok) n++; });
      out.textContent = n ? (n === 1 ? T('1 article') : T('{n} articles', { n: n })) : T('Nothing on that yet. Ask us on WhatsApp and it may become the next one.');
    }
    box.addEventListener('input', show);
    chips.forEach(function (c) { c.addEventListener('click', function () { group = c.dataset.g; chips.forEach(function (o) { o.setAttribute('aria-pressed', String(o === c)); }); show(); }); });
  })();

  /* ---------- questions: type to shorten the list ---------- */
  var qbox = $('#faq-find');
  if (qbox) qbox.addEventListener('input', function () {
    var words = qbox.value.toLowerCase().split(/\s+/).filter(Boolean), n = 0;
    $$('.faq-g').forEach(function (g) {
      var any = false;
      $$('details', g).forEach(function (d) { var hay = (d.dataset.k + ' ' + d.textContent).toLowerCase(), ok = words.every(function (w) { return hay.indexOf(w) > -1; }); d.classList.toggle('none', !ok); d.open = ok && words.length > 0 && n < 3; if (ok) { n++; any = true; } });
      g.classList.toggle('none', !any);
    });
    $('[data-faq-found]').textContent = !words.length ? '' : n ? (n === 1 ? T('1 question') : T('{n} questions', { n: n })) : T('No question like that yet. Ask the assistant in the corner, or call us.');
  });

  /* ---------- stories: swipe, or use the arrows ---------- */
  $$('.stories').forEach(function (row) {
    var end = $('.stories-end', row.parentElement), rtl = root.dir === 'rtl', step = function (d) { row.scrollBy({ left: d * (rtl ? -1 : 1) * 330, behavior: reduced ? 'auto' : 'smooth' }); };
    var btns = [-1, 1].map(function (d) { var b = document.createElement('button'); b.type = 'button'; b.className = 'round'; b.setAttribute('aria-label', d < 0 ? T('Previous tip') : T('Next tip')); b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + ((d < 0) !== rtl ? 'M15 4 7 12l8 8' : 'M9 4l8 8-8 8') + '" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'; b.addEventListener('click', function () { step(d); }); end.appendChild(b); return b; });
    var ends = function () { var x = Math.abs(row.scrollLeft); btns[0].disabled = x < 8; btns[1].disabled = x > row.scrollWidth - row.clientWidth - 8; };
    row.addEventListener('scroll', ends, { passive: true }); LG.onResize(ends); ends();
  });

  /* ---------- wellness: pick a condition ---------- */
  var picker = $('.picker');
  if (picker) (function () {
    var tabs = $$('[role="tab"]', picker), panels = $$('[role="tabpanel"]', picker), still = $('[data-stage="figure"] img');
    function pick(i, focus, quiet) {
      tabs.forEach(function (t, k) { var on = k === i; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; panels[k].hidden = !on; });
      if (focus) tabs[i].focus();
      LG.muscles = panels[i].dataset.muscles.split(' '); LG.topic = tabs[i].dataset.id;
      /* the still stands in until the 3D is ready, and for good where 3D is not available */
      var pic = ROOT + 'img/fig-' + tabs[i].dataset.id + '.webp';
      if (still && still.getAttribute('src') !== pic) { still.src = pic; still.alt = T('The same figure with these muscles picked out in gold: {name}', { name: tabs[i].textContent.trim() }); }
      if (window.LG3D && window.LG3D.current && window.LG3D.current.focus) window.LG3D.current.focus(LG.muscles);
      if (!quiet) try { history.replaceState(null, '', '#' + tabs[i].dataset.id); } catch (e) {}
    }
    tabs.forEach(function (t, i) { t.addEventListener('click', function () { pick(i); }); });
    $('[role="tablist"]', picker).addEventListener('keydown', function (e) {
      var i = tabs.indexOf(document.activeElement), d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (i < 0 || !d) return;
      e.preventDefault(); pick((i + d + tabs.length) % tabs.length, true);
    });
    function fromHash() { var i = tabs.map(function (t) { return t.dataset.id; }).indexOf(location.hash.slice(1)); pick(i < 0 ? 0 : i, false, true); }
    fromHash(); window.addEventListener('hashchange', fromHash);
  })();

  /* ---------- pinned scenes: progress 0..1 while the section is held ---------- */
  function held(section, steps, fn) {
    LG.onScroll(function (y, vh) {
      var r = section.getBoundingClientRect(), p = clamp(-r.top / Math.max(1, r.height - vh), 0, 1), i = Math.min(steps - 1, Math.floor(p * steps * 0.9999));
      if (r.bottom < -vh || r.top > vh * 2) return;
      fn(p, i);
    });
  }
  var goals = $('.goals');
  if (goals) {
    var goalEls = $$('.goal', goals);
    held(goals, goalEls.length, function (p) {
      var t = 0.13 + p * 0.74, i = Math.min(goalEls.length - 1, Math.floor(t * goalEls.length)); // starts and ends with the statue facing you
      if (goals.dataset.at !== String(i)) { goals.dataset.at = i; goalEls.forEach(function (g, k) { g.classList.toggle('on', k === i); }); }
      if (window.LG3D && window.LG3D.current && window.LG3D.current.progress) window.LG3D.current.progress(t, i);
    });
  }
  var dial = $('.dial');
  if (dial) {
    var stages = $$('.dial-step', dial), names = $$('.dial-name', dial), ring = $('.dial-ring', dial), N = stages.length;
    var place = function (p) {
      // rests on each step, then turns to the next one
      var t = p * (N - 1), whole = Math.floor(t), f = clamp((t - whole - 0.3) / 0.4, 0, 1), e = f * f * (3 - 2 * f), at = Math.min(N - 1, whole + e), near = Math.round(at);
      ring.style.setProperty('--turn', (-72 * at).toFixed(2) + 'deg');
      if (dial.dataset.at !== String(near)) { dial.dataset.at = near; stages.forEach(function (s, k) { s.classList.toggle('on', k === near); }); names.forEach(function (s, k) { s.classList.toggle('on', k === near); s.setAttribute('aria-current', k === near ? 'step' : 'false'); }); }
    };
    held(dial, N, place);
    names.forEach(function (n, k) { n.addEventListener('click', function () { var r = dial.getBoundingClientRect(); window.scrollTo({ top: window.scrollY + r.top + (r.height - innerHeight) * k / (N - 1), behavior: reduced ? 'auto' : 'smooth' }); }); });
  }

  /* ---------- the thali ---------- */
  var thali = $('.thali');
  if (thali) {
    var spots = $$('.spot', thali), notes = $$('.note', thali);
    var serve = function (i) { spots.forEach(function (s, k) { s.setAttribute('aria-pressed', String(k === i)); }); notes.forEach(function (n, k) { n.classList.toggle('on', k === i); }); };
    spots.forEach(function (s, i) { s.addEventListener('click', function () { serve(i); }); if (fine) s.addEventListener('pointerenter', function () { serve(i); }); });
  }

  /* ---------- lifestyle: tap an hour, or drag round the ring ---------- */
  var clockEl = $('.clock');
  if (clockEl) (function () {
    var hours = $$('.hour', clockEl), moments = $$('.moment', clockEl), at = hours.map(function (h) { return parseFloat(h.style.getPropertyValue('--h')); }), drag = false;
    function show(i) { hours.forEach(function (h, k) { h.setAttribute('aria-pressed', String(k === i)); }); moments.forEach(function (m, k) { m.classList.toggle('on', k === i); }); }
    hours.forEach(function (h, i) { h.addEventListener('click', function () { show(i); }); });
    function near(ev) {
      var r = clockEl.getBoundingClientRect(), x = ev.clientX - r.left - r.width / 2, y = ev.clientY - r.top - r.height / 2, a = Math.atan2(x, -y) * 180 / Math.PI, best = 0, gap = 999;
      at.forEach(function (h, i) { var d = Math.abs(((a - h + 540) % 360) - 180); if (d < gap) { gap = d; best = i; } }); show(best);
    }
    function onRing(ev) { var r = clockEl.getBoundingClientRect(), d = Math.hypot(ev.clientX - r.left - r.width / 2, ev.clientY - r.top - r.height / 2) / r.width; return d > 0.385 && d < 0.53; }
    if (fine) {   // on phones a finger on the ring scrolls the page, and the hours are big enough to tap
      clockEl.addEventListener('pointerdown', function (ev) { if (onRing(ev)) { drag = true; near(ev); } });
      window.addEventListener('pointermove', function (ev) { if (drag) near(ev); }); window.addEventListener('pointerup', function () { drag = false; });
    }
  })();

  /* ---------- before / after ---------- */
  $$('.compare').forEach(function (c) {
    var range = $('input', c), set = function () { c.style.setProperty('--x', range.value + '%'); }; range.addEventListener('input', set); set();
  });
  var members = $('.members');
  if (members) {
    var big = $('.compare', members), cap = $('.member-cap', members), thumbs = $$('.thumb', members);
    thumbs.forEach(function (t) {
      t.addEventListener('click', function () {
        thumbs.forEach(function (o) { o.setAttribute('aria-pressed', String(o === t)); });
        $('.c-before', big).src = ROOT + 'img/' + t.dataset.id + '-before.jpg'; $('.c-after', big).src = ROOT + 'img/' + t.dataset.id + '-after.jpg';
        cap.textContent = t.dataset.cap; var r = $('input', big); r.value = 50; big.style.setProperty('--x', '50%');
        big.classList.remove('swap'); void big.offsetWidth; big.classList.add('swap');
      });
    });
  }

  /* ---------- members' words ---------- */
  var voices = $('.voices');
  if (voices) (function () {
    var qs = $$('.voice', voices), i = 0;
    function show(n) { i = (n + qs.length) % qs.length; qs.forEach(function (q, k) { q.hidden = k !== i; }); $('[data-count]', voices).textContent = T('{i} of {n}', { i: i + 1, n: qs.length }); }
    $('[data-prev]', voices).addEventListener('click', function () { show(i - 1); }); $('[data-next]', voices).addEventListener('click', function () { show(i + 1); }); show(0);
  })();

  /* ---------- the visit form writes a WhatsApp message; nothing is stored or sent by this site ---------- */
  var form = $('#book');
  if (form) (function () {
    var HEALTH = 'train with a health condition', which = $('[data-which]', form), msg = $('.form-msg', form);
    var asked = function () { which.hidden = new FormData(form).get('goal') !== HEALTH; };
    form.addEventListener('change', function () { asked(); msg.textContent = ''; }); asked();
    form.addEventListener('submit', function (e) {
      e.preventDefault(); var d = new FormData(form), name = (d.get('name') || '').toString().trim(), goal = d.get('goal');
      if (!name) { form.elements.name.focus(); msg.textContent = T('Add your name first, so the coach knows who is coming.'); return; }
      if (goal === HEALTH) {
        var other = (d.get('other') || '').toString().trim(), list = d.getAll('condition'); if (other) list.push(other);
        if (!list.length) { $('input', which).focus(); msg.textContent = T('Tap your health condition or type it, so the coach can prepare.'); return; }   // focus first: leaving a field counts as a change, which clears the message
        goal += ' (' + list.join(', ') + ')';
      }
      var text = 'Hello Lord\'s Gym, I am ' + name + '. I want to ' + goal + '. I would like to visit in the ' + d.get('time') + '.';
      msg.textContent = T('WhatsApp is opening with your message. Press send there.');
      window.open(LG.wa(text), '_blank', 'noopener');
    });
  })();

  /* ---------- one suggestion per page: comes in after some reading, leaves after a few seconds or with the X.
     Which pages it can suggest is decided in tools/pages/tips.py ---------- */
  (function () {
    var name = function (href) { return new URL(href, location.href).pathname.split('/').filter(function (x) { return x && !/^[a-z]{2}$/.test(x); }).join('/').replace(/\.html$/, '') || 'index'; };
    var been = (store.get('lg-been') || '').split(',').filter(Boolean), me = name(location.href); if (been.indexOf(me) < 0) { been.push(me); store.set('lg-been', been.slice(-60).join(',')); }
    var tip = $('.tip'), SHOW = 10000, WAIT = 7000, born = Date.now(), done = false, timer = 0, no = parseInt(store.get('lg-tip-no'), 10) || 0;
    if (!tip || no >= 2) return;   // closed twice: this person does not want them
    function busy() { var f = document.activeElement, chat = $('.chat'); return root.classList.contains('intro') || root.classList.contains('menu-open') || $('dialog[open]') || (chat && !chat.hidden) || (f && /^(INPUT|TEXTAREA)$/.test(f.tagName) && f.type !== 'radio' && f.type !== 'checkbox' && f.type !== 'range'); }
    function choose() {
      var rows = $$('a', tip).filter(function (a) { return been.indexOf(name(a.href)) < 0 && (!a.dataset.when || a.dataset.when === LG.topic); });
      return rows.filter(function (a) { return a.dataset.when; })[0] || rows[0];
    }
    function leave() { clearTimeout(timer); tip.classList.remove('in'); setTimeout(function () { tip.hidden = true; }, 600); }
    function stay() { clearTimeout(timer); timer = setTimeout(function () { if (tip.matches(':hover') || tip.contains(document.activeElement)) stay(); else leave(); }, SHOW); }
    function come() {
      if (done || busy()) return; var a = choose(); done = true; if (!a) return;
      a.hidden = false; tip.hidden = false; void tip.offsetWidth; tip.classList.add('in'); stay();
    }
    $('.tip-x', tip).addEventListener('click', function () { store.set('lg-tip-no', String(no + 1)); leave(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !tip.hidden) leave(); });
    function look(y, vh) {
      if (done) return; var end = $('.next') || $('.foot'), room = end.getBoundingClientRect().top + y - vh;   // how far there is to read on this page
      if (Date.now() - born > WAIT && y > Math.min(room * 0.35, vh * 1.6) && y < room) come();
    }
    LG.onScroll(look); setTimeout(function () { look(window.scrollY, window.innerHeight); }, WAIT + 300);
  })();

  /* ---------- entrances: the parts of a section rise in, once ---------- */
  $$('main > section').forEach(function (s) { $$('[data-in]', s).forEach(function (el, i) { el.style.setProperty('--d', Math.min(i, 6) * 80 + 'ms'); }); });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    $$('[data-in], [data-bar]').forEach(function (el) { io.observe(el); });
  } else $$('[data-in], [data-bar]').forEach(function (el) { el.classList.add('in'); });

  /* ---------- one scroll loop for the whole page ---------- */
  var queued = false;
  function run() { queued = false; for (var i = 0; i < scrollFns.length; i++) scrollFns[i](window.scrollY, window.innerHeight); }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(run); } }
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', function () { resizeFns.forEach(function (f) { f(); }); queue(); });
  window.addEventListener('load', queue); run();

  /* ---------- 3D: after the page itself, and only where there is a stage ---------- */
  var stage = $('[data-stage]');
  function script(src) { return new Promise(function (ok, no) { var s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); }); }
  function webgl() { try { var c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } }
  function start3D() {
    if (!webgl()) { stage.classList.add('no3d'); return; }
    script(ROOT + 'vendor/three.min.js').then(function () { return script(ROOT + 'js/stage3d.js'); }).then(function () {
      if (window.LG3D) { window.LG3D.current = window.LG3D[stage.dataset.stage](stage, { focus: LG.muscles }); run(); }
    }).catch(function () { stage.classList.add('no3d'); });
  }
  if (stage) {
    var begin = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 250); })(start3D, { timeout: 1200 }); };
    var arm = function () { if (!('IntersectionObserver' in window)) { begin(); return; } var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); begin(); } }, { rootMargin: '120% 0px' }); o.observe(stage); };
    if (document.readyState === 'complete') arm(); else window.addEventListener('load', arm);
  }
})();
