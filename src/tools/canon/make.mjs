// canon.glb from "Canon AT-1 Retro Camera" by AleixoAlonso (Sketchfab, CC BY 4.0): its one material made opaque (the
// file has it blended, though its picture is see-through only at the edges of its islands: drawn blended, the camera
// would sort badly against itself); its maps at most `size` px, as WebP; welded, quantized and meshopt-compressed.
// Positions as the file has them: the page measures it (lib3d/world/camera.js, CANON).
//   node make.mjs <source.glb> <out.glb> [size = 512]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, quantize, meshopt, textureCompress } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
const [,, src, out, size = '512'] = process.argv;
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(src), root = doc.getRoot();
for (const m of root.listMaterials()) { m.setAlphaMode('OPAQUE'); m.setDoubleSided(false); }
await doc.transform(dedup(), prune(), weld(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [+size, +size], quality: 88 }), quantize(), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
for (const t of root.listTextures()) { const s = t.getSize(); console.log('texture', s && s.join('x'), Math.round(t.getImage().byteLength / 1024) + ' KB'); }
await io.write(out, doc);
