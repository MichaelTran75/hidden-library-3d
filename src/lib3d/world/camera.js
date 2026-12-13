import './camparts.js';   // build order: the module before this one runs first
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { fileBytes } from '../core/base.js';
import { canvas, ctex } from '../core/utils.js';
import { camera, prime, renderer, scene } from '../core/renderer.js';
import { room } from './room.js';
import { DECOR } from './decor/kit.js';
import { cellLight, cellOn } from './shelves.js';
import { POST, QUAD_VS } from '../fx/post.js';
import { SHARP, crispPass, sharpQuad } from './pets.js';
import { DECKR } from '../ui/deck.js';
import { setNeeds } from '../core/loop.js';
import { buildCamParts } from './camparts.js';
import { ckColumns } from './clock.js';

/* ---------------------------------------------------------------- the vintage camera on the tall shelf
   "Vintage Camera ~ Asahi Pentax H2" by Robin Vandenberghe (Sketchfab, CC BY 4.0; tools/camera/make.mjs), in its
   leather case, where the mantel clock stood (decor/build.js gives that cell up: DECOR.camera). Its body 0.24 m wide,
   1.7 times the H2's 143 mm, so it reads from across the room as the clock there did. Upright as the file has it (y
   up); its lens, found from its parts (Lence_LP from Body_LP), toward the room, turned a little to show its side. Its
   strap is left out: the model has it hanging straight down, as from a hook, and on a shelf it went through the board;
   the rings it hung from stay, the pins and buckles at its ends go with it.
   Drawn sharp over the room on a layer of its own, as the clock is drawn: under the pointer it is outlined; a click brings it out of the shelf, three times its size,
   the room dimmed, tipped a little to show its top, and it comes apart, each part named in two columns beside it.
   Dragged, it turns; a click on it puts it together or apart; Esc, the × or a click beside it puts it back.
   The model is a shell (a closed body, a closed lens, the knobs). Apart, the body's shell is drawn as the camera's own
   covers (vcShell: top cover, bottom cover, back, the mirror box's front, the body), and what such a camera holds
   inside comes from camparts.js: the lens's glass and diaphragm, the mirror box, the focusing screen and pentaprism,
   the cloth shutter, the film's way, the wind train and the slow-speed escapement (the Asahi Pentax H2 of 1959: one
   speed dial on top, 1 s to 1/500 s and B; a rapid wind lever with a frame counter set by hand; no self-timer; the
   M42 screw mount; an instant-return mirror; a Fresnel screen with a microprism spot).
   Beside it, in the bronze head's cell, a second camera made the same way (CANON below): "Canon AT-1 Retro Camera" by
   AleixoAlonso (Sketchfab, CC BY 4.0; tools/canon/make.mjs) with its FD 50 mm f/1.4. Its body and lens are one shell in
   the model, so its lens barrel is cut from it as well as its covers (its own vcShell cuts, in the same camera frame),
   and its eyecup (the lens: in front of the flange and within the barrel's 34.5 mm, so the name plate over the mount stays
   with the top cover); its five knobs are pieces of their own. What is inside is camparts.js with its own measures (CP over).
   Each camera is a makeCam(cfg) of its own: its layer, its shelf, its parts, its names, its X-ray plate (camxray.js). */
const VC_PARTS = {
  lens: { nodes: ['Lence_LP', 'LensInside_LP', 'Iris_LP'], to: [0, 0, 78], name: ['Lens barrel: Auto-Takumar 55 mm f/2, M42 thread', 'Vỏ ống kính Auto-Takumar 55 mm f/2, ren M42'] },
  front: { name: ['Front group: three air-spaced elements', 'Nhóm trước: ba thấu kính cách nhau bằng khí'] },
  iris: { name: ['Diaphragm, semi-automatic', 'Màng khẩu độ, bán tự động'] },
  rear: { name: ['Rear group: cemented pair, rear element', 'Nhóm sau: cặp thấu kính dán, thấu kính cuối'] },
  mbox: { shell: 3, to: [0, 0, 30], name: ['Mirror box: instant-return mirror, M42 × 1 mount', 'Hộp gương: gương lật trả nhanh, ngàm M42 × 1'] },
  screen: { name: ['Focusing screen: Fresnel lens, microprism spot', 'Kính lấy nét: thấu kính Fresnel, chấm vi lăng kính'] },
  prism: { name: ['Pentaprism', 'Lăng kính năm mặt'] },
  eye: { nodes: ['ViewPort_LP'], to: [0, 52, -16], name: ['Eyepiece', 'Thị kính'] },
  top: { shell: 1, to: [0, 52, 0], name: ['Top cover', 'Nắp trên'] },
  rewind: { nodes: ['Knop4_LP', 'Knop4_Onder_LP'], to: [0, 63, 0], name: ['Rewind knob, film reminder dial', 'Núm tua phim, vòng nhắc loại phim'] },
  lever: { nodes: ['Knop1_LP', 'Knop1_Onder_LP'], to: [0, 62, 0], name: ['Rapid wind lever, frame counter', 'Cần lên phim, bộ đếm khung'] },
  dial: { nodes: ['Knop3_LP', 'Knop3_Onder_LP'], to: [0, 68, 0], name: ['Shutter speed dial, 1 s – 1/500 s, B', 'Núm tốc độ màn trập, 1 s – 1/500 s, B'] },
  release: { nodes: ['Knop2_LP'], to: [0, 74, 0], name: ['Shutter release', 'Nút chụp'] },
  body: { nodes: ['Knop5_LP'], shell: 0, to: [0, 0, 0], name: ['Die-cast body: film gate, sprocket, take-up spool', 'Thân đúc: khung phim, trục răng kéo phim, lõi cuốn phim'] },
  shutter: { name: ['Cloth focal-plane shutter: two curtains, four rollers', 'Màn trập vải: hai màn, bốn trục cuốn'] },
  gov: { name: ['Slow-speed escapement, 1 s – 1/30 s', 'Bộ hãm tốc độ chậm, 1 s – 1/30 s'] },
  gears: { name: ['Wind train: film, shutter and mirror in one stroke', 'Bộ truyền lên phim: phim, màn trập, gương trong một lần gạt'] },
  film: { name: ['35 mm film in its cassette, frame 24 × 36 mm', 'Phim 35 mm trong hộp, khung hình 24 × 36 mm'] },
  plate: { name: ['Pressure plate', 'Tấm ép phim'] },
  back: { shell: 4, to: [0, 0, -52], name: ['Hinged back', 'Lưng máy bản lề'] },
  bottom: { shell: 2, to: [0, -22, 0], name: ['Bottom cover: tripod socket, rewind button', 'Nắp đáy: lỗ chân máy, nút nhả tua phim'] },
  case: { nodes: ['Bag_LP', 'Haakjes_LP', 'Rings_LP'], to: [0, -64, -70], name: ['Leather ever-ready case', 'Bao da'] },
};

// the Canon AT-1 (1976) with its FD 50 mm f/1.4 S.S.C.: in the same camera frame (x toward the rewind side, y up, z out
// along the lens; mm), the frame's origin on the lens's axis, its z 0 ~5 mm in front of the back's outer face. The model
// in metres: the axis at y 31.9 mm over its foot, the back's outer face at z −19.1 mm (frame −4.8), the body's front at
// 20.4 (34.7), the lens's flange at 22 (36.3), the top cover's seam taken at 62 (30.1), the bottom cover's at 4 (−27.9)
const CN_PARTS = {
  lens: { shell: 5, to: [0, 0, 96], name: ['Lens barrel: Canon FD 50 mm f/1.4 S.S.C.', 'Vỏ ống kính Canon FD 50 mm f/1.4 S.S.C.'] },
  front: { name: ['Front group: three air-spaced elements', 'Nhóm trước: ba thấu kính cách nhau bằng khí'] },
  iris: { name: ['Diaphragm, automatic', 'Màng khẩu độ, tự động'] },
  rear: { name: ['Rear group: cemented pair, rear element', 'Nhóm sau: cặp thấu kính dán, thấu kính cuối'] },
  mbox: { shell: 3, to: [0, 0, 30], name: ['Mirror box: instant-return mirror, FD breech-lock mount', 'Hộp gương: gương lật trả nhanh, ngàm FD khoá vặn'] },
  screen: { name: ['Focusing screen: Fresnel lens, microprism spot', 'Kính lấy nét: thấu kính Fresnel, chấm vi lăng kính'] },
  prism: { name: ['Pentaprism', 'Lăng kính năm mặt'] },
  eye: { shell: 6, to: [0, 40, -34], name: ['Eyepiece and rubber eyecup', 'Thị kính và chụp mắt cao su'] },
  top: { shell: 1, to: [0, 52, 0], name: ['Top cover', 'Nắp trên'] },
  rewind: { nodes: ['#CAM0001_Spool'], to: [0, 72, 0], name: ['Rewind crank, film speed dial', 'Tay quay tua phim, vòng độ nhạy phim'] },
  battery: { nodes: ['#CAM0001_Battery_Check'], to: [0, 54, 0], name: ['Battery check', 'Nút kiểm tra pin'] },
  lever: { nodes: ['#CAM0001_Film_Advance'], to: [0, 76, 0], name: ['Film advance lever, frame counter', 'Cần lên phim, bộ đếm khung'] },
  dial: { nodes: ['#CAM0001_Shutter_Speed'], to: [0, 58, 0], name: ['Shutter speed dial, 2 s – 1/1000 s, B', 'Núm tốc độ màn trập, 2 s – 1/1000 s, B'] },
  release: { nodes: ['#CAM0001_Shutter'], to: [0, 88, 0], name: ['Shutter release', 'Nút chụp'] },
  body: { shell: 0, to: [0, 0, 0], name: ['Body: film gate, sprocket, take-up spool', 'Thân máy: khung phim, trục răng kéo phim, lõi cuốn phim'] },
  shutter: { name: ['Cloth focal-plane shutter, run across the frame', 'Màn trập vải chạy ngang khung hình'] },
  gears: { name: ['Wind train: film, shutter and mirror in one stroke', 'Bộ truyền lên phim: phim, màn trập, gương trong một lần gạt'] },
  film: { name: ['35 mm film in its cassette, frame 24 × 36 mm', 'Phim 35 mm trong hộp, khung hình 24 × 36 mm'] },
  plate: { name: ['Pressure plate', 'Tấm ép phim'] },
  back: { shell: 4, to: [0, 0, -52], name: ['Hinged back', 'Lưng máy bản lề'] },
  bottom: { shell: 2, to: [0, -22, 0], name: ['Bottom cover: tripod socket, rewind button', 'Nắp đáy: lỗ chân máy, nút nhả tua phim'] },
};
// the two cameras: their shelf cells (decor/build.js), their models (inline, or a file beside the page), their layers
// (each drawn sharp on its own), their size on the shelf and out, how their shells are cut (GLSL on p, the shell's point
// in the camera frame, mm: part, then holes), what is inside (camparts.js measures)
const PENTAX = { key: 'pentax', spot: 'camera', glb: 'camera-glb', layer: 8, bodyW: 0.24, turn: 0.42, big: 3, tilt: 0.32, base: 1.95, parts: VC_PARTS,
  title: 'Asahi Pentax H2 <small>(1959)</small>', drop: ['Ribbon_LP', 'Pins_LP', 'IronPieces_LP'], bodyNode: 'Body_LP', shells: 5,
  frame(model) {   // the lens's axis (its part's middle, z 0 where the model's is) and its way out; mm a model unit (its body 143 mm wide)
    const centre = name => new THREE.Box3().setFromObject(model.getObjectByName(name), true).getCenter(new THREE.Vector3());
    const body = centre('Body_LP'), lens = centre('Lence_LP'), b = new THREE.Box3().setFromObject(model.getObjectByName('Body_LP'), true);
    return { at: new THREE.Vector3(lens.x, lens.y, 0), f: lens.clone().sub(body), mm: 143 / (b.max.x - b.min.x), w: b.max.x - b.min.x };
  },
  cut: `float part = p.y > 26.9 ? 1.0 : (p.y < -29.4 ? 2.0 : (p.z > 26.95 && abs(p.x) < 26.3 ? 3.0 : (p.z < -4.2 ? 4.0 : 0.0)));
        if (abs(part - uPart) > 0.5) discard;
        if (part == 3.0 && p.z > 39.5 && length(p.xy) < 20.3) discard;
        if (part == 2.0 && p.y < -33.6 && (length(p.xz - vec2(0.0, 12.0)) < 3.25 || length(p.xz - vec2(-36.5, 3.25)) < 2.3)) discard;`,
  inner: {} };
const CANON = { key: 'canon', spot: 'canon', glb: 'canon-glb', layer: 12, bodyW: 0.24, turn: 0.42, big: 3, tilt: 0.32, base: 1.95, parts: CN_PARTS,
  title: 'Canon AT-1 <small>(1976)</small>', drop: [], bodyNode: '#CAM0001_Body', shells: 7,
  frame: () => ({ at: new THREE.Vector3(0, 0.0319, -0.0143), f: new THREE.Vector3(0, 0, 1), mm: 1000, w: 0.1439 }),   // (the model in metres, its lens along +z)
  cut: `float part = p.z > 36.3 && length(p.xy) < 34.5 ? 5.0 : (p.z < -5.5 && p.y > 10.0 ? 6.0 : (p.y > 30.1 ? 1.0 : (p.y < -27.9 ? 2.0 : (p.z > 33.5 && abs(p.x) < 30.5 ? 3.0 : (p.z < -4.2 ? 4.0 : 0.0)))));
        if (abs(part - uPart) > 0.5) discard;
        if (part == 3.0 && p.z > 33.5 && length(p.xy) < 20.0) discard;`,
  inner: { ZF: 36.3, yTop: 30.1, yBot: -27.9, bottom: -31.9, wind: [-57.5, 13.4], dial: [-57.5, 13.4], dialY: 5, rel: [-35, 20.8], rew: [50.3, 13.4],
    lens: { k: 0.7, R: [69.8, 222.62, 43.53, 158.6, 198.03, 28.98, -31.2, 133.8, -40.95, 221.94, -84.3], d: [6.61, 0.21, 8.81, 3.57, 3.84, 18.35, 2.28, 11.45, 0.21, 6.46], bfl: 50.8, h: [19.3, 17.3, 14.3, 14, 14, 15.7] } } };   // (the glass of the same kind, made as large as its barrel)

const _vcv = new THREE.Vector3();
function boxIn(objs, inv) {   // pieces' box in a frame (inv: that frame's inverse world matrix)
  const B = new THREE.Box3(), M = new THREE.Matrix4();
  for (const o of objs) o.traverse(m => { if (!m.isMesh) return; m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox; M.multiplyMatrices(inv, m.matrixWorld);
    for (let i = 0; i < 8; i++) B.expandByPoint(_vcv.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(M)); });
  return B;
}
const vcEase = k => k * k * (3 - 2 * k), vcLerp = (a, b, k) => a + (b - a) * k;
const VCV = { q: new THREE.Quaternion(), e: new THREE.Euler(0, 0, 0, 'YXZ'), f: new THREE.Vector3(), r: new THREE.Vector3(), c: new THREE.Vector3(), w: new THREE.Vector3(), box: new THREE.Box3(), dim: null };

function makeCam(cfg) {
  const C = { ok: false, cfg, layer: cfg.layer, bodyW: cfg.bodyW, turn: cfg.turn, big: cfg.big, tilt: cfg.tilt, group: null, hover: false, out: 0, home: null, local: null, box: null, xray: null,
    parts: {}, span: null, key: null, fill: null, side: 0, rp: 0, lab: null, view: { on: false, k: 0, e: 0, eT: 0, yaw: 0, sway: 0, ph: 0, held: 0, drag: null, el: null, labels: null, rects: null },
    P: { rt: null, quad: null, paint: 0, wash: 0, layer: cfg.layer, toneK: 1, pad: 12, outline: true },   // on its shelf (no watercolour: none indoors; its outline)
    PI: { rt: null, quad: null, paint: 0, wash: 0, layer: cfg.layer, toneK: 1, pad: 6, focus: true } };     // out, in front of the room (large on the screen: 1.25 px a CSS px)
  const U = { uRoomDepth: { value: 1 } };   // 1: hidden where the room is nearer (on its shelf); 0: out in front of it
  const SH = { uShellM: { value: new THREE.Matrix4() } };
  function patch(sh) {   // (hidden where the room is nearer, as the clock: on its shelf only)
    sh.uniforms.uDepth = DECKR.u.uDepth; sh.uniforms.uFull = DECKR.u.uFull; sh.uniforms.uOff = DECKR.u.uOff; sh.uniforms.uRoomDepth = U.uRoomDepth;
    sh.fragmentShader = 'uniform sampler2D uDepth; uniform vec2 uFull, uOff; uniform float uRoomDepth;\n' + sh.fragmentShader.replace('void main() {', 'void main() {\n  if (uRoomDepth > 0.5 && gl_FragCoord.z > texture2D(uDepth, (gl_FragCoord.xy + uOff) / uFull).r + 2e-6) discard;');
  }
  // the body is one closed shell in the model; the camera's own covers are cut from it where it is drawn, each a copy of the
  // shell that keeps one part (mm, the camera's frame: uShellM takes the shell's points there; cfg.cut). Inside, each is
  // dark, bare metal. Holes where the real camera has them
  function shellMat(mat, part) {
    const m = mat.clone(), up = { value: part }; m.side = THREE.DoubleSide; m.fog = false; m.customProgramCacheKey = () => cfg.key + '-shell';
    m.onBeforeCompile = sh => { patch(sh); sh.uniforms.uShellM = SH.uShellM; sh.uniforms.uPart = up;
      sh.vertexShader = 'uniform mat4 uShellM; varying vec3 vShP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvShP = (uShellM * vec4(position, 1.0)).xyz;');
      sh.fragmentShader = 'uniform float uPart; varying vec3 vShP;\n' + sh.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
        { vec3 p = vShP; ${cfg.cut} }`)
        .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nif (!gl_FrontFacing) { diffuseColor.rgb = vec3(0.016, 0.015, 0.014); metalnessFactor = 0.3; roughnessFactor = 0.7; }'); };
    return m;
  }
  async function build() {
    const spot = DECOR[cfg.spot]; if (!spot) return;
    const buf = await fileBytes(cfg.glb); if (!buf) return;   // (inline in the one-file build, a file next to the page on GitHub Pages: core/base.js)
    const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buf, '');
    const model = gltf.scene; model.updateMatrixWorld(true);
    for (const n of cfg.drop) { const o = model.getObjectByName(n); if (o) o.parent.remove(o); }
    const F = cfg.frame(model), s = C.bodyW / F.w, mm = F.mm;
    // what is inside it (camparts.js: made in millimetres about the lens's axis), in a frame of the model's that reads so
    const core = C.core = new THREE.Group(); core.position.copy(F.at); core.scale.setScalar(1 / mm); model.add(core);
    const made = buildCamParts(cfg.inner), inside = {};
    for (const [k, list] of Object.entries(made.P)) { if (!cfg.parts[k]) continue;   // (a part this camera has not: left out)
      for (const p of list) { const grp = new THREE.Group();
        for (const [mk, geo] of Object.entries(p.geo)) { const mats = mk.split('+').map(n => made.M[n]), mesh = new THREE.Mesh(geo, mats.length > 1 ? mats : mats[0]); mesh.name = k + ':' + mk; if (mats[0].transparent) mesh.renderOrder = 2; grp.add(mesh); }
        core.add(grp); (inside[k] = inside[k] || []).push({ o: grp, to: p.to, lag: p.lag, keep: !!p.keep }); } }
    // turned about the vertical so its lens looks along +z (the cell's way into the room): by quarter turns, so its own axes
    // stay the camera's (its lens may stand a little off the body's middle: the way from the one to the other askew); what
    // is left of that turn goes to the whole group, and it stands on its shelf as it did
    const f = F.f.clone(); f.y = 0; f.normalize();
    const turn = -Math.atan2(-f.x, f.z), square = Math.round(turn / (Math.PI / 2)) * Math.PI / 2; C.skew = turn - square;
    const inner = new THREE.Group(); inner.add(model); inner.rotation.y = square; inner.updateMatrixWorld(true);
    inner.scale.setScalar(s); inner.updateMatrixWorld(true);
    const all = new THREE.Box3().setFromObject(inner, true), c = all.getCenter(new THREE.Vector3());
    inner.position.set(-c.x, -all.min.y, -c.z);   // (its foot on the board, its middle over the cell's)
    const g = new THREE.Group(); g.add(inner); g.position.copy(spot.at); g.rotation.y = spot.yaw + C.turn + C.skew;
    g.traverse(o => { if (!o.isMesh) return; o.layers.set(C.layer); o.castShadow = false; o.receiveShadow = true; o.frustumCulled = false;
      o.material = [].concat(o.material).map(m => { m = m.clone(); m.fog = false; if (m.transparent) m.depthWrite = false; m.onBeforeCompile = patch; m.customProgramCacheKey = () => 'vcam-crisp'; return m; });
      if (o.material.length === 1) o.material = o.material[0]; });
    scene.add(g); g.updateMatrixWorld(true);
    C.group = g; C.home = { pos: g.position.clone(), yaw: g.rotation.y };
    const inv = g.matrixWorld.clone().invert(); C.local = boxIn([g], inv); C.size = C.local.getSize(new THREE.Vector3()).toArray();
    // the body's shell as its parts (cfg.cut): copies of it, each drawing its own part
    let bm = null; model.getObjectByName(cfg.bodyNode).traverse(o => { if (o.isMesh && !bm) bm = o; });
    SH.uShellM.value.copy(core.matrixWorld).invert().multiply(bm.matrixWorld);
    const shell = Array.from({ length: cfg.shells }, (_, i) => { const m = new THREE.Mesh(bm.geometry, shellMat(bm.material, i)); m.position.copy(bm.position); m.quaternion.copy(bm.quaternion); m.scale.copy(bm.scale);
      m.name = 'shell:' + i; m.layers.set(C.layer); m.frustumCulled = false; m.receiveShadow = true; bm.parent.add(m); return m; });
    bm.parent.remove(bm); g.updateMatrixWorld(true);
    // its parts: the pieces of each (the model's, the shell's, what is inside), how far each moves apart in its own parent's
    // frame, how late it starts; the part's box (its frame) together and apart
    const perMm = s / mm, pieces = [];
    const piece = (o, to, lag = 0, keep = true) => { const m3 = new THREE.Matrix3().setFromMatrix4(o.parent.matrixWorld.clone().invert().multiply(g.matrixWorld));
      const p = { o, base: o.position.clone(), d: new THREE.Vector3().fromArray(to).multiplyScalar(perMm).applyMatrix3(m3), lag, keep }; pieces.push(p); return p; };
    for (const [k, P] of Object.entries(cfg.parts)) {
      const list = (P.nodes || []).map(n => model.getObjectByName(n)).filter(Boolean).map(o => piece(o, P.to));
      if (P.shell !== undefined) list.push(piece(shell[P.shell], P.to));
      for (const q of inside[k] || []) list.push(piece(q.o, q.to, q.lag, q.keep));
      if (list.length) C.parts[k] = { pieces: list, box: [null, null] };
    }
    C.pieces = pieces;
    for (const e of [1, 0]) { spread(e, true); g.updateMatrixWorld(true); for (const k in C.parts) C.parts[k].box[e] = boxIn(C.parts[k].pieces.map(p => p.o), inv); }
    C.span = [0, 1].map(e => { const b = new THREE.Box3(); for (const k in C.parts) b.union(C.parts[k].box[e]); return b; });
    const wb = new THREE.Box3().setFromObject(g, true), wc = wb.getCenter(new THREE.Vector3());
    C.box = [wc.x, wb.min.y - 0.01, wc.z, (wb.max.x - wb.min.x) / 2 + 0.03, wb.max.y - wb.min.y + 0.04, (wb.max.z - wb.min.z) / 2 + 0.03];
    {   // its shadow on the board: a soft patch under it (its layer is not in the room's shadows)
      const c2 = canvas(128, 128), gc = c2.getContext('2d'), gr = gc.createRadialGradient(64, 64, 4, 64, 64, 62);
      gr.addColorStop(0, 'rgba(18,11,5,.5)'); gr.addColorStop(0.65, 'rgba(18,11,5,.2)'); gr.addColorStop(1, 'rgba(18,11,5,0)'); gc.fillStyle = gr; gc.fillRect(0, 0, 128, 128);
      const L = C.local, m = new THREE.Mesh(new THREE.PlaneGeometry((L.max.x - L.min.x) * 1.15, (L.max.z - L.min.z) * 1.3), new THREE.MeshBasicMaterial({ map: ctex(c2, { rep: false }), transparent: true, depthWrite: false, fog: false }));
      m.rotation.set(-Math.PI / 2, 0, g.rotation.y, 'YXZ'); m.position.copy(spot.at); m.position.y += 0.001; m.renderOrder = 1; room.add(m);
    }
    scene.traverse(o => { if (o.isLight) o.layers.enable(C.layer); });   // (the room's lights light it on its layer)
    C.key = new THREE.DirectionalLight(0xfff4e6, 0); C.key.layers.set(C.layer); scene.add(C.key, C.key.target);   // (its own lights when out: dark until then)
    C.fill = new THREE.DirectionalLight(0xdfe8ff, 0); C.fill.layers.set(C.layer); scene.add(C.fill, C.fill.target);
    C.down = cellLight(C.layer, { z: spot.o.z + spot.len / 2, yBot: spot.o.y, yTop: spot.o.y + spot.hgt, wide: spot.len, base: cfg.base });   // (its downlight)
    sharpQuad(C.P); sharpQuad(C.PI);
    SHARP.cam.layers.set(C.layer); await prime(g, POST.rt, SHARP.cam, scene, C.layer); spread(0);   // (its shaders made with all of it shown; then what is inside hidden)
    buildUI(); C.ok = true; setNeeds(true);
  }

  // ---- on its shelf, and out of it
  function spread(e, all = false) {   // each piece as far apart as it is (the later ones start late); what is inside shown only once it comes apart
    for (const p of C.pieces) { p.o.position.copy(p.base).addScaledVector(p.d, vcEase(Math.min(1, Math.max(0, (e - p.lag) / (1 - p.lag))))); p.o.visible = !p.off && (all || p.keep || e > 0.001); }
  }
  function place() {   // its parts apart (as far as they are), and where it is: on its shelf, out in front of the camera, or between
    const V = C.view, H = C.group, k = vcEase(V.k), e = vcEase(V.e);
    spread(V.e);
    if (k <= 0) { H.position.copy(C.home.pos); H.rotation.set(0, C.home.yaw, 0); H.scale.setScalar(1); H.updateMatrixWorld(true); return; }
    const cam = camera, f = cam.getWorldDirection(VCV.f), s = C.big;
    const B = VCV.box.copy(C.span[0]); B.min.lerp(C.span[1].min, e); B.max.lerp(C.span[1].max, e);   // (its extent as it stands, together or apart)
    const hgt = (B.max.y - B.min.y) * s, wid = Math.max(B.max.x - B.min.x, B.max.z - B.min.z) * s;
    const th = Math.tan(cam.fov * Math.PI / 360), side = C.side = (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sidebar-w')) || 0) * (1 - k);   // (the sidebar goes while it is out: body.ck-out)
    const rp = C.rp = C.xray ? C.xray.room() : 0;   // (the X-ray plate's room at the right: camxray.js)
    const lw = C.lab ? [(C.lab[0] + 30) * e, (C.lab[1] + 30) * e] : [0, 0];   // (apart: room either side for its parts' names, as wide as they are: ckColumns)
    const across = vcLerp(wid, Math.hypot(B.max.x - B.min.x, B.max.z - B.min.z) * s * 0.9, e);   // (apart it is long: turned askew it is wider than either of its sides)
    const free = Math.max(0.3, 1 - (side + rp + lw[0] + lw[1]) / innerWidth), d = Math.max(hgt / (2 * th * 0.8), across / (2 * th * cam.aspect * free * 0.94)) + wid * 0.15;
    const right = VCV.r.set(-f.z, 0, f.x).normalize(), shift = (side + lw[0] - rp - lw[1]) / 2 / (innerWidth / 2) * d * th * cam.aspect;
    const centre = VCV.c.copy(cam.position).addScaledVector(f, d).addScaledVector(right, shift);
    // its lens toward the camera, turned a little to show its side (apart: further, so the row of parts along the lens's axis
    // is seen from the side), tipped to show its top; its own turn
    let yaw = Math.atan2(-f.x, -f.z) + vcLerp(0.5, 0.95, e) + C.skew + V.yaw + V.sway, y0 = C.home.yaw; while (yaw - y0 > Math.PI) yaw -= Math.PI * 2; while (yaw - y0 < -Math.PI) yaw += Math.PI * 2;
    H.rotation.set(vcLerp(0, C.tilt, k), vcLerp(y0, yaw, k), 0, 'YXZ'); H.scale.setScalar(vcLerp(1, s, k));
    const mid = B.getCenter(VCV.w).multiplyScalar(H.scale.x).applyQuaternion(VCV.q.setFromEuler(VCV.e.copy(H.rotation)));
    H.position.copy(C.home.pos).lerp(centre.sub(mid), k); H.updateMatrixWorld(true);
    const kl = C.key, fl = C.fill; kl.intensity = 2.6 * k; fl.intensity = 1.1 * k; if (C.down) { C.down.pull = 1 - k; cellOn(C.down); }   // (its light: from above the viewer's left)
    kl.position.copy(H.position).addScaledVector(right, -3).add(VCV.w.set(0, 4, 0)).addScaledVector(f, -4); kl.target.position.copy(H.position); kl.target.updateMatrixWorld();
    fl.position.copy(H.position).addScaledVector(right, 4).add(VCV.w.set(0, 1, 0)).addScaledVector(f, -2); fl.target.position.copy(H.position); fl.target.updateMatrixWorld();
  }
  function draw() {   // on its shelf: over the picture, sharp (out of it: inspect)
    if (!C.ok || C.view.k > 0.001) return;
    place(); U.uRoomDepth.value = 1;
    const PU = POST.mat.uniforms, Q = C.P.quad.material.uniforms, pr = renderer.getPixelRatio();
    SHARP.u.uExp.value = PU.exposure.value; SHARP.u.uLift.value = PU.lift.value; SHARP.u.uVeil.value = PU.veil.value;
    Q.uOut.value = C.out; Q.uOutW.value = 2 * pr; Q.uHalo.value = 1.6 * pr; Q.uFade.value = 1;
    crispPass(C.P, C.box);
  }
  function step(dt = 0.016) {   // the outline in and out, the flight out and back, coming apart: true while any of it moves
    if (!C.ok) return false;
    const V = C.view, was = C.out + V.k * 3 + V.e * 7, to = C.hover && !V.on ? 1 : 0;
    C.out += Math.sign(to - C.out) * Math.min(Math.abs(to - C.out), dt / 0.14);
    V.k = Math.max(0, Math.min(1, V.k + (V.on ? 1 : -1) * dt / 0.85));
    const eT = V.on && V.k >= 1 ? V.eT : 0; V.e += Math.sign(eT - V.e) * Math.min(Math.abs(eT - V.e), dt / (eT > V.e ? 1.1 : 0.6));
    if (!V.on && V.e > 0) V.k = Math.max(V.k, 0.999);   // (put together before it flies back)
    if (V.on && V.k >= 1) V.held += dt;
    const amp = V.on && V.k >= 1 && !V.drag ? 0.32 * vcEase(Math.min(1, Math.max(0, (V.held - 4) / 3))) : 0;   // (left alone a while, it sways a little either way)
    if (amp > 0) V.ph += dt * Math.PI * 2 / 18; V.sway = amp * Math.sin(V.ph);
    return C.out + V.k * 3 + V.e * 7 !== was || (V.on && V.k >= 1);
  }
  function open() { const V = C.view; if (V.on || !C.ok || CAMS.some(o => o.view.on)) return; V.on = true; V.eT = 1; V.yaw = V.sway = V.ph = V.held = 0; C.hover = false; document.body.classList.add('ck-out'); setNeeds(true); }
  function close() { const V = C.view; if (!V.on) return; V.on = false; document.body.classList.remove('ck-out'); setNeeds(true); }
  function inspect() {   // out: the room dimmed, the camera over it (sharp, not hidden by the room), its parts' names
    if (!C.ok) return;
    const V = C.view;
    if (V.k <= 0.001) { if (V.el) V.el.classList.remove('is-on'); if (C.xray) C.xray.step(false); return; }
    place(); U.uRoomDepth.value = 0;
    if (!VCV.dim) VCV.dim = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { a: { value: 0 } }, vertexShader: QUAD_VS, fragmentShader: 'uniform float a; void main(){ gl_FragColor = vec4(0.03, 0.025, 0.02, a); }', transparent: true, depthTest: false, depthWrite: false }));
    VCV.dim.material.uniforms.a.value = 0.78 * vcEase(V.k); renderer.autoClear = false; VCV.dim.render(renderer); renderer.autoClear = true;
    const PU = POST.mat.uniforms; SHARP.u.uExp.value = Math.max(PU.exposure.value * 1.2, 0.95); SHARP.u.uLift.value = PU.lift.value; SHARP.u.uVeil.value = PU.veil.value;
    // its box in the world now (as it stands apart): what the pass covers
    const H = C.group, e = vcEase(V.e), B = VCV.box.copy(C.span[0]); B.min.lerp(C.span[1].min, e); B.max.lerp(C.span[1].max, e);
    const W = new THREE.Box3(); for (let i = 0; i < 8; i++) W.expandByPoint(_vcv.set(i & 1 ? B.max.x : B.min.x, i & 2 ? B.max.y : B.min.y, i & 4 ? B.max.z : B.min.z).applyMatrix4(H.matrixWorld));
    const wc = W.getCenter(new THREE.Vector3()), pad = 0.02 * H.scale.x;
    crispPass(C.PI, [wc.x, W.min.y - pad, wc.z, (W.max.x - W.min.x) / 2 + pad, W.max.y - W.min.y + 2 * pad, (W.max.z - W.min.z) / 2 + pad]);
    SHARP.u.uExp.value = PU.exposure.value;
    labels(); if (C.xray) C.xray.step(V.on && V.k >= 0.98);
  }

  // ---- its parts' names: the clock's (clock.js) panel and labels
  function buildUI() {
    const ui = document.getElementById('l3-ui') || document.body, el = document.createElement('div'); el.className = 'ck-out-ui ck-cols vc-ui';
    const named = Object.keys(cfg.parts).filter(k => C.parts[k]);
    el.innerHTML = `<div class="ck-head"><b>${cfg.title}</b>`
      + '<small><span class="en">drag to turn · click it: apart / together · Esc to close</span><span class="vi">kéo để xoay · bấm vào: tách / ráp · Esc để đóng</span></small>'
      + '<button type="button" class="ck-x" aria-label="Close">&times;</button></div>'
      + '<svg class="ck-lines" aria-hidden="true">' + named.map(k => `<g data-k="${k}"><line></line><circle r="3"></circle></g>`).join('') + '</svg>'
      + named.map(k => `<span class="ck-name" data-k="${k}"><span class="en">${cfg.parts[k].name[0]}</span><span class="vi">${cfg.parts[k].name[1]}</span></span>`).join('');
    ui.appendChild(el); if (C.xray) C.xray.build(el);   // (its X-ray plate, at the screen's right: camxray.js)
    const V = C.view; V.el = el; V.head = el.querySelector('.ck-head'); V.labels = [...el.querySelectorAll('.ck-name')];
    for (const lab of V.labels) { const g = el.querySelector(`.ck-lines g[data-k="${lab.dataset.k}"]`); lab._g = g; lab._l = g.firstChild; lab._d = g.lastChild; }
    el.querySelector('.ck-x').addEventListener('click', e => { e.stopPropagation(); close(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && C.view.on) { e.stopImmediatePropagation(); close(); } }, true);
  }
  function rect(k) {   // a part's box on the screen (CSS pixels), where it is now
    const p = C.parts[k], e = vcEase(C.view.e), a = p.box[0], b = p.box[1], r = [1e9, 1e9, -1e9, -1e9], M = C.group.matrixWorld, L = vcLerp;
    for (let i = 0; i < 8; i++) {
      const v = _vcv.set(i & 1 ? L(a.max.x, b.max.x, e) : L(a.min.x, b.min.x, e), i & 2 ? L(a.max.y, b.max.y, e) : L(a.min.y, b.min.y, e), i & 4 ? L(a.max.z, b.max.z, e) : L(a.min.z, b.min.z, e)).applyMatrix4(M).project(camera);
      const x = (v.x + 1) / 2 * innerWidth, y = (1 - v.y) / 2 * innerHeight; r[0] = Math.min(r[0], x); r[1] = Math.min(r[1], y); r[2] = Math.max(r[2], x); r[3] = Math.max(r[3], y);
    }
    return r;
  }
  function labels() {   // the names in two columns, left and right of the camera (clock.js ckColumns), a fine line from each to its part
    const V = C.view; if (!V.el) return;
    V.el.classList.toggle('is-on', V.on && V.k >= 0.98);
    V.rects = {}; for (const k in C.parts) V.rects[k] = rect(k);
    const show = V.e > 0.9 && V.on, L = []; let fx0 = 1e9, fx1 = -1e9;
    for (const lab of V.labels) {
      const r = V.rects[lab.dataset.k]; lab.classList.toggle('is-on', show); lab._g.classList.toggle('is-on', show); if (!show || !r) { lab._on = false; continue; }
      lab._w = lab.offsetWidth; lab._h = lab.offsetHeight; lab._cx = (r[0] + r[2]) / 2; lab._cy = (r[1] + r[3]) / 2; fx0 = Math.min(fx0, r[0]); fx1 = Math.max(fx1, r[2]); L.push(lab);
    }
    if (!C.lab) { let w = 0; for (const lab of V.labels) w = Math.max(w, lab.offsetWidth); C.lab = [w, w]; }   // (before they are placed: the widest of them either side)
    if (L.length) C.lab = ckColumns(L, (C.side || 0) + 10, (V.head ? V.head.offsetTop + V.head.offsetHeight : 60) + 12, innerWidth - 10 - (C.rp || 0), innerHeight - 12, fx0, fx1);
  }
  // the pointer while it is out: a drag turns it, a click on it puts it together or apart, beside it puts it back
  function pointer(type, e) {
    const V = C.view; if (!V.on) return false;
    if (type === 'down') { V.yaw += V.sway; V.sway = V.ph = V.held = 0; V.drag = { x: e.clientX, y: e.clientY, yaw: V.yaw, moved: false }; }
    else if (type === 'move' && V.drag) { const dx = e.clientX - V.drag.x; if (Math.abs(dx) > 4) V.drag.moved = true; V.yaw = V.drag.yaw + dx * 0.008; V.held = 0; setNeeds(true); }
    else if (type === 'up') {
      const d = V.drag; V.drag = null;
      if (d && !d.moved && V.k >= 1) { const on = Object.values(V.rects || {}).some(r => r && e.clientX > r[0] - 12 && e.clientX < r[2] + 12 && e.clientY > r[1] - 12 && e.clientY < r[3] + 12); if (on) { V.eT = V.eT > 0.5 ? 0 : 1; setNeeds(true); } else close(); }
    }
    return true;
  }
  // the pointer's ray against it on its shelf (its box, in its own frame): the distance along the ray, or −1
  const HR = { inv: new THREE.Matrix4(), ray: new THREE.Ray(), p: new THREE.Vector3() };
  function hit(ray) {
    if (!C.ok || C.view.k > 0) return -1;
    HR.inv.copy(C.group.matrixWorld).invert(); HR.ray.copy(ray).applyMatrix4(HR.inv);
    return HR.ray.intersectBox(C.local, HR.p) ? HR.p.applyMatrix4(C.group.matrixWorld).distanceTo(ray.origin) : -1;
  }
  Object.assign(C, { build, step, draw, inspect, open, close, pointer, hit });
  return C;
}
const VCAM = makeCam(PENTAX), VCAN = makeCam(CANON), CAMS = [VCAM, VCAN];

// ---- both cameras, for the room's loop and its pointer
const buildCamera = () => Promise.all(CAMS.map(C => C.build()));
const stepCamera = dt => CAMS.reduce((m, C) => C.step(dt) || m, false);
const drawCamera = () => { for (const C of CAMS) C.draw(); };
const drawCamInspect = () => { for (const C of CAMS) C.inspect(); };
const camOut = () => CAMS.find(C => C.view.on) || null;   // (the one out of its shelf, if one is)
const camPointer = (type, e) => { const C = camOut(); return C ? C.pointer(type, e) : false; };
const openCamera = (C = VCAM) => C.open();
const closeCamera = () => { for (const C of CAMS) C.close(); };
function camHit(ray) {   // the camera under the pointer (the nearer of the two), or null
  let best = null, bd = Infinity; for (const C of CAMS) { const d = C.hit(ray); if (d >= 0 && d < bd) { bd = d; best = C; } } return best;
}
const camHover = () => CAMS.find(C => C.hover) || null;
function setCamHover(h) { for (const C of CAMS) C.hover = C === h; }

export { CAMS, VCAM, VCAN, buildCamera, camHit, camHover, camOut, camPointer, closeCamera, drawCamInspect, drawCamera, openCamera, setCamHover, stepCamera };
