/* Lord's Gym: body-scan page. Day 0 to day 90 on a holographic 3D figure (js/body3d.js + three.js),
   with still posters as the fallback when WebGL is missing. Needs common.js (window.LG). */
(function () {
  'use strict';
  var LG = window.LG; if (!LG) return;
  var $ = LG.$, $$ = LG.$$, clamp = LG.clamp, smooth = LG.smooth, lerp = LG.lerp, reduced = LG.reduced;

  var stage = $('#stage'), canvas = $('#scan-canvas'), range = $('#day-range'), dayOut = $('#day-out');
  if (!stage || !canvas) return;
  var phaseEl = $('#phase'), factEl = $('#fact'), posterB = $('.poster-b'), fillEl = $('.days-fill');
  var mWaist = $('#m-waist'), mShoulders = $('#m-shoulders');
  var S = { day: 0, start: 'heavy', sex: 'm', body: null, used: false, anim: null };
  var FACTS = {
    heavy: 'Fat loss first: strength training, nutrition built around the food you already eat, and a review every week.',
    soft: 'Recomposition: less fat around the middle, more muscle on the frame. The scale may barely move while the mirror changes.',
    lean: 'Healthy gain: progressive lifting and enough food to add muscle, not just weight.'
  };
  var PHASES = [[1, 'Coached: training, nutrition and a review every week.'], [61, 'Free month: you run the plan, we keep watching.'], [90, 'Day 90: the habit holds. Drag back to rewind.']];
  // meter values when WebGL is unavailable (0 slim .. 1 wide)
  var FALLBACK = { heavy: { w: 1, s: .7 }, soft: { w: .62, s: .45 }, lean: { w: .1, s: 0 }, fit: { w: .3, s: 1 } };
  var MAG = [255, 45, 138], CYA = [25, 230, 255];

  function meters(w, s) {
    var t = smooth(S.day / 90), c = MAG.map(function (v, i) { return Math.round(lerp(v, CYA[i], t)); }), col = 'rgb(' + c.join(',') + ')';
    mWaist.style.width = (12 + 88 * clamp(w, 0, 1)).toFixed(1) + '%';
    mShoulders.style.width = (12 + 88 * clamp(s, 0, 1)).toFixed(1) + '%';
    mWaist.style.setProperty('--meter', col); mShoulders.style.setProperty('--meter', col);
  }
  function fallbackMeters() { var t = smooth(S.day / 90), a = FALLBACK[S.start], b = FALLBACK.fit; meters(lerp(a.w, b.w, t), lerp(a.s, b.s, t)); }
  function setDay(d, fromRange) {
    S.day = clamp(d, 0, 90);
    var di = Math.round(S.day);
    dayOut.textContent = di;
    var ph = 'Day 0: we assess your starting point, goals and habits.';
    PHASES.forEach(function (p) { if (di >= p[0]) ph = p[1]; });
    if (di === 0 && !S.used && !S.anim) ph = 'Drag across the body, or use the slider, to move from day 0 to day 90.';
    if (phaseEl.textContent !== ph) phaseEl.textContent = ph;
    if (!fromRange) range.value = di;
    var pct = di / 90;
    fillEl.style.setProperty('--fill', 'calc(' + (pct * 100).toFixed(2) + '% + ' + (11 - pct * 22).toFixed(1) + 'px)');
    fillEl.style.setProperty('--bgw', pct > 0 ? (100 / pct).toFixed(1) + '%' : '100%');
    if (S.body) S.body.setProgress(S.day / 90);
    else { posterB.style.opacity = smooth(S.day / 90); fallbackMeters(); }
  }
  function markUsed() { S.used = true; stage.classList.add('used'); if (S.anim) { cancelAnimationFrame(S.anim); S.anim = null; } }
  range.addEventListener('input', function () { markUsed(); setDay(+range.value, true); });

  function animateDay(from, to, ms, done) {
    if (reduced) { setDay(to); if (done) done(); return; }
    var t0 = performance.now();
    var step = function (now) {
      var k = clamp((now - t0) / ms, 0, 1), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      setDay(from + (to - from) * e);
      if (k < 1) S.anim = requestAnimationFrame(step); else { S.anim = null; if (done) done(); }
    };
    S.anim = requestAnimationFrame(step);
  }

  function radios(group, attr, onPick) {
    var items = $$('button', group);
    var pick = function (b) { items.forEach(function (o) { o.setAttribute('aria-checked', String(o === b)); }); onPick(b.dataset[attr]); };
    items.forEach(function (b) { b.addEventListener('click', function () { pick(b); }); });
    LG.arrowKeys(group, items, pick);
  }
  radios($('.seg-start'), 'start', function (v) {
    S.start = v; factEl.textContent = FACTS[v]; markUsed();
    if (S.body) S.body.setStart(v); else fallbackMeters();
    if (S.day > 40) animateDay(S.day, 0, 900);
  });
  radios($('.seg-sex'), 'sex', function (v) {
    S.sex = v; markUsed();
    if (!S.body) return;
    if (v === 'f' && !window.LORDS_BODY_F) loadScript('js/body-f.js').then(function () { S.body.setSex('f'); });
    else S.body.setSex(v);
  });

  (function drag() {
    var down = false, x0 = 0, d0 = 0, id = null;
    stage.addEventListener('pointerdown', function (e) {
      if (e.button > 0) return;
      down = true; id = e.pointerId; x0 = e.clientX; d0 = S.day; markUsed();
      stage.classList.add('dragging'); document.body.classList.add('grabbing'); if (S.body) S.body.setDragging(true);
      if (e.pointerType === 'mouse') { try { stage.setPointerCapture(id); } catch (err) {} }
    });
    stage.addEventListener('pointermove', function (e) {
      var r = stage.getBoundingClientRect();
      if (S.body && e.pointerType === 'mouse' && !down) S.body.setPointer(clamp((e.clientX - r.left) / r.width - 0.5, -0.5, 0.5));
      if (!down || e.pointerId !== id) return;
      var dx = e.clientX - x0;
      if (e.pointerType !== 'mouse' && Math.abs(dx) > 6) { try { stage.setPointerCapture(id); } catch (err) {} }
      setDay(d0 + dx / r.width * 130);
    });
    var end = function () { down = false; stage.classList.remove('dragging'); document.body.classList.remove('grabbing'); if (S.body) S.body.setDragging(false); };
    stage.addEventListener('pointerup', end); stage.addEventListener('pointercancel', end);
    stage.addEventListener('pointerleave', function () { if (S.body) S.body.setPointer(0); });
  })();

  function loadScript(src) {
    return new Promise(function (res, rej) { var s = document.createElement('script'); s.src = src; s.async = false; s.onload = res; s.onerror = function () { rej(new Error(src)); }; document.head.appendChild(s); });
  }
  function webgl() { try { var c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; } }
  function demo() {
    if (reduced || S.used) return;
    LG.whenVisible(stage, function () { setTimeout(function () { if (!S.used) animateDay(0, 90, 4600); }, 900); }, 0.4);
  }
  function start3D() {
    if (!webgl()) { demo(); return; }
    Promise.all([loadScript('vendor/three.lords.min.js'), loadScript('js/body-m.js'), loadScript('js/body3d.js')]).then(function () {
      var body = new window.BodyScan(canvas, { reducedMotion: reduced });
      body.setStart(S.start); body.setProgress(S.day / 90); body.setSex('m');
      var mt = 0;
      body.onFrame = function () { if (++mt % 2) return; var m = body.metrics(); if (m) meters(m.waist, m.shoulders); };
      S.body = body; window.__scan = body; stage.classList.add('has-3d');
      if (S.sex === 'f') $('.seg-sex [data-sex="f"]').click();
      demo();
    }).catch(function () { demo(); });
  }
  setDay(0);
  if (document.readyState === 'complete') setTimeout(start3D, 60); else window.addEventListener('load', function () { setTimeout(start3D, 60); });
})();
