/** monty_hall reel v2 hero (vertical 1080x1920): "Would you switch?" with 100 doors (REELS_PLANS #34).
 * A bright TV studio: a 10 x 10 wall of indigo lacquer doors over a glossy floor that mirrors it. You hold #37 (white
 * ring). The host flings open 98 goat doors in a rising cascade (8ths, 16ths, pairs, groups) until only yours and #74
 * stay shut. Glow streams from every opened booth into #74 (yours keeps a thin 1%); #74 swings open on the gold car,
 * confetti, beams converge. Bridge: cut to the famous 3-door version, same move, the glow flows to door 2.
 * Times come from shots.json events (vars). Everything is a pure function of t (any frame renders alone). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Cam, rng} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {clamp01, lerp, mixCam, projectN, RigN, smooth, smoother} from './screen_yellow_common';

// ---- palette (showroom_gloss look; colour = meaning: gold = car, white ring = you, warm glow = chance) ----
const BG = '#E9ECF3', INK = '#22205E', GOLD = '#F2B21B';
const LBL = "'Franklin Gothic Medium', 'Franklin Gothic', 'Arial Narrow', sans-serif";
const NUMF = "'Bodoni MT', 'Bodoni 72', Didot, Georgia, serif";

// ---- world (metres, y up, the wall's face at z = 0 looking +z) ----
const DW = 2.2, DH = 2.8, CW = 2.65, CH = 3.55, Y0 = 1.2;     // door leaf, cell pitch, plinth
const OW = DW + 0.1, OH = DH + 0.1;                             // opening (a 5 cm light gap around the leaf)
const YOU = 37, CAR = 74;
const X3 = 70;                                                  // the 3-door set, off to the side of the studio
const A_OPEN = 1.85;                                            // a door swings out ~106 deg

type WallCfg = {cols: number; rows: number; X: number; nums: number[]; hires: number[]; deep: number[]};
const MAIN: WallCfg = {cols: 10, rows: 10, X: 0, nums: [...Array(100).keys()].map((i) => i + 1), hires: [YOU, CAR], deep: [CAR]};
const TRIO: WallCfg = {cols: 3, rows: 1, X: X3, nums: [1, 2, 3], hires: [1, 2, 3], deep: []};
const cellOf = (cfg: WallCfg, i: number) => {
  const r = Math.floor(i / cfg.cols), c = i % cfg.cols;
  return {r, c, x: cfg.X + (c - (cfg.cols - 1) / 2) * CW, y: Y0 + (cfg.rows - 1 - r) * CH + DH / 2};
};
const doorCentre = (cfg: WallCfg, n: number, dz = 0) => { const k = cellOf(cfg, cfg.nums.indexOf(n)); return new THREE.Vector3(k.x, k.y, dz); };
const WALL_W = 10 * CW + 1.2, WALL_H = Y0 + 9 * CH + DH + 1.4;

// ---------------------------------------------------------------------------------------------------------------
// the cascade: 8 singles on 8ths, 16 singles on 16ths, 12 pairs on 16ths, then 12 groups on 16ths (50 doors);
// the neighbours of #37 and #74 go last, so the eye ends on the two shut doors
type Plan = {openAt: number[]; steps: number[]};
const buildPlan = (cascade: number): Plan => {
  const r = rng(3708);
  const near = (n: number) => [YOU, CAR].some((s) => {
    const a = cellOf(MAIN, n - 1), b = cellOf(MAIN, s - 1);
    return Math.abs(a.r - b.r) <= 1 && Math.abs(a.c - b.c) <= 1;
  });
  const pool = MAIN.nums.filter((n) => n !== YOU && n !== CAR);
  const shuffle = (a: number[]) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  // early singles spread out: no two consecutive picks in the same row
  const far = shuffle(pool.filter((n) => !near(n))), last = shuffle(pool.filter(near));
  const order = [...far, ...last];
  const sizes: number[] = [], steps: number[] = [];
  for (let i = 0; i < 8; i++) { sizes.push(1); steps.push(cascade + 0.25 * i); }
  for (let i = 0; i < 16; i++) { sizes.push(1); steps.push(cascade + 2.0 + 0.125 * i); }
  for (let i = 0; i < 12; i++) { sizes.push(2); steps.push(cascade + 4.0 + 0.125 * i); }
  const G = [4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5];
  G.forEach((g, i) => { sizes.push(g); steps.push(cascade + 5.5 + 0.125 * i); });
  const openAt = Array(101).fill(Infinity);
  let p = 0;
  sizes.forEach((s, i) => { for (let j = 0; j < s; j++) openAt[order[p++]] = steps[i] + 0.012 * j; });
  if (p !== 98) throw new Error(`cascade opens ${p} doors, not 98`);
  return {openAt, steps};
};
export const MONTY_STEPS = (cascade: number) => buildPlan(cascade).steps;

/** door angle after it starts opening at t0: a fast fling that overshoots and settles */
const swing = (t: number, t0: number, speed = 1) => {
  if (t <= t0) return 0;
  const u = (t - t0) * speed;
  return A_OPEN * (1 - Math.exp(-7.5 * u) * Math.cos(9.5 * u));
};
const bumpAt = (t: number, t0: number, life = 0.3) => (t < t0 ? 0 : Math.exp(-(t - t0) / life));

// ---------------------------------------------------------------------------------------------------------------
// textures (canvas, cached per page)
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const tx = new THREE.CanvasTexture(c);
  if (srgb) tx.colorSpace = THREE.SRGBColorSpace;
  tx.anisotropy = 16; tx.needsUpdate = true;
  return tx;
};
/** one door face: indigo lacquer, two raised panels, the number in cream Bodoni (w x h px at x0, y0) */
const drawDoor = (g: CanvasRenderingContext2D, x0: number, y0: number, w: number, h: number, n: number) => {
  const s = w / 256;
  const base = g.createLinearGradient(x0, y0, x0 + w * 0.3, y0 + h);
  base.addColorStop(0, '#34318a'); base.addColorStop(0.55, '#26236c'); base.addColorStop(1, '#1b1953');
  g.fillStyle = base; g.fillRect(x0, y0, w, h);
  const panel = (px: number, py: number, pw: number, ph: number) => {
    const b = 7 * s;
    g.fillStyle = 'rgba(255,255,255,0.10)'; g.fillRect(x0 + px, y0 + py, pw, b); g.fillRect(x0 + px, y0 + py, b, ph);   // lit bevel
    g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(x0 + px, y0 + py + ph - b, pw, b); g.fillRect(x0 + px + pw - b, y0 + py, b, ph);
    const f = g.createLinearGradient(x0 + px, y0 + py, x0 + px, y0 + py + ph);
    f.addColorStop(0, '#2d2a7c'); f.addColorStop(1, '#221f63');
    g.fillStyle = f; g.fillRect(x0 + px + b, y0 + py + b, pw - 2 * b, ph - 2 * b);
  };
  panel(26 * s, 24 * s, w - 52 * s, h * 0.5);
  panel(26 * s, 24 * s + h * 0.5 + 18 * s, w - 52 * s, h - h * 0.5 - 66 * s);
  g.fillStyle = '#F5EEDC'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `700 ${(n >= 100 ? 92 : 118) * s}px ${NUMF}`;
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 6 * s; g.shadowOffsetY = 3 * s;
  g.fillText(String(n), x0 + w / 2, y0 + 24 * s + h * 0.25);
  g.shadowColor = 'transparent';
};
let TX: Record<string, THREE.Texture> | null = null;
const HI: Record<number, THREE.Texture> = {};
const textures = () => {
  if (TX) return TX;
  const CWp = 256, CHp = 326;
  const atlas = canvasTex(CWp * 10, CHp * 10, (g) => {
    for (let i = 0; i < 100; i++) drawDoor(g, (i % 10) * CWp, Math.floor(i / 10) * CHp, CWp, CHp, i + 1);
  });
  // booth back wall: warm light box, hotter at the top (an LED cove), soft vignette
  const booth = canvasTex(256, 320, (g) => {
    const v = g.createLinearGradient(0, 0, 0, 320);
    v.addColorStop(0, '#ffffff'); v.addColorStop(0.35, '#f4efe6'); v.addColorStop(1, '#d9d2c6');
    g.fillStyle = v; g.fillRect(0, 0, 256, 320);
    const rr = g.createRadialGradient(128, 150, 40, 128, 150, 210);
    rr.addColorStop(0, 'rgba(0,0,0,0)'); rr.addColorStop(1, 'rgba(60,40,20,0.22)');
    g.fillStyle = rr; g.fillRect(0, 0, 256, 320);
  });
  const soft = canvasTex(128, 128, (g) => {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }, false);
  // a soft rectangular halo (white on black: used as alpha)
  const halo = canvasTex(256, 320, (g) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, 256, 320);
    g.filter = 'blur(9px)'; g.strokeStyle = '#fff'; g.lineWidth = 12; g.strokeRect(48, 50, 160, 220);
  }, false);
  // a wide soft aura (the shimmer): same rectangle, fat blurred stroke
  const aura = canvasTex(256, 320, (g) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, 256, 320);
    g.filter = 'blur(16px)'; g.strokeStyle = '#fff'; g.lineWidth = 34; g.strokeRect(48, 50, 160, 220);
  }, false);
  TX = {atlas, booth, soft, halo, aura};
  return TX;
};
const hiTex = (n: number) => {
  if (!HI[n]) HI[n] = canvasTex(1024, 1304, (g) => drawDoor(g, 0, 0, 1024, 1304, n));
  return HI[n];
};

// ---------------------------------------------------------------------------------------------------------------
// goats: low-poly, cute (big head, stubby horns, beard), merged by material and instanced
const goatGeos = () => {
  const fur: THREE.BufferGeometry[] = [], dark: THREE.BufferGeometry[] = [];
  const add = (arr: THREE.BufferGeometry[], g: THREE.BufferGeometry, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => {
    g.scale(sx, sy, sz); g.rotateX(rx); g.rotateY(ry); g.rotateZ(rz); g.translate(x, y, z);
    arr.push(g.index ? g.toNonIndexed() : g);
  };
  add(fur, new THREE.IcosahedronGeometry(0.3, 1), 0, 0.62, -0.08, 0, 0, 0, 0.82, 0.78, 1.25);            // body
  add(fur, new THREE.IcosahedronGeometry(0.19, 1), 0, 0.98, 0.3, 0, 0, 0, 0.92, 1.0, 1.05);              // head
  add(fur, new THREE.IcosahedronGeometry(0.11, 0), 0, 0.9, 0.46, 0, 0, 0, 0.95, 0.8, 1.0);               // snout
  for (const sx of [-1, 1]) {
    add(fur, new THREE.ConeGeometry(0.06, 0.2, 5), sx * 0.2, 1.0, 0.28, 0, 0, sx * 1.9, 1, 1, 0.55);     // ears, sideways
    for (const sz of [-1, 1]) add(fur, new THREE.CylinderGeometry(0.05, 0.04, 0.42, 6), sx * 0.13, 0.21, -0.08 + sz * 0.2);  // legs
    add(dark, new THREE.ConeGeometry(0.04, 0.2, 6), sx * 0.07, 1.16, 0.25, -0.55, 0, sx * -0.18);        // horns, swept back
    add(dark, new THREE.SphereGeometry(0.028, 8, 6), sx * 0.085, 1.02, 0.45);                            // eyes
    for (const sz of [-1, 1]) add(dark, new THREE.CylinderGeometry(0.045, 0.05, 0.05, 6), sx * 0.13, 0.025, -0.08 + sz * 0.2);  // hooves
  }
  add(fur, new THREE.ConeGeometry(0.05, 0.16, 5), 0, 0.77, 0.47, Math.PI, 0, 0);                         // beard
  add(fur, new THREE.ConeGeometry(0.05, 0.16, 5), 0, 0.82, -0.47, -2.2, 0, 0);                            // tail
  add(dark, new THREE.SphereGeometry(0.03, 8, 6), 0, 0.92, 0.565);                                         // nose
  const strip = (a: THREE.BufferGeometry[]) => a.map((g) => { const h = g.clone(); h.deleteAttribute('uv'); return h; });
  const F = mergeGeometries(strip(fur))!, D = mergeGeometries(strip(dark))!;
  F.computeVertexNormals(); D.computeVertexNormals();
  return {F, D};
};
const FUR = ['#F6F3EC', '#F2EEE6', '#EDE5D7', '#F6F3EC', '#E3D5BF', '#F4F0E8', '#C9AE8C', '#F6F3EC', '#8B6B52', '#EFE9DE'];

// ---------------------------------------------------------------------------------------------------------------
// the gold car: extruded side profiles (lower body + glass house), rounded with big bevels; faces +x (turned later)
const carGroup = () => {
  // a rounded "designer toy" coupe (matches the low-poly goats): smooth rounded boxes so the gold reads in reflections
  const g = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({color: new THREE.Color(1.0, 0.68, 0.18), metalness: 1.0, roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.04,
    envMapIntensity: 1.7});
  const glass = new THREE.MeshPhysicalMaterial({color: '#141329', metalness: 0.3, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 1.4});
  const chromeM = new THREE.MeshPhysicalMaterial({color: '#f4f4f8', metalness: 1, roughness: 0.1, envMapIntensity: 1.5});
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; g.add(me); return me; };
  add(new RoundedBoxGeometry(4.1, 0.72, 1.86, 8, 0.33), paint, 0, 0.66, 0);                 // body
  add(new RoundedBoxGeometry(3.3, 0.3, 1.8, 6, 0.14), paint, -0.05, 0.98, 0);               // shoulder line
  const cab = add(new RoundedBoxGeometry(2.05, 0.74, 1.5, 8, 0.32), glass, -0.35, 1.32, 0);  // glass house
  cab.scale.set(1, 1, 1);
  add(new RoundedBoxGeometry(1.55, 0.14, 1.42, 6, 0.07), paint, -0.42, 1.66, 0);            // roof
  for (const z of [-0.7, 0.7]) for (const x of [0.6, -1.3]) add(new RoundedBoxGeometry(0.16, 0.62, 0.12, 4, 0.05), paint, x, 1.33, z);   // corner pillars
  const lamp = new THREE.MeshStandardMaterial({color: '#ffffff', emissive: '#fff6e0', emissiveIntensity: 5});
  for (const z of [-0.6, 0.6]) {
    const l = add(new THREE.CylinderGeometry(0.17, 0.17, 0.08, 32), lamp, 2.05, 0.74, z); l.rotation.z = Math.PI / 2;
    const r = add(new THREE.TorusGeometry(0.18, 0.035, 10, 32), chromeM, 2.07, 0.74, z); r.rotation.y = Math.PI / 2;
  }
  add(new RoundedBoxGeometry(0.1, 0.12, 1.84, 3, 0.05), chromeM, 2.08, 0.38, 0);            // front bumper
  add(new RoundedBoxGeometry(0.06, 0.18, 0.62, 3, 0.03), new THREE.MeshStandardMaterial({color: '#1a1830', roughness: 0.4, metalness: 0.6}), 2.07, 0.56, 0);   // grille
  const tire = new THREE.MeshStandardMaterial({color: '#151515', roughness: 0.8});
  for (const x of [-1.3, 1.3]) for (const z of [-0.86, 0.86]) {
    const t = add(new THREE.TorusGeometry(0.27, 0.11, 14, 32), tire, x, 0.36, z);
    const rr = add(new THREE.CylinderGeometry(0.24, 0.24, 0.16, 28), chromeM, x, 0.36, z + Math.sign(z) * 0.02); rr.rotation.x = Math.PI / 2;
    t.rotation.y = 0;
  }
  return g;
};

// ---------------------------------------------------------------------------------------------------------------
// a wall of doors (built twice: once real, once mirrored under the glossy floor)
type DoorState = {ang: number; back: THREE.Color; pop: number; swell: number; rim?: number};
type Wall = {group: THREE.Group; update: (f: (n: number) => DoorState, goatT: number) => void; car?: THREE.Group};
const makeWall = (cfg: WallCfg, withCar: boolean): Wall => {
  const tx = textures();
  const n = cfg.nums.length;
  const group = new THREE.Group();
  const W = cfg.cols * CW + 1.2, H = Y0 + (cfg.rows - 1) * CH + DH + 1.4;
  const x0 = cfg.X - W / 2;
  // the wall slab: one shape with an opening per door
  const sh = new THREE.Shape();
  sh.moveTo(x0, 0); sh.lineTo(x0 + W, 0); sh.lineTo(x0 + W, H); sh.lineTo(x0, H); sh.closePath();
  const cells = cfg.nums.map((_, i) => cellOf(cfg, i));
  cells.forEach((k) => {
    const h = new THREE.Path();
    h.moveTo(k.x - OW / 2, k.y - OH / 2); h.lineTo(k.x - OW / 2, k.y + OH / 2); h.lineTo(k.x + OW / 2, k.y + OH / 2); h.lineTo(k.x + OW / 2, k.y - OH / 2); h.closePath();
    sh.holes.push(h);
  });
  const slab = new THREE.ExtrudeGeometry(sh, {depth: 0.35, bevelEnabled: false});
  slab.translate(0, 0, -0.35);
  const wallMat = new THREE.MeshStandardMaterial({color: '#f3f4f8', roughness: 0.5});
  const slabM = new THREE.Mesh(slab, wallMat); slabM.castShadow = true; slabM.receiveShadow = true; group.add(slabM);
  // casings around each opening + a ledge under each row
  const cas: THREE.BufferGeometry[] = [];
  const box = (w: number, h: number, d: number, x: number, y: number, z: number) => { const b = new THREE.BoxGeometry(w, h, d); b.translate(x, y, z); cas.push(b); };
  cells.forEach((k) => {
    const cw = 0.13, d = 0.07;
    box(OW + 2 * cw, cw, d, k.x, k.y + OH / 2 + cw / 2, d / 2);
    box(cw, OH, d, k.x - OW / 2 - cw / 2, k.y, d / 2); box(cw, OH, d, k.x + OW / 2 + cw / 2, k.y, d / 2);
  });
  for (let r = 0; r < cfg.rows; r++) box(W - 0.2, 0.1, 0.34, cfg.X, Y0 + (cfg.rows - 1 - r) * CH - 0.05, 0.17);
  const casM = new THREE.Mesh(mergeGeometries(cas)!, new THREE.MeshStandardMaterial({color: '#e6e8f0', roughness: 0.35}));
  casM.castShadow = true; casM.receiveShadow = true; group.add(casM);
  // LED coves: one along the top, one along the plinth
  const led = new THREE.MeshBasicMaterial({color: '#ffffff', toneMapped: false});
  for (const y of [H - 0.35, 0.55]) { const m = new THREE.Mesh(new THREE.BoxGeometry(W - 0.4, 0.08, 0.05), led); m.position.set(cfg.X, y, 0.03); group.add(m); }
  // booths: interiors (merged) + an instanced light-box back wall per booth
  const inner: THREE.BufferGeometry[] = [];
  const depthOf = (num: number) => (cfg.deep.includes(num) ? 6.0 : 2.6);
  cells.forEach((k, i) => {
    const D = depthOf(cfg.nums[i]);
    const pl = (w: number, h: number, x: number, y: number, z: number, rx: number, ry: number) => { const p = new THREE.PlaneGeometry(w, h); p.rotateX(rx); p.rotateY(ry); p.translate(x, y, z); inner.push(p); };
    pl(OW, D, k.x, k.y - OH / 2, -0.35 - D / 2, -Math.PI / 2, 0);
    pl(OW, D, k.x, k.y + OH / 2, -0.35 - D / 2, Math.PI / 2, 0);
    pl(D, OH, k.x - OW / 2, k.y, -0.35 - D / 2, 0, Math.PI / 2);
    pl(D, OH, k.x + OW / 2, k.y, -0.35 - D / 2, 0, -Math.PI / 2);
  });
  const innerM = new THREE.Mesh(mergeGeometries(inner)!, new THREE.MeshStandardMaterial({color: '#f3e3c8', roughness: 0.8, side: THREE.DoubleSide}));
  innerM.receiveShadow = true; group.add(innerM);
  const back = new THREE.InstancedMesh(new THREE.PlaneGeometry(OW, OH), new THREE.MeshBasicMaterial({map: tx.booth, color: '#ffffff'}), n);
  const m4 = new THREE.Matrix4();
  cells.forEach((k, i) => { m4.makeTranslation(k.x, k.y, -0.35 - depthOf(cfg.nums[i])); back.setMatrixAt(i, m4); back.setColorAt(i, new THREE.Color(1, 1, 1)); });
  back.frustumCulled = false; group.add(back);
  // a soft gold rim per door (the shimmer that runs behind the doors at 0.5 s)
  const rims = new THREE.InstancedMesh(new THREE.PlaneGeometry((OW + 0.5) / 0.625, (OH + 0.5) / 0.6875),
    new THREE.MeshBasicMaterial({color: '#ffffff', alphaMap: tx.aura, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending}), n);
  cells.forEach((k, i) => { m4.makeTranslation(k.x, k.y, 0.085); rims.setMatrixAt(i, m4); rims.setColorAt(i, new THREE.Color(0, 0, 0)); });
  rims.frustumCulled = false; rims.renderOrder = 3; group.add(rims);
  const cRim = new THREE.Color(GOLD);
  // doors: instanced lacquer leaves + a face plane each (atlas UVs, or a hi-res face) + a chrome knob
  const leafG = new RoundedBoxGeometry(DW, DH, 0.1, 2, 0.03); leafG.translate(DW / 2, 0, 0);
  const lacquer = new THREE.MeshPhysicalMaterial({color: '#2a2775', roughness: 0.5, clearcoat: 0.6, clearcoatRoughness: 0.25, envMapIntensity: 0.15});
  const leaves = new THREE.InstancedMesh(leafG, lacquer, n); leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false;
  group.add(leaves);
  const faceAtlas = new THREE.MeshPhysicalMaterial({map: tx.atlas, roughness: 0.38, clearcoat: 0.7, clearcoatRoughness: 0.2, envMapIntensity: 0.3});
  const knobG = new THREE.SphereGeometry(0.075, 20, 14);
  const chrome = new THREE.MeshPhysicalMaterial({color: '#f0f0f4', metalness: 1, roughness: 0.12});
  const pivots: THREE.Group[] = [];
  cells.forEach((k, i) => {
    const num = cfg.nums[i];
    const pv = new THREE.Group(); pv.position.set(k.x - DW / 2, k.y, -0.1);
    const fg = new THREE.PlaneGeometry(DW - 0.04, DH - 0.04); fg.translate(DW / 2, 0, 0.0515);
    let mat: THREE.Material = faceAtlas;
    if (cfg.hires.includes(num)) mat = new THREE.MeshPhysicalMaterial({map: hiTex(num), roughness: 0.38, clearcoat: 0.7, clearcoatRoughness: 0.2, envMapIntensity: 0.3});
    else {
      const uv = fg.attributes.uv, c = (num - 1) % 10, r = Math.floor((num - 1) / 10);
      for (let j = 0; j < uv.count; j++) uv.setXY(j, (c + uv.getX(j)) / 10, 1 - (r + 1 - uv.getY(j)) / 10);
    }
    const face = new THREE.Mesh(fg, mat); face.receiveShadow = true; pv.add(face);
    const kn = new THREE.Mesh(knobG, chrome); kn.position.set(DW - 0.24, -0.12, 0.11); kn.castShadow = true; pv.add(kn);
    group.add(pv); pivots.push(pv);
  });
  // goats (one per booth, except the car's)
  const {F, D} = goatGeos();
  const goatIdx = cfg.nums.map((num, i) => ({num, i})).filter((g) => !(withCar && g.num === CAR));
  const furM = new THREE.InstancedMesh(F, new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.85, flatShading: true}), goatIdx.length);
  const darkM = new THREE.InstancedMesh(D, new THREE.MeshStandardMaterial({color: '#3a3330', roughness: 0.6, flatShading: true}), goatIdx.length);
  for (const m of [furM, darkM]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; group.add(m); }
  const gr = rng(cfg.X + 77);
  const goatPh = goatIdx.map(() => ({yaw: (gr() - 0.5) * 1.3, ph: gr() * 6.28, col: FUR[Math.floor(gr() * FUR.length)], s: 0.92 + gr() * 0.14, dx: (gr() - 0.5) * 0.5}));
  goatIdx.forEach((g, j) => furM.setColorAt(j, new THREE.Color(goatPh[j].col)));
  let car: THREE.Group | undefined;
  if (withCar) {
    car = carGroup();
    const k = cellOf(cfg, cfg.nums.indexOf(CAR));
    car.position.set(k.x, k.y - OH / 2, -3.1); car.rotation.y = -Math.PI / 2 + 0.22;
    car.scale.setScalar(0.92);
    group.add(car);
  }
  const q = new THREE.Quaternion(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), pos = new THREE.Vector3();
  const update = (f: (num: number) => DoorState, goatT: number) => {
    cells.forEach((k, i) => {
      const s = f(cfg.nums[i]);
      pivots[i].rotation.y = -s.ang;
      const sw = 1 + 0.045 * s.swell;
      pivots[i].scale.set(sw, sw, 1);
      pivots[i].position.set(k.x - DW / 2 * sw, k.y, -0.1);
      pivots[i].updateMatrix();
      leaves.setMatrixAt(i, pivots[i].matrix);
      back.setColorAt(i, s.back);
      rims.setColorAt(i, cRim.clone().multiplyScalar(3.2 * (s.rim ?? 0)));
    });
    leaves.instanceMatrix.needsUpdate = true; back.instanceColor!.needsUpdate = true; rims.instanceColor!.needsUpdate = true;
    goatIdx.forEach((g, j) => {
      const k = cells[g.i], st = f(g.num), p = goatPh[j];
      const hop = Math.max(0, Math.sin(Math.min(1, st.pop) * Math.PI)) * 0.25;
      const look = st.pop > 0 ? lerp(p.yaw, p.yaw * 0.35, smooth(st.pop * 1.5)) : p.yaw;
      q.setFromAxisAngle(up, look + 0.06 * Math.sin(goatT * 1.7 + p.ph));
      const ss = 1.45 * p.s * (1 + 0.08 * Math.sin(Math.min(1, st.pop) * Math.PI));
      pos.set(k.x + p.dx * 0.6, k.y - OH / 2 + hop, -1.35);
      m4.compose(pos, q, sc.set(ss, ss, ss));
      furM.setMatrixAt(j, m4); darkM.setMatrixAt(j, m4);
    });
    furM.instanceMatrix.needsUpdate = true; darkM.instanceMatrix.needsUpdate = true;
  };
  return {group, update, car};
};

// ---------------------------------------------------------------------------------------------------------------
// studio pieces
const SceneSetup: React.FC = () => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const tx = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return tx;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = 0.4;
  scene.background = new THREE.Color(BG);
  if (!(scene.fog instanceof THREE.Fog)) scene.fog = new THREE.Fog('#e6e9f1', 140, 420);
  return null;
};
const backdropMat = () => new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `varying vec3 vD; void main(){ float h = clamp(vD.y * 2.2, 0.0, 1.0);
    vec3 low = vec3(0.925, 0.935, 0.962), high = vec3(0.50, 0.53, 0.74);
    gl_FragColor = vec4(mix(low, high, pow(h, 0.8)), 1.0); }`,
});
/** a visible spot beam: an open cone, bright at the fixture, fading along its length and at its edges */
const beamMat = () => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
  uniforms: {o: {value: 0.1}, col: {value: new THREE.Color('#fff7e6')}},
  vertexShader: `varying float vA; varying vec3 vN; varying vec3 vV; void main(){ vA = uv.y; vec4 mv = modelViewMatrix * vec4(position,1.0);
    vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform float o; uniform vec3 col; varying float vA; varying vec3 vN; varying vec3 vV; void main(){
    float edge = pow(abs(dot(vN, vV)), 1.6); float along = pow(vA, 1.4);
    gl_FragColor = vec4(col * o * edge * along, 1.0); }`,
});
const Beam: React.FC<{from: THREE.Vector3; to: THREE.Vector3; r: number; o: number; mat: THREE.ShaderMaterial}> = ({from, to, r, o, mat}) => {
  const L = from.distanceTo(to);
  const geo = React.useMemo(() => new THREE.ConeGeometry(1, 1, 40, 1, true), []);
  const mid = from.clone().add(to).multiplyScalar(0.5);
  const qq = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), to.clone().sub(from).normalize());
  mat.uniforms.o.value = o;
  return <mesh geometry={geo} material={mat} position={mid} quaternion={qq} scale={[r, L, r]} renderOrder={9} />;
};
const Spot: React.FC<{from: THREE.Vector3; to: THREE.Vector3; i: number}> = ({from, to, i}) => {
  const l = React.useMemo(() => { const s = new THREE.SpotLight('#fff3e0', i, 0, 0.075, 0.55, 0); return s; }, []);
  l.intensity = i; l.position.copy(from); l.target.position.copy(to); l.target.updateMatrixWorld();
  return <><primitive object={l} /><primitive object={l.target} /></>;
};

// ---------------------------------------------------------------------------------------------------------------
export const MontyDoorsReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const plan = React.useMemo(() => buildPlan(v.cascade), [v.cascade]);
  const main = React.useMemo(() => makeWall(MAIN, true), []);
  const mirror = React.useMemo(() => { const w = makeWall(MAIN, true); w.group.scale.y = -1; return w; }, []);
  const trio = React.useMemo(() => makeWall(TRIO, false), []);
  const trioM = React.useMemo(() => { const w = makeWall(TRIO, false); w.group.scale.y = -1; return w; }, []);
  const backdrop = React.useMemo(backdropMat, []);
  const beamMats = React.useMemo(() => [0, 1, 2, 3].map(beamMat), []);
  const tx = textures();
  const inBridge = t >= v.bridge;

  // ---- door states (main wall)
  const youC = doorCentre(MAIN, YOU), carC = doorCentre(MAIN, CAR);
  const shimmerAt = (num: number) => { const kk = cellOf(MAIN, num - 1); return v.shimmer + 0.06 * kk.c + 0.035 * kk.r; };
  const flowE = smooth((t - v.flow) / 1.6);
  const cBack = new THREE.Color(1.22, 1.1, 0.94), cGold = new THREE.Color(GOLD), cWarm = new THREE.Color('#fff1d6');
  const mainState = (num: number): DoorState => {
    const t0 = plan.openAt[num];
    let ang = swing(t, t0);
    const shim = Math.exp(-(((t - shimmerAt(num)) / 0.13) ** 2));
    const back = new THREE.Color(0.55, 0.52, 0.48).lerp(cBack, smooth((t - t0) / 0.2));
    back.lerp(cGold.clone().multiplyScalar(2.2), 0.85 * shim);
    let swell = 0;
    if (num === CAR) {
      swell = flowE * (1 + 0.15 * Math.sin((t - v.flow) * 9) * (1 - smooth((t - v.open + 0.4) / 0.4)));
      // the booth fills with light as the chance flows in; blazes gold when the door opens
      back.lerp(cWarm.clone().multiplyScalar(2.0), flowE * 0.8);
      back.lerp(cGold.clone().multiplyScalar(2.6), smooth((t - v.open) / 0.15));
      ang = swing(t, v.open, 0.8);
      if (t > v.roll && t < v.open) ang = 0.012 * Math.sin(t * 60) * smooth((t - v.roll) / 1.2);    // rattles under the drum roll
      swell *= 1 - smooth((t - v.open) / 0.3);
    }
    if (num === YOU) back.lerp(cWarm, 0.25 * flowE);
    const pop = t >= t0 ? clamp01((t - t0) / 0.5) : 0;
    return {ang, back, pop, swell, rim: shim * (1 - smooth((t - t0) / 0.15))};
  };
  main.update(mainState, t); mirror.update(mainState, t);

  // ---- door states (3-door set): door 3 shows a goat, the glow flows into door 2
  const flow3E = smooth((t - v.flow3) / 1.0);
  const trioState = (num: number): DoorState => {
    const t0 = num === 3 ? v.goat3 : Infinity;
    const back = new THREE.Color(0.55, 0.52, 0.48).lerp(cBack, smooth((t - t0) / 0.2));
    if (num === 2) back.lerp(cWarm.clone().multiplyScalar(2.0), 0.8 * flow3E);
    return {ang: swing(t, t0), back, pop: t >= t0 ? clamp01((t - t0) / 0.5) : 0, swell: num === 2 ? flow3E : 0};
  };
  trio.update(trioState, t); trioM.update(trioState, t);

  // ---- camera: one long push (wide wall -> the two shut doors -> into #74's booth), then the 3-door set
  const W0 = {pos: new THREE.Vector3(0.9, 8.6, 127), look: new THREE.Vector3(0.9, 19.4, 0), fov: 30};
  const W1 = {pos: new THREE.Vector3(0.9, 8.9, 121), look: new THREE.Vector3(0.9, 19.2, 0), fov: 30};
  const TW = {pos: new THREE.Vector3(0.6, 12.6, 74), look: new THREE.Vector3(0.6, 16.8, 0), fov: 30};
  const TW2 = {pos: new THREE.Vector3(0.6, 13.4, 66), look: new THREE.Vector3(0.5, 16.8, 0), fov: 30};
  const RL = {pos: new THREE.Vector3(carC.x + 0.2, 10.4, 26), look: new THREE.Vector3(carC.x, carC.y + 0.1, -1), fov: 30};
  const CC = {pos: new THREE.Vector3(carC.x + 0.3, 9.65, 6.3), look: new THREE.Vector3(carC.x, carC.y - 0.4, -2.9), fov: 30};
  const T0 = {pos: new THREE.Vector3(X3 + 0.35, 3.9, 32), look: new THREE.Vector3(X3 + 0.35, 2.4, 0), fov: 30};
  const T1 = {pos: new THREE.Vector3(X3 + 0.35, 3.7, 30), look: new THREE.Vector3(X3 + 0.35, 2.35, 0), fov: 30};
  let cam: Cam;
  if (t < v.cascade) cam = mixCam(W0, W1, smooth(t / v.cascade));
  else if (t < v.two) cam = mixCam(W1, TW, smoother((t - v.cascade) / (v.two - v.cascade)));
  else if (t < v.roll + 0.5) cam = mixCam(TW, TW2, smooth((t - v.two) / (v.roll + 0.5 - v.two)));
  else if (t < v.open) cam = mixCam(TW2, RL, smoother((t - v.roll - 0.5) / (v.open - v.roll - 0.5)));
  else if (!inBridge) { const e = 1 - Math.pow(1 - clamp01((t - v.open) / (v.bridge - v.open)), 2.2); cam = mixCam(RL, CC, e); }
  else cam = mixCam(T0, T1, smooth((t - v.bridge) / (v.dur - v.bridge)));
  const drift = new THREE.Vector3(Math.sin(t * 0.7) * 0.25, Math.sin(t * 0.5 + 1) * 0.12, 0);
  const shake = (t0: number, amp: number) => { const a = bumpAt(t, t0, 0.16) * amp; return new THREE.Vector3(Math.sin(t * 63) * a, Math.sin(t * 49 + 1) * a, 0); };
  const sh = shake(v.open, inBridge ? 0 : 0.09).add(shake(v.two, 0.12)).add(shake(v.goat3, 0.03));
  cam = {pos: cam.pos.clone().add(drift).add(sh), look: cam.look.clone().add(drift.clone().multiplyScalar(0.5)).add(sh), fov: cam.fov};
  const camD = cam.pos.distanceTo(cam.look);

  // ---- beams: 4 moving heads above the frame; sweep, then all converge on #74 when it opens (on #2 in the bridge)
  const conv = smooth((t - v.open + 0.35) / 0.45);
  const conv3 = smooth((t - v.flow3) / 0.6);
  const beams = [-1.5, -0.5, 0.5, 1.5].map((s, i) => {
    const from = inBridge ? new THREE.Vector3(X3 + s * 6, 26, 18) : new THREE.Vector3(s * 13, 58, 34);
    let to = inBridge ? new THREE.Vector3(X3 + s * 2.4 + Math.sin(t * 0.9 + i) * 1.2, 2.6, 0)
      : new THREE.Vector3(s * 7 + Math.sin(t * (0.55 + 0.12 * i) + i * 1.7) * 6, 18 + Math.cos(t * (0.45 + 0.1 * i) + i) * 11, 0);
    to = to.lerp(inBridge ? doorCentre(TRIO, 2) : carC.clone().add(new THREE.Vector3((i - 1.5) * 0.25, 0, 0)), inBridge ? conv3 : conv);
    return {from, to};
  });
  const beamO = (inBridge ? 0.07 : 0.06) * (1 + 0.8 * (inBridge ? conv3 : conv));

  // ---- glow streams (chance): from every opened booth into #74 (12 -> ~14 s); in the bridge from door 3 into door 2
  const streams = React.useMemo(() => {
    const src = MAIN.nums.filter((n) => n !== YOU && n !== CAR);
    const r = rng(511);
    return src.map((n) => ({n, a: doorCentre(MAIN, n, -0.6), lag: r() * 0.35, side: (r() - 0.5) * 6}));
  }, []);
  const PER = 9;
  const pts = React.useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((streams.length * PER + 3 * 40) * 3), 3));
    return new THREE.Points(g, new THREE.PointsMaterial({map: tx.soft, color: '#ffd98a', size: 0.8, sizeAttenuation: true, transparent: true,
      depthWrite: false, blending: THREE.AdditiveBlending, opacity: 1, toneMapped: false}));
  }, [streams]);
  {
    const arr = (pts.geometry.attributes.position as THREE.BufferAttribute).array as Float32Array;
    const bez = (a: THREE.Vector3, c: THREE.Vector3, b: THREE.Vector3, s: number, out: number) => {
      const u = 1 - s;
      arr[out] = u * u * a.x + 2 * u * s * c.x + s * s * b.x; arr[out + 1] = u * u * a.y + 2 * u * s * c.y + s * s * b.y; arr[out + 2] = u * u * a.z + 2 * u * s * c.z + s * s * b.z;
    };
    let o = 0;
    const B = carC.clone().setZ(0.6);
    streams.forEach((st) => {
      const C = st.a.clone().add(B).multiplyScalar(0.5).add(new THREE.Vector3(st.side * 0.5, 1.5, 3.5));
      for (let j = 0; j < PER; j++) {
        const s = clamp01((t - v.flow - st.lag * 2.2 - 0.022 * j) / 0.75);
        if (s <= 0 || s >= 1 || inBridge) { arr[o] = 0; arr[o + 1] = -500; arr[o + 2] = 0; } else bez(st.a, C, B, smoother(s), o);
        o += 3;
      }
    });
    const A3 = doorCentre(TRIO, 3, -0.6), B3 = doorCentre(TRIO, 2, 0.6);
    for (let j = 0; j < 120; j++) {
      const s = clamp01((t - v.flow3 - 0.012 * j) / 0.9);
      const C3 = A3.clone().add(B3).multiplyScalar(0.5).add(new THREE.Vector3(0, 1.4 + 0.6 * Math.sin(j * 1.7), 3.5 + Math.cos(j * 2.3)));
      if (s <= 0 || s >= 1 || !inBridge) { arr[o] = 0; arr[o + 1] = -500; arr[o + 2] = 0; } else bez(A3, C3, B3, smoother(s), o);
      o += 3;
    }
    pts.geometry.attributes.position.needsUpdate = true;
    (pts.material as THREE.PointsMaterial).size = inBridge ? 0.5 : 0.8;
  }

  // ---- confetti: 420 pieces from two cannons beside #74, drag-limited fall (terminal ~1.2 m/s) with flutter
  const confetti = React.useMemo(() => {
    const geo = new THREE.PlaneGeometry(0.05, 0.08);
    const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.35, metalness: 0.4, side: THREE.DoubleSide}), 260);
    const r = rng(902), cols = ['#F2B21B', '#FFD35C', '#FFFFFF', '#F2B21B', '#E8A10F', '#FFF4D6'];
    const P = [...Array(260).keys()].map((i) => {
      const side = i % 2 ? 1 : -1, th = (0.35 + r() * 0.75) * side, sp = 5 + r() * 5;
      return {side, v0: new THREE.Vector3(-Math.sin(th) * sp * 0.6, Math.cos(th) * sp * 0.7, r() * 0.7), ph: r() * 6.28, w: 4 + r() * 6, ax: new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(), dl: r() * 0.12};
    });
    P.forEach((_, i) => m.setColorAt(i, new THREE.Color(cols[i % cols.length])));
    m.frustumCulled = false;
    return {m, P};
  }, []);
  {
    const {m, P} = confetti, mm = new THREE.Matrix4(), qq = new THREE.Quaternion(), ps = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
    const tau = 0.28, vt = new THREE.Vector3(0, -1.2, 0);
    P.forEach((c, i) => {
      const dt = t - v.open - c.dl;
      if (dt <= 0 || inBridge) { mm.makeScale(0, 0, 0); m.setMatrixAt(i, mm); return; }
      // v(t) = vt + (v0 - vt) e^{-t/tau}  ->  x(t) = x0 + vt t + (v0 - vt) tau (1 - e^{-t/tau})
      const e = tau * (1 - Math.exp(-dt / tau));
      ps.set(carC.x + c.side * 1.3, carC.y + 1.1, 0.25).addScaledVector(vt, dt).addScaledVector(c.v0.clone().sub(vt), e);
      ps.x += 0.15 * Math.sin(dt * c.w + c.ph) * Math.min(1, dt);
      qq.setFromAxisAngle(c.ax, dt * c.w + c.ph);
      mm.compose(ps, qq, one); m.setMatrixAt(i, mm);
    });
    m.instanceMatrix.needsUpdate = true;
  }

  // ---- shadow + light focus
  const keyLight = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#fff3e2', 3.0);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0003; l.shadow.radius = 3;
    return l;
  }, []);
  const focus = cam.look.clone(), span = Math.max(6, Math.min(24, camD * 0.3));
  keyLight.position.copy(focus.clone().add(new THREE.Vector3(-0.42, 0.62, 0.66).normalize().multiplyScalar(80)));
  keyLight.target.position.copy(focus); keyLight.target.updateMatrixWorld();
  {
    const c = keyLight.shadow.camera as THREE.OrthographicCamera;
    c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.near = 1; c.far = 220; c.updateProjectionMatrix();
    keyLight.shadow.normalBias = 0.01 + span * 0.001;
  }

  // ---- HUD
  const opened = MAIN.nums.filter((n) => plan.openAt[n] <= t).length;
  const lastStep = plan.steps.filter((s) => s <= t).pop() ?? -9;
  const youAt = projectN(youC.clone().add(new THREE.Vector3(0, DH / 2 + 0.55, 0)), cam, W, H);
  const carTop = projectN(carC.clone().add(new THREE.Vector3(0, DH / 2 + 0.55, 0)), cam, W, H);
  const carAt = projectN(carC, cam, W, H);
  const youTagO = (1 - smooth((t - v.open + 0.3) / 0.3)) * (inBridge ? 0 : 1);
  const counterO = smooth((t - v.cascade + 0.05) / 0.25) * (1 - smooth((t - v.two - 0.15) / 0.25));
  const pctO = smooth((t - v.flow - 0.5) / 0.3) * (1 - smooth((t - v.open + 0.2) / 0.25));
  const pct = Math.round(lerp(1, 99, smooth((t - v.flow - 0.5) / 1.4)));
  const ringO = inBridge ? 0 : 1 - smooth((t - v.open) / 0.3);
  const ringPulse = 1 + 0.25 * bumpAt(t, 0, 0.35) + 0.04 * Math.sin(t * 3.2);
  const t1At = projectN(doorCentre(TRIO, 1).add(new THREE.Vector3(0, DH / 2 + 0.42, 0)), cam, W, H);

  // the YOU ring: a white outline around #37's casing (and door 1 in the bridge) + a soft halo
  const ringFor = (c: THREE.Vector3, o: number, s: number) => o > 0.01 && (
    <group position={[c.x, c.y, 0.09]}>
      {[[0, OH / 2 + 0.32, OW + 0.86, 0.2], [0, -OH / 2 - 0.32, OW + 0.86, 0.2], [-OW / 2 - 0.33, 0, 0.2, OH + 0.84], [OW / 2 + 0.33, 0, 0.2, OH + 0.84]].map(([x, y, w, h], i) => (
        <mesh key={i} position={[x, y, 0]}><planeGeometry args={[w, h]} /><meshBasicMaterial color="#ffffff" transparent opacity={o} toneMapped={false} /></mesh>
      ))}
      <mesh position={[0, 0, -0.01]} scale={[s, s, 1]}><planeGeometry args={[(OW + 0.64) / 0.625, (OH + 0.6) / 0.6875]} />
        <meshBasicMaterial color="#ffffff" alphaMap={tx.halo} transparent opacity={0.75 * o} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
    </group>
  );

  const flashOpen = bumpAt(t, v.open, 0.3) * (t >= v.open && !inBridge ? 1 : 0);
  const flashCut = bumpAt(t, v.bridge, 0.18) * (inBridge ? 1 : 0);
  const pill = (txt: string, n: string | number, o: number, bump: number) => (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: 20 * k, padding: `${6 * k}px ${30 * k}px`, borderRadius: 999, background: INK, opacity: o,
      boxShadow: `0 ${8 * k}px ${24 * k}px rgba(20,18,60,0.3)`}}>
      <span style={{fontFamily: LBL, fontSize: 44 * k, letterSpacing: 2 * k, color: '#F5EEDC'}}>{txt}</span>
      <span style={{fontFamily: NUMF, fontWeight: 700, fontSize: 92 * k, lineHeight: 1.05, color: '#ffffff', display: 'inline-block', minWidth: 150 * k, textAlign: 'center',
        transform: `scale(${1 + 0.22 * bump})`}}>{n}</span>
    </div>
  );
  const tag = (at: {x: number; y: number; vis: boolean}, txt: string, o: number, gold = false, dir: 'up' | 'left' = 'up', scale = 1) => o > 0.01 && at.vis && (
    <div style={{position: 'absolute', left: at.x, top: at.y, opacity: o, transform: dir === 'up' ? `translate(-50%, -100%) scale(${scale})` : `translate(-100%, -50%) scale(${scale})`,
      transformOrigin: dir === 'up' ? '50% 100%' : '100% 50%', display: 'flex', flexDirection: dir === 'up' ? 'column' : 'row', alignItems: 'center'}}>
      <div style={{padding: `${6 * k}px ${22 * k}px`, borderRadius: 999, background: gold ? GOLD : '#ffffff', fontFamily: LBL, fontSize: 46 * k, letterSpacing: 2 * k,
        color: INK, whiteSpace: 'nowrap', boxShadow: `0 ${6 * k}px ${18 * k}px rgba(20,18,60,0.3)`}}>{txt}</div>
      {dir === 'up' ? <div style={{width: 0, height: 0, borderLeft: `${13 * k}px solid transparent`, borderRight: `${13 * k}px solid transparent`, borderTop: `${15 * k}px solid ${gold ? GOLD : '#ffffff'}`}} />
        : <div style={{width: 0, height: 0, borderTop: `${13 * k}px solid transparent`, borderBottom: `${13 * k}px solid transparent`, borderLeft: `${15 * k}px solid ${gold ? GOLD : '#ffffff'}`}} />}
    </div>
  );

  return (
    <AbsoluteFill style={{background: BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}} shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneSetup />
        <RigN cam={cam} />
        <mesh material={backdrop}><sphereGeometry args={[400, 32, 16]} /></mesh>
        <primitive object={keyLight} /><primitive object={keyLight.target} />
        <hemisphereLight args={['#eef2ff', '#cfc8bd', 0.5]} />
        {beams.map((b, i) => <Spot key={i} from={b.from} to={b.to} i={1.4 + 2.0 * (inBridge ? conv3 : conv)} />)}
        <primitive object={main.group} />
        <primitive object={mirror.group} />
        <primitive object={trio.group} />
        <primitive object={trioM.group} />
        {/* glossy studio floor over the mirrored walls; side pillars with LED strips */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[30, 0, 40]} receiveShadow renderOrder={1}>
          <planeGeometry args={[420, 300]} />
          <meshPhysicalMaterial color="#dde1ea" roughness={0.3} clearcoat={1} clearcoatRoughness={0.05} transparent opacity={0.8} />
        </mesh>
        {[-1, 1].map((s) => (
          <group key={s}>
            <mesh position={[s * (WALL_W / 2 + 2.2), WALL_H / 2, 0.5]} castShadow receiveShadow><boxGeometry args={[2.4, WALL_H, 2.4]} /><meshStandardMaterial color="#f0f1f6" roughness={0.45} /></mesh>
            <mesh position={[s * (WALL_W / 2 + 2.2) - s * 0.4, WALL_H / 2, 1.72]}><boxGeometry args={[0.1, WALL_H - 1, 0.04]} /><meshBasicMaterial color="#ffffff" toneMapped={false} /></mesh>
            <mesh position={[X3 + s * (3 * CW / 2 + 1.6), 3.3, 0.5]} castShadow receiveShadow><boxGeometry args={[1.6, 6.6, 1.6]} /><meshStandardMaterial color="#f0f1f6" roughness={0.45} /></mesh>
            <mesh position={[X3 + s * (3 * CW / 2 + 1.6) - s * 0.3, 3.3, 1.32]}><boxGeometry args={[0.08, 6.0, 0.04]} /><meshBasicMaterial color="#ffffff" toneMapped={false} /></mesh>
          </group>
        ))}
        {ringFor(youC, ringO, ringPulse)}
        {inBridge && ringFor(doorCentre(TRIO, 1), 1, 1 + 0.1 * Math.sin(t * 3.2))}
        {/* the chance glow on the two shut doors: yours stays thin, #74 swells */}
        {!inBridge && flowE > 0.01 && <>
          <mesh position={[carC.x, carC.y, 0.12]} scale={[1 + 0.3 * flowE, 1 + 0.3 * flowE, 1]}><planeGeometry args={[OW + 2.8, OH + 3.0]} />
            <meshBasicMaterial color={GOLD} alphaMap={tx.halo} transparent opacity={(0.25 + 0.75 * flowE) * (1 - smooth((t - v.open - 0.6) / 0.6))} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
        </>}
        {inBridge && flow3E > 0.01 && (
          <mesh position={[doorCentre(TRIO, 2).x, doorCentre(TRIO, 2).y, 0.12]} scale={[1 + 0.2 * flow3E, 1 + 0.2 * flow3E, 1]}><planeGeometry args={[OW + 2.8, OH + 3.0]} />
            <meshBasicMaterial color={GOLD} alphaMap={tx.halo} transparent opacity={0.85 * flow3E} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
        )}
        <pointLight position={[carC.x, carC.y + 0.9, -1.2]} color="#ffc760" intensity={18 * smooth((t - v.open) / 0.2) * (inBridge ? 0 : 1)} distance={9} decay={2} />
        <primitive object={pts} />
        <primitive object={confetti.m} />
        {beams.map((b, i) => <Beam key={i} from={b.from} to={b.to} r={inBridge ? 0.9 : 2.2} o={beamO} mat={beamMats[i]} />)}
      </ThreeCanvas>

      {/* flashes on the reveal and on the cut to 3 doors */}
      {flashOpen > 0.01 && <div style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', opacity: Math.min(1, flashOpen * 0.9),
        background: `radial-gradient(circle at ${carAt.x}px ${carAt.y}px, #fff3cf 0%, #ffd56e99 ${0.18 * H}px, transparent ${0.6 * H}px)`}} />}
      {flashCut > 0.01 && <div style={{position: 'absolute', inset: 0, background: '#ffffff', opacity: flashCut}} />}
      {/* soft studio vignette */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(30,28,80,0.16) 100%)'}} />

      {/* soft studio-white bands behind the top text and the closing line */}
      {(() => { const o = inBridge ? 0.85 : smooth((t - v.cascade + 0.4) / 0.6) * 0.9; return o > 0.01 && <div style={{position: 'absolute', left: 0, right: 0, top: 150 * k, height: 420 * k, opacity: o,
        background: 'linear-gradient(to bottom, rgba(233,236,243,0) 0%, rgba(233,236,243,0.86) 24%, rgba(233,236,243,0.8) 66%, rgba(233,236,243,0) 100%)'}} />; })()}
      {t >= v.cta - 0.2 && <div style={{position: 'absolute', left: 0, right: 0, top: 1240 * k, height: 260 * k, opacity: smooth((t - v.cta + 0.2) / 0.4),
        background: 'linear-gradient(to bottom, rgba(233,236,243,0) 0%, rgba(233,236,243,0.85) 30%, rgba(233,236,243,0.85) 70%, rgba(233,236,243,0) 100%)'}} />}
      {/* DOORS LEFT counter */}
      {counterO > 0.01 && <div style={{position: 'absolute', left: 40 * k, width: 860 * k, top: 232 * k, display: 'flex', justifyContent: 'center'}}>
        {pill('DOORS LEFT', 100 - opened, counterO, bumpAt(t, lastStep, 0.1))}
      </div>}

      {/* YOU over your door; it turns into "YOURS 1%" while the chance flows */}
      {tag(youAt, pctO > 0.5 ? 'YOURS 1%' : 'YOU', youTagO, false, 'up', 1 + 0.25 * bumpAt(t, 0, 0.25))}
      {tag(carTop, `THIS ONE ${pct}%`, pctO, true, 'up', 1 + 0.12 * bumpAt(t, v.flow + 1.9, 0.2))}
      {inBridge && tag(t1At, 'YOU', smooth((t - v.bridge - 0.15) / 0.2), false, 'up')}
    </AbsoluteFill>
  );
};
