// Tripo (or any AI) GLB -> web-ready hero pose model.
// Usage (from tools/): npm i @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer sharp@0.33
//   node prep-tripo.mjs "men_front.glb" ../site/models/pose-front.glb 0.009 1.75 90 1536 1024
//   args: input, output, simplify ratio (0.009 of 5M = 45k triangles), height in metres,
//         arm angle (90 = leave the pose alone; a smaller number lowers T-pose arms), colour texture size, other maps size
// The simplifier weighs UVs and normals, so texture edges (the shorts hem) stay clean. The turn axis is the middle of the
// lower body, so a posed arm does not pull the figure off-centre. Re-render img/man-poster.webp after changing the first pose.
// Tripo T-pose GLB -> web-ready figure: simplified, arms lowered to a relaxed A-pose, upright (Y up, facing +Z),
// real height in metres, feet on y=0, WebP textures, meshopt-compressed.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dequantize, weld, simplify, prune, dedup, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
await MeshoptDecoder.ready; await MeshoptEncoder.ready; await MeshoptSimplifier.ready;
const [,, inp, out, ratio, heightM, armDeg, texSize, mapSize] = process.argv;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(inp);
for (const ext of doc.getRoot().listExtensionsUsed()) if (['EXT_meshopt_compression', 'KHR_mesh_quantization'].includes(ext.extensionName)) ext.dispose();
await doc.transform(dequantize(), weld());
// UV- and normal-aware simplification: a plain geometric simplifier drags texels across the shorts hem.
for (const mesh of doc.getRoot().listMeshes()) for (const pr of mesh.listPrimitives()) {
  const Pa = pr.getAttribute('POSITION'), Na = pr.getAttribute('NORMAL'), Ta = pr.getAttribute('TEXCOORD_0'), Ia = pr.getIndices();
  const nv = Pa.getCount(), posA = new Float32Array(Pa.getArray()), idx = new Uint32Array(Ia.getArray());
  const attr = new Float32Array(nv * 5), nA = Na.getArray(), tA = Ta.getArray();
  for (let i = 0; i < nv; i++) { attr[i * 5] = tA[i * 2]; attr[i * 5 + 1] = tA[i * 2 + 1]; attr[i * 5 + 2] = nA[i * 3]; attr[i * 5 + 3] = nA[i * 3 + 1]; attr[i * 5 + 4] = nA[i * 3 + 2]; }
  const target = Math.floor(idx.length * +ratio / 3) * 3;
  const [newIdx, err] = MeshoptSimplifier.simplifyWithAttributes(idx, posA, 3, attr, 5, [3, 3, 0.35, 0.35, 0.35], null, target, 0.02, []);
  // compact the vertex buffers to the vertices still referenced
  const remap = new Int32Array(nv).fill(-1); let m = 0;
  for (const v of newIdx) if (remap[v] < 0) remap[v] = m++;
  for (const sem of pr.listSemantics()) {
    const acc = pr.getAttribute(sem), es = acc.getElementSize(), src = acc.getArray(), dst = new src.constructor(m * es);
    for (let i = 0; i < nv; i++) if (remap[i] >= 0) for (let c = 0; c < es; c++) dst[remap[i] * es + c] = src[i * es + c];
    acc.setArray(dst);
  }
  const outIdx = new Uint32Array(newIdx.length); for (let i = 0; i < newIdx.length; i++) outIdx[i] = remap[newIdx[i]];
  Ia.setArray(outIdx);
  console.log('simplified', idx.length / 3, '->', outIdx.length / 3, 'tris,', m, 'verts, error', err.toFixed(4));
}
await doc.transform(prune(), dedup());
const prim = doc.getRoot().listMeshes()[0].listPrimitives()[0];
const P = prim.getAttribute('POSITION'), N = prim.getAttribute('NORMAL');
const pos = P.getArray().slice(), nor = N.getArray().slice(), n = P.getCount();
// --- native frame: front +X, up +Y, arms along +-Z ---
let minY = Infinity, maxY = -Infinity;
for (let i = 0; i < n; i++) { const y = pos[i * 3 + 1]; if (y < minY) minY = y; if (y > maxY) maxY = y; }
const H = maxY - minY;
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const report = { H };
if (+armDeg !== 90) for (const s of [1, -1]) {
  // walk outward from the body centre; the arm starts where a thin slice stops spanning the torso's height
  let armStart = null;
  for (let t = 0.04; t < 0.45; t += 0.004) {
    let lo = Infinity, hi = -Infinity, c = 0;
    for (let i = 0; i < n; i++) { const dz = s * pos[i * 3 + 2]; if (dz >= t && dz < t + 0.004) { const y = pos[i * 3 + 1]; lo = Math.min(lo, y); hi = Math.max(hi, y); c++; } }
    if (c > 10 && hi - lo < 0.13 * H) { armStart = t; break; }
  }
  // arm axis just outside that point
  let sy = 0, sx = 0, c = 0, pit = Infinity;
  for (let i = 0; i < n; i++) {
    const dz = s * pos[i * 3 + 2];
    if (dz >= armStart + 0.03 && dz < armStart + 0.06) { sy += pos[i * 3 + 1]; sx += pos[i * 3]; c++; }
    if (dz >= armStart && dz < armStart + 0.012) pit = Math.min(pit, pos[i * 3 + 1]);
  }
  const py = sy / c, px = sx / c, pivot = armStart - 0.03 * H, theta = s * (90 - +armDeg) * Math.PI / 180;
  const zA = pivot - 0.015 * H, zB = pivot + 0.075 * H;
  let moved = 0;
  for (let i = 0; i < n; i++) {
    const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], dz = s * z;
    if (dz <= zA) continue;
    let w = ss(zA, zB, dz);
    if (dz < zB) w *= ss(pit - 0.04 * H, pit + 0.01 * H, y);           // keep the ribcage and lats in place
    if (w <= 0) continue;
    const a = w * theta, ca = Math.cos(a), sa = Math.sin(a), yy = y - py, zz = z - s * pivot;
    pos[i * 3 + 1] = py + yy * ca - zz * sa; pos[i * 3 + 2] = s * pivot + yy * sa + zz * ca;
    const ny = nor[i * 3 + 1], nz = nor[i * 3 + 2];
    nor[i * 3 + 1] = ny * ca - nz * sa; nor[i * 3 + 2] = ny * sa + nz * ca; moved++;
  }
  report[s > 0 ? 'left' : 'right'] = { armStart: +armStart.toFixed(3), pivot: +pivot.toFixed(3), shoulderY: +py.toFixed(3), armpitY: +pit.toFixed(3), moved };
}
// --- upright, facing +Z, real height, feet on the floor, centred ---
const k = +heightM / H;
// turn axis: the middle of the lower body (feet to hips), so posed arms do not pull the figure off-centre
let lx = Infinity, hx = -Infinity, lz = Infinity, hz = -Infinity;
for (let i = 0; i < n; i++) if (pos[i * 3 + 1] < minY + 0.45 * H) { const x = pos[i * 3], z = pos[i * 3 + 2]; if (x < lx) lx = x; if (x > hx) hx = x; if (z < lz) lz = z; if (z > hz) hz = z; }
const cx = (lx + hx) / 2, cz = (lz + hz) / 2;
const outP = new Float32Array(n * 3), outN = new Float32Array(n * 3);
let newMinY = Infinity;
for (let i = 0; i < n; i++) {
  const x = pos[i * 3] - cx, y = pos[i * 3 + 1], z = pos[i * 3 + 2] - cz;
  outP[i * 3] = -z * k; outP[i * 3 + 1] = (y - minY) * k; outP[i * 3 + 2] = x * k;
  const nx = nor[i * 3], ny = nor[i * 3 + 1], nz = nor[i * 3 + 2], l = Math.hypot(nx, ny, nz) || 1;
  outN[i * 3] = -nz / l; outN[i * 3 + 1] = ny / l; outN[i * 3 + 2] = nx / l;
}
P.setArray(outP); N.setArray(outN);
// gentle material defaults: Tripo bakes a wet look; let the scene lighting do the work
const mat = prim.getMaterial(); mat.setRoughnessFactor(1).setMetallicFactor(0);
mat.setName('skin');
const size = +texSize, mapS = +(mapSize || Math.min(size, 1024));
await doc.transform(
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [mapS, mapS], quality: 90, slots: /^(normalTexture|metallicRoughnessTexture|occlusionTexture)$/ }),
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: 84, slots: /^baseColorTexture$/ }),
  meshopt({ encoder: MeshoptEncoder, level: 'medium' })
);
await io.write(out, doc);
report.tris = prim.getIndices().getCount() / 3; report.verts = n;
console.log(JSON.stringify(report));
