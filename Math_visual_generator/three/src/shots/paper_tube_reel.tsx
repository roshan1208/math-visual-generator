/** paper_tube reel hero (vertical 1080x1920): "Same paper: which tube holds more?" (REELS_PLANS #68, standalone: reels/paper_tube).
 *  0-1 s     two identical US Letter sheets stand side by side on a dark glossy cinema-lobby counter; the right one turns sideways
 *  1-2       both roll edge to edge into tubes (tall: round the 8.5 in side; wide: round the 11 in side), the same tape seam on both
 *  3-4       the wide tube lifts and sleeves over the tall one
 *  4-7.5     popcorn pours into the tall tube to the brim (counter: pieces in)
 *  8-10      the tall tube lifts out; the same popcorn slumps into the wide tube and settles at 77 % of its height (gold ring)
 *  11.5-12.5 the empty tall tube lands beside it; hold
 * Popcorn: a soft-sphere granular simulation (reels/paper_tube/sim.py) baked by make_spec.py -> data/paper_tube_reel.json
 * (int16 positions per frame, base64). World units: inches; counter top y = 0; the camera looks toward -z. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {Cam, Rig, project, rng} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {canvasTex} from './pizza_table';
import Draw from './data/paper_tube_reel.json';

const D = Draw as unknown as {fps: number; t0: number; n: number; nf: number; rad: number[]; ts: number[]; pos: string; spin: string;
  RT: number; RW: number; HT: number; HW: number; XT: number; XW: number; lift: [number, number, number]; yspawn: number; vspawn: number;
  level_full: number; level_wide: number; pct: number; settle: number};
const GOLD = '#FFC23A', CREAM = '#FFF3DA', BG = '#1A0708';
const FONT = "'Gill Sans Ultra Bold Condensed', Impact, 'Segoe UI Black', sans-serif";
const PW = 8.5, PH = 11;
const RT = D.RT, RW = D.RW, XT = D.XT, XW = D.XW, ZT = -RT;
const X_BESIDE = XT - (RT + RW + 0.9);

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------- baked popcorn ----------
const dec16 = (s: string) => {
  const bin = atob(s); const u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  return new Int16Array(u.buffer);
};
let _pos: Int16Array | null = null, _spin: Int16Array | null = null;
const POS = () => (_pos ??= dec16(D.pos));
const SPIN = () => (_spin ??= dec16(D.spin));
const liftY = (t: number) => D.lift[2] * smooth((t - D.lift[0]) / (D.lift[1] - D.lift[0]));

/** Piece i at reel time t (sim frame, linear between frames; before its spawn it is still falling in from above). */
const pieceAt = (i: number, t: number, out: THREE.Vector3): number | null => {
  const ts = D.t0 + D.ts[i];
  const P = POS(), S = SPIN(), n = D.n;
  if (t < ts) {
    const dt = ts - t;
    if (dt > 0.7) return null;
    out.set(P[i * 3] / 1000 + XT, P[i * 3 + 1] / 1000 + D.vspawn * dt, P[i * 3 + 2] / 1000 + ZT);
    return 0;
  }
  const ff = Math.min(D.nf - 1, (t - D.t0) * D.fps), f0 = Math.floor(ff), f1 = Math.min(D.nf - 1, f0 + 1), e = ff - f0;
  const a = (f0 * n + i) * 3, b = (f1 * n + i) * 3;
  out.set(lerp(P[a], P[b], e) / 1000 + XT, lerp(P[a + 1], P[b + 1], e) / 1000, lerp(P[a + 2], P[b + 2], e) / 1000 + ZT);
  return lerp(S[f0 * n + i], S[f1 * n + i], e) / 60;
};

// ---------- popcorn kernels: "butterfly" pieces (many uneven puffed lobes round a small golden core, wing-like outliers) and a few
// "mushroom" pieces (one big round puff); creamy white flesh, buttery yellow in the creases, golden-brown hull flecks ----------
const kernelGeo = (seed: number, mushroom: boolean) => {
  const r = rng(seed);
  let g: THREE.BufferGeometry = new THREE.IcosahedronGeometry(1, 4);
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  g = mergeVertices(g);
  const lobes: {c: THREE.Vector3; rad: number}[] = [];
  if (mushroom) {
    lobes.push({c: v3(0, 0.12, 0), rad: 0.86});
    for (let k = 0; k < 3; k++) lobes.push({c: v3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(0.3), rad: 0.55 + 0.12 * r()});
  } else {
    const nl = 6 + Math.floor(r() * 5);
    for (let k = 0; k < nl; k++) {
      const d = v3(r() * 2 - 1, (r() * 2 - 1) * 0.8, r() * 2 - 1).normalize();
      const far = r() < 0.3;                                   // a few lobes flung out like wings
      lobes.push({c: d.multiplyScalar(far ? 0.5 + 0.12 * r() : 0.22 + 0.2 * r()), rad: far ? 0.3 + 0.12 * r() : 0.36 + 0.26 * r()});
    }
  }
  const p = g.attributes.position as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  const rr: number[] = [], lid: number[] = [];
  let mx = 0;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    let best = mushroom ? 0.45 : 0.34, which = -1;
    lobes.forEach((L, k) => {
      const b = v.dot(L.c), disc = b * b - L.c.lengthSq() + L.rad * L.rad;
      if (disc >= 0) { const tt = b + Math.sqrt(disc); if (tt > best) { best = tt; which = k; } }
    });
    // fluffy, puckered skin: two octaves of bumps
    best *= 1 + 0.05 * Math.sin(v.x * 19 + seed) * Math.sin(v.y * 23 + seed * 0.7) * Math.sin(v.z * 17 + seed * 2)
      + 0.025 * Math.sin(v.x * 47 + v.y * 41 + seed) * Math.sin(v.z * 43 - v.y * 37);
    rr.push(best); lid.push(which); mx = Math.max(mx, best);
    p.setXYZ(i, v.x * best, v.y * best * (mushroom ? 0.88 : 1), v.z * best);
  }
  const col = new Float32Array(p.count * 3);
  const flesh = new THREE.Color('#FFF4DC'), cream = new THREE.Color('#F9E0A6'), butter = new THREE.Color('#EFBE52'), hull = new THREE.Color('#A8692A');
  const c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    p.setXYZ(i, p.getX(i) / mx, p.getY(i) / mx, p.getZ(i) / mx);
    const q = rr[i] / mx;
    v.fromBufferAttribute(p, i).normalize();
    c.copy(flesh).lerp(cream, 0.35 + 0.35 * Math.sin(v.x * 7 + v.y * 5 + seed + lid[i]));
    c.lerp(butter, smooth((0.78 - q) / 0.3) * 0.85);          // creases between puffs go buttery yellow
    if (q < 0.62) {
      const fl = Math.sin(v.x * 29 + seed) * Math.sin(v.z * 31 - seed) * Math.sin(v.y * 27 + seed * 3);
      if (fl > 0.35) c.lerp(hull, 0.8);                        // golden-brown hull flecks round the core
    }
    col.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.computeVertexNormals();
  return g;
};
const KINDS = [false, false, false, false, true, false];      // 6 shapes, one of them a mushroom
const NV = KINDS.length;
const popMat = () => new THREE.MeshPhysicalMaterial({vertexColors: true, roughness: 0.62, metalness: 0, sheen: 0.8, sheenRoughness: 0.5,
  sheenColor: new THREE.Color('#FFFFFF'), clearcoat: 0.22, clearcoatRoughness: 0.45,       // a light butter sheen
  emissive: '#FFB45A', emissiveIntensity: 0.14, envMapIntensity: 1.0});                    // a little warm subsurface glow
let _geos: THREE.BufferGeometry[] | null = null;
const GEOS = () => (_geos ??= KINDS.map((m, k) => kernelGeo(17 + k * 13, m)));

const usePopcorn = () => React.useMemo(() => {
  const mat = popMat();
  const r = rng(91);
  const counts = new Array(NV).fill(0);
  const slot: {v: number; s: number; q: THREE.Quaternion; ax: THREE.Vector3; sc: THREE.Vector3}[] = [];
  for (let i = 0; i < D.n; i++) {
    const vv = Math.floor(r() * NV);
    const f = 1.02 + 0.2 * r();
    slot.push({v: vv, s: counts[vv]++, q: new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 6.3, r() * 6.3, r() * 6.3)),
      ax: v3(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1).normalize(), sc: v3(f * (0.9 + 0.2 * r()), f * (0.85 + 0.2 * r()), f * (0.9 + 0.2 * r()))});
  }
  const meshes = counts.map((cnt, k) => {
    const m = new THREE.InstancedMesh(GEOS()[k], mat, Math.max(1, cnt));
    m.count = cnt; m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true;
    return m;
  });
  const mirror = meshes.map((m) => {
    const mm = new THREE.InstancedMesh(m.geometry, mat, Math.max(1, m.count));
    mm.count = m.count; mm.instanceMatrix = m.instanceMatrix; mm.frustumCulled = false;
    return mm;
  });
  return {meshes, mirror, slot};
}, []);

const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), QS = new THREE.Quaternion(), V = new THREE.Vector3(), SC = new THREE.Vector3();
const updatePopcorn = (pc: ReturnType<typeof usePopcorn>, t: number) => {
  for (let i = 0; i < D.n; i++) {
    const s = pc.slot[i];
    const ang = pieceAt(i, t, V);
    if (ang === null) M4.makeScale(0, 0, 0);
    else {
      QS.setFromAxisAngle(s.ax, ang); Q.copy(s.q).premultiply(QS);
      SC.copy(s.sc).multiplyScalar(D.rad[i]);
      M4.compose(V, Q, SC);
    }
    pc.meshes[s.v].setMatrixAt(s.s, M4);
  }
  for (const m of pc.meshes) m.instanceMatrix.needsUpdate = true;
};

// ---------- paper: a plane curled round a vertical axis behind it (u = 0 flat .. 1 a closed tube, edges meeting at the back) ----------
const makeSheet = (w: number, h: number) => {
  const g = new THREE.PlaneGeometry(w, h, 120, 6);
  if (w > h) {                    // the wide sheet is the same page turned a quarter: image (u, v) = (1 - v, u) of its plane
    const uv = g.attributes.uv as THREE.BufferAttribute;
    for (let i = 0; i < uv.count; i++) { const u = uv.getX(i), v = uv.getY(i); uv.setXY(i, 1 - v, u); }
  }
  return {g, base: Float32Array.from(g.attributes.position.array), w};
};
const curl = (s: ReturnType<typeof makeSheet>, u: number) => {
  const p = s.g.attributes.position as THREE.BufferAttribute;
  const k = Math.max(1e-5, u) * 2 * Math.PI / s.w;
  for (let i = 0; i < p.count; i++) {
    const x = s.base[3 * i], th = x * k;
    p.setXYZ(i, Math.sin(th) / k, s.base[3 * i + 1], -(1 - Math.cos(th)) / k);
  }
  p.needsUpdate = true; s.g.computeVertexNormals(); s.g.computeBoundingSphere();
};

const useTex = () => React.useMemo(() => {
  // US Letter ruled paper (200 px per inch): faint blue rules every 9/32 in from 1 in down, a red margin 1.25 in from the left,
  // a little fibre grain. The same image on both sheets (the wide sheet's UVs are turned with it, see makeSheet)
  const grain = canvasTex(1700, 2200, (g, r) => {
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, 1700, 2200);
    for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${200 + r() * 40},${195 + r() * 40},${185 + r() * 40},${0.04 + r() * 0.05})`; g.fillRect(r() * 1700, r() * 2200, 1 + r() * 4, 1); }
    g.fillStyle = 'rgba(96,150,214,0.55)';
    for (let y = 200; y < 2160; y += 56.25) g.fillRect(0, y, 1700, 4);
    g.fillStyle = 'rgba(226,96,104,0.6)'; g.fillRect(250, 0, 4, 2200);
  }, 5);
  // the lobby behind, out of focus: velvet folds, a red-and-gold popcorn machine glowing, amber sconces (no text, no brand)
  const back = canvasTex(2048, 1536, (g, r) => {
    const px = (x: number) => (x + 60) * 2048 / 120, py = (y: number) => (88 - y) * 1536 / 90;
    const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 1536;
    const c = cv.getContext('2d')!;
    const gr = c.createLinearGradient(0, 0, 0, 1536); gr.addColorStop(0, '#0E0306'); gr.addColorStop(0.55, '#2A080D'); gr.addColorStop(1, '#3E0E10');
    c.fillStyle = gr; c.fillRect(0, 0, 2048, 1536);
    for (let x = 0; x < 2048; x += 34) { c.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '120,20,30'},${0.12 + r() * 0.18})`; c.fillRect(x, 0, 18 + r() * 14, 1536); }
    // amber wall sconces and a second warm counter far right
    for (const [x, y] of [[30, 28], [44, 16], [-52, 20]]) {
      const s = c.createRadialGradient(px(x), py(y), 0, px(x), py(y), 120); s.addColorStop(0, 'rgba(255,190,110,0.9)'); s.addColorStop(1, 'rgba(255,150,60,0)');
      c.fillStyle = s; c.fillRect(px(x) - 120, py(y) - 120, 240, 240);
    }
    const halo = c.createRadialGradient(px(-2), py(14), 40, px(-2), py(14), 560); halo.addColorStop(0, 'rgba(255,170,80,0.16)'); halo.addColorStop(1, 'rgba(255,120,40,0)');
    c.fillStyle = halo; c.fillRect(0, 0, 2048, 1536);
    g.filter = 'blur(16px)'; g.drawImage(cv, 0, 0); g.filter = 'none';
  }, 9);
  const bokeh = canvasTex(256, 256, (g) => {
    const s = g.createRadialGradient(128, 128, 0, 128, 128, 120);
    s.addColorStop(0, 'rgba(255,255,255,0.55)'); s.addColorStop(0.78, 'rgba(255,255,255,0.7)'); s.addColorStop(0.9, 'rgba(255,255,255,0.95)'); s.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = s; g.fillRect(0, 0, 256, 256);
  }, 1);
  return {grain, back, bokeh};
}, []);

const useMats = (tex: ReturnType<typeof useTex>) => React.useMemo(() => ({
  // paper: front and back faces drawn separately (back first) so the tube can turn see-through after rolling (the x-ray, disclosed)
  // paper is drawn as two layers: the outside (front faces) matte and ruled, and the inside of the far wall (back faces), which glows
  // with the popcorn machine's light coming through it; once the tubes nest, the near wall lets some of that glow through, so the
  // popcorn shows as a silhouette against the lit paper, like a lantern (paper is translucent; the amount is exaggerated: disclosed)
  paperF: new THREE.MeshStandardMaterial({color: '#FFFFFF', map: tex.grain, roughness: 0.95, metalness: 0, side: THREE.FrontSide,
    emissive: '#FFDDB0', emissiveIntensity: 0.05, envMapIntensity: 0.25, transparent: true}),
  paperB: new THREE.MeshStandardMaterial({color: '#FFF4E2', map: tex.grain, roughness: 0.95, metalness: 0, side: THREE.BackSide,
    emissive: '#FFC777', emissiveIntensity: 0.2, envMapIntensity: 0.2, transparent: true}),
  tape: new THREE.MeshPhysicalMaterial({color: '#F6F2E8', roughness: 0.15, clearcoat: 1, transparent: true, opacity: 0.55, side: THREE.DoubleSide}),
  counter: new THREE.MeshPhysicalMaterial({color: '#1A0608', roughness: 0.2, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.06,
    transparent: true, opacity: 0.86, envMapIntensity: 0.1}),
  brass: new THREE.MeshStandardMaterial({color: '#D9A44A', metalness: 1, roughness: 0.25}),
  front: new THREE.MeshStandardMaterial({color: '#3A0A10', roughness: 0.5}),
}), [tex]);
type Mats = ReturnType<typeof useMats>;

const LobbyEnv: React.FC<{intensity: number; counter: THREE.MeshPhysicalMaterial}> = ({intensity, counter}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const s = new THREE.Scene();
    s.add(new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16), new THREE.MeshBasicMaterial({color: '#2A0A0E', side: THREE.BackSide})));
    const panel = (c: string, k: number, pos: [number, number, number], size: [number, number]) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]), new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide}));
      m.position.set(...pos); m.lookAt(0, 0, 0); s.add(m);
    };
    panel('#FFD38A', 5, [0, 8, -40], [36, 20]);
    panel('#FFF4E6', 4, [-30, 36, 30], [24, 16]);
    panel('#FF9A50', 2, [40, 12, -10], [12, 24]);
    const pm = new THREE.PMREMGenerator(gl); const t = pm.fromScene(s, 0.03).texture; pm.dispose(); return t;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = intensity;
  // an explicit envMap makes the counter's own (low) envMapIntensity count: its gloss comes from the mirrored scene, not the env
  if (counter.envMap !== env) { counter.envMap = env; counter.needsUpdate = true; }
  return null;
};


// ---------- the popcorn machine (generic, no lettering): red lacquer cart, gold-framed glass cabinet lit by its heat lamp, a heap of
// popcorn inside, a steel kettle that keeps popping kernels over its rim, a marquee roof of chasing bulbs. It is set dressing: none of
// its popcorn is counted; the 336 poured pieces are the simulation's ----------
const MX = -0.5, MZ = -58, MB = 7, MC = 27, MW = 24, MD = 14, MS = 0.58;   // MS: the machine is drawn at 0.58 scale about its foot    // centre x, z; base top, cabinet top; cabinet width, depth
const KET = v3(MX, 21.2, MZ + 1.5);                              // kettle rim centre
const NPOP = 40;
const heapTop = (x: number, z: number) => MB + 4.6 * (1 - (x / (MW / 2 + 1)) ** 2) * (1 - 0.35 * (z / (MD / 2)) ** 2) + 0.6;
const useMachine = () => React.useMemo(() => {
  const mat = popMat();
  const r = rng(401);
  const heap: {p: THREE.Vector3; q: THREE.Quaternion; s: number}[] = [];
  for (let i = 0; i < 520; i++) {
    const x = (r() - 0.5) * (MW - 1.2), z = (r() - 0.5) * (MD - 1.2);
    heap.push({p: v3(MX + x, heapTop(x, z) - r() ** 2 * 1.6, MZ + z), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 6.3, r() * 6.3, r() * 6.3)),
      s: 0.36 + 0.16 * r()});
  }
  const pops = Array.from({length: NPOP}, (_, i) => {
    const a = r() * Math.PI * 2;
    return {a, ph: r(), per: 0.9 + 0.7 * r(), vo: 14 + 16 * r(), vu: 18 + 22 * r(), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 6.3, r() * 6.3, r() * 6.3)),
      ax: v3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(), s: 0.38 + 0.14 * r(), k: i % NV};
  });
  const Z0 = new THREE.Matrix4().makeScale(0, 0, 0);       // unused slots stay invisible (an identity slot would draw a stray kernel)
  const mk = (n: number, k: number) => { const m = new THREE.InstancedMesh(GEOS()[k], mat, n); for (let j = 0; j < n; j++) m.setMatrixAt(j, Z0);
    m.frustumCulled = false; m.castShadow = false; m.receiveShadow = true; return m; };
  const heapM = KINDS.map((_, k) => mk(Math.ceil(heap.length / NV), k));
  const popM = KINDS.map((_, k) => mk(Math.ceil(NPOP / NV), k));
  const fill = (ms: THREE.InstancedMesh[]) => ms.map((m) => { const mm = new THREE.InstancedMesh(m.geometry, mat, m.count); mm.instanceMatrix = m.instanceMatrix; mm.frustumCulled = false; return mm; });
  const cnt = new Array(NV).fill(0);
  heap.forEach((h, i) => { const k = i % NV; M4.compose(h.p, h.q, SC.set(h.s, h.s, h.s)); heapM[k].setMatrixAt(cnt[k]++, M4); });
  heapM.forEach((m, k) => { m.count = cnt[k]; m.instanceMatrix.needsUpdate = true; });
  const heapMir = fill(heapM);
  heapMir.forEach((m, k) => { m.count = heapM[k].count; });
  return {heapM, popM, heapMir, popMir: fill(popM), pops};
}, []);
const updateMachine = (mc: ReturnType<typeof useMachine>, t: number) => {
  const cnt = new Array(NV).fill(0);
  for (const pp of mc.pops) {
    const tt = ((t / pp.per + pp.ph) % 1) * pp.per;              // time since this kernel popped
    const land = (pp.vu + Math.sqrt(pp.vu * pp.vu + 4 * 193 * (KET.y + 0.4 - 11.5))) / 386;   // it stops where it lands on the heap
    const th = Math.min(tt, land);
    const x = KET.x + Math.cos(pp.a) * (2.9 + pp.vo * th), z = KET.z + Math.sin(pp.a) * (2.9 + pp.vo * th);
    let y = KET.y + 0.4 + pp.vu * tt - 0.5 * 386 * tt * tt;
    const floor = heapTop(x - MX, Math.max(-MD / 2, Math.min(MD / 2, z - MZ)));
    const inBox = Math.abs(x - MX) < MW / 2 - 0.6 && Math.abs(z - MZ) < MD / 2 - 0.6;
    if (y < floor) y = floor;
    const vis = inBox ? 1 : 0;
    QS.setFromAxisAngle(pp.ax, th * 14); Q.copy(pp.q).premultiply(QS);
    M4.compose(V.set(x, y, z), Q, SC.setScalar(pp.s * vis));
    mc.popM[pp.k].setMatrixAt(cnt[pp.k]++, M4);
  }
  mc.popM.forEach((m, k) => { m.count = cnt[k]; mc.popMir[k].count = cnt[k]; m.instanceMatrix.needsUpdate = true; });
};
const kettleGeo = (() => {
  const P = [[0, 0], [2.2, 0], [2.9, 0.6], [3.1, 2.6], [3.3, 3.2], [3.0, 3.25], [2.85, 2.7], [2.65, 0.8], [0, 0.75]].map(([x, y]) => new THREE.Vector2(x, y));
  return new THREE.LatheGeometry(P, 48);
})();
const useMachineMats = () => React.useMemo(() => ({
  red: new THREE.MeshPhysicalMaterial({color: '#B3121C', roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, envMapIntensity: 0.8}),
  gold: new THREE.MeshStandardMaterial({color: '#E0B050', metalness: 1, roughness: 0.22, envMapIntensity: 1.2}),
  steel: new THREE.MeshStandardMaterial({color: '#C8C4BE', metalness: 1, roughness: 0.28, envMapIntensity: 1.1}),
  glass: new THREE.MeshPhysicalMaterial({color: '#FFF6E8', roughness: 0.04, clearcoat: 1, transparent: true, opacity: 0.1, depthWrite: false, envMapIntensity: 1.6}),
  glow: new THREE.MeshBasicMaterial({color: '#E8963A', toneMapped: true}),
  bulbOn: new THREE.MeshBasicMaterial({color: '#FFE2A0', toneMapped: false}),
  bulbOff: new THREE.MeshBasicMaterial({color: '#7A4A20', toneMapped: false}),
}), []);
type MMats = ReturnType<typeof useMachineMats>;
const Machine: React.FC<{t: number; mm: MMats; heap: THREE.InstancedMesh[]; pop: THREE.InstancedMesh[]}> = ({t, mm, heap, pop}) => {
  const cy = (MB + MC) / 2, ch = MC - MB;
  const chase = Math.floor(t * 8);
  const bulbs: React.ReactNode[] = [];
  for (let i = 0; i < 15; i++) {
    const x = MX - 12.5 + i * (25 / 14);
    bulbs.push(<mesh key={i} position={[x, MC + 2, MZ + MD / 2 + 1.05]} material={(i + chase) % 3 === 0 ? mm.bulbOff : mm.bulbOn}><sphereGeometry args={[0.42, 12, 8]} /></mesh>);
  }
  return (
    <group position={[MX * (1 - MS), 0, MZ * (1 - MS)]} scale={MS}>
      {/* cart */}
      <mesh position={[MX, MB / 2, MZ]} material={mm.red}><boxGeometry args={[MW + 2, MB, MD + 1.5]} /></mesh>
      <mesh position={[MX, MB - 0.2, MZ]} material={mm.gold}><boxGeometry args={[MW + 2.4, 0.5, MD + 1.9]} /></mesh>
      <mesh position={[MX, 0.3, MZ]} material={mm.gold}><boxGeometry args={[MW + 2.4, 0.6, MD + 1.9]} /></mesh>
      {/* cabinet: glowing back panel, gold posts, glass */}
      <mesh position={[MX, cy, MZ - MD / 2 + 0.1]} material={mm.glow}><planeGeometry args={[MW, ch]} /></mesh>
      {[-1, 1].map((sx) => [-1, 1].map((sz) => <mesh key={`${sx}${sz}`} position={[MX + sx * MW / 2, cy, MZ + sz * MD / 2]} material={mm.gold}><boxGeometry args={[0.7, ch, 0.7]} /></mesh>))}
      <mesh position={[MX, cy, MZ + MD / 2]} material={mm.glass}><planeGeometry args={[MW, ch]} /></mesh>
      {[-1, 1].map((sx) => <mesh key={sx} position={[MX + sx * MW / 2, cy, MZ]} rotation-y={Math.PI / 2} material={mm.glass}><planeGeometry args={[MD, ch]} /></mesh>)}
      {/* roof with marquee bulbs */}
      <mesh position={[MX, MC + 2, MZ]} material={mm.red}><boxGeometry args={[MW + 3, 4, MD + 2]} /></mesh>
      <mesh position={[MX, MC + 0.15, MZ]} material={mm.gold}><boxGeometry args={[MW + 3.4, 0.4, MD + 2.4]} /></mesh>
      <mesh position={[MX, MC + 4.1, MZ]} material={mm.gold}><boxGeometry args={[MW + 3.4, 0.4, MD + 2.4]} /></mesh>
      {bulbs}
      {/* kettle on its rod, heat-lamp glow */}
      <mesh position={[KET.x, MC - 1.6, KET.z]} material={mm.steel}><cylinderGeometry args={[0.25, 0.25, 3.4, 12]} /></mesh>
      <mesh position={[KET.x, KET.y - 3.25 + 0.4, KET.z]} geometry={kettleGeo} material={mm.steel} />
      {heap.map((m, i) => <primitive key={`h${i}`} object={m} />)}
      {pop.map((m, i) => <primitive key={`p${i}`} object={m} />)}
    </group>
  );
};

// ---------- timeline helpers (events come from shots.json via vars) ----------
type Ev = Record<string, number>;
/** Sheets / tubes: centre x, base y, front z, curl u, in-plane rotation, plus the wide sheet's lift for the sleeve. */
const sheets = (t: number, v: Ev) => {
  const bow = lerp(0.2, 0.07, smooth((t - 0.3) / 0.4)) + 0.012 * Math.sin(2 * Math.PI * 0.9 * t);   // bowed at frame 0 (catches the light), relaxes for the turn
  const u = lerp(bow, 1, smoother((t - v.roll) / 1.0));
  const turn = smoother((t - v.turn) / 0.5);
  const rot = (Math.PI / 2) * (1 - turn);
  const half = 4.25 * Math.abs(Math.cos(rot)) + 5.5 * Math.abs(Math.sin(rot));
  const ur = smoother((t - v.roll) / 1.0);
  // tall (portrait, never turns)
  const tall = {x: lerp(-4.75, XT, ur), y: PH / 2, z: 0, u, rot: 0, flutter: 0};
  // the wide sheet: landscape geometry shown portrait until it turns; then rolls; then sleeves over the tall tube
  const s1 = smoother((t - v.sleeve) / 0.45), s2 = smoother((t - v.sleeve - 0.3) / 0.4), s3 = smoother((t - v.sleeve - 0.6) / 0.4);
  const wide = {x: lerp(lerp(4.75, 5.3, turn), XW, ur), y: half, z: 0, u, rot, flutter: 0.12 * Math.sin(Math.PI * turn)};
  wide.x = lerp(wide.x, XT, s2);
  wide.z = lerp(0, -RT + RW, s2);
  wide.y += 12.3 * s1 * (1 - s3);
  // the lift and the landing beside
  const pl = smoother((t - v.place) / 1.0);
  tall.y += liftY(t) * (1 - pl);
  tall.x = lerp(tall.x, X_BESIDE, smoother((t - v.place) / 0.8));
  return {tall, wide};
};

type CP = {look: THREE.Vector3; dist: number; az: number; el: number; fov: number};
const camOf = (k: CP): Cam => {
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: v3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(k.dist).add(k.look), look: k.look.clone(), fov: k.fov};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({
  look: a.look.clone().lerp(b.look, k), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
const K0: CP = {look: v3(2.4, 9.6, -6), dist: 94, az: 96, el: 4.0, fov: 24};
const K1: CP = {look: v3(2.4, 9.4, -6), dist: 104, az: 90, el: 4.0, fov: 24};
const KR: CP = {look: v3(0.6, 5.4, -1.6), dist: 60, az: 87, el: 6, fov: 24};
const KS: CP = {look: v3(-1.0, 8.6, -1.5), dist: 64, az: 86, el: 8, fov: 24};
const KP: CP = {look: v3(XT, 7.6, ZT), dist: 50, az: 87, el: 13, fov: 24};
const KF: CP = {look: v3(XT, 8.8, ZT), dist: 42, az: 88, el: 22, fov: 24};
const KY: CP = {look: v3(XT, 5.0, ZT), dist: 47, az: 89, el: 36, fov: 24};
const KB: CP = {look: v3((XT + X_BESIDE) / 2, 5.4, ZT), dist: 50, az: 92, el: 13, fov: 24};
const KE: CP = {look: v3((XT + X_BESIDE) / 2 + 0.2, 5.2, ZT), dist: 46, az: 95, el: 11, fov: 24};

const camAt = (t: number, v: Ev): Cam => {
  let cp = mixCP(K0, K1, smooth(t / v.roll));
  cp = mixCP(cp, KR, smoother((t - v.roll) / 1.4));
  cp = mixCP(cp, KS, smoother((t - v.sleeve) / 0.7));
  cp = mixCP(cp, KP, smoother((t - v.sleeve - 0.8) / 0.8));
  cp = {...cp, dist: cp.dist * (1 - 0.06 * smooth((t - v.pour) / 3.5))};
  cp = mixCP(cp, KF, smoother((t - v.full + 0.4) / 0.8));
  // follow the tube up, then tilt down into the wide tube
  const ly = liftY(t);
  const fol = smooth((t - v.lift) / 0.4) * (1 - smoother((t - v.lift - 1.1) / 0.9));
  cp = {...cp, look: cp.look.clone().add(v3(0, 0.45 * ly * fol, 0))};
  cp = mixCP(cp, KY, smoother((t - v.lift - 0.9) / 1.1));
  cp = mixCP(cp, KB, smoother((t - v.place) / 1.2));
  cp = mixCP(cp, KE, smooth((t - v.rest) / 2.5));
  const punch = 0.035 * pulse(t, v.payoff, 0.25) * smooth((t - v.payoff + 0.04) / 0.04);
  return camOf({...cp, dist: cp.dist * (1 - punch)});
};

// ---------- scene pieces ----------
const Tube: React.FC<{sh: ReturnType<typeof makeSheet>; s: {x: number; y: number; z: number; u: number; rot: number; flutter: number}; h: number; mats: Mats; order: number}> = ({sh, s, h, mats, order}) => {
  void h;
  // render order: wide back (1), tall back (2), tall front (3), wide front (4): each layer is nearer than the last
  return (
    <group position={[s.x, s.y, s.z]} rotation={[s.flutter, 0, s.rot]}>
      <mesh geometry={sh.g} material={mats.paperB} renderOrder={order === 0 ? 2 : 1} castShadow receiveShadow />
      <mesh geometry={sh.g} material={mats.paperF} renderOrder={order === 0 ? 3 : 4} castShadow receiveShadow />
    </group>
  );
};

const World: React.FC<{t: number; v: Ev; tall: ReturnType<typeof makeSheet>; wide: ReturnType<typeof makeSheet>; mats: Mats;
  pop: THREE.InstancedMesh[]; tex: ReturnType<typeof useTex>; bulbs: {x: number; y: number; i: number}[]; mm: MMats; heap: THREE.InstancedMesh[];
  mpop: THREE.InstancedMesh[]}> = ({t, v, tall, wide, mats, pop, tex, bulbs, mm, heap, mpop}) => {
  const s = sheets(t, v);
  const chase = Math.floor(t * 7);
  return (
    <>
      <Tube sh={tall} s={s.tall} h={PH} mats={mats} order={0} />
      <Tube sh={wide} s={s.wide} h={PW} mats={mats} order={1} />
      {pop.map((m, i) => <primitive key={i} object={m} />)}
      <Machine t={t} mm={mm} heap={heap} pop={mpop} />
      <mesh position={[0, 43, -75]}><planeGeometry args={[120, 90]} /><meshBasicMaterial map={tex.back} color="#9A8A86" toneMapped={false} /></mesh>
      {bulbs.map((b) => {
        const on = (b.i + chase) % 3 === 0 ? 1 : 0.38;
        return <sprite key={b.i} position={[b.x, b.y, -62]} scale={[2.9, 2.9, 1]}>
          <spriteMaterial map={tex.bokeh} color="#FFC070" transparent opacity={0.85 * on} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>;
      })}
    </>
  );
};

/** The front half of a horizontal ring round the axis (x, z) at height y, projected to screen as an SVG path. */
const ringPath = (x: number, z: number, y: number, R: number, cam: Cam, W: number, H: number) => {
  const pts: string[] = [];
  for (let k = 0; k <= 48; k++) {
    const a = Math.PI * (k / 48);                    // 0..pi: from +x round the front (+z) to -x
    const p = project(v3(x + R * Math.cos(a), y, z + R * Math.sin(a)), cam, W, H);
    pts.push(`${k ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`);
  }
  return pts.join(' ');
};

export const PaperTubeReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const tex = useTex();
  const mats = useMats(tex);
  const tall = React.useMemo(() => makeSheet(PW, PH), []);
  const wide = React.useMemo(() => makeSheet(PH, PW), []);
  const pc = usePopcorn();
  const bulbs = React.useMemo(() => {                        // far marquee bokeh along the lobby wall, either side of the machine
    const out: {x: number; y: number; i: number}[] = [];
    let i = 0;
    for (let x = -34; x <= 34; x += 3) if (Math.abs(x) > 17) out.push({x, y: 30, i: i++});
    return out;
  }, []);
  const mc = useMachine(), mm = useMachineMats();
  updateMachine(mc, t);
  const s = sheets(t, v);
  curl(tall, s.tall.u); curl(wide, s.wide.u);
  const xr = smooth((t - v.sleeve - 0.6) / 0.6);            // the x-ray: opaque white sheets until the tubes nest, then see-through
  mats.paperF.opacity = 1 - 0.3 * xr; mats.paperB.opacity = 1;
  mats.paperB.emissiveIntensity = 0.2 + 0.75 * xr; mats.paperF.emissiveIntensity = 0.05 + 0.1 * xr;
  mats.paperF.depthWrite = xr < 0.01;
  updatePopcorn(pc, t);
  const cam = camAt(t, v);

  // overlays: TALL / WIDE tags after the roll, FULL at the brim, the gold level ring at the payoff
  const tagO = win(t, v.tags, v.sleeve - 0.15, 0.2);
  const tags = tagO > 0.01 ? [
    {p: project(v3(s.tall.x, PH + 1.4, -RT), cam, W, H), text: 'TALL'},
    {p: project(v3(s.wide.x, PW + 1.4, -RW), cam, W, H), text: 'WIDE'},
  ] : [];
  const fullO = win(t, v.full, v.lift + 0.3, 0.2);
  const fullP = project(v3(XT, PH + 1.3, ZT), cam, W, H);
  const ringFull = win(t, v.full - 0.05, v.lift + 0.25, 0.2);
  const ringO = smooth((t - v.payoff + 0.1) / 0.25);
  const flash = pulse(t, v.payoff, 0.45);
  const ring = (path: string, o: number, fl: number) => <g opacity={o}>
    <path d={path} fill="none" stroke="rgba(40,8,10,0.55)" strokeWidth={14 * k} strokeLinecap="round" />
    <path d={path} fill="none" stroke={GOLD} strokeWidth={(7 + 6 * fl) * k} strokeLinecap="round" style={{filter: `drop-shadow(0 0 ${(10 + 28 * fl) * k}px ${GOLD})`}} />
  </g>;

  return (
    <AbsoluteFill style={{background: BG}}>
      <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.32}}>
        <color attach="background" args={[BG]} />
        <LobbyEnv intensity={0.55} counter={mats.counter} />
        <Rig cam={cam} />
        <Lights />
        <World t={t} v={v} tall={tall} wide={wide} mats={mats} pop={pc.meshes} tex={tex} bulbs={bulbs} mm={mm} heap={mc.heapM} mpop={mc.popM} />
        {/* the glossy counter mirrors everything on it */}
        <group scale={[1, -1, 1]}>
          <World t={t} v={v} tall={tall} wide={wide} mats={mats} pop={pc.mirror} tex={tex} bulbs={bulbs} mm={mm} heap={mc.heapMir} mpop={mc.popMir} />
        </group>
        <mesh rotation-x={-Math.PI / 2} position={[0, 0, 0]} material={mats.counter} receiveShadow><planeGeometry args={[220, 220]} /></mesh>
      </ThreeCanvas>
      {/* lens softness: the frame's edges fall out of focus (the far lobby under the header, the right edge, the counter's reflection
          near the bottom), the way a long lens focused on the tubes renders them; it also keeps the Shorts UI bands calm */}
      {[{m: `linear-gradient(to bottom, black 0px, black ${250 * k}px, transparent ${380 * k}px)`, b: 9},
        {m: `linear-gradient(to left, black 0px, black ${115 * k}px, transparent ${175 * k}px)`, b: 11},
        {m: `linear-gradient(to top, black 0px, black ${250 * k}px, transparent ${380 * k}px)`, b: 5}].map((q, i) => (
        <div key={`dof${i}`} style={{position: 'absolute', inset: 0, backdropFilter: `blur(${q.b * k}px)`, maskImage: q.m, WebkitMaskImage: q.m}} />))}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {ringFull > 0.01 && ring(ringPath(XT, ZT, D.level_full, RT + 0.08, cam, W, H), ringFull * 0.85, pulse(t, v.full, 0.35))}
        {ringO > 0.01 && ring(ringPath(s.wide.x, s.wide.z - RW, D.level_wide, RW + 0.08, cam, W, H), ringO, flash)}
      </svg>
      {tags.map((q, i) => (
        <div key={i} style={{position: 'absolute', left: q.p.x, top: q.p.y, transform: `translate(-50%,-100%) scale(${0.85 + 0.15 * tagO})`, opacity: tagO,
          fontFamily: FONT, fontSize: 66 * k, color: CREAM, padding: `${2 * k}px ${18 * k}px`, borderRadius: 12 * k, background: 'rgba(52,8,14,0.62)',
          textShadow: `0 ${2 * k}px ${10 * k}px rgba(0,0,0,0.8)`, whiteSpace: 'nowrap'}}>{q.text}</div>
      ))}
      {fullO > 0.01 && <div style={{position: 'absolute', left: fullP.x, top: fullP.y, transform: `translate(-50%,-100%) scale(${0.9 + 0.1 * fullO})`, opacity: fullO,
        fontFamily: FONT, fontSize: 66 * k, color: GOLD, padding: `${2 * k}px ${18 * k}px`, borderRadius: 12 * k, background: 'rgba(52,8,14,0.62)',
        textShadow: `0 0 ${18 * k}px rgba(255,180,60,0.6)`, whiteSpace: 'nowrap'}}>FULL</div>}
      {/* frame-0 hit, payoff bloom, warm vignette, calm band for the Shorts UI */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(255,230,190,0.5), transparent 62%)',
        opacity: pulse(t, 0, 0.12) * 0.45, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 58%, ${GOLD}88, transparent 55%)`,
        opacity: 0.5 * flash, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 52%, transparent 48%, rgba(20,2,4,0.55) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1480 * k, bottom: 0,
        background: 'linear-gradient(to bottom, rgba(20,2,4,0) 0%, rgba(20,2,4,0.3) 60%, rgba(20,2,4,0.45) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Lobby light: a soft warm key from front-left above (shadows toward the back-right), a gold rim from the machine behind. */
const Lights: React.FC = () => {
  const key = React.useMemo(() => {
    const d = new THREE.DirectionalLight('#FFF1DC', 3.3);
    d.position.set(-30, 45, 40); d.castShadow = true;
    d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0003; d.shadow.normalBias = 0.02; d.shadow.radius = 6;
    const c = d.shadow.camera as THREE.OrthographicCamera; c.left = -22; c.right = 22; c.top = 26; c.bottom = -12; c.near = 1; c.far = 160;
    return d;
  }, []);
  return <>
    <primitive object={key} /><primitive object={key.target} />
    <directionalLight color="#FFB050" intensity={2.2} position={[15, 18, -40]} />
    <pointLight color="#FFB860" intensity={60} distance={0} decay={2} position={[XT + 3, 13, -14]} />
    <hemisphereLight args={['#FFE2C0', '#3A0C10', 0.3]} />
  </>;
};
