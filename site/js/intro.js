/* The opening on the home page. A black screen; the fist lifts; LORD'S GYM lands letter by letter; the words
   around the badge sweep in; the ribbon opens with the slogan; then the badge shrinks into the logo in the header.
   It plays when someone arrives or reloads, not when they come back to the home page from another page here.
   A tap, Enter or Escape skips to the end. First visits stay on the black screen to choose a language (lang.js). */
(function () {
  'use strict';
  var LG = window.LG, $ = LG.$, $$ = LG.$$, root = document.documentElement, screen = $('.intro-screen');
  if (!screen || !root.classList.contains('intro') || root.classList.contains('held')) return;
  var logo = $('.intro-logo', screen), svg = $('svg', logo), bg = $('.intro-bg', screen), mark = $('.nav .mk'), flying = false, over = false, seen = null;
  try { sessionStorage.setItem('lg-intro', '1'); seen = localStorage.getItem('lg-opened'); localStorage.setItem('lg-opened', '1'); } catch (e) {}
  var me = LG.intro = { on: true, ask: null, leave: leave };
  if (!logo.animate) { drop(); return; }                                   // very old browser: straight to the site

  var fast = seen ? 1.45 : 1, amp = matchMedia('(prefers-reduced-motion: reduce)').matches ? .3 : 1, all = [];
  var OUT = 'cubic-bezier(.16,.84,.3,1)', LAND = 'cubic-bezier(.2,1.3,.4,1)';
  function play(el, frames, at, ms, ease) { var a = el.animate(frames, { delay: at / fast, duration: ms / fast, easing: ease || OUT, fill: 'both' }); all.push(a); return a; }
  function pop(els, at, step, from, ms) { els.forEach(function (el, i) { play(el, [{ opacity: 0, transform: 'scale(' + (1 + (from - 1) * amp) + ')' }, { opacity: 1, offset: .45 }, { opacity: 1, transform: 'none' }], at + i * step, ms, LAND); }); }
  function sweep(els, at, step, deg) { els.forEach(function (el, i) { play(el, [{ opacity: 0, transform: 'rotate(' + deg * amp + 'deg)' }, { opacity: 1, transform: 'none' }], at + i * step, 460); }); }

  root.classList.add('intro-lock'); history.scrollRestoration = 'manual'; scrollTo(0, 0);
  /* the lift */
  play($('.i-fist', svg), [{ opacity: 0, transform: 'translateY(' + 170 * amp + 'px)' }, { opacity: 1, offset: .35 }, { opacity: 1, transform: 'translateY(' + -20 * amp + 'px)', offset: .72 }, { opacity: 1, transform: 'none' }], 150, 900);
  play($('.i-ring', svg), [{ opacity: 0, transform: 'scale(' + (1 - .75 * amp) + ')' }, { opacity: 1, offset: .5 }, { opacity: 1, transform: 'none' }], 640, 620);
  /* the name */
  pop($$('.i-lords path', svg), 1000, 85, 2.1, 460); pop($$('.i-gym path', svg), 1560, 130, 2.1, 480);
  play($('.i-core', svg), [{ transform: 'none' }, { transform: 'scale(' + (1 + .045 * amp) + ')' }, { transform: 'none' }], 2020, 420, 'ease-in-out');
  /* the words around it */
  play($('.i-disc', svg), [{ opacity: 0, transform: 'scale(.8)' }, { opacity: 1, transform: 'none' }], 2700, 620);
  sweep($$('.i-top path', svg), 2860, 34, -26); sweep($$('.i-bottom path', svg), 3060, 34, 26); pop($$('.i-marks path', svg), 3420, 45, .2, 420);
  /* the slogan */
  $$('.i-band', svg).forEach(function (b) { play(b, [{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], 4050, 620, 'cubic-bezier(.6,0,.2,1)'); });
  play($('.i-line', svg), [{ opacity: 0 }, { opacity: 1 }], 4420, 420);
  play(screen, [{ opacity: 1 }, { opacity: 1 }], 0, 5650).onfinish = fly;
  logo.style.visibility = 'visible';

  /* into the header */
  function fly() {
    if (flying) return; flying = true;
    var b = svg.getBoundingClientRect(), m = mark.getBoundingClientRect(), v = svg.viewBox.baseVal, ox = b.left - b.width * v.x / v.width, oy = b.top - b.height * v.y / v.height;
    var s = m.width / 824 / (b.width / v.width), ms = (skipped ? 620 : 1150) / (seen ? 1.2 : 1), o = { duration: ms, easing: 'cubic-bezier(.7,0,.16,1)', fill: 'forwards' };
    $('.i-disc', svg).animate([{ strokeWidth: 5, fillOpacity: 1 }, { strokeWidth: 12, fillOpacity: 0 }], o); $('.i-rib', svg).animate([{ opacity: 1 }, { opacity: 0, offset: .28 }, { opacity: 0 }], o);
    $('.i-ring', svg).animate([{ strokeWidth: 10 }, { strokeWidth: 12 }], o); svg.animate([{ color: '#fff' }, { color: getComputedStyle(mark).color }], o);
    if (!me.ask) bg.animate([{ opacity: 1 }, { opacity: 1, offset: .35 }, { opacity: 0 }], { duration: ms, fill: 'forwards' });
    logo.animate([{ transform: 'none' }, { transform: 'translate(' + (m.left + m.width / 2 - ox) + 'px,' + (m.top + m.height / 2 - oy) + 'px) scale(' + s + ')' }], o).onfinish = function () {
      if (!me.ask) { drop(); return; }
      root.classList.add('intro-ask'); logo.style.visibility = 'hidden'; me.ask();
    };
  }
  function leave() { if (over) return; root.classList.add('intro-out'); bg.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 520, easing: 'ease-out', fill: 'forwards' }).onfinish = drop; }
  function drop() { if (over) return; over = true; me.on = false; root.classList.remove('intro', 'intro-lock', 'intro-ask', 'intro-out'); screen.remove(); try { history.scrollRestoration = 'auto'; } catch (e) {} removeEventListener('keydown', key); }

  var skipped = false;
  function skip() { if (flying) return; skipped = true; all.forEach(function (a) { a.onfinish = null; a.finish(); }); fly(); }
  function key(e) { if (!flying && (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); skip(); } }
  screen.addEventListener('click', skip); addEventListener('keydown', key);
  setTimeout(function () { if (!flying) skip(); setTimeout(function () { if (!me.ask) drop(); }, 1500); }, 9000);   // whatever happens, the site is never left behind a black screen
})();
