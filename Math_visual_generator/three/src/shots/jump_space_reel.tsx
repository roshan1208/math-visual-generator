/** jump_space reel hero (vertical 1080x1920): "Can you jump into space?" (REELS_PLANS #27, standalone: reels/jump_space).
 * One suited jumper, the same 3 m/s standing jump (46 cm on Earth) on four airless worlds under one hard sun:
 *  0-2.5 s   the Moon (Earth a crescent in the sky): 2.8 m
 *  2.5-5.5   Ceres: 16 m (the camera cranes up over the jumper and looks down at the ground)
 *  5.5-10    Deimos (Mars huge overhead): 2.5 km, an hour up and back down: ESCAPED? then it lands (the fake-out)
 *  10-20     Bennu (the real OSIRIS-REx shape model): one hop and it never comes back; Bennu shrinks to a dot.
 * Heights: reels/jump_space/bake.py (RK4 with each body's gravity, spin, and Mars's tide on Deimos), played back through
 * make_spec.py's per-world time-lapse tables (labelled on screen). Terrain: assets.py (polar meshes dense under the boots).
 * The jumper is a stylised procedural suit (no agency marks), posed by a small hand-made rig. */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import type {HeroCtx} from '../kit/heroes';
import TLraw from './data/jump_space_tl.json';
import WDraw from './data/jump_space_worlds.json';

type WName = 'moon' | 'ceres' | 'deimos' | 'bennu';
type TLW = {show: [number, number]; take: number; land: number | null; rate: number | null; table: number[][]};
const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; worlds: Record<WName, TLW>};
type Rock = number[];
type WMeta = {R: number; centre: number[]; kind: string; rocks: Rock[]};
const WD = WDraw as unknown as {NR: number; NA: number; detail_tile: number} & Record<WName, WMeta>;
const EV = TL.ev;
const DW = 1080, DH = 1920;
const ICE = '#8FE3FF', INK = '#EEF6FF', GOLD = '#FFB13B';
const FONT = "'Century Gothic', 'Segoe UI', sans-serif";

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rng = (seed: number) => { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };

const worldAt = (t: number): WName => (t < EV.ceres ? 'moon' : t < EV.deimos ? 'ceres' : t < EV.bennu ? 'deimos' : 'bennu');
/** [real seconds since take-off, height m] at reel time t (0 before the jump) */
const jumpAt = (w: WName, t: number) => {
  const W = TL.worlds[w];
  if (t <= W.take) return {real: 0, h: 0};
  const tb = W.table, f = (t - tb[0][0]) * 60, i = Math.max(0, Math.min(tb.length - 2, Math.floor(f))), u = clamp01(f - i);
  return {real: lerp(tb[i][1], tb[i + 1][1], u), h: Math.max(0, lerp(tb[i][2], tb[i + 1][2], u))};
};

// ---------- per-world setup (local frame: the jump site at the origin, +y up) ----------
const SUN: Record<WName, THREE.Vector3> = {
  moon: v3(0.77, 0.34, -0.54).normalize(),
  ceres: v3(-0.62, 0.42, 0.66).normalize(),
  deimos: v3(0.55, 0.5, 0.67).normalize(),     // replaced below: from behind the camera (Mars nearly full)
  bennu: v3(-0.62, 0.55, 0.56).normalize(),
};
const TINT: Record<WName, [number, number, number]> = {moon: [1.0, 0.98, 0.95], ceres: [0.46, 0.5, 0.58], deimos: [1.1, 0.9, 0.78], bennu: [0.72, 0.7, 0.69]};
const G: Record<WName, number> = {moon: 1.624, ceres: 0.284, deimos: 0.00256, bennu: 0.0000815};
// sky bodies: direction (local), angular radius (rad, true size), texture
let EARTH_DIR = v3(-0.3, 0.3, -0.92).normalize();   // set below from the frame-0 camera
// Mars from the Deimos site: Hill -x in the site's local frame (assets.py basis), 49 deg above the horizon
const MARS_DIR = (() => { const m = (WDraw as unknown as {deimos: {M: number[][]}}).deimos.M; return v3(-m[0][0], -m[0][1], -m[0][2]).normalize(); })();
const SUN_ANG: Record<WName, number> = {moon: 0.00465, ceres: 0.00168, deimos: 0.00306, bennu: 0.0042};

// ---------- assets ----------
const useTex = (file: string, srgb = true, repeat = false) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
      t.anisotropy = 16; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb, repeat]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
const useBin = (file: string) => {
  const [b, setB] = React.useState<ArrayBuffer | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => { fetch(staticFile(file)).then((r) => r.arrayBuffer()).then(setB).catch((e) => cancelRender(e)); }, [file]);
  React.useEffect(() => { if (b) continueRender(h); }, [b, h]);
  return b;
};

/** the polar terrain mesh: rings x spokes from assets.py, normals from the mesh, a tiled regolith normal map on top */
const terrainGeo = (pos: ArrayBuffer, alb: ArrayBuffer, w: WName) => {
  const NR = WD.NR, NA = WD.NA, P = new Float32Array(pos), A = new Uint8Array(alb);
  const n = (NR + 1) * (NA + 1);
  const col = new Float32Array(n * 3), uv = new Float32Array(n * 2), tint = TINT[w], tile = WD.detail_tile;
  for (let i = 0; i < n; i++) {
    const a = A[i] / 255;
    col[i * 3] = a * tint[0]; col[i * 3 + 1] = a * tint[1]; col[i * 3 + 2] = a * tint[2];
    uv[i * 2] = P[i * 3] / tile; uv[i * 2 + 1] = P[i * 3 + 2] / tile;
  }
  const idx = new Uint32Array(NR * NA * 6);
  let k = 0;
  for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) {
    const a = i * (NA + 1) + j, b = (i + 1) * (NA + 1) + j, c = b + 1, d = a + 1;
    idx[k++] = a; idx[k++] = d; idx[k++] = b; idx[k++] = b; idx[k++] = d; idx[k++] = c;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeVertexNormals();
  // spoke seam: average the duplicated first/last column normals so the seam doesn't show
  const N = g.attributes.normal as THREE.BufferAttribute;
  for (let i = 0; i <= NR; i++) {
    const a = i * (NA + 1), b = a + NA;
    const x = N.getX(a) + N.getX(b), y = N.getY(a) + N.getY(b), z = N.getZ(a) + N.getZ(b), l = Math.hypot(x, y, z) || 1;
    N.setXYZ(a, x / l, y / l, z / l); N.setXYZ(b, x / l, y / l, z / l);
  }
  g.computeBoundingSphere();
  return g;
};

/** four lumpy boulder shapes (unit radius, flattened), shared by every world */
const ROCK_GEOS = [0, 1, 2, 3].map((v) => {
  const g = new THREE.IcosahedronGeometry(1, 4), p = g.attributes.position, R = rng(91 + v * 7);
  const waves = Array.from({length: 7}, () => ({d: v3(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), f: 1.2 + R() * 3.5, a: 0.05 + R() * 0.12, ph: R() * 6.28}));
  const cuts = Array.from({length: 3}, () => ({d: v3(R() - 0.5, R() * 0.6, R() - 0.5).normalize(), o: 0.55 + R() * 0.3}));
  const q = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    q.fromBufferAttribute(p, i);
    let r = 1;
    for (const w of waves) r += w.a * Math.sin(q.dot(w.d) * w.f * 3.14 + w.ph);
    q.multiplyScalar(r);
    for (const c of cuts) { const s = q.dot(c.d); if (s > c.o) q.addScaledVector(c.d, -(s - c.o) * 0.25); }   // fractured flat faces
    p.setXYZ(i, q.x * (0.9 + v * 0.05), q.y * (0.62 + 0.06 * v), q.z);
  }
  g.computeVertexNormals();
  return g;
});

const rocksFor = (w: WName, mat: THREE.Material) => {
  const list = WD[w].rocks, tint = TINT[w];
  return ROCK_GEOS.map((geo, v) => {
    const mine = list.filter((r) => r[8] === v);
    const m = new THREE.InstancedMesh(geo, mat, Math.max(1, mine.length));
    const M = new THREE.Matrix4(), q = new THREE.Quaternion(), qy = new THREE.Quaternion(), c = new THREE.Color();
    mine.forEach((r, i) => {
      q.setFromUnitVectors(v3(0, 1, 0), v3(r[3], r[4], r[5]));
      qy.setFromAxisAngle(v3(0, 1, 0), r[7]);
      q.multiply(qy);
      const s = r[6] / 2, sy = w === 'bennu' ? s * 1.45 : s;   // Bennu's boulders are blocky, not flat chips
      M.compose(v3(r[0], r[1], r[2]), q, v3(s, sy, s));
      m.setMatrixAt(i, M);
      c.setRGB(r[9] * tint[0] * 1.1, r[9] * tint[1] * 1.1, r[9] * tint[2] * 1.1);
      m.setColorAt(i, c);
    });
    m.count = mine.length;
    m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false;
    return m;
  });
};

// ---------- the jumper: a stylised suit on a small rig ----------
type Pose = {c: number; swing: number; out: number; elbow: number; lean: number; head: number};
const L_LEG = 0.43, BOOT = 0.1;
const makeSuit = () => {
  const suit = new THREE.MeshPhysicalMaterial({color: '#ECE8DF', roughness: 0.78, metalness: 0, sheen: 0.6, sheenRoughness: 0.8, sheenColor: new THREE.Color('#ffffff'), envMapIntensity: 0.9});
  const grey = new THREE.MeshStandardMaterial({color: '#9EA3AA', roughness: 0.55, metalness: 0.35, envMapIntensity: 0.9});
  const dark = new THREE.MeshStandardMaterial({color: '#3A3D44', roughness: 0.7, metalness: 0.1, envMapIntensity: 0.6});
  const visor = new THREE.MeshPhysicalMaterial({color: '#E9B048', roughness: 0.06, metalness: 1, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 2.2});
  const ice = new THREE.MeshStandardMaterial({color: '#BFF3FF', emissive: new THREE.Color(ICE), emissiveIntensity: 1.4, roughness: 0.4});
  const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; return o; };
  const root = new THREE.Group();
  const hips = new THREE.Group(); root.add(hips);
  hips.add(mesh(new THREE.CapsuleGeometry(0.17, 0.12, 6, 18).scale(1.15, 1, 0.85), suit, 0, 0.02, 0));
  const legs: {thigh: THREE.Group; knee: THREE.Group; ankle: THREE.Group}[] = [];
  for (const sx of [-1, 1]) {
    const thigh = new THREE.Group(); thigh.position.set(sx * 0.11, 0, 0); hips.add(thigh);
    thigh.add(mesh(new THREE.CapsuleGeometry(0.088, L_LEG - 0.12, 6, 16), suit, 0, -L_LEG / 2, 0));
    const knee = new THREE.Group(); knee.position.set(0, -L_LEG, 0); thigh.add(knee);
    knee.add(mesh(new THREE.TorusGeometry(0.083, 0.018, 8, 20).rotateY(Math.PI / 2).rotateZ(Math.PI / 2), grey, 0, 0, 0));
    knee.add(mesh(new THREE.CapsuleGeometry(0.08, L_LEG - 0.12, 6, 16), suit, 0, -L_LEG / 2, 0));
    const ankle = new THREE.Group(); ankle.position.set(0, -L_LEG, 0); knee.add(ankle);
    ankle.add(mesh(new RoundedBoxGeometry(0.15, 0.11, 0.3, 3, 0.04), dark, 0, -0.045, 0.04));
    ankle.add(mesh(new THREE.CylinderGeometry(0.085, 0.09, 0.06, 18), grey, 0, 0.02, 0));
    legs.push({thigh, knee, ankle});
  }
  const torso = new THREE.Group(); torso.position.set(0, 0.06, 0); hips.add(torso);
  torso.add(mesh(new THREE.CapsuleGeometry(0.2, 0.26, 6, 20).scale(1.2, 1, 0.82), suit, 0, 0.28, 0));
  torso.add(mesh(new RoundedBoxGeometry(0.2, 0.11, 0.07, 3, 0.02), grey, 0, 0.3, 0.17));                 // chest control box
  torso.add(mesh(new THREE.BoxGeometry(0.03, 0.03, 0.02), ice, 0.05, 0.31, 0.21));                        // status light
  torso.add(mesh(new RoundedBoxGeometry(0.44, 0.56, 0.2, 4, 0.06), suit, 0, 0.36, -0.24));                // life-support pack
  torso.add(mesh(new RoundedBoxGeometry(0.4, 0.05, 0.21, 2, 0.02), grey, 0, 0.12, -0.24));
  torso.add(mesh(new THREE.TorusGeometry(0.16, 0.025, 10, 28).rotateX(Math.PI / 2), grey, 0, 0.6, 0));    // neck ring
  const head = new THREE.Group(); head.position.set(0, 0.62, 0); torso.add(head);
  head.add(mesh(new THREE.SphereGeometry(0.175, 40, 28), suit, 0, 0.14, -0.01));
  head.add(mesh(new THREE.SphereGeometry(0.168, 40, 28, Math.PI * 0.08, Math.PI * 0.84, Math.PI * 0.2, Math.PI * 0.42), visor, 0, 0.13, 0.025));
  head.add(mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.05, 10).rotateX(Math.PI / 2), grey, 0.15, 0.22, 0.06));   // helmet lamp
  const arms: {sh: THREE.Group; el: THREE.Group}[] = [];
  for (const sx of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(sx * 0.27, 0.5, 0); torso.add(sh);
    sh.add(mesh(new THREE.SphereGeometry(0.085, 20, 14), suit, 0, 0, 0));
    sh.add(mesh(new THREE.CapsuleGeometry(0.07, 0.2, 6, 14), suit, 0, -0.15, 0));
    const el = new THREE.Group(); el.position.set(0, -0.3, 0); sh.add(el);
    el.add(mesh(new THREE.TorusGeometry(0.066, 0.014, 8, 18).rotateX(Math.PI / 2), grey, 0, 0, 0));
    el.add(mesh(new THREE.CapsuleGeometry(0.062, 0.18, 6, 14), suit, 0, -0.13, 0));
    el.add(mesh(new THREE.SphereGeometry(0.062, 16, 12).scale(1, 1.15, 0.8), dark, 0, -0.29, 0.01));
    arms.push({sh, el});
  }
  const pose = (p: Pose) => {
    const as = 0.7 * p.c, at = 1.05 * p.c;
    hips.position.set(0, BOOT + L_LEG * (Math.cos(as) + Math.cos(at)), L_LEG * (Math.sin(as) - Math.sin(at)));
    for (const l of legs) { l.thigh.rotation.x = -at; l.knee.rotation.x = as + at; l.ankle.rotation.x = -as; }
    torso.rotation.x = p.lean;
    head.rotation.x = p.head;
    arms.forEach((a, i) => { const sx = i ? 1 : -1; a.sh.rotation.x = p.swing; a.sh.rotation.z = sx * p.out; a.el.rotation.x = -p.elbow; });
  };
  return {root, pose};
};

/** the pose at reel time t on world w: crouch, push-off, float, (landing) */
const poseAt = (w: WName, t: number): Pose => {
  const W = TL.worlds[w], s0 = W.show[0], tk = W.take;
  const breathe = 0.03 * Math.sin((t - s0) * 5.2);
  const crouch: Pose = {c: 0.86 + breathe, swing: 0.75, out: 0.12, elbow: 0.5, lean: 0.55, head: -0.25};
  if (t < tk - 0.14) {
    const k = smooth((t - s0) / 0.3);
    return {...crouch, c: lerp(0.78, crouch.c, k)};
  }
  const air: Pose = {c: 0.16, swing: -1.25, out: 0.55, elbow: 0.45, lean: 0.06, head: 0.1};
  if (t < tk + 0.02) {
    const k = smoother((t - (tk - 0.14)) / 0.16);
    return {c: lerp(crouch.c, 0, k), swing: lerp(0.75, -2.5, k), out: lerp(0.12, 0.2, k), elbow: lerp(0.5, 0.15, k), lean: lerp(0.55, -0.05, k), head: lerp(-0.25, 0.15, k)};
  }
  const k = smooth((t - tk - 0.02) / 0.9);
  const drift = Math.sin((t - tk) * 1.3) * 0.06;
  let p: Pose = {c: lerp(0.02, air.c, k) + drift * 0.5, swing: lerp(-2.5, air.swing, k) + drift, out: lerp(0.2, air.out, k), elbow: lerp(0.15, air.elbow, k),
    lean: lerp(-0.05, air.lean, k), head: lerp(0.15, air.head, k)};
  if (W.land !== null) {
    const ld = W.land;
    const pre = smooth((t - (ld - 0.3)) / 0.28);
    p = {...p, c: lerp(p.c, 0.05, pre), swing: lerp(p.swing, -0.6, pre), out: lerp(p.out, 0.35, pre)};
    if (t > ld) {
      const a = smooth((t - ld) / 0.14), b = smooth((t - ld - 0.18) / 0.6);
      p = {c: lerp(lerp(0.05, 0.72, a), 0.35, b), swing: lerp(-0.6, -0.9, a), out: lerp(0.35, 0.2, b), elbow: 0.7, lean: lerp(0.1, 0.5, a) - 0.25 * b, head: -0.1};
    }
  }
  return p;
};

// ---------- camera per world ----------
type Cam = {pos: THREE.Vector3; at: THREE.Vector3; fov: number; shift: number};
/** look from pos so the point c lands at screen height fy (0 = top), the lens level (no roll) */
const aim = (pos: THREE.Vector3, c: THREE.Vector3, fy: number, fov: number) => {
  const d = c.clone().sub(pos).normalize(), up = v3(0, 1, 0);
  const r = d.clone().cross(up).normalize();
  const a = (fy - 0.5) * fov * Math.PI / 180;
  const t = d.clone().multiplyScalar(Math.cos(a)).add(r.clone().cross(d).multiplyScalar(Math.sin(a)));
  return pos.clone().add(t);
};
const MH = v3(MARS_DIR.x, 0, MARS_DIR.z).normalize();          // Mars's compass direction from the Deimos site
const MR = MH.clone().cross(v3(0, 1, 0)).normalize();
SUN.deimos = MH.clone().multiplyScalar(-0.6).addScaledVector(MR, 0.55).add(v3(0, 0.55, 0)).normalize();
const camAt = (w: WName, t: number, h: number): Cam => {
  const W = TL.worlds[w], s0 = W.show[0];
  const fig = v3(0, h, 0), figC = v3(0, h + 0.85, 0);
  const mk = (pos: THREE.Vector3, fy: number, fov: number, c = figC): Cam => ({pos, at: aim(pos, c, fy, fov), fov, shift: 0});
  if (w === 'moon') {
    const d = (t - s0) * 0.05;
    return mk(v3(3.0 + d, 0.72 + 0.66 * h, 3.75 - d * 0.6), 0.55, 56);
  }
  if (w === 'ceres') {
    const u = smooth(h / 16.4), d = (t - s0) * 0.05;
    const az = -0.95 + 0.25 * u + d * 0.2, r = lerp(4.1, 4.9, u);
    return mk(v3(Math.sin(az) * r, lerp(0.6, h + 3.4, smooth(h / 9)), Math.cos(az) * r), lerp(0.55, 0.5, u), lerp(56, 62, u));
  }
  if (w === 'deimos') {
    // ground: low, opposite Mars, looking up at the jumper with Mars behind; rising: ride below-beside him; high: above, looking down at Deimos
    const lg = Math.log10(1 + h), up = smooth(lg / 1.3), far = smooth((lg - 1.7) / 1.2);
    const d = (t - s0) * 0.04;
    const ground = mk(MH.clone().multiplyScalar(-3.5).add(MR.clone().multiplyScalar(0.68 + d)).add(v3(0, 0.3, 0)), 0.57, 58);
    const ride = mk(fig.clone().add(MH.clone().multiplyScalar(-3.0)).add(MR.clone().multiplyScalar(1.0)).add(v3(0, -0.6, 0)), 0.64, 58);
    const look = mk(fig.clone().add(MH.clone().multiplyScalar(-2.6)).add(MR.clone().multiplyScalar(1.6)).add(v3(0, 4.4, 0)), 0.46, 60);
    const pos = ground.pos.clone().lerp(ride.pos, up).lerp(look.pos, far);
    const fy = lerp(lerp(0.57, 0.58, up), 0.53, far);
    return mk(pos, fy, 58 + 2 * far);
  }
  // bennu: low among the boulders, then ride along, then high above him looking down past him at the shrinking asteroid
  const lg = Math.log10(1 + h), up = smooth(lg / 0.8), far = smooth((lg - 0.9) / 1.3);
  const orb = 0.06 * Math.max(0, t - EV.bennu_jump);
  const ground = v3(-2.0, 0.45, 2.7), ride = fig.clone().add(v3(-2.6, 0.4, 3.2));
  const back = 1 + 0.6 * smoother((t - EV.payoff - 0.8) / 5.2);          // the hold: a slow pull-back, the jumper alone
  const look = fig.clone().add(v3((-0.7 * Math.cos(orb) + 0.25 * Math.sin(orb)) * back, 6.8 * back, (0.7 * Math.sin(orb) + 0.35 * Math.cos(orb)) * back));
  const pos = ground.clone().lerp(ride, up).lerp(look, far);
  return mk(pos, lerp(0.55, 0.54, far), 60);
};

const makeCamera = (c: Cam, W: number, H: number) => {
  const cam = new THREE.PerspectiveCamera(c.fov, W / H, 0.03, 4e6);
  const d = c.shift * H;
  cam.setViewOffset(W, H + 2 * d, 0, 0, W, H);                 // the aim point sits `shift` below the frame centre
  cam.position.copy(c.pos); cam.lookAt(c.at); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
};
const Rig: React.FC<{c: THREE.PerspectiveCamera}> = ({c}) => {
  const {camera} = useThree();
  const k = camera as THREE.PerspectiveCamera;
  k.fov = c.fov; k.aspect = c.aspect; k.near = c.near; k.far = c.far; k.position.copy(c.position); k.quaternion.copy(c.quaternion);
  k.updateProjectionMatrix(); k.projectionMatrix.copy(c.projectionMatrix); k.projectionMatrixInverse.copy(c.projectionMatrixInverse); k.updateMatrixWorld();
  return null;
};
{ // Earth sits upper-left of the crouched jumper on frame 0 (its true angular size; the direction is a choice of where we stand)
  const c0 = makeCamera(camAt('moon', 0, 0), DW, DH);
  EARTH_DIR = v3(-0.5, 0.2, 0.5).unproject(c0).sub(c0.position).normalize();
  // the sun from camera-right and a little behind it: a 3/4 key on the jumper, a gibbous Earth
  const fwd = new THREE.Vector3(); c0.getWorldDirection(fwd); fwd.y = 0; fwd.normalize();
  const right = fwd.clone().cross(v3(0, 1, 0));
  SUN.moon = right.clone().multiplyScalar(0.8).addScaledVector(fwd, -0.45).add(v3(0, 0.42, 0)).normalize();
}
const proj = (p: THREE.Vector3, c: THREE.PerspectiveCamera) => {
  const depth = -p.clone().applyMatrix4(c.matrixWorldInverse).z;
  const s = p.clone().project(c);
  return {x: (s.x + 1) / 2 * DW, y: (1 - s.y) / 2 * DH, front: depth > 0, depth};
};

/** the sky's reflection for the visor and a faint ground bounce: black above, grey regolith below, the sun */
const Env: React.FC<{sun: THREE.Vector3; ground: number}> = ({sun, ground}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const w = 256, h = 128, data = new Float32Array(w * h * 4);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const lon = (x / w) * 2 * Math.PI - Math.PI, lat = Math.PI / 2 - (y / h) * Math.PI;
      const d = v3(Math.cos(lat) * Math.sin(lon), Math.sin(lat), Math.cos(lat) * Math.cos(lon));
      let v = lat < 0 ? ground * (0.6 + 0.4 * Math.min(1, -lat * 3)) : 0.004;
      const s = Math.max(0, d.dot(sun));
      v += Math.pow(s, 3000) * 60 + Math.pow(s, 40) * 0.3;
      const i = (y * w + x) * 4; data[i] = v; data[i + 1] = v * 0.97; data[i + 2] = v * 0.93; data[i + 3] = 1;
    }
    const tex = new THREE.DataTexture(data, w, h, THREE.RGBAFormat, THREE.FloatType);
    tex.mapping = THREE.EquirectangularReflectionMapping; tex.needsUpdate = true;
    const pm = new THREE.PMREMGenerator(gl);
    const rt = pm.fromEquirectangular(tex); pm.dispose();
    return rt.texture;
  }, [gl, sun, ground]);
  scene.environment = env;
  scene.environmentIntensity = 1;
  return null;
};

const SunLight: React.FC<{sun: THREE.Vector3; focus: THREE.Vector3; span: number}> = ({sun, focus, span}) => {
  const l = React.useMemo(() => {
    const d = new THREE.DirectionalLight('#FFF4E6', 3.6);
    d.castShadow = true;
    d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.00025; d.shadow.normalBias = 0.02;
    return d;
  }, []);
  const c = l.shadow.camera as THREE.OrthographicCamera;
  c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.near = 1; c.far = 400; c.updateProjectionMatrix();
  l.position.copy(focus).addScaledVector(sun, 150); l.target.position.copy(focus); l.target.updateMatrixWorld();
  return <><primitive object={l} /><primitive object={l.target} /></>;
};

// ---------- the hero ----------
export const JumpSpaceReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const detail = useTex('js_detail_n.png', false, true);
  const earthTex = useTex('gtr_earth.jpg');
  const marsTex = useTex('sf_mars.jpg');
  const bins = {
    moon: [useBin('js_moon_pos.bin'), useBin('js_moon_alb.bin')], ceres: [useBin('js_ceres_pos.bin'), useBin('js_ceres_alb.bin')],
    deimos: [useBin('js_deimos_pos.bin'), useBin('js_deimos_alb.bin')], bennu: [useBin('js_bennu_pos.bin'), useBin('js_bennu_alb.bin')],
  };
  const w = worldAt(t);
  // every world's terrain is built before the canvas mounts: a mesh that arrives after the canvas has painted would
  // miss the still (the frame is captured before WebGL draws it)
  const ready = Object.values(bins).every(([a, b]) => a && b) && detail && earthTex && marsTex;
  const geos = React.useMemo(() => (ready ? Object.fromEntries((Object.keys(bins) as WName[]).map((n) => [n, terrainGeo(bins[n][0]!, bins[n][1]!, n)])) as Record<WName, THREE.BufferGeometry> : null),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [ready]);
  const geo = geos ? geos[w] : null;
  const groundMat = React.useMemo(() => new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.98, metalness: 0, envMapIntensity: 0.15,
    normalMap: detail ?? undefined, normalScale: new THREE.Vector2(1.1, 1.1)}), [detail]);
  const rockMat = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.92, metalness: 0, envMapIntensity: 0.2,
    normalMap: detail ?? undefined, normalScale: new THREE.Vector2(0.8, 0.8)}), [detail]);
  const rocks = React.useMemo(() => rocksFor(w, rockMat), [w, rockMat]);
  const suit = React.useMemo(makeSuit, []);
  const stars = React.useMemo(() => {
    const R = rng(5), n = 5000, pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const z = R() * 2 - 1, a = R() * 6.283, s = Math.sqrt(1 - z * z);
      pos.set([s * Math.cos(a) * 1e6, z * 1e6, s * Math.sin(a) * 1e6], i * 3);
      const b = Math.pow(R(), 6) * 0.9 + 0.05, warm = R();
      col.set([b * (0.85 + 0.15 * warm), b * 0.92, b * (1.05 - 0.15 * warm)], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  const starMat = React.useMemo(() => new THREE.PointsMaterial({size: 2.2, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false}), []);
  const dustGeo = React.useMemo(() => new THREE.BufferGeometry(), []);
  const dustMat = React.useMemo(() => new THREE.PointsMaterial({size: 0.018, color: '#b9b4ab', transparent: true, opacity: 0.9, depthWrite: false}), []);

  const {h, real} = jumpAt(w, t);
  const pose = poseAt(w, t);
  suit.pose(pose);
  const cs = camAt(w, t, h);
  // landing jolt (Deimos lands hardest in the reel's eye: an hour of build-up)
  const Wd = TL.worlds[w];
  let jolt = 0;
  if (Wd.land !== null) { const q = t - Wd.land; if (q > 0 && q < 0.5) jolt = (w === 'deimos' ? 0.09 : 0.03) * Math.exp(-q * 10) * Math.sin(q * 60); }
  if (Math.abs(t - Wd.take) < 0.4 && t > Wd.take) jolt += 0.015 * Math.exp(-(t - Wd.take) * 12) * Math.sin((t - Wd.take) * 55);
  cs.pos.y += jolt;
  const cam = makeCamera(cs, W, H);
  const yaw = Math.atan2(cs.pos.x, cs.pos.z) - (w === 'bennu' ? -0.55 : 0.5) + (w === 'bennu' && t > Wd.take ? 0.05 * (t - Wd.take) : 0);
  suit.root.position.set(0, h, 0);
  suit.root.rotation.set(0, yaw, 0);
  if (w === 'bennu' && t > Wd.take) { suit.root.rotation.order = 'YXZ'; suit.root.rotation.x = -1.05 * smooth((t - Wd.take - 0.4) / 2.6); }

  // vacuum dust: take-off and landing puffs on clean ballistic arcs under this world's gravity (real time)
  React.useMemo(() => {
    const R = rng(w.length * 31), n = 700, pos = new Float32Array(n * 3);
    let m = 0;
    const g = G[w];
    const puff = (tr: number, seed0: number, power: number) => {
      if (tr <= 0) return;
      for (let i = 0; i < n / 2 && m < n; i++) {
        const a = R() * 6.283, el = 0.25 + R() * 0.9, sp = (0.25 + R() * 1.4) * power, r0 = 0.08 + R() * 0.12;
        const vx = Math.cos(a) * Math.cos(el) * sp, vy = Math.sin(el) * sp, vz = Math.sin(a) * Math.cos(el) * sp;
        let y = vy * tr - 0.5 * g * tr * tr;
        const tl = vy > 0 ? (2 * vy) / g : 0;
        const te = Math.min(tr, tl > 0 ? tl : tr);
        if (y < 0) y = 0;
        pos.set([Math.cos(a) * r0 + vx * te, y, Math.sin(a) * r0 + vz * te], m * 3); m++;
        void seed0;
      }
    };
    puff(real, 1, 1);
    if (Wd.land !== null && t > Wd.land) puff(t - Wd.land, 2, 1.3);
    dustGeo.setAttribute('position', new THREE.BufferAttribute(pos.slice(0, m * 3), 3));
    dustGeo.computeBoundingSphere();
  }, [w, real, t, Wd.land, dustGeo]);
  const dustO = w === 'bennu' ? 1 - smooth((h - 30) / 200) : 1;

  // sky bodies follow the camera (no parallax at their true angular size)
  const sun = SUN[w];
  const skyR = 3e5;
  const earthPos = cs.pos.clone().addScaledVector(EARTH_DIR, skyR), marsPos = cs.pos.clone().addScaledVector(MARS_DIR, skyR);
  const earthRad = skyR * Math.tan(0.00953), marsRad = skyR * Math.tan(0.1449);
  const focus = h < 25 ? v3(0, h * 0.5, 0) : v3(0, h, 0);
  const span = h < 25 ? 9 + h * 0.9 : 4;

  // ---- overlays: sun glare, height bar, labels, notes ----
  const ov: React.ReactNode[] = [];
  const sp = proj(cs.pos.clone().addScaledVector(sun, 1e5), cam);
  const g0 = proj(v3(0, 0, 0), cam), g1 = proj(v3(0, h, 0), cam), gc = proj(v3(0, h + 0.85, 0), cam);
  const barX = g1.x + 150;
  const bodyCentre = v3(WD[w].centre[0], WD[w].centre[1], WD[w].centre[2]);
  const occl = (() => { // is the ground point hidden behind the body? (small bodies seen from high up)
    const ro = cs.pos, rd = v3(0, 0, 0).sub(ro).normalize(), oc = ro.clone().sub(bodyCentre), b = oc.dot(rd), c2 = oc.lengthSq() - (WD[w].R * 0.98) ** 2, D = b * b - c2;
    return D > 0 && -b - Math.sqrt(D) < ro.length() * 0.98;
  })();
  const barO = (t > Wd.take - 0.2 ? 1 : 0.55) * (w === 'bennu' ? 1 - smooth((t - EV.payoff - 1.5) / 0.8) : 1) * (1 - smooth((t - (Wd.show[1] - 0.12)) / 0.1));
  if (barO > 0.01 && g1.front) {
    const y0 = g0.front && !occl ? Math.min(g0.y, 1470) : 1470, y1 = g1.y + 4;
    const ticks: [number, string][] = w === 'moon' ? [[0.46, 'EARTH']] : w === 'ceres' ? [[2.77, 'MOON']] : [];
    ov.push(<svg key="bar" width={W} height={H} style={{position: 'absolute', inset: 0, opacity: barO}}>
      <defs><filter id="jsglow"><feGaussianBlur stdDeviation={6 * k} /></filter></defs>
      <g filter="url(#jsglow)" opacity={0.7}><line x1={barX * k} y1={y0 * k} x2={barX * k} y2={y1 * k} stroke={ICE} strokeWidth={8 * k} /></g>
      <line x1={barX * k} y1={y0 * k} x2={barX * k} y2={y1 * k} stroke={ICE} strokeWidth={4.5 * k} />
      <line x1={(barX - 24) * k} y1={y1 * k} x2={(barX + 24) * k} y2={y1 * k} stroke={ICE} strokeWidth={5 * k} strokeLinecap="round" />
      {g0.front && !occl && g0.y < 1470 && <line x1={(barX - 24) * k} y1={y0 * k} x2={(barX + 24) * k} y2={y0 * k} stroke={ICE} strokeWidth={5 * k} strokeLinecap="round" />}
      {ticks.map(([th, lab]) => { const q = proj(v3(0, th, 0), cam); return q.front && q.y < y0 - 4 ? <g key={lab} opacity={0.9}>
        <line x1={(barX - 16) * k} y1={q.y * k} x2={(barX + 16) * k} y2={q.y * k} stroke="#ffffff" strokeWidth={3 * k} strokeDasharray={`${5 * k} ${4 * k}`} />
      </g> : null; })}
    </svg>);
    ticks.forEach(([th, lab]) => { const q = proj(v3(0, th, 0), cam); if (q.front && q.y < y0 - 30 && q.y > 680 && q.y < 1400) ov.push(<div key={`tk${lab}`} style={{position: 'absolute', left: (barX + 28) * k, top: (q.y - 32) * k,
      fontFamily: FONT, fontWeight: 700, fontSize: 52 * k, color: '#ffffff', opacity: 0.85 * barO, letterSpacing: 2 * k, whiteSpace: 'nowrap',
      textShadow: `0 ${2 * k}px ${10 * k}px rgba(0,0,0,0.95)`}}>{lab}</div>); });
  }
  const label = (key: string, txt: React.ReactNode, top: number, o: number, size = 62, left = 50, width = 870) => o > 0.01 && ov.push(
    <div key={key} style={{position: 'absolute', left: left * k, top: top * k, width: width * k, textAlign: 'center', opacity: o, transform: `translateY(${(1 - o) * 14 * k}px)`,
      fontFamily: FONT, fontWeight: 700, fontSize: size * k, lineHeight: 1.12, color: INK, letterSpacing: 2 * k,
      textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.95), 0 0 ${30 * k}px rgba(0,0,0,0.7)`}}>{txt}</div>);
  // Bennu, once it is a ball below: a thin ring and its name (true size, so it needs pointing out)
  if (w === 'bennu') {
    const bc = proj(bodyCentre, cam), edge = proj(bodyCentre.clone().add(new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1).multiplyScalar(WD.bennu.R * 1.05)), cam);
    const rr = Math.max(26, Math.hypot(edge.x - bc.x, edge.y - bc.y));
    const bo = smooth((t - 12.6) / 0.5) * (rr < 260 ? 1 : 0);
    const lo = bo * (1 - smooth((t - EV.why + 0.3) / 0.3));
    if (bo > 0.01 && bc.front) {
      ov.push(<svg key="bring" width={W} height={H} style={{position: 'absolute', inset: 0, opacity: bo * 0.9}}>
        <circle cx={bc.x * k} cy={bc.y * k} r={(rr + 14) * k} fill="none" stroke={ICE} strokeWidth={3 * k} strokeDasharray={`${10 * k} ${7 * k}`} />
      </svg>);
      if (lo > 0.01) ov.push(<div key="blab" style={{position: 'absolute', left: (bc.x + rr + 30) * k, top: (bc.y - 36) * k, opacity: lo, fontFamily: FONT, fontWeight: 700,
        fontSize: 62 * k, color: INK, letterSpacing: 2 * k, whiteSpace: 'nowrap', textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.95)`}}>BENNU</div>);
    }
  }
  label('same', <>SAME JUMP,<br />EVERY WORLD</>, 1300, win(t, 0.6, EV.ceres - 0.25, 0.25));
  label('esc', <span style={{color: ICE}}>ESCAPED?</span>, 1300, win(t, EV.peak, EV.deimos_fall + 0.3, 0.2), 76);
  label('why', <>BENNU CAN'T HOLD<br />ANYTHING OVER <span style={{color: ICE}}>20 cm/s</span></>, 1240, win(t, EV.why, TL.dur - 0.35, 0.35), 60);
  // time-lapse note: honest speed per world; on Bennu a live clock since the jump
  const clock = (s: number) => { const hh = Math.floor(s / 3600), mm = Math.floor((s % 3600) / 60), ss = Math.floor(s % 60); return hh >= 24 ? `${Math.floor(hh / 24)} DAY` : `${hh}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`; };
  const note = w === 'bennu' ? (t > Wd.take ? `SIMULATION · TIME SINCE JUMP ${clock(real)}` : 'SIMULATION · REAL SPEED')
    : t > Wd.take && Wd.rate ? (w === 'deimos' ? `SIMULATION · TIME-LAPSE ×${Math.round(Wd.rate / 100) * 100}` : `SIMULATION · ×${Math.round(Wd.rate)} SPEED`) : 'SIMULATION · REAL SPEED';
  ov.push(<div key="note" style={{position: 'absolute', left: 52 * k, top: 1432 * k, fontFamily: FONT, fontWeight: 700, fontSize: 34 * k, color: '#D9E3EE', opacity: 0.85,
    letterSpacing: 2 * k, whiteSpace: 'nowrap', textShadow: '0 2px 8px rgba(0,0,0,0.95)', background: 'rgba(0,4,12,0.45)', padding: `${4 * k}px ${14 * k}px`, borderRadius: 10 * k}}>{note}</div>);

  // payoff: the sun bursts past the jumper's shoulder, a cold flash ring
  const pq = t - EV.payoff, pe = 1 - Math.pow(1 - clamp01(pq / 1.1), 3);
  const flareO = (sp.front ? 1 : 0);
  const cut = Math.min(...['ceres', 'deimos', 'bennu'].map((e) => Math.abs(t - EV[e])), Math.abs(t));
  const cutFlash = Math.exp(-Math.pow(cut / 0.05, 2)) * (t > 0.01 ? 0.5 : 0);

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {ready && <ThreeCanvas width={W} height={H} gl={{antialias: true, logarithmicDepthBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}
        shadows>
        <Rig c={cam} />
        <Env sun={sun} ground={w === 'bennu' ? 0.05 : w === 'ceres' ? 0.06 : 0.1} />
        <color attach="background" args={['#000000']} />
        <points geometry={stars} material={starMat} position={cs.pos} frustumCulled={false} renderOrder={-1} />
        <SunLight sun={sun} focus={focus} span={span} />
        <hemisphereLight args={['#000000', w === 'deimos' ? '#3a2a22' : '#2a2a2c', 0.25]} />
        {w === 'moon' && earthTex && <mesh position={earthPos} rotation={[0.35, 2.4, 0.1]} scale={earthRad}>
          <sphereGeometry args={[1, 96, 64]} /><meshStandardMaterial map={earthTex} roughness={0.85} metalness={0} envMapIntensity={0} />
        </mesh>}
        {w === 'deimos' && marsTex && <mesh position={marsPos} rotation={[0.42, 1.2, 0]} scale={marsRad}>
          <sphereGeometry args={[1, 128, 96]} /><meshStandardMaterial map={marsTex} roughness={0.9} metalness={0} envMapIntensity={0} />
        </mesh>}
        {geo && <mesh geometry={geo} material={groundMat} receiveShadow />}
        {rocks.map((r, i) => <primitive key={`${w}${i}`} object={r} />)}
        <primitive object={suit.root} />
        <points geometry={dustGeo} material={dustMat} visible={dustO > 0.01} />
      </ThreeCanvas>}
      {/* the sun's glare (true position; strongest when it sits near the frame) */}
      {flareO > 0 && <div style={{position: 'absolute', left: (sp.x - 420) * k, top: (sp.y - 420) * k, width: 840 * k, height: 840 * k, borderRadius: '50%',
        background: `radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(255,250,235,0.95) ${2.6 * SUN_ANG[w] / 0.0047}%, rgba(255,236,200,0.28) 9%, rgba(255,220,170,0.06) 30%, transparent 62%)`,
        mixBlendMode: 'screen', opacity: 0.95}} />}
      <div style={{position: 'absolute', inset: 0}}>{ov}</div>
      {pq > -0.05 && pq < 1.6 && <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <circle cx={gc.x * k} cy={gc.y * k} r={(40 + 520 * pe) * k} fill="none" stroke={ICE} strokeWidth={(14 * (1 - pe) + 2) * k} opacity={0.9 * (1 - pe)} />
      </svg>}
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${gc.x / DW * 100}% ${gc.y / DH * 100}%, rgba(190,240,255,0.55), transparent 45%)`,
        opacity: Math.exp(-Math.max(0, pq) * 2.2) * smooth((pq + 0.06) / 0.06) * 0.8, mixBlendMode: 'screen'}} />
      {cutFlash > 0.01 && <div style={{position: 'absolute', inset: 0, background: '#ffffff', opacity: cutFlash * 0.35}} />}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 52%, transparent 55%, rgba(0,0,0,0.45) 100%)'}} />
    </AbsoluteFill>
  );
};
