/* Lord's Gym: the body scan.
   A sculpted figure with four morph targets (heavy, lean, soft, fit), drawn as a holographic scan:
   dark body, neon rim light, height contour lines and a sweeping scan beam, on a turntable whose
   floor ring counts the 90 days of Transform 60 + 30.
   Needs window.THREE (vendor/three.lords.min.js) and window.LORDS_BODY_M / _F (js/body-m.js, js/body-f.js). */
(function () {
  'use strict';

  function b64ToBuffer(b64) {
    var bin = atob(b64), n = bin.length, out = new Uint8Array(n);
    for (var i = 0; i < n; i++) out[i] = bin.charCodeAt(i);
    return out.buffer;
  }

  function buildGeometry(THREE, data) {
    var m = data.meta, buf = b64ToBuffer(data.b64), nv = m.nv, off = 0;
    var q = new Int16Array(buf, off, nv * 3); off += nv * 6;
    var pos = new Float32Array(nv * 3);
    for (var i = 0; i < nv; i++) for (var k = 0; k < 3; k++) pos[i * 3 + k] = m.lo[k] + (q[i * 3 + k] + 32767) * m.scale[k];
    var deltas = [];
    for (var t = 0; t < m.targets.length; t++) {
      var d8 = new Int8Array(buf, off, nv * 3); off += nv * 3;
      var d = new Float32Array(nv * 3), s = m.dscale[t];
      for (var j = 0; j < nv * 3; j++) d[j] = d8[j] * s;
      deltas.push(d);
    }
    off += m.pad;
    var idx = m.idx32 ? new Uint32Array(buf, off, m.ni) : new Uint16Array(buf.slice(off, off + m.ni * 2));
    var geo = new THREE.BufferGeometry();
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.computeVertexNormals();
    var baseN = geo.getAttribute('normal').array, tmp = new THREE.BufferGeometry(), mp = [], mn = [];
    tmp.setIndex(geo.getIndex());
    for (t = 0; t < deltas.length; t++) {
      var abs = new Float32Array(nv * 3);
      for (j = 0; j < nv * 3; j++) abs[j] = pos[j] + deltas[t][j];
      tmp.setAttribute('position', new THREE.BufferAttribute(abs, 3));
      tmp.computeVertexNormals();
      var tn = tmp.getAttribute('normal').array, dn = new Float32Array(nv * 3);
      for (j = 0; j < nv * 3; j++) dn[j] = tn[j] - baseN[j];
      mp.push(new THREE.BufferAttribute(deltas[t], 3));
      mn.push(new THREE.BufferAttribute(dn, 3));
    }
    tmp.dispose();
    geo.morphAttributes.position = mp;
    geo.morphAttributes.normal = mn;
    geo.morphTargetsRelative = true;
    geo.computeBoundingSphere();

    // vertex bands used to measure waist and shoulders of the current shape. The female figure is
    // drawn at 0.955 scale, so the bands follow the figure's height; |x| stays inside the forearms.
    var top = 0;
    for (i = 0; i < nv; i++) if (pos[i * 3 + 1] > top) top = pos[i * 3 + 1];
    var k = top / 1.755, waist = [], shoulder = [];
    for (i = 0; i < nv; i++) {
      var x = pos[i * 3], y = pos[i * 3 + 1];
      if (Math.abs(y - 1.07 * k) < 0.018 && Math.abs(x) < 0.245 * k) waist.push(i);
      if (Math.abs(y - 1.415 * k) < 0.02) shoulder.push(i);
    }
    return { geo: geo, targets: m.targets, pos: pos, deltas: deltas, waist: waist, shoulder: shoulder };
  }

  var VERT = [
    '#include <common>',
    '#include <morphtarget_pars_vertex>',
    'varying vec3 vN; varying vec3 vWP; varying vec3 vVD;',
    'void main(){',
    '  #include <beginnormal_vertex>',
    '  #include <morphnormal_vertex>',
    '  #include <begin_vertex>',
    '  #include <morphtarget_vertex>',
    '  vec4 wp = modelMatrix * vec4(transformed, 1.0);',
    '  vWP = wp.xyz;',
    '  vN = normalize(mat3(modelMatrix) * objectNormal);',
    '  vVD = cameraPosition - wp.xyz;',
    '  gl_Position = projectionMatrix * viewMatrix * wp;',
    '}'
  ].join('\n');

  var FRAG = [
    'uniform vec3 uStart; uniform vec3 uGoal; uniform vec3 uBase; uniform vec3 uBase2;',
    'uniform float uMix; uniform float uScan; uniform float uLines; uniform float uTime;',
    'varying vec3 vN; varying vec3 vWP; varying vec3 vVD;',
    'void main(){',
    '  vec3 n = normalize(vN); vec3 v = normalize(vVD);',
    '  float nd = clamp(dot(n, v), 0.0, 1.0);',
    '  float fres = pow(1.0 - nd, 2.4);',
    '  vec3 neon = mix(uStart, uGoal, uMix);',
    '  float key = clamp(dot(n, normalize(vec3(-0.5, 0.7, 0.6))) * 0.5 + 0.5, 0.0, 1.0);',
    '  vec3 base = mix(uBase, uBase2, key * key);',
    '  float h = vWP.y * uLines;',
    '  float dist = abs(fract(h - 0.5) - 0.5);',
    '  float lw = fwidth(h);',
    '  float line = (1.0 - smoothstep(0.0, lw * 1.3, dist)) * (0.35 + 0.65 * fres);',
    '  float band = exp(-pow((vWP.y - uScan) * 9.0, 2.0));',
    '  float edge = exp(-pow((vWP.y - uScan) * 55.0, 2.0));',
    '  vec3 c = base;',
    '  c += neon * fres * 1.35;',
    '  c += neon * line * 0.55;',
    '  c += neon * band * (0.18 + fres * 0.6);',
    '  c += vec3(0.85, 1.0, 1.0) * edge * 0.55;',
    '  gl_FragColor = vec4(c, 1.0);',
    '}'
  ].join('\n');

  function ringTexture(THREE) {
    var c = document.createElement('canvas'); c.width = c.height = 1024;
    var tex = new THREE.CanvasTexture(c);
    tex.anisotropy = 4;
    return { canvas: c, ctx: c.getContext('2d'), tex: tex };
  }

  function glowTexture(THREE, rgba) {
    var c = document.createElement('canvas'); c.width = c.height = 256;
    var g = c.getContext('2d'), r = g.createRadialGradient(128, 128, 4, 128, 128, 126);
    r.addColorStop(0, rgba(0.55)); r.addColorStop(0.45, rgba(0.18)); r.addColorStop(1, rgba(0));
    g.fillStyle = r; g.fillRect(0, 0, 256, 256);
    return new THREE.CanvasTexture(c);
  }

  var smooth = function (x) { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
  var hex = function (h) { return [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255]; };

  function BodyScan(canvas, opts) {
    var THREE = window.THREE;
    opts = opts || {};
    this.THREE = THREE; this.canvas = canvas; this.reduced = !!opts.reducedMotion;
    this.col = { cyan: opts.cyan || 0x19e6ff, magenta: opts.magenta || 0xff2d8a, gold: opts.gold || 0xe2b547 };
    var small = Math.min(window.innerWidth, window.innerHeight) < 700;
    var r = this.renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true, powerPreference: 'default' });
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, small ? 1.6 : 2));
    r.setClearColor(0x000000, 0);

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(24, 1, 0.1, 50);
    this.group = new THREE.Group(); this.scene.add(this.group);

    var V3 = THREE.Vector3, c1 = hex(this.col.magenta), c2 = hex(this.col.cyan);
    this.uniforms = {
      uStart: { value: new V3(c1[0], c1[1], c1[2]) },
      uGoal: { value: new V3(c2[0], c2[1], c2[2]) },
      uBase: { value: new V3(0.018, 0.027, 0.07) },
      uBase2: { value: new V3(0.07, 0.11, 0.24) },
      uMix: { value: 0 }, uScan: { value: 0.9 }, uLines: { value: 34 }, uTime: { value: 0 }
    };
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, vertexShader: VERT, fragmentShader: FRAG });
    this.material.extensions = { derivatives: true };

    // floor: 90-day ring + soft glow + scan ring
    var ring = this.ring = ringTexture(THREE);
    var floor = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: ring.tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = 0.003; this.scene.add(floor);
    var cy = hex(this.col.cyan);
    var glow = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), new THREE.MeshBasicMaterial({
      map: glowTexture(THREE, function (a) { return 'rgba(' + Math.round(cy[0] * 255) + ',' + Math.round(cy[1] * 255) + ',' + Math.round(cy[2] * 255) + ',' + a + ')'; }),
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.55
    }));
    glow.rotation.x = -Math.PI / 2; glow.position.y = 0.001; this.scene.add(glow);
    this.scanRing = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.315, 96), new THREE.MeshBasicMaterial({ color: this.col.cyan, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.scanRing.rotation.x = -Math.PI / 2; this.scene.add(this.scanRing);

    this.meshes = {}; this.data = {}; this.sex = null;
    this.start = 'heavy'; this.t = 0;
    this.inf = { heavy: 1, lean: 0, soft: 0, fit: 0 };
    this.rot = 0.5; this.spin = 0; this.pointerX = 0; this.dragging = false;
    this.visible = true; this.clock = 0; this._raf = null; this._last = 0; this._ringDay = -1;
    var self = this;
    this._loop = function (ts) { self._frame(ts); };
    this.resize();
    if ('ResizeObserver' in window) { this._ro = new ResizeObserver(function () { self.resize(); }); this._ro.observe(canvas); }
    if ('IntersectionObserver' in window) {
      this._io = new IntersectionObserver(function (es) { self.visible = es[0].isIntersecting; if (self.visible) self.kick(); }, { threshold: 0.01 });
      this._io.observe(canvas);
    }
    document.addEventListener('visibilitychange', function () { if (!document.hidden) self.kick(); });
  }

  BodyScan.prototype.drawRing = function (day) {
    if (day === this._ringDay) return;
    this._ringDay = day;
    var g = this.ring.ctx, S = 1024, cx = S / 2, R0 = 420, R1 = 470;
    g.clearRect(0, 0, S, S);
    var cyan = '#' + this.col.cyan.toString(16).padStart(6, '0'), gold = '#' + this.col.gold.toString(16).padStart(6, '0');
    g.lineCap = 'round';
    for (var i = 1; i <= 90; i++) {
      var a = -Math.PI / 2 + (i / 90) * Math.PI * 2, on = i <= day, free = i > 60;
      var ca = Math.cos(a), sa = Math.sin(a);
      g.globalAlpha = on ? 1 : 0.22;
      g.strokeStyle = free ? gold : cyan;
      g.lineWidth = on ? 9 : 6;
      var r0 = free ? R0 + 14 : R0, r1 = free ? R1 - 14 : R1;
      g.beginPath(); g.moveTo(cx + ca * r0, cx + sa * r0); g.lineTo(cx + ca * r1, cx + sa * r1); g.stroke();
    }
    g.globalAlpha = 0.35; g.strokeStyle = cyan; g.lineWidth = 3;
    g.beginPath(); g.arc(cx, cx, 380, 0, Math.PI * 2); g.stroke();
    g.globalAlpha = 0.18; g.beginPath(); g.arc(cx, cx, 300, 0, Math.PI * 2); g.stroke();
    g.globalAlpha = 1;
    this.ring.tex.needsUpdate = true;
  };

  BodyScan.prototype.setSex = function (sex) {
    var THREE = this.THREE, key = sex === 'f' ? 'F' : 'M', data = window['LORDS_BODY_' + key];
    if (!data) return false;
    if (!this.meshes[key]) {
      var built = buildGeometry(THREE, data);
      var mesh = new THREE.Mesh(built.geo, this.material);
      mesh.visible = false; this.group.add(mesh);
      this.meshes[key] = mesh; this.data[key] = built;
      built.range = this._ranges(built);
    }
    for (var k in this.meshes) this.meshes[k].visible = (k === key);
    this.sex = key; this.mesh = this.meshes[key];
    this._apply(true); this.kick();
    return true;
  };
  BodyScan.prototype.setStart = function (s) { this.start = s; this.kick(); };
  BodyScan.prototype.setProgress = function (t) { this.t = Math.min(1, Math.max(0, t)); this.kick(); };
  BodyScan.prototype.setPointer = function (x) { this.pointerX = x; this.kick(); };
  BodyScan.prototype.setDragging = function (d) { this.dragging = d; this.kick(); };

  BodyScan.prototype._goal = function () {
    var e = smooth(this.t), g = { heavy: 0, lean: 0, soft: 0, fit: e };
    g[this.start] = 1 - e; return g;
  };
  BodyScan.prototype._apply = function (snap) {
    if (!this.mesh) return false;
    var g = this._goal(), moving = false, names = this.data[this.sex].targets, infl = this.mesh.morphTargetInfluences;
    for (var i = 0; i < names.length; i++) {
      var n = names[i], cur = this.inf[n] || 0, to = g[n];
      var nx = snap || this.reduced ? to : cur + (to - cur) * 0.18;
      if (Math.abs(nx - to) < 0.0015) nx = to; else moving = true;
      this.inf[n] = nx; infl[i] = nx;
    }
    this.uniforms.uMix.value = smooth(this.t);
    return moving;
  };

  // measurements of the current shape (waist girth and shoulder width, model units)
  BodyScan.prototype._measure = function (d, w) {
    var pos = d.pos, D = d.deltas, names = d.targets;
    function at(i, k) { var v = pos[i * 3 + k]; for (var t = 0; t < names.length; t++) if (w[names[t]]) v += D[t][i * 3 + k] * w[names[t]]; return v; }
    var minx = 9, maxx = -9, minz = 9, maxz = -9;
    for (var a = 0; a < d.waist.length; a++) { var i = d.waist[a], x = at(i, 0), z = at(i, 2); if (x < minx) minx = x; if (x > maxx) maxx = x; if (z < minz) minz = z; if (z > maxz) maxz = z; }
    var A = (maxx - minx) / 2, B = (maxz - minz) / 2;
    var girth = Math.PI * (3 * (A + B) - Math.sqrt((3 * A + B) * (A + 3 * B)));
    var sw = 0;
    for (a = 0; a < d.shoulder.length; a++) { var s = Math.abs(at(d.shoulder[a], 0)); if (s > sw) sw = s; }
    return { waist: girth, shoulders: sw * 2 };
  };
  BodyScan.prototype._ranges = function (d) {
    var self = this, keys = ['heavy', 'lean', 'soft', 'fit'], wv = [], sv = [];
    keys.forEach(function (k) { var w = { heavy: 0, lean: 0, soft: 0, fit: 0 }; w[k] = 1; var m = self._measure(d, w); wv.push(m.waist); sv.push(m.shoulders); });
    return { w: [Math.min.apply(0, wv), Math.max.apply(0, wv)], s: [Math.min.apply(0, sv), Math.max.apply(0, sv)] };
  };
  // 0..1 position of waist and shoulders between the slimmest and widest body type
  BodyScan.prototype.metrics = function () {
    if (!this.mesh) return null;
    var d = this.data[this.sex], m = this._measure(d, this.inf), r = d.range;
    return { waist: (m.waist - r.w[0]) / (r.w[1] - r.w[0]), shoulders: (m.shoulders - r.s[0]) / (r.s[1] - r.s[0]) };
  };

  BodyScan.prototype.resize = function () {
    var c = this.canvas, w = c.clientWidth || 1, h = c.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    var cam = this.camera; cam.aspect = w / h;
    var tan = Math.tan(cam.fov * Math.PI / 360);
    var needH = 2.12, needW = 1.55;          // figure plus floor ring
    var dist = Math.max(needH / (2 * tan), needW / (2 * tan * cam.aspect));
    cam.position.set(0, 1.18, dist);
    cam.lookAt(0, 0.86, 0);
    cam.updateProjectionMatrix();
    this.kick();
  };

  BodyScan.prototype.kick = function () {
    if (this._raf == null && this.visible && !document.hidden) this._raf = requestAnimationFrame(this._loop);
  };

  BodyScan.prototype._frame = function (ts) {
    this._raf = null;
    var busy = this.dragging || this._moving;
    if (!busy && this._last && ts - this._last < 30) { this.kick(); return; } // idle at ~30 fps
    var dt = this._last ? Math.min(0.05, (ts - this._last) / 1000) : 0.016; this._last = ts;
    this.clock += dt;
    this._moving = this._apply(false);
    var day = Math.round(this.t * 90);
    this.drawRing(day);
    if (!this.reduced) {
      this.spin += dt * (this.dragging ? 0.05 : 0.32);
      var s = (Math.sin(this.clock * 0.55) * 0.5 + 0.5);
      this.uniforms.uScan.value = 0.05 + s * 1.72;
      this.scanRing.position.y = this.uniforms.uScan.value;
      this.scanRing.material.opacity = 0.18 + 0.32 * Math.sin(Math.PI * Math.min(1, this.uniforms.uScan.value / 1.8));
    } else {
      this.uniforms.uScan.value = -1; this.scanRing.visible = false;
    }
    var goalRot = (this.reduced ? 0.45 : this.spin) + this.pointerX * 0.8;
    this.rot += (goalRot - this.rot) * (this.reduced ? 1 : 0.08);
    this.group.rotation.y = this.rot;
    this.uniforms.uTime.value = this.clock;
    this.renderer.render(this.scene, this.camera);
    if (typeof this.onFrame === 'function') this.onFrame();
    if ((this._moving || !this.reduced) && this.visible && !document.hidden) this.kick();
    else this._last = 0;
  };

  BodyScan.prototype.snapshot = function () { this.renderer.render(this.scene, this.camera); return this.canvas.toDataURL('image/png'); };

  window.BodyScan = BodyScan;
})();
