/* Lord's Gym: behaviour shared by every page (nav, menu, open-now status, entrances, pointer feel,
   footer word, one scroll loop). Page scripts register work with LG.onScroll / LG.onResize. No dependencies. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var mq = function (q) { return !!(window.matchMedia && window.matchMedia(q).matches); };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var reduced = mq('(prefers-reduced-motion: reduce)');
  var fine = mq('(pointer: fine)');
  var scrollFns = [], resizeFns = [];

  var LG = window.LG = {
    $: $, $$: $$, clamp: clamp, reduced: reduced, fine: fine,
    smooth: function (x) { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); },
    lerp: function (a, b, t) { return a + (b - a) * t; },
    WA: 'https://wa.me/916305814045?text=',
    wa: function (text) { return LG.WA + encodeURIComponent(text); },
    onScroll: function (fn) { scrollFns.push(fn); },
    onResize: function (fn) { resizeFns.push(fn); },
    /* run fn once when el is on screen (or straight away without IntersectionObserver) */
    whenVisible: function (el, fn, threshold) {
      if (!el) return;
      if (!('IntersectionObserver' in window)) { fn(); return; }
      var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); fn(); } }, { threshold: threshold || 0.2 });
      io.observe(el);
    },
    /* keyboard arrows for a group of radio-like buttons */
    arrowKeys: function (group, items, pick) {
      group.addEventListener('keydown', function (e) {
        var i = items.indexOf(document.activeElement); if (i < 0) return;
        var n = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
        if (!n) return; e.preventDefault();
        var t = items[(i + n + items.length) % items.length]; t.focus(); pick(t);
      });
    }
  };

  var y = $('#year'); if (y) y.textContent = new Date().getFullYear();

  /* ---------- open now (Hyderabad time) ---------- */
  var SESSIONS = [[390, 690], [990, 1320]]; // 6:30–11:30, 16:30–22:00
  function fmt(min) { var h = Math.floor(min / 60), m = min % 60, ap = h >= 12 ? 'pm' : 'am'; h = h % 12 || 12; return h + (m ? ':' + (m < 10 ? '0' : '') + m : '') + ' ' + ap; }
  function ist() {
    try {
      var p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(new Date());
      var g = function (t) { return +p.filter(function (x) { return x.type === t; })[0].value; };
      return (g('hour') % 24) * 60 + g('minute');
    } catch (e) { var d = new Date(); return (d.getUTCHours() * 60 + d.getUTCMinutes() + 330) % 1440; }
  }
  function status() {
    var els = $$('[data-status]'); if (!els.length) return;
    var now = ist(), open = false, text;
    SESSIONS.forEach(function (s) { if (now >= s[0] && now < s[1]) { open = true; text = 'Open now, until ' + fmt(s[1]); } });
    if (!open) { var n = SESSIONS.filter(function (s) { return s[0] > now; })[0]; text = 'Closed now, opens ' + (n ? 'at ' + fmt(n[0]) : 'tomorrow at ' + fmt(SESSIONS[0][0])); }
    els.forEach(function (el) { el.textContent = text; el.classList.toggle('open', open); });
  }
  status(); setInterval(status, 60000);

  /* ---------- nav + menu ---------- */
  var nav = $('.nav'), menu = $('#menu'), menuBtn = $('.menu-btn'), lastY = window.scrollY;
  function setMenu(open) {
    if (!menu) return;
    menu.hidden = !open; menuBtn.setAttribute('aria-expanded', String(open));
    document.documentElement.style.overflow = open ? 'hidden' : '';
    nav.classList.toggle('solid', open || window.scrollY > 40); nav.classList.remove('away');
  }
  if (menu && menuBtn) {
    menuBtn.addEventListener('click', function () { setMenu(menu.hidden); });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { setMenu(false); menuBtn.focus(); } });
  }

  /* ---------- headline letters (used by [data-split]) ---------- */
  $$('[data-split]').forEach(function (el) {
    var i = 0, words = el.textContent.split(' ');
    el.setAttribute('aria-label', el.textContent);
    el.innerHTML = words.map(function (w) {
      return '<span class="wd">' + w.split('').map(function (c) { return '<span class="ch" style="--i:' + (i++) + '">' + c + '</span>'; }).join('') + '</span>';
    }).join('<span class="sp"> </span>');
  });

  /* ---------- footer word fitted to the page width ---------- */
  var fw = $('.foot-word');
  function fitWord() {
    if (!fw) return;
    var cs = getComputedStyle(fw.parentElement);
    fw.style.fontSize = '100px';
    var avail = fw.parentElement.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    fw.style.fontSize = Math.floor(100 * avail / fw.scrollWidth * 0.995) + 'px';
  }
  fitWord();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitWord);
  resizeFns.push(fitWord);

  /* ---------- entrances: content stays visible without script ---------- */
  var sections = $$('main > section');
  sections.forEach(function (sec) { $$('[data-reveal]', sec).forEach(function (el, i) { el.style.setProperty('--d', Math.min(i * 80, 480) + 'ms'); }); });
  if ('IntersectionObserver' in window && !reduced) {
    var rio = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); rio.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px', threshold: 0.1 });
    $$('[data-reveal]').forEach(function (el) { rio.observe(el); });
    var sio = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in-view'); sio.unobserve(e.target); } }); }, { threshold: 0.12 });
    sections.forEach(function (s) { sio.observe(s); });
  } else {
    $$('[data-reveal]').forEach(function (el) { el.classList.add('in'); });
    sections.forEach(function (s) { s.classList.add('in-view'); });
  }
  requestAnimationFrame(function () { requestAnimationFrame(function () { var h = $('.hero'); if (h) h.classList.add('ready'); }); });

  /* ---------- pointer feel: plate ring on click, magnetic buttons ---------- */
  if (fine && !reduced) {
    document.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      var b = document.createElement('span'); b.className = 'burst';
      b.style.setProperty('--x', e.clientX + 'px'); b.style.setProperty('--y', e.clientY + 'px');
      document.body.appendChild(b); setTimeout(function () { b.remove(); }, 600);
    });
    $$('.magnetic').forEach(function (el) {
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
        el.style.transform = 'translate(' + (dx * 0.2).toFixed(1) + 'px,' + (dy * 0.28).toFixed(1) + 'px)';
      });
      el.addEventListener('pointerleave', function () { el.style.transform = ''; });
    });
  }

  /* ---------- current section in the nav ---------- */
  if ('IntersectionObserver' in window) {
    var links = {}; $$('.nav-links a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var lio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { var a = links[e.target.id]; if (a && e.isIntersecting) $$('.nav-links a').forEach(function (o) { o.classList.toggle('on', o === a); }); });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(links).forEach(function (id) { var s = document.getElementById(id); if (s) lio.observe(s); });
  }

  /* ---------- the one scroll loop ---------- */
  var dock = $('.dock'), first = $('main > section'), ticking = false;
  function onScroll() {
    var sy = window.scrollY, vh = window.innerHeight;
    if (nav && (!menu || menu.hidden)) {
      nav.classList.toggle('solid', sy > 40);
      nav.classList.toggle('away', sy > 700 && sy > lastY + 3 ? true : (sy < lastY - 3 ? false : nav.classList.contains('away')));
    }
    lastY = sy;
    if (dock && first) dock.classList.toggle('show', first.getBoundingClientRect().bottom < 80);
    for (var i = 0; i < scrollFns.length; i++) scrollFns[i](sy, vh);
    ticking = false;
  }
  LG.refresh = onScroll;
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  var rt = null;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { resizeFns.forEach(function (f) { f(); }); onScroll(); }, 120); });
  window.addEventListener('load', function () { resizeFns.forEach(function (f) { f(); }); onScroll(); });
  document.addEventListener('DOMContentLoaded', function () { onScroll(); });
})();
