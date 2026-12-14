/* Lord's Gym: home page interactions. Needs common.js (window.LG). Every section works without it. */
(function () {
  'use strict';
  var LG = window.LG; if (!LG) return;
  var $ = LG.$, $$ = LG.$$, clamp = LG.clamp, smooth = LG.smooth, reduced = LG.reduced, fine = LG.fine;

  /* =========================================================
     HERO: one pose per full turn (gym3d.js). Under him: the pose name, a Pause
     button, and one segment per pose that fills as he turns (tap one to jump)
     ========================================================= */
  (function hero() {
    var sec = $('#home'); if (!sec) return;
    var visual = $('.hero-visual', sec), stage = $('.hv-stage', sec), buttons = $$('.hv-pose', sec), viewer = null, cur = 0;
    var nameEl = $('[data-pose-name]', sec), numEl = $('[data-pose-num]', sec), play = $('.hv-play', sec), playLabel = $('[data-play-label]', sec);
    var bars = buttons.map(function (b) { return b.querySelector('i'); });
    function mark(i) {
      cur = i;
      buttons.forEach(function (b, k) { b.classList.toggle('on', k === i); b.setAttribute('aria-pressed', String(k === i)); });
      nameEl.textContent = buttons[i].getAttribute('aria-label'); numEl.textContent = String(i + 1);
    }
    buttons.forEach(function (b, k) { b.addEventListener('click', function () { if (viewer) viewer.goTo(k); }); });
    play.addEventListener('click', function () {
      if (!viewer) return;
      var pause = !viewer.paused;
      if (pause) viewer.pause(); else viewer.play();
      play.setAttribute('aria-pressed', String(pause)); playLabel.textContent = pause ? 'Play the turn' : 'Pause the turn';
    });

    /* the 3D layer loads after everything else; the poster stands in until then (or for good, without WebGL) */
    function loadScript(src) { return new Promise(function (res, rej) { var s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); }); }
    function webgl() { try { var c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; } }
    function start3D() {
      if (!webgl()) return;
      loadScript('vendor/three.gym.min.js').then(function () { return loadScript('js/gym3d.js'); }).then(function () {
        if (!window.Gym3D) return;
        viewer = window.Gym3D.Hero(stage, {
          onReady: function () { visual.classList.add('gl'); },
          onPose: mark,
          onTurn: function (p) { var b = bars[cur]; if (b) b.style.setProperty('--p', p.toFixed(4)); }
        });
        window.Gym3D.Equipment();
      }).catch(function () {});
    }
    var go = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 300); })(start3D, { timeout: 1500 }); };
    if (document.readyState === 'complete') go(); else window.addEventListener('load', go);
  })();

  /* =========================================================
     GOAL FINDER
     ========================================================= */
  (function finder() {
    var sec = $('#plan'); if (!sec) return;
    var GOALS = {
      fat: ['Fat loss', 'Structured exercise and strength training to support a sustainable weight-management programme.', ['Weight management', 'Personal training', 'Nutrition guidance'], 'No crash diets, punishment workouts or unrealistic promises.', 'fat loss'],
      muscle: ['Muscle building', 'Progressive resistance training, exercise selection and recovery guidance to support muscle development.', ['Muscle building', 'Personal training', 'Nutrition guidance'], 'Progress comes from steady overload, food and recovery, not from one heroic session.', 'muscle building'],
      strength: ['Strength', 'Improve your ability to perform resistance exercises through suitable training progression.', ['Gym & strength training', 'Personal training', 'Fitness assessments'], 'Technique first, then load.', 'strength development'],
      recomp: ['Body recomposition', 'Combine resistance training and suitable nutrition habits while working towards better body composition.', ['Body recomposition', 'Nutrition guidance', 'Personal training'], 'The scale may barely move while your measurements and strength change.', 'body recomposition'],
      beginner: ['Beginner training', 'Learn gym equipment, basic movements, exercise technique and how to follow a structured routine.', ['Beginner fitness', 'Gym membership', 'Personal training'], 'Start with what you can do today and build gradually.', 'beginner training'],
      women: ["Women's fitness", 'Fitness guidance that respects your goals, training experience, comfort and life stage.', ["Women's fitness", 'Personal training', 'Nutrition guidance'], 'PCOS, thyroid or menopause? Your plan works alongside your doctor\'s care.', "women's fitness"],
      health: ['Health-aware fitness', 'Physical-activity support, strength guidance and general nutrition education alongside your medical care.', ['Lifestyle & health support', 'Personal training', 'Nutrition guidance'], 'Bring your doctor\'s advice. Medical clearance may be needed before you start.', 'fitness with a health condition'],
      general: ['General fitness', 'Develop exercise consistency, physical capacity, strength and confidence in your everyday routine.', ['Gym membership', 'Fitness assessments'], 'Consistency beats intensity.', 'general fitness']
    };
    var LEVELS = [
      ['on my own', 'Gym membership: strength training, cardio and a space to build a consistent routine, with guidance for beginners.', 'a gym membership'],
      ['alternate-day PT', 'Coached sessions on alternate days, with independent practice between sessions according to your training plan.', 'alternate-day personal training'],
      ['full-month PT', 'More frequent coaching and structured guidance, with regular trainer support throughout your routine.', 'full-month personal training'],
      ['one-to-one PT', 'Individual coaching with focused attention on exercise technique, workout structure and your personal goals.', 'one-to-one personal training']
    ];
    var range = $('#level', sec), card = $('.finder-card', sec), marks = $$('.level-marks li', sec), fill = $('.level-fill', sec);
    var f = {}; $$('[data-f]', card).forEach(function (el) { f[el.dataset.f] = el; });
    function update(anim) {
      var g = GOALS[(sec.querySelector('[name=fgoal]:checked') || {}).value || 'fat'], lv = +range.value, L = LEVELS[lv];
      f.goal.textContent = g[0]; f.level.textContent = L[0]; f.goalText.textContent = g[1]; f.levelText.textContent = L[1];
      f.tags.innerHTML = g[2].map(function (t) { return '<li>' + t + '</li>'; }).join('');
      f.note.textContent = g[3];
      f.wa.href = LG.wa("Hello LORD'S GYM, my goal is " + g[4] + " and I'm interested in " + L[2] + '. How do I start?');
      range.setAttribute('aria-valuetext', L[2]);
      sec.style.setProperty('--lv', lv); fill.style.setProperty('--lv', lv);
      marks.forEach(function (m, k) { m.classList.toggle('on', k === lv); });
      if (anim && !reduced) { card.classList.remove('swap'); void card.offsetWidth; card.classList.add('swap'); }
    }
    sec.addEventListener('change', function (e) { if (e.target.name === 'fgoal') update(true); });
    range.addEventListener('input', function () { update(true); });
    marks.forEach(function (m, k) { m.addEventListener('click', function () { range.value = k; update(true); }); });
    update(false);
  })();

  /* =========================================================
     SERVICES: accordion with a picture that follows
     ========================================================= */
  (function services() {
    var sec = $('#services'); if (!sec) return;
    var items = $$('.svc-item', sec), vis = $('.svc-visual', sec), photo = $('.sv-photo', sec), icon = $('.sv-icon', sec), useEl = $('.sv-icon use', sec), name = $('.sv-name', sec);
    var TONES = { magenta: 'var(--magenta)', cyan: 'var(--cyan)', gold: 'var(--gold)', ivory: 'var(--ivory)' };
    var shown = null;
    $$('[data-ask]', sec).forEach(function (a) { a.href = LG.wa("Hello LORD'S GYM, I'd like to know about " + a.dataset.ask + '.'); });
    function visual(it) {
      if (!vis || shown === it) return; shown = it;
      name.textContent = $('b', it).textContent;
      if (it.dataset.visual === 'photo') {
        vis.dataset.mode = 'photo';
        var old = $$('img', photo), im = new Image();
        im.alt = ''; im.decoding = 'async'; im.src = it.dataset.img; im.style.objectPosition = it.dataset.pos || '50% 50%';
        var put = function () { if (shown !== it) return; im.className = 'in'; photo.appendChild(im); setTimeout(function () { old.forEach(function (o) { if (o.parentNode) o.remove(); }); }, 1200); };
        if (im.complete) put(); else { im.onload = put; im.onerror = put; }
      } else {
        vis.dataset.mode = 'icon';
        icon.style.setProperty('--tone', TONES[it.dataset.tone] || TONES.gold);
        useEl.setAttribute('href', '#i-' + it.dataset.icon);
        vis.classList.remove('swap'); void vis.offsetWidth; vis.classList.add('swap');
      }
    }
    function open(it) {
      items.forEach(function (o) {
        var on = o === it && !o.classList.contains('open');
        if (o === it && o.classList.contains('open') && window.innerWidth > 900) on = true; // desktop keeps one open
        o.classList.toggle('open', on); $('.svc-btn', o).setAttribute('aria-expanded', String(on));
      });
      visual(it);
    }
    items.forEach(function (it) {
      var b = $('.svc-btn', it);
      b.addEventListener('click', function () { open(it); });
      if (fine) b.addEventListener('pointerenter', function () { visual(it); });
    });
    $('.svc-list', sec).addEventListener('pointerleave', function () { var o = $('.svc-item.open', sec); if (o) visual(o); });
    // the first picture is already in the markup
    shown = items[0]; if (vis) vis.dataset.mode = 'photo';
  })();

  /* =========================================================
     RESULTS: pinned sideways run on desktop, swipe on phones
     ========================================================= */
  (function results() {
    var sec = $('#results'); if (!sec) return;
    var track = $('#track'), wrap = $('.track-wrap', sec), progEl = $('.pin-progress', sec);
    var pinned = false, shift = 0;
    function layout() {
      pinned = window.innerWidth > 900 && !reduced;
      if (pinned) { shift = Math.max(0, track.scrollWidth - wrap.clientWidth); sec.style.height = (window.innerHeight + shift) + 'px'; }
      else { sec.style.height = ''; track.style.transform = ''; }
    }
    LG.onResize(layout); layout();
    LG.onScroll(function (sy, vh) {
      if (!pinned) return;
      var top = sec.offsetTop, span = sec.offsetHeight - vh, p = clamp((sy - top) / Math.max(span, 1), 0, 1);
      track.style.transform = 'translate3d(' + (-p * shift).toFixed(1) + 'px,0,0)';
      progEl.style.setProperty('--prog', p.toFixed(4));
    });
    $$('[data-strip]', sec).forEach(function (b) {
      b.addEventListener('click', function () {
        var card = $('.ba', track), step = card ? card.getBoundingClientRect().width + 22 : 300, dir = b.dataset.strip === 'next' ? 1 : -1;
        if (pinned) window.scrollBy({ top: dir * step / Math.max(shift, 1) * (sec.offsetHeight - window.innerHeight), behavior: 'smooth' });
        else wrap.scrollBy({ left: dir * step, behavior: reduced ? 'auto' : 'smooth' });
      });
    });
    $$('.ba', sec).forEach(function (fig) {
      var frame = $('.ba-frame', fig), handle = $('.ba-handle', fig), p = 50, dragging = false;
      function set(v) { p = clamp(v, 0, 100); fig.style.setProperty('--p', p + '%'); handle.setAttribute('aria-valuenow', Math.round(p)); }
      function fromX(x) { var r = frame.getBoundingClientRect(); return (x - r.left) / r.width * 100; }
      handle.addEventListener('pointerdown', function (e) { dragging = true; fig.classList.add('dragging'); document.body.classList.add('grabbing'); handle.setPointerCapture(e.pointerId); e.preventDefault(); });
      handle.addEventListener('pointermove', function (e) { if (dragging) set(fromX(e.clientX)); });
      var stop = function () { dragging = false; fig.classList.remove('dragging'); document.body.classList.remove('grabbing'); };
      handle.addEventListener('pointerup', stop); handle.addEventListener('pointercancel', stop);
      var tx = 0, ty = 0, tt = 0;
      frame.addEventListener('pointerdown', function (e) { tx = e.clientX; ty = e.clientY; tt = Date.now(); });
      frame.addEventListener('pointerup', function (e) { if (e.target !== handle && Math.abs(e.clientX - tx) < 8 && Math.abs(e.clientY - ty) < 8 && Date.now() - tt < 400) set(fromX(e.clientX)); });
      handle.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowLeft' ? -5 : e.key === 'ArrowRight' ? 5 : 0;
        if (e.key === 'Home') { set(0); e.preventDefault(); } else if (e.key === 'End') { set(100); e.preventDefault(); } else if (d) { set(p + d); e.preventDefault(); }
      });
      fig._set = set;
    });
    if ('IntersectionObserver' in window && !reduced) {
      var nio = new IntersectionObserver(function (es) {
        es.forEach(function (e, i) {
          if (!e.isIntersecting) return; nio.unobserve(e.target);
          var fig = e.target, t0 = null;
          setTimeout(function () {
            var run = function (now) { if (t0 === null) t0 = now; var k = (now - t0) / 1500; if (k > 1) { fig._set(50); return; } fig._set(50 + Math.sin(k * Math.PI * 2) * 20 * (1 - k)); requestAnimationFrame(run); };
            requestAnimationFrame(run);
          }, 200 + i * 150);
        });
      }, { threshold: 0.65 });
      $$('.ba', sec).forEach(function (f) { nio.observe(f); });
    }
  })();

  /* =========================================================
     HEALTH: filter + open a topic
     ========================================================= */
  (function health() {
    var sec = $('#health'); if (!sec) return;
    var topics = $$('.topic', sec), tabs = $$('.filters button', sec);
    $$('[data-ask]', sec).forEach(function (a) { a.href = LG.wa("Hello LORD'S GYM, I'd like to know about lifestyle and fitness support for " + a.dataset.ask + '.'); });
    function toggle(t, force) {
      var on = typeof force === 'boolean' ? force : !t.classList.contains('open');
      topics.forEach(function (o) { if (o !== t && on) { o.classList.remove('open'); $('.topic-btn', o).setAttribute('aria-expanded', 'false'); } });
      t.classList.toggle('open', on); $('.topic-btn', t).setAttribute('aria-expanded', String(on));
    }
    topics.forEach(function (t) { $('.topic-btn', t).addEventListener('click', function () { toggle(t); }); });
    function pick(b) {
      tabs.forEach(function (o) { o.setAttribute('aria-selected', String(o === b)); o.tabIndex = o === b ? 0 : -1; });
      var c = b.dataset.cat, n = 0;
      topics.forEach(function (t) {
        var show = c === 'all' || t.dataset.cat === c;
        t.classList.toggle('hide', !show);
        if (!show && t.classList.contains('open')) toggle(t, false);
        if (show && !reduced && t.animate) t.animate([{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }], { duration: 450, delay: (n++) * 30, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards' });
      });
    }
    tabs.forEach(function (b, i) { b.tabIndex = i ? -1 : 0; b.addEventListener('click', function () { pick(b); }); });
    LG.arrowKeys($('.filters', sec), tabs, pick);
  })();

  /* =========================================================
     APPROACH: destruction breaks apart, direction assembles
     ========================================================= */
  (function morph() {
    var sec = $('#approach'); if (!sec) return;
    var wreck = [], build = [];
    $$('[data-letters]', sec).forEach(function (el) {
      var text = el.textContent; el.setAttribute('aria-hidden', 'true');
      var holder = document.createElement('span'); holder.className = 'vh'; holder.textContent = text; el.parentNode.insertBefore(holder, el);
      el.innerHTML = text.split('').map(function (c) { return '<span class="lt">' + c + '</span>'; }).join('');
      var list = $$('.lt', el);
      if (el.classList.contains('m-wreck')) list.forEach(function (s, i) {
        var r = Math.sin(i * 12.9898 + 4.1) * 43758.5453; r = r - Math.floor(r);
        var q = Math.sin(i * 78.233 + 1.7) * 12543.13; q = q - Math.floor(q);
        wreck.push({ el: s, tx: (q - 0.5) * 0.08, ty: 0.03 + r * 0.16, r: (r - 0.5) * 26 });
      });
      else list.forEach(function (s, i) { build.push({ el: s, i: i, n: list.length }); });
    });
    var wrapEl = $('.m-wreck', sec), h2 = $('.morph', sec);
    function paint(p) {
      var a = smooth(p / 0.75);
      wreck.forEach(function (w) {
        w.el.style.setProperty('--tx', (w.tx * a).toFixed(3) + 'em'); w.el.style.setProperty('--ty', (w.ty * a).toFixed(3) + 'em');
        w.el.style.setProperty('--r', (w.r * a).toFixed(1) + 'deg'); w.el.style.setProperty('--o', (1 - a * 0.6).toFixed(3));
      });
      wrapEl.style.setProperty('--strike', smooth(p / 0.35).toFixed(3));
      build.forEach(function (b) {
        var q = smooth((p - 0.2 - b.i / b.n * 0.35) / 0.4);
        b.el.style.setProperty('--ty', ((1 - q) * 0.5).toFixed(3) + 'em'); b.el.style.setProperty('--o', q.toFixed(3));
      });
    }
    if (reduced) { paint(1); return; }
    paint(0);
    LG.onScroll(function (sy, vh) {
      var r = h2.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return;
      paint(clamp((vh * 0.92 - r.top) / (vh * 0.62), 0, 1));
    });
  })();

  /* =========================================================
     PROCESS: the five-stage ring
     ========================================================= */
  (function ring() {
    var el = $('#ring'); if (!el) return;
    var nodes = $$('.node', el), center = $('.ring-center', el), nEl = $('#rc-n'), nameEl = $('#rc-name'), textEl = $('#rc-text');
    var cur = 0, timer = null, hold = false, visible = false, DUR = 3600;
    function show(i, user) {
      cur = (i + nodes.length) % nodes.length;
      nodes.forEach(function (n, k) { n.classList.toggle('on', k === cur); n.classList.toggle('done', k < cur); n.setAttribute('aria-selected', String(k === cur)); n.tabIndex = k === cur ? 0 : -1; });
      nEl.textContent = cur + 1; nameEl.textContent = nodes[cur].textContent; textEl.textContent = nodes[cur].dataset.text;
      el.style.setProperty('--arc', (cur / nodes.length * 100 + (cur ? 0 : 0.01)).toFixed(2));
      if (!reduced) { center.classList.remove('swap'); void center.offsetWidth; center.classList.add('swap'); }
      if (user) hold = true;
      schedule();
    }
    function schedule() { clearTimeout(timer); if (reduced || hold || !visible) return; timer = setTimeout(function () { show(cur + 1); }, DUR); }
    nodes.forEach(function (n, k) { n.addEventListener('click', function () { show(k, true); }); });
    LG.arrowKeys($('.ring-nodes', el), nodes, function (t) { show(nodes.indexOf(t), true); });
    el.addEventListener('pointerleave', function () { if (hold) { hold = false; schedule(); } });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; schedule(); }, { threshold: 0.45 }).observe(el);
    show(0);
  })();

  /* =========================================================
     FLOOR parallax + COACH badge spin, on the shared scroll loop
     ========================================================= */
  (function scrollFx() {
    if (reduced) return;
    var floorImg = $('.floor .parallax'), floorHero = $('.floor-hero'), badge = $('.coach-badge'), coach = $('#coach');
    LG.onScroll(function (sy, vh) {
      if (floorHero) { var fr = floorHero.getBoundingClientRect(); if (fr.bottom > 0 && fr.top < vh) floorImg.style.transform = 'translate3d(0,' + ((fr.top + fr.height / 2 - vh / 2) * -0.12).toFixed(1) + 'px,0) scale(1.02)'; }
      if (coach) { var cr = coach.getBoundingClientRect(); if (cr.bottom > 0 && cr.top < vh) badge.style.transform = 'rotate(' + ((1 - (cr.top + cr.height) / (vh + cr.height)) * 140 - 40).toFixed(1) + 'deg)'; }
    });
  })();

  /* =========================================================
     TESTIMONIALS
     ========================================================= */
  (function voices() {
    var quotes = $$('.quote'); if (!quotes.length) return;
    var qi = 0, vBar = $('#voice-bar'), vNum = $('#voice-i'), vTimer = null, vHold = false, vSeen = false, vStage = $('.voice-stage');
    function restartBar() {
      clearTimeout(vTimer); vBar.classList.remove('run');
      if (reduced || vHold || !vSeen) return;
      void vBar.offsetWidth; vBar.classList.add('run');
      vTimer = setTimeout(function () { showQuote(qi + 1); }, 9000);
    }
    function showQuote(i) {
      qi = (i + quotes.length) % quotes.length;
      quotes.forEach(function (q, k) { q.classList.toggle('on', k === qi); q.setAttribute('aria-hidden', String(k !== qi)); });
      vNum.textContent = (qi < 9 ? '0' : '') + (qi + 1);
      restartBar();
    }
    $$('[data-voice]').forEach(function (b) { b.addEventListener('click', function () { showQuote(qi + (b.dataset.voice === 'next' ? 1 : -1)); }); });
    ['pointerenter', 'focusin'].forEach(function (ev) { vStage.addEventListener(ev, function () { vHold = true; restartBar(); }); });
    ['pointerleave', 'focusout'].forEach(function (ev) { vStage.addEventListener(ev, function () { vHold = false; restartBar(); }); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { vSeen = es[0].isIntersecting; restartBar(); }, { threshold: 0.4 }).observe(vStage);
    showQuote(0);
  })();

  /* ---------- FAQ: one open at a time (for browsers without details[name]) ---------- */
  var dets = $$('.faq-list details');
  dets.forEach(function (d) { d.addEventListener('toggle', function () { if (d.open) dets.forEach(function (o) { if (o !== d) o.open = false; }); }); });

  /* ---------- booking → WhatsApp ---------- */
  (function book() {
    var form = $('#book'), msg = $('#form-msg'); if (!form) return;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var f = form.elements, name = f.name.value.trim(), phone = f.phone.value.trim();
      if (!name) { msg.textContent = 'Add your name so the team knows who is writing.'; f.name.focus(); return; }
      var text = "Hello LORD'S GYM, I'm " + name + (phone ? ' (' + phone + ')' : '') + '. I want to ' + form.querySelector('[name=goal]:checked').value + ' and would like to visit for ' + form.querySelector('[name=time]:checked').value + '.';
      var url = LG.wa(text), w = null;
      try { w = window.open(url, '_blank', 'noopener'); } catch (err) {}
      msg.textContent = '';
      var a = document.createElement('a'); a.href = url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Open WhatsApp';
      msg.appendChild(document.createTextNode(w ? 'WhatsApp opened in a new tab. If not: ' : 'Your message is ready: ')); msg.appendChild(a);
      msg.appendChild(document.createTextNode(' or call 63058 14045.'));
    });
  })();
})();
