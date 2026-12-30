/* Lord's Gym: the 3D layer. Loaded by site.js once a page is idle, and only on pages that have a [data-stage].
   Needs vendor/three.min.js (global THREE) and site.js (window.LG).

   Two stages, one per page:
     figure   wellness  an anatomical figure, every muscle a separate part; LG3D.current.focus(['quads', 'glutes'])
                        lights exactly those muscles, names them, and turns the figure to show them
     statues  training  one statue per goal; the page scroll turns him and changes the pose

   Every stage draws only when something moves and only while it is on screen. Until the first frame is ready
   (or for good, without WebGL) the poster image inside the stage is what people see. */
(function () {
  'use strict';
  var T = window.THREE, LG = window.LG;
  if (!T || !LG) return;
  var TAU = Math.PI * 2, clamp = LG.clamp, reduced = LG.reduced;
  var small = window.matchMedia('(max-width: 760px), (pointer: coarse)').matches;
  var EXT = document.documentElement.dataset.ext || 'glb', BASE = (window.LG.root || '') + 'models/';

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
  /* The muscle groups stored in models/muscles.glb (attribute _M: group number, ambient shade).
     Order matters: it is the number in the file. at: a point on the muscle, out: which way it faces, name: the label.
     FIBRE: which way each muscle's fibres run, for the body's left side (the right side is mirrored). Same order. */
  var FIBRE = [[0, 1, 0], [0.16, 1, 0.02], [0.72, -0.66, 0.1], [0.2, 1, 0], [0.08, 1, 0], [0.06, 1, 0], [0.05, 1, 0], [0.42, -0.9, 0], [0, 1, 0], [0.62, 0.74, -0.1], [0.94, 0.26, -0.2], [0.6, 0.78, 0.1],
    [0.9, 0.3, 0], [0.7, -0.68, 0.1], [0.05, 1, 0], [0.1, 1, 0], [0.2, -1, 0], [0.2, -1, 0], [0.18, -1, 0.1], [0.55, -0.6, 0.55]];
  var MUSCLES = [null,
    { id: 'quads', name: 'Front thighs', at: [0.104, 0.60, 0.10], out: [0.45, 0.89] },
    { id: 'glutes', name: 'Glutes', at: [0.10, 0.84, -0.11], out: [0.45, -0.89] },
    { id: 'hips', name: 'Side hips', at: [0.16, 0.90, 0.02], out: [0.97, 0.2] },
    { id: 'hams', name: 'Hamstrings', at: [0.09, 0.56, -0.08], out: [0.2, -0.98] },
    { id: 'calves', name: 'Calves', at: [0.10, 0.32, -0.08], out: [0.3, -0.95] },
    { id: 'shins', name: 'Shins', at: [0.115, 0.26, 0.03], out: [0.75, 0.66] },
    { id: 'inner', name: 'Inner thighs', at: [0.05, 0.68, 0.07], out: [-0.3, 0.95] },
    { id: 'abs', name: 'Abs', at: [0.05, 1.03, 0.14], out: [0.2, 0.98] },
    { id: 'sides', name: 'Sides of the waist', at: [0.135, 0.99, 0.05], out: [0.85, 0.5] },
    { id: 'chest', name: 'Chest', at: [0.10, 1.27, 0.125], out: [0.3, 0.95] },
    { id: 'lats', name: 'Back (lats)', at: [0.13, 1.15, -0.06], out: [0.5, -0.86] },
    { id: 'upperback', name: 'Upper back', at: [0.07, 1.31, -0.10], out: [0.2, -0.98] },
    { id: 'traps', name: 'Top of the shoulders', at: [0.07, 1.40, -0.03], out: [0.5, -0.86] },
    { id: 'lowerback', name: 'Lower back', at: [0.04, 1.02, -0.05], out: [0.15, -0.99] },
    { id: 'shoulders', name: 'Shoulders', at: [0.205, 1.32, 0.02], out: [0.9, 0.3] },
    { id: 'biceps', name: 'Biceps', at: [0.205, 1.16, 0.06], out: [0.3, 0.95] },
    { id: 'triceps', name: 'Triceps', at: [0.215, 1.15, -0.05], out: [0.4, -0.92] },
    { id: 'forearms', name: 'Forearms', at: [0.262, 0.91, 0.06], out: [0.75, 0.66] },
    { id: 'ribs', name: 'Serratus', at: [0.14, 1.20, 0.05], out: [0.75, 0.66] }];

  function figure(el, opts) {
    var st = Stage(el, { fov: 22, exposure: 1.06, poster: opts.poster }), pivot = new T.Group(), N = MUSCLES.length;
    st.scene.add(pivot);
    st.frame = function (aspect) {
      var lo = -0.03, hi = 1.68, v = st.cam.fov * Math.PI / 360, h = Math.atan(Math.tan(v) * aspect), mid = (lo + hi) / 2;
      st.cam.position.set(0, mid + 0.05, Math.max((hi - lo) / 2 / Math.tan(v), 0.40 / Math.tan(h)) + 0.12); st.cam.lookAt(0, mid, 0);
    };
    key(st.scene, 0xffffff, 1.9, -2.2, 2.6, 3.6); key(st.scene, 0xe6f4ff, 1.8, 3, 1.6, -2.6); key(st.scene, 0xffffff, 0.7, 2.6, 0.6, 3);
    var level = { value: new Float32Array(N) }, goal = new Float32Array(N), pulse = { value: 1 };
    var fibre = { value: FIBRE.map(function (f) { return new T.Vector3(f[0], f[1], f[2]).normalize(); }) };
    var yaw = -0.4, yawT = -0.4, off = 0, vel = 0, scroll = 0, time = 0, tags = [], P = new T.Vector3();

    // name tags that sit beside the lit muscles and hide while their side is turned away
    var layer = document.createElement('div'); layer.className = 'tags3d'; layer.setAttribute('aria-hidden', 'true'); el.appendChild(layer);
    function place() {
      if (!tags.length) return;
      var a = pivot.rotation.y, c = Math.cos(a), s = Math.sin(a), W = el.clientWidth, H = el.clientHeight, left = [], right = [];
      tags.forEach(function (t) {
        // the muscle exists on both sides of the body: label the side that faces the camera more
        var best = -2, bx = 0, bz = 0, bs = 1;
        [1, -1].forEach(function (k) { var ox = t.m.out[0] * k, oz = t.m.out[1], f = -ox * s + oz * c, x = t.m.at[0] * k, z = t.m.at[2]; f += 0.12 * (k === t.side ? 1 : 0); if (f > best) { best = f; bx = x * c + z * s; bz = -x * s + z * c; bs = k; } });
        P.set(bx, t.m.at[1], bz).project(st.cam); t.side = bs; t.x = (P.x + 1) / 2 * W; t.y = (1 - P.y) / 2 * H; t.on = best > 0.18; (t.x >= W / 2 ? right : left).push(t);
      });
      // balance the two columns, then keep the labels of one column from touching
      [left, right].forEach(function (list, i) {
        list = list.filter(function (t) { return t.on; }).sort(function (p, q) { return p.y - q.y; }); var y = 8, gap = t0h + 8;
        list.forEach(function (t) { t.ly = Math.max(y, t.y - t0h / 2); y = t.ly + gap; });
        for (var k = list.length - 1, lim = H - 8; k >= 0; k--) { if (list[k].ly + t0h > lim) list[k].ly = lim - t0h; lim = list[k].ly - 8; }
        list.forEach(function (t) { t.right = i === 1; });
      });
      tags.forEach(function (t) {
        t.el.classList.toggle('on', t.on); if (!t.on) return;
        var lx = t.right ? Math.min(W - t.w, W / 2 + reach(H)) : Math.max(0, W / 2 - reach(H) - t.w), ex = t.right ? lx : lx + t.w, ey = t.ly + t0h / 2, dx = t.x - ex, dy = t.y - ey;
        t.pill.style.transform = 'translate(' + lx.toFixed(1) + 'px,' + t.ly.toFixed(1) + 'px)';
        t.line.style.transform = 'translate(' + ex.toFixed(1) + 'px,' + ey.toFixed(1) + 'px) rotate(' + Math.atan2(dy, dx).toFixed(4) + 'rad) scaleX(' + (Math.hypot(dx, dy) / 100).toFixed(4) + ')';
        t.dot.style.transform = 'translate(' + t.x.toFixed(1) + 'px,' + t.y.toFixed(1) + 'px)';
      });
    }
    var t0h = 34; function reach(H) { return H * 0.255; }

    st.tick = function (dt) {
      var k = Math.min(1, dt * 5), busy = false;
      for (var i = 1; i < N; i++) { var d = goal[i] - level.value[i]; if (Math.abs(d) > 0.002) busy = true; level.value[i] += d * k; }
      if (Math.abs(vel) > 0.0004) { off += vel; vel *= 0.94; busy = true; }
      yaw += (yawT - yaw) * Math.min(1, dt * 3.2); if (Math.abs(yawT - yaw) > 0.002) busy = true;
      if (!reduced) { time += dt; busy = true; }
      pulse.value = reduced ? 1 : 0.9 + 0.1 * Math.sin(time * 2.2);
      pivot.rotation.y = yaw + off + scroll * 0.9 + (reduced ? 0 : Math.sin(time * 0.5) * 0.10);
      pivot.updateMatrixWorld(); place();
      return busy;
    };
    draggable(st, function (d) { off += d; vel = d; });
    LG.onScroll(function (y, vh) { scroll = clamp(y / vh, 0, 1.4); st.wake(); });
    st.focus = function (names) {
      var ox = 0, oz = 0; layer.textContent = ''; tags = [];
      for (var i = 1; i < N; i++) {
        var on = names.indexOf(MUSCLES[i].id) > -1; goal[i] = on ? 1 : 0; if (!on) continue;
        oz += MUSCLES[i].out[1]; ox += Math.abs(MUSCLES[i].out[0]) * 0.35;
        var t = { m: MUSCLES[i], side: 1, el: document.createElement('div') }; t.el.innerHTML = '<i class="l3"></i><i class="d3"></i><b></b>'; t.pill = t.el.lastChild; t.line = t.el.children[0]; t.dot = t.el.children[1]; t.pill.textContent = window.LG.T ? window.LG.T(MUSCLES[i].name) : MUSCLES[i].name; layer.appendChild(t.el); tags.push(t);
      }
      tags.forEach(function (t) { t.w = t.pill.offsetWidth; t0h = t.pill.offsetHeight || t0h; });
      // turn to the side where most of the lit muscles are; a three-quarter view shows a mixed set
      // turned a little further when the front and the back both matter
      var target = oz < -1.2 ? Math.PI - 0.62 : oz < 0.6 ? -2.05 : oz < 1.2 && names.indexOf('glutes') > -1 ? -1.5 : -0.42;
      off = 0; vel = 0; yawT = target + Math.round((yaw - target) / TAU) * TAU; st.wake();
    };
    load('muscles').then(function (root) {
      each(root, function (o) {
        var m = o.material = new T.MeshPhysicalMaterial({ color: 0x3b3843, metalness: 0.35, roughness: 0.42, envMapIntensity: 1.0 });
        var NOISE = 'float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }\n' +
          'float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + 1.0), f.x), f.y), f.z); }';
        /* Lit muscles look like living muscle: red flesh with a fine grain along the fibres and a slightly wet shine.
           The grain is noise stretched along each muscle's own direction, so it needs no picture and no extra download. */
        m.onBeforeCompile = function (s) {
          s.uniforms.uL = level; s.uniforms.uPulse = pulse; s.uniforms.uF = fibre;
          s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _m; uniform float uL[' + N + ']; uniform vec3 uF[' + N + ']; varying float vLit; varying float vAo; varying float vSkin; varying float vBlood; varying vec3 vP; varying vec3 vF;')
            .replace('#include <begin_vertex>', '#include <begin_vertex>\nint g = int(_m.x + 0.5); vLit = uL[g]; vAo = _m.y / 255.0; vSkin = _m.x < 0.5 ? 0.0 : 1.0; vP = vec3(abs(position.x), position.yz); vF = uF[g]; vBlood = 0.97 + 0.11 * sin(vP.x * 41.0 + vP.y * 23.0) * sin(vP.y * 37.0 - vP.z * 29.0);');
          s.fragmentShader = s.fragmentShader.replace('#include <common>', ['#include <common>', 'varying float vLit; varying float vAo; varying float vSkin; varying float vBlood; varying vec3 vP; varying vec3 vF; uniform float uPulse;',
            NOISE].join('\n'))
            .replace('#include <map_fragment>', ['#include <map_fragment>', 'float grain = 0.5; if (vSkin > 0.5) { vec3 fd = normalize(vF); float along = dot(vP, fd); vec3 across = vP - fd * along; grain = n3(across * 130.0 + fd * along * 4.5 + 40.0);',
              'if (vLit > 0.01) grain = mix(grain, n3(across * 300.0 + fd * along * 8.0 + 70.0), 0.4); }',
              'vec3 flesh = mix(vec3(0.150, 0.006, 0.014), vec3(0.440, 0.024, 0.044), smoothstep(0.16, 0.60, grain)); flesh = mix(flesh, vec3(0.770, 0.205, 0.235), smoothstep(0.52, 0.98, grain) * 0.60) * vBlood;',
              'diffuseColor.rgb = mix(diffuseColor.rgb * (0.25 + 0.95 * vAo) * mix(1.0, 0.72 + 0.56 * grain, vSkin), flesh * (0.12 + 0.98 * vAo * vAo), vLit);'].join('\n'))
            .replace('#include <normal_fragment_maps>', ['#include <normal_fragment_maps>', 'vec2 dg = vec2(dFdx(grain), dFdy(grain)) * vSkin * mix(0.10, 0.42, vLit); vec3 sx = normalize(dFdx(-vViewPosition)), sy = normalize(dFdy(-vViewPosition)), r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1);',
              'normal = normalize(abs(det) * normal - sign(det) * (dg.x * r1 + dg.y * r2));'].join('\n'))
            .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.36, vLit);')
            .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = mix(metalnessFactor, 0.0, vLit);')
            .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += flesh * vLit * vAo * 0.10 * uPulse;')
            .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= vAo; reflectedLight.indirectSpecular *= mix(0.15, 1.0, vAo); reflectedLight.directSpecular *= mix(0.3, 1.0, vAo);');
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

  window.LG3D = { figure: figure, statues: statues, current: null };
})();
