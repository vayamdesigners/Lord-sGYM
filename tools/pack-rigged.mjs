// Rigged man (Blender export) -> web GLB: WebP textures sized per slot, meshopt geometry (skin weights kept).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune, dedup, textureCompress, meshopt, resample } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const [,, inp, out, colorPx = '1536', otherPx = '1024'] = process.argv;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(inp);
const root = doc.getRoot();
console.log('in:', root.listTextures().map(t => `${t.getName()} ${t.getSize()}`).join(' | '));
console.log('anims:', root.listAnimations().map(a => a.getName()).join(', '), 'joints:', root.listSkins()[0]?.listJoints().length);
await doc.transform(
  resample(), prune(), dedup(),
  textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^baseColor/, resize: [+colorPx, +colorPx], quality: 86 }),
  textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^(normal|metallicRoughness|occlusion)/, resize: [+otherPx, +otherPx], quality: 90 }),
  meshopt({ encoder: MeshoptEncoder, level: 'medium' })
);
await io.write(out, doc);
console.log('out:', root.listTextures().map(t => `${t.getName()} ${t.getSize()}`).join(' | '));
