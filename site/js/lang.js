/* Language. The first visit to the home page asks which language to use; after that the choice is
   remembered on this device. The words themselves are ordinary pages (/te/, /hi/ ...), so Google can
   read them and nothing is translated while the visitor waits. */
(function () {
  'use strict';
  var LG = window.LG, T = LG.T, $ = LG.$, $$ = LG.$$, root = document.documentElement, body = document.body;
  var LANGS = [['en', 'English', 'English'], ['hi', 'हिन्दी', 'Hindi'], ['te', 'తెలుగు', 'Telugu'], ['ta', 'தமிழ்', 'Tamil'], ['ur', 'اردو', 'Urdu'], ['mr', 'मराठी', 'Marathi'], ['kn', 'ಕನ್ನಡ', 'Kannada']];
  var TITLE = { en: 'Choose your language', hi: 'अपनी भाषा चुनें', te: 'మీ భాషను ఎంచుకోండి', ta: 'உங்கள் மொழியைத் தேர்ந்தெடுங்கள்', ur: 'اپنی زبان منتخب کریں', mr: 'तुमची भाषा निवडा', kn: 'ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆರಿಸಿ' };
  var cur = LG.lang, name = root.dataset.name || '', home = name === 'index', box = null;
  var store = { get: function () { try { return localStorage.getItem('lg-lang'); } catch (e) { return null; } }, set: function (v) { try { localStorage.setItem('lg-lang', v); } catch (e) {} } };
  var once = { get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { if (v) sessionStorage.setItem(k, v); else sessionStorage.removeItem(k); } catch (e) {} } };
  function known(c) { return LANGS.some(function (l) { return l[0] === c; }); }

  /* the same page in another language; a page that exists only in English sends you to the closest one that does not */
  function address(code) {
    var near = { training: 'training', learn: 'knowledge-hub' }[body.dataset.page] || 'index';
    return LG.page(name || near, LG.root + (code === 'en' ? '' : code + '/')) + (name ? location.hash : '');
  }
  function choose(code) {
    store.set(code);
    if (code === cur) { if (box) box.close(); settle(); return; }
    if (!(LG.intro && LG.intro.on) && box) box.close();                     // on the opening screen the choice stays up until the new page is there
    try { sessionStorage.setItem('lg-intro', 'in'); } catch (e) {}
    location.href = address(code);
  }
  /* the language is settled: open the site if the opening screen is still up, then the chat on a first visit */
  function settle() {
    var wait = 0; if (LG.intro && LG.intro.on) { LG.intro.leave(); wait = 700; }
    if (home && LG.openChat && once.get('lg-first')) { once.set('lg-first'); setTimeout(function () { LG.openChat(true); }, wait); }
  }

  function guess() {
    var want = (navigator.languages || [navigator.language || 'en']).map(function (l) { return l.slice(0, 2).toLowerCase(); });
    return want.filter(known)[0] || 'en';
  }
  function open(strip, full) {
    var look = 'langs' + (strip ? ' strip' : full ? ' full' : '');
    if (box) { box.className = look; } else {
      box = document.createElement('dialog'); box.className = look; box.setAttribute('aria-labelledby', 'langs-h'); box.setAttribute('translate', 'no');
      box.innerHTML = '<div class="langs-top"><img src="' + LG.root + 'img/disc-hub.webp" alt="" width="618" height="618"><div><h2 id="langs-h"></h2><p>One life. Live fit.</p></div></div><ul>' +
        LANGS.map(function (l) { return '<li><button type="button" class="pick" data-code="' + l[0] + '" lang="' + l[0] + '"><b>' + l[1] + '</b>' + (l[0] === 'en' ? '' : '<small lang="en">' + l[2] + '</small>') + '</button></li>'; }).join('') + '</ul>';
      body.appendChild(box);
      box.addEventListener('click', function (e) { var b = e.target.closest('.pick'); if (b) choose(b.dataset.code); });
      box.addEventListener('cancel', function () { if (!store.get()) { store.set(cur); settle(); } });
    }
    var hint = store.get() || (cur === 'en' ? guess() : cur);
    $('#langs-h', box).textContent = TITLE[hint] || TITLE.en; $('#langs-h', box).lang = hint;
    $$('.pick', box).forEach(function (b) { if (b.dataset.code === hint) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    if (box.open) return;
    if (strip) box.show(); else if (box.showModal) box.showModal(); else box.setAttribute('open', '');
    var first = $('.pick[aria-current]', box); if (first && !strip) first.focus({ preventScroll: true });
  }

  $$('[data-lang-now]').forEach(function (el) { el.textContent = LANGS.filter(function (l) { return l[0] === cur; })[0][1]; el.lang = cur; });
  $$('[data-lang-open]').forEach(function (b) { b.setAttribute('aria-label', LANGS.filter(function (l) { return l[0] === cur; })[0][1] + ': ' + T('Change language')); b.addEventListener('click', function () { open(false); }); });
  $$('.foot-langs a').forEach(function (a) { if (a.dataset.lang === cur && name) a.setAttribute('aria-current', 'true'); a.addEventListener('click', function (e) { e.preventDefault(); choose(a.dataset.lang); }); });

  var saved = store.get(); if (saved && !known(saved)) saved = null;
  if (cur !== 'en') { store.set(cur); }                                   // came straight to a translated page
  else if (saved && saved !== 'en' && home) { location.replace(address(saved)); return; }
  else if (saved && saved !== 'en') {                                     // an English-only page: its links lead back to the visitor's language
    var tr = (body.dataset.tr || '').split(' ');
    if (tr[0]) $$('a[href]').forEach(function (a) {
      var h = a.getAttribute('href'), m = h.match(/^(?:\.\.\/|\/|\.\/)?([a-z-]*)(?:\.html)?(#.*)?$/), to = m && (m[1] || (/^\.*\//.test(h) ? 'index' : ''));
      if (to && tr.indexOf(to) > -1 && !a.dataset.lang) a.setAttribute('href', LG.page(to, LG.root + saved + '/') + (m[2] || ''));
    });
  }
  if (cur === 'en' && !saved) {
    if (home) { once.set('lg-first', '1'); if (LG.intro && LG.intro.on) LG.intro.ask = function () { open(false, true); }; else open(false); } else setTimeout(function () { open(true); }, 1500);
  }
  LG.langOpen = open; LG.firstVisit = function () { return once.get('lg-first') === '1'; }; LG.firstDone = function () { once.set('lg-first'); };
})();
