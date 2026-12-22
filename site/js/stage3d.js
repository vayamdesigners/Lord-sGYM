/* Lord's Gym: the 3D layer. Loaded by site.js once a page is idle, and only on pages that have a [data-stage].
   Needs vendor/three.min.js (global THREE) and site.js (window.LG).

   Three stages, one per page:
     plates   home      the gold weight plate and the steel thali; both turn as you scroll, drag to spin
     figure   wellness  the body; lights the muscles named in LG3D.current.focus(['quads', 'back'])
     statues  training  one statue per goal; the page scroll turns him and changes the pose

   Every stage draws only when something moves and only while it is on screen. Until the first frame is ready
   (or for good, without WebGL) the poster image inside the stage is what people see. */
(function () {
  'use strict';
  var T = window.THREE, LG = window.LG;
  if (!T || !LG) return;
  var TAU = Math.PI * 2, clamp = LG.clamp, reduced = LG.reduced;
  var small = window.matchMedia('(max-width: 760px), (pointer: coarse)').matches;
  var EXT = document.documentElement.dataset.ext || 'glb', BASE = 'models/';
  var GROUPS = ['quads', 'glutes', 'calves', 'core', 'chest', 'back', 'shoulders', 'arms'];
  var BEHIND = { glutes: 1, back: 1, calves: 0.6 };

  /* A dark photo studio with bright softboxes. Metal looks like gold because of what it reflects,
     so this room matters more than the colour value of the metal. */
  function studio(renderer) {
    var room = new T.Scene(), box = new T.BoxGeometry(1, 1, 1);
    function panel(x, y, z, w, h, power, tint) {
      var m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(tint || 0xffffff).multiplyScalar(power), side: T.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); room.add(m);
    }
    room.add(new T.Mesh(box, new T.MeshBasicMaterial({ color: 0x2c2f3c, side: T.BackSide }))); room.children[0].scale.setScalar(20);
    panel(-5, 4.5, 5, 5, 2.6, 13, 0xfff0dc);      // key, high left
    panel(-6.4, -0.6, 6.2, 5.2, 4.6, 3.1, 0xffe8c8); // wide soft light the gold plate faces
    panel(6, 0.8, 3.4, 1.1, 7, 15, 0xfff6ea);     // tall strip, right
    panel(0, -5.5, 4, 7, 1.2, 3.2, 0xdfe8ff);     // low cool fill
    panel(1.6, 2.4, 8.5, 5.4, 4.2, 2.9, 0xfff0dc);  // big soft front: what a face-on plate reflects
    panel(-6.5, -1, -4, 1.2, 6, 9, 0xffe2b8);     // rim left
    panel(5, 4, -6, 3, 1.4, 9, 0xdff2ff);         // rim right
    var pm = new T.PMREMGenerator(renderer), env = pm.fromScene(room, 0.012).texture; pm.dispose(); return env;
  }

  /* ---- shared by all stages: renderer, sizing, on-demand drawing ---- */
  function Stage(el, opts) {
    var canvas = document.createElement('canvas'); canvas.setAttribute('aria-hidden', 'true'); el.appendChild(canvas);
    var r = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!opts.poster });
    var dpr = Math.min(window.devicePixelRatio || 1, small ? 1.6 : 1.75);
    r.setPixelRatio(dpr); r.outputColorSpace = T.SRGBColorSpace; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = opts.exposure || 1; r.setClearColor(0, 0);
    var scene = new T.Scene(); scene.environment = studio(r);
    var cam = new T.PerspectiveCamera(opts.fov || 24, 1, 0.1, 60);
    var self = { el: el, canvas: canvas, renderer: r, scene: scene, cam: cam, ready: false, frame: null, tick: null };
    var raf = 0, last = 0, visible = true, slow = 0, count = 0;
    function resize() {
      var w = el.clientWidth, h = el.clientHeight; if (!w || !h) return;
      r.setSize(w, h, false); cam.aspect = w / h; if (self.frame) self.frame(cam.aspect); cam.updateProjectionMatrix(); self.wake();
    }
    function loop(now) {
      raf = 0; var dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!self.ready) return;
      var again = self.tick ? self.tick(dt) : false;
      r.render(scene, cam);
      // a phone that cannot keep up drops to a lower resolution once, early, instead of stuttering
      if (dpr > 1 && count < 90) { count++; if (dt > 0.03) slow++; if (count === 90 && slow > 36) { dpr = 1; r.setPixelRatio(1); resize(); } }
      if (again) self.wake();
    }
    self.wake = function () { if (!raf && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(loop); } };
    self.show = function () { self.ready = true; resize(); requestAnimationFrame(function () { el.classList.add('live'); }); };
    self.isVisible = function () { return visible; };
    if ('ResizeObserver' in window) new ResizeObserver(resize).observe(el); else LG.onResize(resize);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) self.wake(); }, { rootMargin: '10% 0px' }).observe(el);
    document.addEventListener('visibilitychange', self.wake);
    return self;
  }
  var loader = new T.GLTFLoader(); loader.setMeshoptDecoder(T.MeshoptDecoder);
  function load(name) { return new Promise(function (ok, no) { loader.load(BASE + name + '.' + EXT, function (g) { ok(g.scene); }, undefined, no); }); }
  function each(root, fn) { root.traverse(function (o) { if (o.isMesh) fn(o); }); }
  function key(scene, color, power, x, y, z) { var l = new T.DirectionalLight(color, power); l.position.set(x, y, z); scene.add(l); return l; }

  /* horizontal drag with a little weight behind it; vertical swipes still scroll the page */
  function draggable(stage, onMove) {
    var id = null, x0 = 0, y0 = 0, last = 0, on = false, c = stage.canvas;
    c.addEventListener('pointerdown', function (e) { id = e.pointerId; x0 = last = e.clientX; y0 = e.clientY; on = e.pointerType === 'mouse'; if (on) c.setPointerCapture(id); });
    c.addEventListener('pointermove', function (e) {
      if (e.pointerId !== id) return;
      if (!on) { var ax = Math.abs(e.clientX - x0), ay = Math.abs(e.clientY - y0); if (ay > 8 && ay > ax) { id = null; return; } if (ax < 8) return; on = true; c.setPointerCapture(id); }
      onMove((e.clientX - last) * 0.0095); last = e.clientX; stage.el.classList.add('touched'); stage.wake();
    });
    function up() { id = null; on = false; } c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
  }

  /* ---------------------------------------------------------------- plates */
  function plates(el, opts) {
    var st = Stage(el, { fov: 26, exposure: 0.98, poster: opts.poster });
    key(st.scene, 0xfff1de, 1.5, -3, 4, 5); key(st.scene, 0xcfe0ff, 0.5, 4, -1, 4);
    var gold = new T.Group(), thali = new T.Group(), G = new T.Group(), S = new T.Group();   // outer: place and tilt, inner: turn
    gold.add(G); thali.add(S); st.scene.add(gold, thali);
    var roll = 0, scrollT = 0, scrollS = 0, spin = 0, vel = 0, px = 0, py = 0, sx = 0, sy = 0, time = 0;
    st.frame = function (aspect) {
      var tall = aspect < 1.12;
      // two plates overlapping like coins: side by side when the stage is wide, stacked on a diagonal when it is not
      gold.position.set(tall ? -0.40 : -0.74, tall ? -0.60 : -0.22, 0.45); thali.position.set(tall ? 0.40 : 0.86, tall ? 0.70 : 0.24, -0.55);
      var halfW = tall ? 1.50 : 1.98, halfH = tall ? 1.80 : 1.36, v = st.cam.fov * Math.PI / 360, h = Math.atan(Math.tan(v) * aspect);
      st.cam.position.set(0, 0, Math.max(halfH / Math.tan(v), halfW / Math.tan(h)) + 0.5); st.cam.lookAt(0, 0, 0);
    };
    st.tick = function (dt) {
      var k = Math.min(1, dt * 7);
      scrollS += (scrollT - scrollS) * k; sx += (px - sx) * k; sy += (py - sy) * k;
      if (Math.abs(vel) > 0.0004) { spin += vel; vel *= 0.95; } else { vel = 0; spin -= Math.sin(spin) * Math.min(1, dt * 1.6) * (Math.abs(spin % TAU) > 0.002 ? 1 : 0); }
      if (!reduced) time += dt;
      var sway = reduced ? 0 : Math.sin(time * 0.55);
      roll = LG.turn() ;
      gold.rotation.set(0.10 + sy * 0.10 - scrollS * 0.25, -0.40 + sx * 0.22 + sway * 0.10 + scrollS * 0.55 + spin, 0);
      G.rotation.z = roll - scrollS * TAU * 0.62;
      thali.rotation.set(-0.30 + sy * 0.10 + scrollS * 0.18, 0.36 + sx * 0.22 - sway * 0.08 - scrollS * 0.5, 0);
      S.rotation.z = 0.16 - roll * 0.6 + scrollS * TAU * 0.40;
      return !reduced || vel !== 0 || Math.abs(Math.sin(spin / 2)) > 0.002 || Math.abs(scrollT - scrollS) > 0.0005 || Math.abs(px - sx) + Math.abs(py - sy) > 0.002;
    };
    draggable(st, function (d) { spin += d; vel = d; });
    if (LG.fine) window.addEventListener('pointermove', function (e) { px = e.clientX / innerWidth - 0.5; py = e.clientY / innerHeight - 0.5; st.wake(); }, { passive: true });
    LG.onScroll(function (y, vh) { scrollT = clamp(y / vh, 0, 1.2); st.wake(); });
    Promise.all([load('plate'), load('thali')]).then(function (r) {
      each(r[0], function (o) {
        var n = o.material.name;
        o.material = n === 'web'
          ? new T.MeshPhysicalMaterial({ color: 0x15161c, metalness: 0, roughness: 0.38, clearcoat: 0.5, clearcoatRoughness: 0.25, envMapIntensity: 0.9 })
          : new T.MeshPhysicalMaterial({ color: n === 'letters' ? 0xf6d6a2 : 0xe6ba7c, metalness: 1, roughness: n === 'letters' ? 0.2 : 0.27, anisotropy: n === 'letters' ? 0 : 0.0, envMapIntensity: 1.25 });
      });
      each(r[1], function (o) {
        if (o.material.name === 'food') { o.material.alphaTest = 0.5; o.material.transparent = false; o.material.depthWrite = true; o.material.roughness = 0.55; o.material.envMapIntensity = 0.55; o.material.side = T.DoubleSide; }
        else o.material = new T.MeshPhysicalMaterial({ color: 0xc9cacd, metalness: 1, roughness: 0.22, envMapIntensity: 1.0, side: T.DoubleSide });
      });
      G.add(r[0]); S.add(r[1]); st.show(); if (opts.onReady) opts.onReady(st);
    }).catch(function () { el.classList.add('no3d'); });
    return st;
  }

  /* ------------------------------------------------- the body, as a statue */
  function statueMaterial(src, tone, metal, rough) {
    var m = new T.MeshPhysicalMaterial({ color: tone, metalness: metal, roughness: rough, map: src.map, normalMap: src.normalMap, envMapIntensity: 1.15 });
    if (src.normalScale) m.normalScale.copy(src.normalScale); return m;
  }
  function frameBody(st, top) { // whole body in view, whatever the stage's shape
    st.frame = function (aspect) {
      var lo = -0.05, hi = top || 1.80, v = st.cam.fov * Math.PI / 360, h = Math.atan(Math.tan(v) * aspect), mid = (lo + hi) / 2;
      st.cam.position.set(0, mid + 0.05, Math.max((hi - lo) / 2 / Math.tan(v), 0.47 / Math.tan(h)) + 0.12); st.cam.lookAt(0, mid, 0);
    };
  }
  function figure(el, opts) {
    var st = Stage(el, { fov: 22, exposure: 1.05, poster: opts.poster }), pivot = new T.Group(), hot = { value: new T.Color(0xe0a857) };
    st.scene.add(pivot); frameBody(st);
    key(st.scene, 0xffffff, 1.6, -2, 3, 4); key(st.scene, 0xffc9e6, 1.4, 3, 2, -3);
    var w0 = { value: new T.Vector4() }, w1 = { value: new T.Vector4() }, now = GROUPS.map(function () { return 0; }), goal = now.slice();
    var yaw = -0.35, yawT = -0.35, off = 0, vel = 0, scroll = 0, time = 0, pulse = { value: 0 };
    st.tick = function (dt) {
      var k = Math.min(1, dt * 5), busy = false;
      for (var i = 0; i < 8; i++) { var d = goal[i] - now[i]; if (Math.abs(d) > 0.002) busy = true; now[i] += d * k; }
      w0.value.fromArray(now, 0); w1.value.fromArray(now, 4);
      if (Math.abs(vel) > 0.0004) { off += vel; vel *= 0.94; busy = true; }
      yaw += (yawT - yaw) * Math.min(1, dt * 3.2); if (Math.abs(yawT - yaw) > 0.002) busy = true;
      if (!reduced) { time += dt; busy = true; }
      pulse.value = reduced ? 1 : 0.86 + 0.14 * Math.sin(time * 2.4);
      pivot.rotation.y = yaw + off + scroll * 0.9 + (reduced ? 0 : Math.sin(time * 0.5) * 0.10);
      return busy;
    };
    draggable(st, function (d) { off += d; vel = d; });
    LG.onScroll(function (y, vh) { scroll = clamp(y / vh, 0, 1.4); st.wake(); });
    st.focus = function (names) {
      goal = GROUPS.map(function (g) { return names.indexOf(g) > -1 ? 1 : 0; });
      var b = 0, f = 0; names.forEach(function (n) { if (BEHIND[n]) b += BEHIND[n]; else f += 1; });
      var target = b > f ? Math.PI - 0.55 : b === f ? Math.PI * 0.62 : -0.35;       // turn him so the lit muscles face you
      off = 0; vel = 0; var base = yaw; yawT = target + Math.round((base - target) / TAU) * TAU; st.wake();
    };
    load('figure').then(function (root) {
      each(root, function (o) {
        var m = o.material = statueMaterial(o.material, 0x3a3740, 0.82, 0.40);
        m.onBeforeCompile = function (s) {
          s.uniforms.uW0 = w0; s.uniforms.uW1 = w1; s.uniforms.uHot = hot; s.uniforms.uPulse = pulse;
          s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _m0; attribute vec4 _m1; varying vec4 vM0; varying vec4 vM1;')
            .replace('#include <begin_vertex>', '#include <begin_vertex>\nvM0 = _m0; vM1 = _m1;');
          s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vM0; varying vec4 vM1; uniform vec4 uW0; uniform vec4 uW1; uniform vec3 uHot; uniform float uPulse;')
            .replace('#include <map_fragment>', '#include <map_fragment>\nfloat lit = clamp(dot(vM0, uW0) + dot(vM1, uW1), 0.0, 1.0); float cav = 0.30 + 1.0 * texture2D(map, vMapUv).g;\ndiffuseColor.rgb = mix(diffuseColor.rgb, uHot * cav, lit);')
            .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uHot * lit * cav * 0.20 * uPulse;');
        };
      });
      pivot.add(root); if (opts.focus) st.focus(opts.focus); st.show(); if (opts.onReady) opts.onReady(st);
    }).catch(function () { el.classList.add('no3d'); });
    return st;
  }

  /* --------------------------------------- training: one statue per goal */
  function statues(el, opts) {
    var names = (el.dataset.models || 'statue-front').split(','), st = Stage(el, { fov: 22, exposure: 1.18, poster: opts.poster });
    var pivot = new T.Group(), slots = names.map(function () { return null; }), cur = 0, shown = 1, p = 0.13, ps = 0.13, off = 0, vel = 0, want = 0;
    st.scene.add(pivot); frameBody(st, 1.84);
    key(st.scene, 0xfff0da, 2.4, -2.4, 3, 4); key(st.scene, 0xffe0b0, 1.6, 2.6, 1.4, 3.4); key(st.scene, 0xbfe9ff, 0.9, 3, 2.4, -3);
    function fetch(i) {
      if (slots[i]) return; slots[i] = { group: null, mats: [] };
      load(names[i]).then(function (root) {
        var s = slots[i]; each(root, function (o) { o.material = statueMaterial(o.material, 0xe9bd80, 1, 0.36); s.mats.push(o.material); });
        s.group = root; root.visible = false; pivot.add(root); if (i === want) swap(i);
        if (!st.ready && i === 0) { root.visible = true; cur = 0; shown = 1; st.show(); if (opts.onReady) opts.onReady(st); setTimeout(function () { names.forEach(function (_, k) { fetch(k); }); }, 900); }
        st.wake();
      }).catch(function () { if (i === 0) el.classList.add('no3d'); });
    }
    function swap(i) { if (!slots[i] || !slots[i].group || i === cur) return; if (slots[cur] && slots[cur].group) slots[cur].group.visible = false; cur = i; slots[i].group.visible = true; shown = 0; }
    st.tick = function (dt) {
      ps += (p - ps) * Math.min(1, dt * 7); if (Math.abs(vel) > 0.0004) { off += vel; vel *= 0.94; } else vel = 0;
      if (shown < 1) { shown = Math.min(1, shown + dt * 3.2); var k = shown * shown * (3 - 2 * shown); slots[cur].mats.forEach(function (m) { m.transparent = k < 1; m.opacity = k; }); pivot.position.y = reduced ? 0 : (1 - k) * -0.05; }
      // one full turn per goal: he lingers facing you, and the pose changes while his back is turned
      var t = ps * names.length, q = t - Math.floor(t) - 0.5;
      pivot.rotation.y = -0.38 + (Math.floor(t) + q - Math.sin(q * TAU) * 0.13) * TAU + off;
      return Math.abs(p - ps) > 0.0004 || vel !== 0 || shown < 1;
    };
    draggable(st, function (d) { off += d; vel = d; });
    st.progress = function (v, index) { p = clamp(v, 0, 1); want = index; swap(index); st.wake(); };
    fetch(0); return st;
  }

  window.LG3D = { plates: plates, figure: figure, statues: statues, current: null };
})();
