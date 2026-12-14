/* Lord's Gym: home-page 3D.
   1) Hero: one physique in five poses (five Tripo models). He turns a full 360 degrees in each pose, then the
      next pose fades in. Drag to turn him yourself; Pause stops the turn.
   2) Floating gym equipment behind the page, built in code. Held back while the hero is on screen.
   Loaded once the page is idle (see home.js). Needs vendor/three.gym.min.js (global THREE) and common.js (window.LG).
   Plain fallbacks: a poster for the hero, nothing at all for the background. */
(function () {
  'use strict';
  var T = window.THREE, LG = window.LG;
  if (!T || !LG) return;
  var reduced = LG.reduced, clamp = LG.clamp;
  var small = window.matchMedia('(max-width: 760px), (pointer: coarse)').matches;

  function environment(renderer) {
    var pm = new T.PMREMGenerator(renderer), env = pm.fromScene(new T.RoomEnvironment(), 0.04).texture;
    pm.dispose(); return env;
  }
  function onVisible(el, cb) {
    if (!('IntersectionObserver' in window)) { cb(true); return; }
    new IntersectionObserver(function (es) { cb(es[0].isIntersecting); }, { threshold: 0.01 }).observe(el);
  }
  function softDisc(alpha) {
    var c = document.createElement('canvas'); c.width = c.height = 256;
    var g = c.getContext('2d'), grd = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grd.addColorStop(0, 'rgba(0,0,0,' + alpha + ')'); grd.addColorStop(0.55, 'rgba(0,0,0,' + alpha * 0.45 + ')'); grd.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
    var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
  }
  var ease = function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

  /* =====================================================================
     HERO: one pose per full turn, then the next pose
     Each pose is its own model (stage data-models, comma-separated). Only the pose on show and the next one are
     kept in memory, so phones never hold all five. The next pose is fetched and uploaded to the GPU while the
     current one turns, so the change itself never stalls.
     opts: turn (seconds per 360), onReady(), onPose(i), onTurn(progress 0..1)
     ===================================================================== */
  function Hero(stage, opts) {
    opts = opts || {};
    var FILES = (stage.dataset.models || '').split(',').map(function (x) { return x.trim(); }).filter(Boolean);
    if (!FILES.length) return null;
    // the turn is the point of the hero, so it keeps going when the system asks for less motion,
    // but slower, with plain fades; the Pause button stops it for anyone
    var TURN = (opts.turn || (small ? 11 : 12)) * (reduced ? 1.6 : 1), OUT = reduced ? 0.25 : 0.4, IN = reduced ? 0.3 : 0.55, TAU = Math.PI * 2;
    var canvas = document.createElement('canvas');
    canvas.className = 'hv-3d'; canvas.setAttribute('aria-hidden', 'true');
    stage.appendChild(canvas);
    var dprCap = Math.min(window.devicePixelRatio || 1, small ? 1.5 : 1.75);
    var renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!opts.poster });
    renderer.setPixelRatio(dprCap);
    renderer.outputColorSpace = T.SRGBColorSpace;
    renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.2;
    renderer.setClearColor(0x000000, 0);
    var scene = new T.Scene(); scene.environment = environment(renderer);
    var cam = new T.PerspectiveCamera(24, 1, 0.1, 40);
    // neutral studio light: warm key, cool fill, a gold and a pale-cyan rim to lift him off the navy
    scene.add(new T.HemisphereLight(0xe6ecff, 0x2a2018, 0.8));
    var key = new T.DirectionalLight(0xfff2e2, 2.35); key.position.set(-2.2, 3.4, 3.6); scene.add(key);
    var fill = new T.DirectionalLight(0xc8d8ff, 0.45); fill.position.set(3, 1.2, 2.6); scene.add(fill);
    var rimG = new T.DirectionalLight(0xffd18a, 1.5); rimG.position.set(2.8, 2.6, -3.2); scene.add(rimG);
    var rimC = new T.DirectionalLight(0xa8ecff, 1.0); rimC.position.set(-3, 2.2, -3); scene.add(rimC);
    var shadow = new T.Mesh(new T.PlaneGeometry(1.5, 1.5), new T.MeshBasicMaterial({ map: softDisc(0.7), transparent: true, depthWrite: false }));
    shadow.rotation.x = -Math.PI / 2; shadow.position.y = 0.002; scene.add(shadow);
    var pivot = new T.Group(); scene.add(pivot);

    // frame the whole body, whatever the stage's shape (every pose is scaled to 1.75 m, raised fists included)
    var TOP = 1.84, BOTTOM = -0.12, HALFW = 0.62;
    function frameCamera() {
      var vfov = cam.fov * Math.PI / 180, hfov = 2 * Math.atan(Math.tan(vfov / 2) * cam.aspect);
      var needH = (TOP - BOTTOM) / 2 / Math.tan(vfov / 2), needW = HALFW / Math.tan(hfov / 2), mid = (TOP + BOTTOM) / 2;
      cam.position.set(0, mid + 0.06, Math.max(needH, needW)); cam.lookAt(0, mid, 0);
    }
    function resize() {
      var w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
      renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); frameCamera(); kick();
    }
    if ('ResizeObserver' in window) new ResizeObserver(resize).observe(stage); else LG.onResize(resize);

    // ---- models: load on demand, keep at most two ----
    var loader = new T.GLTFLoader(); loader.setMeshoptDecoder(T.MeshoptDecoder);
    var slots = FILES.map(function (src) { return { src: src, group: null, mats: [], promise: null }; });
    function load(i) {
      var m = slots[i];
      if (m.promise) return m.promise;
      m.promise = new Promise(function (res, rej) {
        loader.load(m.src, function (g) {
          var root = g.scene; m.mats = [];
          root.traverse(function (o) {
            if (!o.isMesh) return;
            o.material.envMapIntensity = 0.5; m.mats.push(o.material);
            ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'].forEach(function (k) { if (o.material[k]) renderer.initTexture(o.material[k]); });
          });
          m.group = new T.Group(); m.group.add(root); m.group.visible = false; pivot.add(m.group);
          setOpacity(m, 0);
          res(m);
        }, undefined, function (e) { m.promise = null; rej(e); });
      });
      return m.promise;
    }
    function unload(i) {
      var m = slots[i]; if (!m.group) return;
      pivot.remove(m.group);
      m.group.traverse(function (o) {
        if (!o.isMesh) return;
        o.geometry.dispose();
        ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'].forEach(function (k) { if (o.material[k]) o.material[k].dispose(); });
        o.material.dispose();
      });
      m.group = null; m.mats = []; m.promise = null;
    }
    function setOpacity(m, a) {
      if (!m.group) return;
      m.group.visible = a > 0.001;
      m.mats.forEach(function (mt) { mt.opacity = a; mt.transparent = a < 0.999; mt.depthWrite = a > 0.5; });
    }
    function keepOnly(a, b) { slots.forEach(function (m, i) { if (i !== a && i !== b) unload(i); }); }

    var cur = 0, target = -1, phase = 'show', t = 0, ready = false, paused = false;
    var FRONT = 0.5, angle = FRONT, poseStart = FRONT, poseLen = Math.PI * 2, vel = 0, hover = 0, hoverS = 0, dragging = false, visible = true, spin = 1;
    var nextOf = function (i) { return (i + 1) % slots.length; };
    function preloadNext() { if (slots.length > 1) load(nextOf(cur)).catch(function () {}); }

    load(0).then(function () {
      // the first pose appears at once, at the poster's angle, so the poster can simply fade off it
      setOpacity(slots[0], 1); ready = true; phase = 'show'; resize(); kick();
      if (opts.onPose) opts.onPose(0);
      if (opts.onReady) opts.onReady();
      setTimeout(preloadNext, 800);              // the second pose follows once the first is on screen
    }, function () { if (opts.onError) opts.onError(); });

    function change(i) {          // start the change to pose i (once it has loaded)
      if (!ready || phase === 'out' || i === cur) return;
      target = i;
      load(i).then(function () { if (target === i && phase !== 'out') { phase = 'out'; t = 0; kick(); } }).catch(function () { target = -1; });
    }

    // drag to turn (horizontal drags only on touch, so the page still scrolls)
    var x0 = 0, y0 = 0, lastX = 0, decided = false, pid = null;
    canvas.addEventListener('pointerdown', function (e) {
      if (!ready) return;
      pid = e.pointerId; x0 = lastX = e.clientX; y0 = e.clientY; decided = e.pointerType === 'mouse'; dragging = decided;
      if (decided) { canvas.setPointerCapture(pid); document.body.classList.add('grabbing'); }
    });
    canvas.addEventListener('pointermove', function (e) {
      var r = canvas.getBoundingClientRect();
      if (e.pointerType === 'mouse' && !dragging) { hover = ((e.clientX - r.left) / r.width - 0.5) * 0.35; kick(); }
      if (e.pointerId !== pid) return;
      if (!decided) {
        if (Math.abs(e.clientX - x0) > 8 && Math.abs(e.clientX - x0) > Math.abs(e.clientY - y0)) { decided = dragging = true; canvas.setPointerCapture(pid); document.body.classList.add('grabbing'); }
        else if (Math.abs(e.clientY - y0) > 8) { pid = null; return; }
      }
      if (!dragging) return;
      var dx = e.clientX - lastX; lastX = e.clientX; angle += dx * 0.011; vel = dx * 0.011; stage.classList.add('turned'); kick();
    });
    function release() { dragging = false; pid = null; document.body.classList.remove('grabbing'); }
    canvas.addEventListener('pointerup', release); canvas.addEventListener('pointercancel', release);
    canvas.addEventListener('pointerleave', function () { hover = 0; kick(); });

    // quality guard: if frames run long on this device, drop the pixel ratio once
    var slow = 0, frames = 0, downgraded = false;
    var raf = null, last = 0;
    function kick() { if (!raf && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(loop); } }
    function loop(now) {
      raf = null;
      var dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!ready) return;
      var busy = false, m = slots[cur];
      if (!downgraded && frames < 120) { frames++; if (dt > 0.026) slow++; if (frames === 120 && slow > 45 && dprCap > 1) { renderer.setPixelRatio(1); downgraded = true; resize(); } }

      // turn: eases down while a pose changes, then back to speed
      if (!dragging) {
        if (Math.abs(vel) > 0.0005) { angle += vel; vel *= 0.93; busy = true; }
        else if (!paused) { spin += ((phase === 'show' ? 1 : 0.3) - spin) * Math.min(1, dt * 3); angle += dt * TAU / TURN * spin; busy = true; }
      }
      var prog = clamp((angle - poseStart) / poseLen, 0, 1);
      if (opts.onTurn) opts.onTurn(phase === 'show' || phase === 'in' ? prog : 1);
      if (phase === 'show' && prog >= 1 && slots.length > 1 && target < 0) change(nextOf(cur));

      if (phase === 'out') {                      // current pose fades away
        t = Math.min(1, t + dt / OUT); setOpacity(m, 1 - ease(t)); busy = true;
        if (t >= 1) {
          setOpacity(m, 0); cur = target; target = -1; m = slots[cur];
          phase = 'in'; t = 0; poseStart = angle;
          // this pose runs until he faces front again, after at least three quarters of a turn, so every change happens facing you
          var end = angle + 0.75 * TAU; end += ((FRONT - end) % TAU + TAU) % TAU; poseLen = end - angle;
          keepOnly(cur, nextOf(cur));
          if (opts.onPose) opts.onPose(cur);
        }
      }
      if (phase === 'in') {                       // next pose rises in
        t = Math.min(1, t + dt / IN); var k = ease(t);
        setOpacity(m, k); if (m.group) m.group.position.y = reduced ? 0 : (1 - k) * -0.035; busy = true;
        if (t >= 1) { phase = 'show'; preloadNext(); }
      }
      hoverS += (hover - hoverS) * Math.min(1, dt * 4);
      if (Math.abs(hover - hoverS) > 0.001) busy = true;
      pivot.rotation.y = angle + hoverS;
      renderer.render(scene, cam);
      if (busy || dragging || phase !== 'show') kick();
    }
    onVisible(stage, function (v) { visible = v; if (v) kick(); });
    document.addEventListener('visibilitychange', function () { last = performance.now(); kick(); });
    resize();
    return {
      goTo: function (i) { change(((i % slots.length) + slots.length) % slots.length); },
      pause: function () { paused = true; },
      play: function () { paused = false; kick(); },
      get paused() { return paused; },
      kick: kick, renderer: renderer, canvas: canvas
    };
  }

  /* =====================================================================
     FLOATING EQUIPMENT
     ===================================================================== */
  function Equipment() {
    if (navigator.connection && navigator.connection.saveData) return null;
    var canvas = document.createElement('canvas');
    canvas.id = 'gym-bg'; canvas.setAttribute('aria-hidden', 'true');
    document.body.insertBefore(canvas, document.body.firstChild);
    var renderer = new T.WebGLRenderer({ canvas: canvas, antialias: !small, alpha: true, powerPreference: 'low-power' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, small ? 1 : 1.5));
    renderer.outputColorSpace = T.SRGBColorSpace; renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
    renderer.setClearColor(0x000000, 0);
    var scene = new T.Scene(); scene.environment = environment(renderer);
    scene.fog = new T.Fog(0x0a0f24, 11, 25);
    var cam = new T.PerspectiveCamera(35, 1, 0.1, 60); cam.position.set(0, 0, 12);
    scene.add(new T.HemisphereLight(0x9fc4ff, 0x12081a, 0.45));
    var key = new T.DirectionalLight(0xffffff, 1.4); key.position.set(4, 7, 9); scene.add(key);
    var rc = new T.DirectionalLight(0x8fdcff, 1.4); rc.position.set(-7, 2, -5); scene.add(rc);
    var rm = new T.DirectionalLight(0xffcf86, 1.1); rm.position.set(7, -3, -5); scene.add(rm);

    var M = {
      rubber: new T.MeshStandardMaterial({ color: 0x14151a, roughness: 0.6, metalness: 0, envMapIntensity: 0.5 }),
      hex: new T.MeshStandardMaterial({ color: 0x14151a, roughness: 0.55, metalness: 0, envMapIntensity: 0.5, flatShading: true }),
      chrome: new T.MeshStandardMaterial({ color: 0xdfe3ea, roughness: 0.2, metalness: 1, envMapIntensity: 1.0 }),
      gold: new T.MeshStandardMaterial({ color: 0xe2b547, roughness: 0.3, metalness: 1, envMapIntensity: 0.9 }),
      iron: new T.MeshStandardMaterial({ color: 0x18191e, roughness: 0.78, metalness: 0.35, envMapIntensity: 0.6 }),
      rope: new T.MeshStandardMaterial({ color: 0x24262d, roughness: 0.9, metalness: 0, envMapIntensity: 0.3 })
    };
    var seg = small ? 0.6 : 1;
    function cyl(rt, rb, h, n, mat, open) { return new T.Mesh(new T.CylinderGeometry(rt, rb, h, Math.max(6, Math.round(n * seg)), 1, !!open), mat); }
    function sideways(m) { m.rotation.z = Math.PI / 2; return m; }

    function dumbbell() {
      var g = new T.Group();
      g.add(sideways(cyl(0.055, 0.055, 1.0, 24, M.chrome)));
      [-1, 1].forEach(function (s) {
        var head = sideways(new T.Mesh(new T.CylinderGeometry(0.27, 0.27, 0.34, 6), M.hex)); head.position.x = s * 0.6; head.rotation.x = Math.PI / 6; g.add(head);
        var ring = sideways(cyl(0.1, 0.1, 0.07, 28, M.gold)); ring.position.x = s * 0.39; g.add(ring);
      });
      return g;
    }
    var plateGeo = null;
    function plateGeometry() {
      if (plateGeo) return plateGeo;
      var p = [[0.12, -0.09], [0.2, -0.09], [0.23, -0.055], [0.58, -0.055], [0.62, -0.09], [0.7, -0.09], [0.73, -0.06], [0.73, 0.06], [0.7, 0.09], [0.62, 0.09], [0.58, 0.055], [0.23, 0.055], [0.2, 0.09], [0.12, 0.09], [0.12, -0.09]]
        .map(function (q) { return new T.Vector2(q[0], q[1]); });
      plateGeo = new T.LatheGeometry(p, Math.round(64 * seg)); return plateGeo;
    }
    function plate(scale) {
      var g = new T.Group(), body = new T.Mesh(plateGeometry(), M.rubber); body.rotation.x = Math.PI / 2; g.add(body);
      [-1, 1].forEach(function (s) { var t = new T.Mesh(new T.TorusGeometry(0.665, 0.009, 6, Math.round(96 * seg)), M.gold); t.position.z = s * 0.092; g.add(t); });
      var hub = cyl(0.205, 0.205, 0.19, 40, M.chrome, true); hub.rotation.x = Math.PI / 2; g.add(hub);
      if (scale) g.scale.setScalar(scale);
      return g;
    }
    function kettlebell() {
      var g = new T.Group();
      var prof = [[0.001, -0.42], [0.3, -0.42], [0.4, -0.34], [0.46, -0.16], [0.45, 0.04], [0.39, 0.21], [0.27, 0.33], [0.13, 0.38], [0.001, 0.39]].map(function (q) { return new T.Vector2(q[0], q[1]); });
      g.add(new T.Mesh(new T.LatheGeometry(prof, Math.round(48 * seg)), M.iron));
      var handle = new T.Mesh(new T.TorusGeometry(0.25, 0.05, 14, 40, Math.PI), M.iron); handle.position.y = 0.33; g.add(handle);
      [-1, 1].forEach(function (s) { var h = cyl(0.05, 0.05, 0.12, 14, M.iron); h.position.set(s * 0.25, 0.28, 0); g.add(h); });
      var band = new T.Mesh(new T.TorusGeometry(0.455, 0.012, 6, 64), M.gold); band.rotation.x = Math.PI / 2; band.position.y = -0.1; g.add(band);
      return g;
    }
    function skippingRope() {
      var g = new T.Group();
      var pts = [[-0.75, 0.55, 0], [-0.85, -0.05, 0.15], [-0.45, -0.55, -0.1], [0.1, -0.7, 0.12], [0.6, -0.4, -0.08], [0.85, 0.1, 0.1], [0.55, 0.6, 0]].map(function (q) { return new T.Vector3(q[0], q[1], q[2]); });
      var curve = new T.CatmullRomCurve3(pts);
      g.add(new T.Mesh(new T.TubeGeometry(curve, Math.round(80 * seg), 0.028, 8, false), M.rope));
      [0, 1].forEach(function (end) {
        var p = curve.getPoint(end), t = curve.getTangent(end).multiplyScalar(end ? 1 : -1);
        var h = cyl(0.048, 0.042, 0.34, 18, M.gold); h.position.copy(p).add(t.clone().multiplyScalar(0.17));
        h.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), t.normalize()); g.add(h);
      });
      return g;
    }
    function battleRope() {
      var g = new T.Group(), pts = [];
      for (var i = 0; i <= 8; i++) pts.push(new T.Vector3(-1.3 + i * 0.33, Math.sin(i * 1.15) * 0.28, Math.cos(i * 0.9) * 0.12));
      var curve = new T.CatmullRomCurve3(pts);
      g.add(new T.Mesh(new T.TubeGeometry(curve, Math.round(90 * seg), 0.075, 10, false), M.rope));
      [0, 1].forEach(function (end) {
        var p = curve.getPoint(end), t = curve.getTangent(end).multiplyScalar(end ? 1 : -1);
        var cap = cyl(0.085, 0.085, 0.2, 18, M.rubber); cap.position.copy(p).add(t.clone().multiplyScalar(0.1)); cap.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), t.normalize()); g.add(cap);
        var band = cyl(0.088, 0.088, 0.035, 18, M.gold); band.position.copy(p).add(t.clone().multiplyScalar(0.02)); band.quaternion.copy(cap.quaternion); g.add(band);
      });
      return g;
    }
    function barbell() {
      var g = new T.Group();
      g.add(sideways(cyl(0.035, 0.035, 2.6, 18, M.chrome)));
      [-1, 1].forEach(function (s) {
        var sl = sideways(cyl(0.06, 0.06, 0.5, 20, M.chrome)); sl.position.x = s * 1.05; g.add(sl);
        var p = plate(0.62); p.rotation.y = Math.PI / 2; p.position.x = s * 0.92; g.add(p);
        var c = sideways(cyl(0.08, 0.08, 0.07, 20, M.gold)); c.position.x = s * 0.82; g.add(c);
      });
      return g;
    }
    var MAKERS = [dumbbell, plate, kettlebell, dumbbell, skippingRope, plate, kettlebell, dumbbell];
    var COUNT = small ? 4 : 6;
    var items = [], rnd = (function (s) { return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; })(20261214);
    for (var i = 0; i < COUNT; i++) {
      var o = MAKERS[i % MAKERS.length](); scene.add(o);
      // everything lives at the screen edges, partly off-screen, framing the content rather than sitting under it
      var z = -6.5 + rnd() * 5.5;
      items.push({
        o: o, side: i % 2 ? 1 : -1, edge: true, z: z, ry: rnd(), xr: 1.02 + rnd() * 0.12,
        speed: 0.18 + rnd() * 0.22, sc: (0.6 + rnd() * 0.3) * (small ? 0.7 : 1),
        axis: new T.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize(), spin: 0.15 + rnd() * 0.25,
        extra: 0, push: new T.Vector2(), bob: rnd() * 6.28
      });
      o.rotation.set(rnd() * 6.28, rnd() * 6.28, rnd() * 6.28);
    }
    var pointer = new T.Vector2(-9, -9), camAim = new T.Vector2(), scrollY = window.scrollY, lastScroll = scrollY, scrollVel = 0, hidden = false;
    window.addEventListener('pointermove', function (e) { pointer.set(e.clientX, e.clientY); camAim.set(e.clientX / innerWidth - 0.5, e.clientY / innerHeight - 0.5); kick(); }, { passive: true });
    // tap empty space: the nearest piece of equipment gets a spin
    var ray = new T.Raycaster(), ndc = new T.Vector2();
    window.addEventListener('pointerdown', function (e) {
      if (e.target.closest('a, button, input, label, select, textarea, summary, .ba, canvas.hv-3d, .stage')) return;
      ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); ray.setFromCamera(ndc, cam);
      var hits = ray.intersectObjects(items.map(function (it) { return it.o; }), true);
      if (hits.length) { var root = hits[0].object; while (root.parent && root.parent !== scene) root = root.parent; items.forEach(function (it) { if (it.o === root) it.extra += 6; }); kick(); }
    });
    var heroEl = document.getElementById('home'), show = 0;
    LG.onScroll(function (sy, vh) {
      scrollY = sy;
      // out of the way while the hero is on screen, then in at reduced strength
      var heroH = heroEl ? heroEl.offsetHeight : vh;
      show = clamp((sy - heroH * 0.45) / (heroH * 0.4), 0, 1);
      canvas.style.opacity = (show * 0.8).toFixed(3);
      // stop drawing while an ivory section fills the screen, or before the canvas is visible at all
      hidden = show === 0 || LG.$$('.on-light').some(function (s) { var r = s.getBoundingClientRect(); return r.top <= 0 && r.bottom >= vh; });
      kick();
    });
    if (LG.refresh) LG.refresh();
    function resize() { renderer.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); kick(); }
    LG.onResize(resize); resize();

    var raf = null, last = performance.now(), frameN = 0, tmp = new T.Vector3();
    function kick() { if (!raf && !document.hidden) { raf = requestAnimationFrame(loop); } }
    function loop(now) {
      raf = null;
      if (hidden) return;
      if (small && (++frameN % 2)) { raf = requestAnimationFrame(loop); return; }   // phones: 30 fps
      var dt = Math.min(0.05, (now - last) / 1000); last = now;
      scrollVel += ((scrollY - lastScroll) - scrollVel) * 0.2; lastScroll = scrollY;
      cam.position.x += (camAim.x * 0.8 - cam.position.x) * 0.04; cam.position.y += (-camAim.y * 0.5 - cam.position.y) * 0.04; cam.lookAt(0, 0, 0);
      var tan = Math.tan(cam.fov * Math.PI / 360);
      items.forEach(function (it, idx) {
        var depth = cam.position.z - it.z, halfH = depth * tan, halfW = halfH * cam.aspect, range = halfH * 2 + 3;
        // drift up the screen as the page scrolls, at a speed set by depth, and wrap around
        var y = (it.ry * range - scrollY * it.speed * (halfH * 2 / innerHeight) * 1.6 + Math.sin(now / 1000 * 0.6 + it.bob) * 0.12);
        y = ((y % range) + range) % range - range / 2;
        var x = it.edge ? it.side * halfW * it.xr : (idx % 3 - 1) * halfW * 0.5;
        // pushed aside by the cursor
        tmp.set(x, y, it.z).project(cam);
        var sx = (tmp.x + 1) / 2 * innerWidth, sy = (1 - tmp.y) / 2 * innerHeight, dx = sx - pointer.x, dy = sy - pointer.y, d = Math.hypot(dx, dy);
        var R = 190 * it.sc;
        if (d < R && !reduced) { var f = (1 - d / R) * 0.08; it.push.x += dx / (d || 1) * f; it.push.y -= dy / (d || 1) * f; it.extra = Math.max(it.extra, (1 - d / R) * 1.5); }
        it.push.multiplyScalar(0.94);
        var px = it.push.x * 3; if (it.side * px < -0.35) px = -0.35 * it.side;   // the cursor may nudge a piece, never drag it over the text
        it.o.position.set(x + px, y + it.push.y * 3, it.z);
        it.o.scale.setScalar(it.sc);
        if (!reduced) it.o.rotateOnAxis(it.axis, dt * (it.spin + it.extra + Math.abs(scrollVel) * 0.01));
        it.extra *= 0.96;
      });
      renderer.render(scene, cam);
      if (!reduced) kick();
    }
    document.addEventListener('visibilitychange', function () { last = performance.now(); kick(); });
    kick();
    return { kick: kick, canvas: canvas };
  }

  window.Gym3D = { Hero: Hero, Equipment: Equipment };
})();
