/* The assistant at the bottom right.

   1. A tapped suggestion is answered at once from the approved answers in js/kb/<language>.js.
   2. A typed question goes to the AI on our own server (/api/chat, see server/). The key stays there.
   3. If the AI is not set up, busy or offline, the approved answers are searched on this device instead,
      and anything they do not cover gets the phone number and WhatsApp. So the chat always works. */
(function () {
  'use strict';
  var LG = window.LG, T = LG.T, $ = LG.$, root = document.documentElement, body = document.body, rtl = root.dir === 'rtl';
  var CALL = 'tel:+916305814045', LOG = 'lg-chat', MAX = 500;
  var HERE = LG.lang === 'en' ? [] : 'index why-lords-gym faq wellness lifestyle training plan results visit knowledge-hub'.split(' ');   // pages this language has of its own
  var panel, log, hints, form, box, send, opener, KB = null, busy = false, offline = false;
  var store = { get: function () { try { return JSON.parse(sessionStorage.getItem(LOG)) || []; } catch (e) { return []; } }, set: function (v) { try { sessionStorage.setItem(LOG, JSON.stringify(v.slice(-24))); } catch (e) {} } };
  var talk = store.get();   // [{ me: true|false, text: '...' }], kept only until the tab is closed

  /* ---------- finding an approved answer on this device ---------- */
  var STOP = {}; ('a an the is are am was be do does did can could will would should i me my we you your u it its come too much many feel get very really to of in on at for and or if with from this that there any some have has had please tell about know want need hi hello hey sir madam bro ' +
    'kya hai hain ka ki ke ko se me mein mai main aap aapka mera hum kar karna karne sakta sakte sakti ho hota batao bataiye aur ya ' +
    'undi unda enti cheppandi cheppu naku nenu mee meeru ki ku lo tho ani ante cheyyali cheyali ' +
    'enna iruku irukka naan ungal unga la oru ethu yenu ide idiya nanu nimma alli aahe ahe kay mala tumcha tumchi madhe ' +
    'जिम है हैं क्या का की के को से में मैं मुझे मेरा आप आपका हूं हूँ सकते सकता सकती कर करना कैसे आहे आहेत का मला मी तुमचा तुमची शकतो शकते शकतात कसं कशी काय జిమ్ ఏమిటి ఏంటి నాకు నేను మీరు ఉంది ఉందా ఎలా ఎంత ' +
    'ஜிம் என்ன எனக்கு நான் நீங்கள் உள்ளது எப்படி ಜಿಮ್ ಏನು ನನಗೆ ನಾನು ನೀವು ಇದೆ ಹೇಗೆ جم ہے ہیں کیا کا کی کے کو سے میں مجھے میرا آپ سکتے سکتا سکتی کر کرنا کیسے gym jim lords lord').split(' ').forEach(function (w) { STOP[w] = 1; });
  function tokens(t) {
    return (t || '').toLowerCase().normalize('NFKC').replace(/['’`]/g, '').split(/[^\p{L}\p{M}\p{N}]+/u).filter(function (w) { return w && !STOP[w] && (w.length > 1 || /\d/.test(w)); });
  }
  function like(a, b) {
    if (a === b) return 1;
    var n = Math.min(a.length, b.length), latin = /^[a-z0-9]+$/.test(a + b), need = latin ? 4 : 3, i = 0;
    while (i < n && a[i] === b[i]) i++;
    return i >= need && i >= n - 1 && i >= Math.max(a.length, b.length) * (latin ? 0.6 : 0.45) ? 0.8 : 0;
  }
  function index(kb) {
    var seen = {};
    kb.items.forEach(function (it) { it.t = [[tokens(it.k), 1.15], [tokens(it.q), 1], [tokens(it.a), 0.3]]; var all = {}; it.t.forEach(function (f) { f[0].forEach(function (w) { all[w] = 1; }); }); Object.keys(all).forEach(function (w) { seen[w] = (seen[w] || 0) + 1; }); });
    kb.rare = function (w) { return Math.log(1 + kb.items.length / (seen[w] || 0.7)); };
    return kb;
  }
  function find(text) {
    var q = tokens(text).slice(0, 24), best = null, top = 0, total = 0; if (!KB) return null;
    if (!q.length) return /how much/i.test(text) ? KB.items.filter(function (x) { return x.i === 'fees'; })[0] : null;
    q.forEach(function (w) { total += KB.rare(w); });
    KB.items.forEach(function (it) {
      var score = 0;
      q.forEach(function (w) { var hit = 0; it.t.forEach(function (f) { f[0].forEach(function (x) { var s = like(w, x) * f[1]; if (s > hit) hit = s; }); }); score += hit * KB.rare(w); });
      if (score > top) { top = score; best = it; }
    });
    return best && top >= 1.5 && top / total >= 0.36 ? best : null;
  }

  /* ---------- drawing ---------- */
  function make(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function link(href, text, out) { var a = make('a', '', text); a.href = href; if (out) { a.target = '_blank'; a.rel = 'noopener'; } return a; }
  /* answers are shown as plain text; only our phone numbers and our own pages become links */
  function write(el, text, about) {
    el.textContent = ''; if (about) el.append(make('b', '', about));   // which approved question this answers, so a 'No' cannot be misread
    var re = /(\b\d{5} ?\d{5}\b|\b14416\b)|(?:https?:\/\/)?(?:www\.)?lordsgym\.in(\/[a-z0-9/-]*)?/gi, at = 0, m;
    while ((m = re.exec(text))) {
      el.append(text.slice(at, m.index)); at = m.index + m[0].length;
      if (m[1]) { var a = link(m[1] === '14416' ? 'tel:14416' : 'tel:+91' + m[1].replace(' ', ''), m[1]); a.dir = 'ltr'; el.append(a); }
      else { var page = (m[2] || '/').replace(/^\/|\/$/g, ''); el.append(link(LG.page(page || 'index', HERE.indexOf(page || 'index') < 0 ? LG.root : ''), 'lordsgym.in/' + page)); }
    }
    el.append(text.slice(at));
  }
  function bubble(me, text, about) { var el = make('div', 'msg ' + (me ? 'me' : 'bot')); el.dir = 'auto'; if (text) write(el, text, about); log.append(el); down(); return el; }
  function down() { log.scrollTop = talk.length ? log.scrollHeight : 0; }
  function note(me, text, about) { talk.push({ me: me, text: text, q: about }); store.set(talk); }
  function suggest(ids) {
    hints.textContent = '';
    ids.forEach(function (id) {
      var it = KB.items.filter(function (x) { return x.i === id; })[0]; if (!it) return;
      var b = make('button', '', it.q); b.type = 'button';
      b.addEventListener('click', function () { if (busy) return; bubble(true, it.q); note(true, it.q); answer(it.a); suggest(next(id)); });
      hints.append(b);
    });
    hints.classList.toggle('row', talk.length > 0); down();
  }
  function next(id) { var said = talk.map(function (m) { return m.text; }), list = KB.items.map(function (x) { return x.i; }), at = list.indexOf(id); return list.slice(at + 1).concat(list.slice(0, at)).filter(function (i) { return said.indexOf(KB.items[list.indexOf(i)].q) < 0; }).slice(0, 3); }
  function answer(text, el, about) { if (el) { el.classList.remove('wait'); write(el, text, about); } else bubble(false, text); note(false, text, about); down(); }
  var SORRY = function () { return T("I don't have an answer to that one. Please ask the gym directly: call 63058 14045, or tap WhatsApp below."); };

  /* Someone in distress is answered at once, on this device, whether or not the AI is running. */
  var DANGER = /suicid|kill my ?self|(want|going|wanna) to die|end my life|(hurt|harm|cut)(ing)? my ?self|self.?harm|khudkushi|khud ?kushi|aatm?ahatya|atmahatya|marna chaht|mar jaana chaht|chanipov|tharkolai|saaga|saayabeku|आत्महत्या|मरना चाह|मर जाना|जीव द्या|मरायचं|ఆత్మహత్య|చనిపోవాల|చచ్చిపో|தற்கொலை|சாக வேண்டும்|செத்து|ಆತ್ಮಹತ್ಯೆ|ಸಾಯಬೇಕು|ಸಾಯ್ಬೇಕು|خودکشی|خود کشی|مرنا چاہ/i;
  var LOW = /depress|hopeless|lonely|anxiety|panic|udaas|डिप्रेशन|उदास|डिप्रेस|చాలా బాధ|డిప్రెషన్|டிப்ரஷன்|ಖಿನ್ನತೆ|ಡಿಪ್ರೆಷನ್|ڈپریشن|اداس/i;
  var CARE = function () { return T("I'm sorry you are going through this. Please talk to someone now. Tele-MANAS is free, day and night, and speaks your language: call 14416. If you are in danger, call 112."); };

  /* ---------- asking ---------- */
  function ask(text) {
    if (busy) return; text = text.trim().slice(0, MAX); if (!text) return;
    bubble(true, text); note(true, text); hints.textContent = ''; box.value = ''; busy = true; send.disabled = true;
    var el = bubble(false, ''), got = ''; el.classList.add('wait');
    function finish(t, about) { busy = false; send.disabled = false; answer(t, el, about); }
    function here() { if (LOW.test(text)) { finish(CARE()); suggest(KB.start.slice(0, 3)); return; } var it = find(text); if (it) finish(it.a, it.q); else finish(SORRY()); suggest(it ? next(it.i) : KB.start.slice(0, 3)); }
    if (DANGER.test(text)) { finish(CARE()); return; }
    if (offline) { setTimeout(here, 350); return; }
    var chat = talk.slice(-9).map(function (m) { return { role: m.me ? 'user' : 'assistant', content: (m.q ? m.q + '\n' : '') + m.text }; });
    while (chat.length && chat[0].role !== 'user') chat.shift();
    /* two questions in a row can only happen after a broken answer: keep the last one */
    chat = chat.filter(function (m, i) { return !chat[i + 1] || chat[i + 1].role !== m.role; });
    (window.LG_ASK || server)(chat, LG.lang, function (so) { got = so; if (got) { el.classList.remove('wait'); write(el, got); down(); } })
      .then(function (t) { t = (t || got || '').trim(); if (t) finish(t); else here(); })
      .catch(function (e) { if (e && e.off) offline = true; if (got.length > 40) finish(got); else here(); });
  }
  /* our own server: sends the last few messages, reads the answer as it is written */
  function server(chat, lang, show) {
    var stop = new AbortController(), timer = setTimeout(function () { stop.abort(); }, 30000);
    return fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ lang: lang, messages: chat }), signal: stop.signal }).then(function (r) {
      if (!r.ok || !r.body || !/^text\/plain/.test(r.headers.get('Content-Type') || '')) { var e = new Error('chat ' + r.status); e.off = r.status !== 429; throw e; }
      var read = r.body.getReader(), dec = new TextDecoder(), all = '';
      return (function more() { return read.read().then(function (x) { if (x.done) return all; all += dec.decode(x.value, { stream: true }); show(all); return more(); }); })();
    }).finally(function () { clearTimeout(timer); });
  }

  /* ---------- the window ---------- */
  function load() {
    if (KB) return Promise.resolve();
    return new Promise(function (ok, no) { var s = make('script'); s.src = LG.root + 'js/kb/' + LG.lang + '.js'; s.onload = function () { KB = index(window.LG_KB); ok(); }; s.onerror = no; document.head.append(s); });
  }
  function build() {
    panel = make('section', 'chat'); panel.hidden = true; panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-labelledby', 'chat-h'); panel.dataset.cursor = 'heart';
    panel.innerHTML = '<div class="chat-top"><img src="' + LG.root + 'img/hub-s.webp" alt="" width="200" height="200"><div><h2 id="chat-h"></h2><p></p></div><button class="chat-x" type="button"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 3l14 14M17 3 3 17" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg></button></div>' +
      '<div class="chat-log" role="log" aria-live="polite" tabindex="0"></div><div class="chat-hints"></div>' +
      '<form autocomplete="off"><input type="text" maxlength="' + MAX + '" enterkeyhint="send"><button type="submit"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></button></form><div class="chat-foot"></div>';
    log = $('.chat-log', panel); hints = $('.chat-hints', panel); form = $('form', panel); box = $('input', panel); send = $('form button', panel);
    $('#chat-h', panel).textContent = T("Lord's Gym assistant"); $('.chat-top p', panel).textContent = T('AI, not a doctor. It can make mistakes.');
    $('.chat-x', panel).setAttribute('aria-label', T('Close the chat')); log.setAttribute('aria-label', T('Conversation')); box.placeholder = T('Type your question'); box.setAttribute('aria-label', T('Type your question')); send.setAttribute('aria-label', T('Send'));
    var foot = $('.chat-foot', panel); foot.append(link(CALL, T('Call the gym')), link(LG.wa("Hello Lord's Gym, I have a question."), 'WhatsApp', true));
    $('.chat-x', panel).addEventListener('click', close);
    panel.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
    form.addEventListener('submit', function (e) { e.preventDefault(); ask(box.value); });
    body.append(panel);
    if (window.visualViewport) visualViewport.addEventListener('resize', function () { var k = Math.max(0, innerHeight - visualViewport.height - visualViewport.offsetTop); k = k > 90 ? k : 0; root.style.setProperty('--kb', k + 'px'); root.classList.toggle('kb', k > 0); if (k) down(); });
  }
  function open(first) {
    if (!panel) build();
    load().then(function () {
      if (!log.childNodes.length) {
        bubble(false, T("Hi! I'm the gym's AI assistant. Ask me about timings, fees, training, food or a health condition."));
        talk.forEach(function (m) { bubble(m.me, m.text, m.q); });
        suggest(talk.length ? next(KB.start[0]) : KB.start);
      }
      panel.hidden = false; opener.classList.add('away'); opener.setAttribute('aria-expanded', 'true'); down();
      if (!first && matchMedia('(pointer: fine)').matches) box.focus();   // no keyboard jumping up on phones, no stolen focus on the first visit
    }).catch(function () { location.href = CALL; });
  }
  function close() { panel.hidden = true; opener.classList.remove('away'); opener.setAttribute('aria-expanded', 'false'); opener.focus({ preventScroll: true }); }

  opener = make('button', 'ask'); opener.type = 'button'; opener.setAttribute('aria-haspopup', 'dialog'); opener.setAttribute('aria-expanded', 'false'); opener.dataset.cursor = 'heart';
  opener.innerHTML = '<img src="' + LG.root + 'img/hub-s.webp" alt="" width="200" height="200">'; opener.append(make('span', '', T('Ask us')));
  opener.addEventListener('click', function () { open(false); }); body.append(opener);
  /* phones: once people read on, the button shrinks to the emblem so it covers less of the page */
  if (window.IntersectionObserver) { var mark = make('i', 'ask-mark'); body.append(mark); new IntersectionObserver(function (e) { opener.classList.toggle('small', !e[0].isIntersecting); }).observe(mark); }
  LG.openChat = open;
  /* the first visit: pick a language, and the chat introduces itself */
  if (root.dataset.name === 'index' && LG.lang !== 'en' && LG.firstVisit && LG.firstVisit()) { LG.firstDone(); setTimeout(function () { open(true); }, 900); }
})();
