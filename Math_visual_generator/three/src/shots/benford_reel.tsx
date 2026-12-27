/** benford reel hero (vertical 1080x1920): "Which digit starts most numbers?" (REELS_PLANS #22 v2, planned blind 2026-12-26).
 * A daylit mint (look mint_floor): real 2023 money numbers (World Bank) ride brass plates along a conveyor into a coin
 * press; the ram stamps out only the FIRST DIGIT as a coin, which rolls on its edge along a sorter rail and drops into
 * one of 9 deep glass tubes (2 x 3 coins per layer). 5 GDPs on the beat, then the flood of 2,778; a fair-share line
 * rises with the count. Then "same money, in yen": the USA plate flips to its yen side, the press slides away, every coin
 * is tossed (slow motion), flips over to its yen face and rains into its yen tube. Payoff: the staircase holds.
 * Every coin's times and slots are baked in videos/benford/reel/make_spec.py -> data/benford_reel.json.
 * World units: coin diameter 1 (26 mm); plinth top y = 0; tubes centred on z = 0; the camera looks toward -z. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, Rig, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Env, canvasTex} from './pizza_table';
import D from './data/benford_reel.json';

const GEO = D.geo;
const EV = D.ev as Record<string, number>;
const FPS = D.fps, N = D.N;
const R = GEO.COIN_R, CT = GEO.COIN_T, TX = GEO.TUBE_X as number[];
const COINS = D.coins as number[][];            // [usd, jpy, tp, slot, land, tl, ty, yslot, g, spin, axis]
const GOLD = '#FFC93C', CREAM = '#F7F1E3', INKGREEN = 'rgba(18,50,40,0.72)', BG = '#E6E1D8';
const LABEL_FONT = "Bahnschrift, 'DIN Alternate', 'Segoe UI', sans-serif";
const NUM_FONT = "Bahnschrift, 'DIN Alternate', 'Segoe UI', sans-serif";
const TUBE_W = 2.3, TUBE_D = 3.35, TUBE_H = GEO.TUBE_TOP;
const PLINTH_H = 3.2, PLINTH_D = 5.2;
const PLATE_H = 2.6, PLATE_Z = -0.75, PX_U = 147.7;   // plate height, plate plane z, canvas px per unit
const LIFT = 36;                                      // how far the press assembly slides away (right) for the toss

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const railY = (x: number) => GEO.Y_R0 + Math.abs(x - GEO.X_R0) * (GEO.Y_R1 - GEO.Y_R0) / (GEO.X_R1 - GEO.X_R0);   // roof: apex under the press
const slotPos = (tube: number, s: number, seed: number) => {
  const layer = Math.floor(s / GEO.PER_LAYER), p = s % GEO.PER_LAYER;
  return v3(TX[tube] + (p % 2 ? 1 : -1) * GEO.SLOT_DX + 0.05 * (hash(seed) - 0.5),
    GEO.FLOOR_Y + layer * GEO.LAYER + CT / 2,
    (Math.floor(p / 2) - 1) * GEO.SLOT_DZ + 0.05 * (hash(seed + 7) - 0.5));
};

// ---------- textures ----------
const metalFace = (digit: number, sym: string) => canvasTex(256, 256, (g) => {
  // grey levels: used as colour (times the metal tint) and as a bump map: light = raised
  g.fillStyle = '#7A7A7A'; g.fillRect(0, 0, 256, 256);
  const gr = g.createRadialGradient(110, 100, 10, 128, 128, 128);
  gr.addColorStop(0, '#B4B4B4'); gr.addColorStop(1, '#8E8E8E');
  g.fillStyle = gr; g.beginPath(); g.arc(128, 128, 127, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#E6E6E6'; g.lineWidth = 12; g.beginPath(); g.arc(128, 128, 118, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = '#6A6A6A'; g.lineWidth = 3; g.beginPath(); g.arc(128, 128, 109, 0, Math.PI * 2); g.stroke();
  g.fillStyle = '#D8D8D8';
  for (let i = 0; i < 36; i++) { const a = (i / 36) * Math.PI * 2; g.beginPath(); g.arc(128 + 100 * Math.cos(a), 128 + 100 * Math.sin(a), 2.6, 0, Math.PI * 2); g.fill(); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 6; g.shadowOffsetY = 3;
  g.fillStyle = '#F4F4F4'; g.font = `700 150px ${NUM_FONT}`; g.fillText(String(digit), 128, 140);
  g.font = `700 40px ${NUM_FONT}`; g.fillText(sym, 128, 46);
}, 3 + digit, true);

const plateTex = (text: string, len: number) => canvasTex(Math.round(len * PX_U), Math.round(PLATE_H * PX_U), (g, r) => {
  const W = g.canvas.width, H = g.canvas.height;
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, '#F2D58C'); gr.addColorStop(0.18, '#D8AE57'); gr.addColorStop(0.55, '#C39441'); gr.addColorStop(1, '#8C6326');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,240,200' : '90,60,20'},${0.04 + r() * 0.05})`; g.fillRect(r() * W, r() * H, 20 + r() * 120, 1); }
  g.strokeStyle = 'rgba(80,52,18,0.8)'; g.lineWidth = 6; g.strokeRect(10, 10, W - 20, H - 20);
  g.textBaseline = 'middle'; g.textAlign = 'left';
  g.font = `600 ${Math.round(PX_U * 2.55)}px ${NUM_FONT}`;
  // engraved: dark fill with a light lower edge
  g.fillStyle = 'rgba(255,236,190,0.55)'; g.fillText(text, PX_U * 0.4, H / 2 + 6);
  g.fillStyle = '#3A2608'; g.fillText(text, PX_U * 0.4, H / 2);
}, text.length, true);

const measure = (() => {
  const cache = new Map<string, {len: number; firstX: number}>();
  return (text: string) => {
    if (cache.has(text)) return cache.get(text)!;
    const c = document.createElement('canvas').getContext('2d')!;
    c.font = `600 ${Math.round(PX_U * 2.55)}px ${NUM_FONT}`;
    const w = c.measureText(text).width / PX_U;
    const pre = c.measureText(text.slice(0, 1)).width / PX_U, d1 = c.measureText(text.slice(1, 2)).width / PX_U;
    const m = {len: w + 0.8, firstX: 0.4 + pre + d1 / 2};      // plate length; first digit centre from the left edge
    cache.set(text, m); return m;
  };
})();

const plaqueTex = (digit: number) => canvasTex(256, 318, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 318);
  gr.addColorStop(0, '#F0CF80'); gr.addColorStop(0.5, '#C99A45'); gr.addColorStop(1, '#9A6E2C');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 318);
  g.strokeStyle = 'rgba(70,45,15,0.85)'; g.lineWidth = 8; g.strokeRect(8, 8, 240, 302);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 300px ${NUM_FONT}`;
  g.fillStyle = 'rgba(255,240,200,0.6)'; g.fillText(String(digit), 128, 176);
  g.fillStyle = '#2C1C06'; g.fillText(String(digit), 128, 170);
}, 50 + digit, true);

const useWall = () => React.useMemo(() => canvasTex(4096, 2048, (g, r) => {
  // mint hall: cream-painted brick, a band of tall steel-framed windows (bright sky), green dado
  g.fillStyle = '#E8E0D0'; g.fillRect(0, 0, 4096, 2048);
  for (let y = 0; y < 2048; y += 36) for (let x = (y / 36) % 2 ? -60 : 0; x < 4096; x += 120) {
    g.fillStyle = `hsl(38,${14 + r() * 8}%,${84 + r() * 6}%)`; g.fillRect(x + 3, y + 3, 114, 30);
  }
  for (let i = 0; i < 6; i++) {
    const wx = 260 + i * 640, wy = 60, ww = 470, wh = 980;
    const sky = g.createLinearGradient(0, wy, 0, wy + wh); sky.addColorStop(0, '#CFE5F6'); sky.addColorStop(0.7, '#F4F2EA'); sky.addColorStop(1, '#FFF4DE');
    g.fillStyle = sky; g.fillRect(wx, wy, ww, wh);
    g.fillStyle = '#8E9890';
    for (let c = 0; c <= 4; c++) g.fillRect(wx + c * (ww / 4) - 5, wy, 10, wh);
    for (let rr = 0; rr <= 8; rr++) g.fillRect(wx, wy + rr * (wh / 8) - 5, ww, 10);
    g.fillRect(wx - 18, wy - 18, ww + 36, 20); g.fillRect(wx - 18, wy + wh, ww + 36, 26);
  }
  g.fillStyle = '#2F5D50'; g.fillRect(0, 1560, 4096, 488);
  g.fillStyle = '#E4C46F'; g.fillRect(0, 1552, 4096, 14);
}, 23), []);

const useFloor = () => React.useMemo(() => {
  const t = canvasTex(2048, 2048, (g, r) => {
    g.fillStyle = '#CFC8BC'; g.fillRect(0, 0, 2048, 2048);
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,255,250' : '90,80,70'},${0.03 + r() * 0.05})`; g.beginPath(); g.arc(r() * 2048, r() * 2048, 1 + r() * 7, 0, Math.PI * 2); g.fill(); }
    g.strokeStyle = 'rgba(80,70,60,0.35)'; g.lineWidth = 3;
    for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 512, 0); g.lineTo(i * 512, 2048); g.stroke(); g.beginPath(); g.moveTo(0, i * 512); g.lineTo(2048, i * 512); g.stroke(); }
  }, 11);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4);
  return t;
}, []);

// ---------- static assets (built once) ----------
type Assets = ReturnType<typeof makeAssets>;
const makeAssets = () => {
  const coinGeo = new THREE.CylinderGeometry(R, R, CT, 40, 1, false);
  const faceGeo = new THREE.CircleGeometry(R * 0.985, 40);
  const metal = (c: THREE.Color, rough = 0.26) => new THREE.MeshStandardMaterial({color: c, metalness: 1, roughness: rough, envMapIntensity: 1.25});
  const GOLD_C = new THREE.Color(1.0, 0.6, 0.16), SILVER_C = new THREE.Color(0.7, 0.72, 0.76);
  const rimMat = metal(new THREE.Color(1, 1, 1), 0.3);
  const rims = new THREE.InstancedMesh(coinGeo, rimMat, N);
  rims.instanceMatrix.setUsage(THREE.DynamicDrawUsage); rims.castShadow = true; rims.receiveShadow = true; rims.frustumCulled = false;
  rims.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
  // faces: top = USD digit ($), bottom = yen digit (¥); static membership per digit
  const faces: {mesh: THREE.InstancedMesh; idx: number[]; top: boolean}[] = [];
  for (const top of [true, false]) for (let d = 1; d <= 9; d++) {
    const idx = COINS.map((c, i) => [c, i] as const).filter(([c]) => c[top ? 0 : 1] === d).map(([, i]) => i);
    const tex = metalFace(d, top ? '$' : '¥');
    const m = new THREE.MeshStandardMaterial({color: d === 1 ? GOLD_C : SILVER_C, map: tex, bumpMap: tex, bumpScale: 2.2, metalness: 1,
      roughness: 0.24, envMapIntensity: 1.3, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
    const mesh = new THREE.InstancedMesh(faceGeo, m, Math.max(1, idx.length));
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.frustumCulled = false; mesh.receiveShadow = true;
    faces.push({mesh, idx, top});
  }
  const plaques = Array.from({length: 9}, (_, i) => plaqueTex(i + 1));
  return {rims, faces, GOLD_C, SILVER_C, plaques,
    glass: new THREE.MeshPhysicalMaterial({color: '#EEF7F4', metalness: 0, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.03,
      transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 2.2, ior: 1.5}),
    brass: new THREE.MeshStandardMaterial({color: '#D9AE57', metalness: 1, roughness: 0.3, envMapIntensity: 1.2}),
    chrome: new THREE.MeshStandardMaterial({color: '#F0F0F0', metalness: 1, roughness: 0.12, envMapIntensity: 1.4}),
    green: new THREE.MeshStandardMaterial({color: '#2F5D50', metalness: 0.35, roughness: 0.42, envMapIntensity: 0.8}),
    greenDark: new THREE.MeshStandardMaterial({color: '#21443A', metalness: 0.4, roughness: 0.5}),
    hole: new THREE.MeshBasicMaterial({color: '#1A140C'}),
  };
};

// ---------- per-coin state ----------
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _s = new THREE.Vector3(), _e = new THREE.Euler();
const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
const QSTAND = new THREE.Quaternion().setFromAxisAngle(v3(1, 0, 0), Math.PI / 2);   // local y (coin axis) -> +z: face to camera

/** Coin i at time t: position + orientation + current digit currency (usd/jpy), or null (not there). */
const coinAt = (i: number, t: number, lift: number) => {
  const [du, dj, tp, slot, land, tl, ty, yslot, gacc, spin, axis] = COINS[i];
  if (t < tp || t >= EV.back + 0.2) return null;
  const pos = new THREE.Vector3(); const q = new THREE.Quaternion();
  let yen = false;
  const tube = du - 1;
  const rest = slotPos(tube, slot, i * 3 + 1);
  const restQ = new THREE.Quaternion().setFromEuler(_e.set(0.035 * (hash(i) - 0.5), hash(i + 3) * 6.28, 0.035 * (hash(i + 5) - 0.5)));
  const tRail = tp + GEO.T_DROP;
  const dir = Math.sign(TX[tube] - GEO.X_R0);
  const sHole = Math.abs(TX[tube] - GEO.X_R0) / GEO.RAIL_COS;
  const tHole = tRail + (-GEO.V0_ROLL + Math.sqrt(GEO.V0_ROLL ** 2 + 2 * GEO.A_ROLL * sHole)) / GEO.A_ROLL;
  if (t < tRail) {                                       // punched out of the plate, dropping onto the rail
    const u = (t - tp) / GEO.T_DROP;
    pos.set(GEO.X_PRESS, lerp(GEO.Y_PLATE, GEO.Y_R0 + R, u * u) + lift, lerp(PLATE_Z + 0.15, 0, u));
    q.copy(QSTAND);
  } else if (t < tHole) {                                // rolling on its edge along the rail
    const tau = t - tRail, s = GEO.V0_ROLL * tau + 0.5 * GEO.A_ROLL * tau * tau;
    const x = GEO.X_R0 + dir * s * GEO.RAIL_COS;
    pos.set(x, railY(x) + R + lift, 0);
    q.setFromAxisAngle(v3(0, 0, 1), -dir * s / R).multiply(QSTAND);
  } else if (t < land) {                                 // dropping into the tube, tipping flat
    const tf = land - tHole, u = (t - tHole) / tf;
    const y0 = railY(TX[tube]) + R + lift;
    pos.set(lerp(TX[tube], rest.x, u), y0 - 0.5 * GEO.G * (t - tHole) ** 2, lerp(0, rest.z, u));
    pos.y = Math.max(pos.y, rest.y);
    q.slerpQuaternions(QSTAND, restQ, smooth(u * 1.15));
  } else if (t < tl) {                                   // resting in its dollar tube
    pos.copy(rest); q.copy(restQ);
    const wob = pulse(t, land, 0.08) * 0.12;
    if (wob > 0.002) q.multiply(_q.setFromAxisAngle(v3(1, 0, 0), wob * Math.sin((t - land) * 60)));
  } else {
    const yrest = slotPos(dj - 1, yslot, i * 3 + 2);
    const flipQ = new THREE.Quaternion().setFromAxisAngle(v3(Math.cos(axis), 0, Math.sin(axis)), Math.PI);
    const yQ = new THREE.Quaternion().setFromEuler(_e.set(0.035 * (hash(i + 9) - 0.5), hash(i + 11) * 6.28, 0.035 * (hash(i + 13) - 0.5))).multiply(flipQ);
    if (t < ty) {                                        // the toss (slow motion): a ballistic arc, flipping over
      const T = ty - tl, tau = t - tl;
      const ya0 = rest.y, ya1 = yrest.y;
      const vy = (ya1 - ya0 + 0.5 * gacc * T * T) / T;
      pos.set(lerp(rest.x, yrest.x, tau / T), ya0 + vy * tau - 0.5 * gacc * tau * tau, lerp(rest.z, yrest.z, tau / T));
      const ang = Math.PI * (2 * spin + 1) * smooth(tau / T * 0.92 + 0.04);
      q.setFromAxisAngle(v3(Math.cos(axis), 0, Math.sin(axis)), ang).premultiply(_q2.setFromAxisAngle(v3(0, 1, 0), hash(i + 11) * 6.28 * tau / T));
      yen = tau > T / 2;
    } else {
      pos.copy(yrest); q.copy(yQ); yen = true;
      const wob = pulse(t, ty, 0.08) * 0.1;
      if (wob > 0.002) q.premultiply(_q.setFromAxisAngle(v3(1, 0, 0), wob * Math.sin((t - ty) * 60)));
    }
    if (t >= EV.drain) {                                 // the floors open: every column sinks into the plinth
      pos.y -= GEO.V_DRAIN * (t - EV.drain) * smooth((t - EV.drain) / 0.25 + 0.3);
      if (pos.y < -0.25) return null;
    }
  }
  // the 5 opening coins are hero-sized while punched and rolling, shrinking to true size as they drop in
  const hero = i < 5 ? 1 + 1.2 * (t < tHole ? 1 : 1 - smooth((t - tHole) / Math.max(0.05, land - tHole))) : 1;
  return {pos, q, yen, gold: (yen ? dj : du) === 1, hero};
};

// ---------- camera ----------
type CP = {look: THREE.Vector3; dist: number; az: number; el: number; fov: number};
const camOf = (k: CP): Cam => {
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: v3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(k.dist).add(k.look), look: k.look.clone(), fov: k.fov};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({
  look: a.look.clone().lerp(b.look, k), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
const K0: CP = {look: v3(1.6, 12.0, 0), dist: 108, az: 94, el: 5, fov: 30};          // frame 0: plate, press, empty tubes
const KF: CP = {look: v3(1.66, 12.0, 0), dist: 111, az: 90, el: 5, fov: 30};           // the full rack
const KF2: CP = {look: v3(1.5, 11.8, 0), dist: 112, az: 87, el: 7, fov: 30};         // end of the flood (slight swing)
const KY: CP = {look: v3(1.5, 12.2, 0), dist: 107, az: 91, el: 5, fov: 30};           // the yen plate
const KT: CP = {look: v3(1.6, 11.4, 0), dist: 113, az: 92, el: 6, fov: 30};          // the toss
const KP: CP = {look: v3(1.66, 11.6, 0), dist: 107, az: 90, el: 6, fov: 30};           // payoff hold

const camAt = (t: number): CP => {
  if (t >= EV.back) return mixCP(KP, K0, smoother((t - EV.back) / (D.dur - EV.back)));
  let cp = mixCP(K0, KF, smoother(t / 2.2));
  cp = mixCP(cp, KF2, smooth((t - 3.0) / 7.0));
  cp = mixCP(cp, KY, smoother((t - EV.yen) / 0.6));
  cp = mixCP(cp, KT, smoother((t - EV.ghost) / 0.9));
  cp = mixCP(cp, KP, smoother((t - EV.landed) / 1.2));
  const punch = 0.03 * (pulse(t, EV.payoff, 0.22) * smooth((t - EV.payoff + 0.04) / 0.04) + 0.3 * pulse(t, EV.toss, 0.2) * smooth((t - EV.toss + 0.04) / 0.04));
  return {...cp, dist: cp.dist * (1 - punch - 0.015 * smooth((t - EV.payoff) / 3.5))};
};

// ---------- plates: conveyor offset ----------
type Plate = {text: string; len: number; firstX: number; tp: number};
const usePlates = () => React.useMemo(() => {
  const ex: Plate[] = (D.plates as {text: string; t: number}[]).map((p) => ({text: p.text, ...measure(p.text), tp: p.t}));
  const pool: Plate[] = (D.pool as string[]).map((s) => ({text: s, ...measure(s), tp: 0}));
  const yen = {text: (D.yen_side as {text: string}).text, ...measure((D.yen_side as {text: string}).text)};
  const tex = new Map<string, THREE.Texture>();
  for (const p of [...ex, ...pool, yen]) tex.set(p.text, plateTex(p.text, p.len));
  return {ex, pool, yen, tex};
}, []);
const GAP = 0.7;
/** The chain of plates moves left; returns each visible plate's left edge. Explicit plates index to the ram at their
 * press time (ease with a dwell); after the 5th the chain accelerates through the pool (the flood) and runs out. */
const chainAt = (t: number, ex: Plate[], pool: Plate[]) => {
  const out: {p: Plate; left: number; punched: boolean}[] = [];
  const cum: number[] = [0];
  const chain = [...ex, ...Array.from({length: 60}, (_, j) => pool[j % pool.length])];
  for (let j = 1; j < chain.length; j++) cum.push(cum[j - 1] + chain[j - 1].len + GAP);
  // conveyor position c: plate j's first digit is under the ram when c = cum[j] + firstX[j]
  const at = (j: number) => cum[j] + chain[j].firstX;
  let c: number;
  const tt = t >= EV.back ? t - D.dur : t;
  if (tt < ex[0].tp) c = at(0) - 9 * (1 - smoother((tt + 1.5) / (ex[0].tp + 1.5))) ** 1.4;
  else if (tt < ex[ex.length - 1].tp) {
    let j = 0; while (j < ex.length - 1 && ex[j + 1].tp <= tt) j++;
    const u = (tt - ex[j].tp - 0.12) / (ex[j + 1].tp - ex[j].tp - 0.12);
    c = lerp(at(j), at(j + 1), smoother(u));
  } else {
    const t0 = ex[ex.length - 1].tp;
    const tau = tt - t0;
    c = at(ex.length - 1) + 6 * tau * tau + 2.5 * tau * tau * tau * tau;   // accelerating flood
  }
  for (let j = 0; j < chain.length; j++) {
    const L = GEO.X_PRESS - (c - cum[j]);                                 // left edge x of plate j
    const punched = c >= at(j) - 1e-6 && (j < ex.length ? tt >= chain[j].tp : true);
    if (L > 16 || L + chain[j].len < -16) continue;
    out.push({p: chain[j], left: L, punched});
  }
  return {plates: out, speed: tt > ex[ex.length - 1].tp ? 12 * (tt - ex[ex.length - 1].tp) + 10 * (tt - ex[ex.length - 1].tp) ** 3 : 0};
};

export const BenfordReel: React.FC<HeroCtx> = ({p, t, k}) => {
  const W = p.width, H = p.height;
  const A = React.useMemo(makeAssets, []) as Assets;
  const wall = useWall(), floor = useFloor();
  const PL = usePlates();
  const cp = camAt(t);
  const cam = camOf(cp);

  // press assembly slide (away right for the toss, back for the loop)
  const lift = LIFT * (smoother((t - EV.ghost) / 0.8) * (1 - smoother((t - EV.back) / 1.4)));   // an x offset
  const floodOn = t >= EV.flood && t < D.flood_end + 0.3;
  const yenPlateIn = t >= EV.yen - 0.1 && t < EV.back;

  // ---- coins
  for (const f of A.faces) for (let j = 0; j < f.idx.length; j++) f.mesh.setMatrixAt(j, ZERO);
  const faceSlot = new Map<number, [number, number]>();
  A.faces.forEach((f, fi) => f.idx.forEach((ci, j) => { if (!f.top) faceSlot.set(ci + N, [fi, j]); else faceSlot.set(ci, [fi, j]); }));
  const col = A.rims.instanceColor!;
  for (let i = 0; i < N; i++) {
    const c = coinAt(i, t, 0);
    if (!c) { A.rims.setMatrixAt(i, ZERO); continue; }
    _m.compose(c.pos, c.q, _s.set(c.hero, c.hero, c.hero));
    A.rims.setMatrixAt(i, _m);
    const g = c.gold ? A.GOLD_C : A.SILVER_C;
    col.setXYZ(i, g.r, g.g, g.b);
    for (const top of [true, false]) {
      const [fi, j] = faceSlot.get(top ? i : i + N)!;
      const off = new THREE.Matrix4().makeTranslation(0, top ? CT / 2 + 0.002 : -CT / 2 - 0.002, 0)
        .multiply(new THREE.Matrix4().makeRotationX(top ? -Math.PI / 2 : Math.PI / 2));
      A.faces[fi].mesh.setMatrixAt(j, _m.clone().multiply(off));
    }
  }
  A.rims.instanceMatrix.needsUpdate = true; col.needsUpdate = true;
  for (const f of A.faces) f.mesh.instanceMatrix.needsUpdate = true;

  // ---- plates
  const chain = chainAt(t, PL.ex, PL.pool);
  const plateNodes: React.ReactNode[] = [];
  const showChain = (t < D.flood_end + 0.6 || t >= EV.back) && !(t >= EV.yen - 0.1 && t < EV.back);
  if (showChain) chain.plates.forEach(({p: pl, left, punched}, j) => {
    const blur = clamp01((chain.speed - 25) / 60);
    plateNodes.push(
      <group key={`pl${j}`} position={[left + pl.len / 2 + lift, GEO.Y_PLATE, PLATE_Z]}>
        <mesh castShadow><boxGeometry args={[pl.len, PLATE_H, 0.22]} />
          <meshStandardMaterial attach="material" color="#FFFFFF" map={PL.tex.get(pl.text)} metalness={0.85} roughness={0.32}
            transparent={blur > 0} opacity={1 - 0.55 * blur} envMapIntensity={1.1} /></mesh>
        {punched && <mesh position={[-pl.len / 2 + pl.firstX, 0, 0.115]}><circleGeometry args={[R * 1.02, 40]} /><primitive object={A.hole} attach="material" /></mesh>}
      </group>);
  });
  // the yen demo: the USA plate glides back, flips to its yen side
  if (yenPlateIn) {
    const ex0 = PL.ex[0];
    const slideIn = smoother((t - EV.yen + 0.1) / 0.55);
    const flip = smoother((t - EV.yenflip) / 0.45);
    const len = lerp(ex0.len, PL.yen.len, flip > 0.5 ? 1 : 0);
    const x = lerp(20, -0.6, slideIn);
    plateNodes.push(
      <group key="yen" position={[x + lift, GEO.Y_PLATE - 0.4, PLATE_Z + 0.6]} rotation-x={flip < 0.5 ? Math.PI * flip : Math.PI * (flip - 1)}>
        <mesh castShadow><boxGeometry args={[len, PLATE_H, 0.22]} />
          <meshStandardMaterial attach="material" color="#FFFFFF" map={PL.tex.get(flip > 0.5 ? PL.yen.text : ex0.text)} metalness={0.85} roughness={0.3}
            envMapIntensity={1.1} /></mesh>
      </group>);
  }

  // ---- press ram stroke: down at each explicit press, a blur of strokes in the flood
  let ram = 0;
  for (const pl of PL.ex) ram = Math.max(ram, smooth((t - pl.tp + 0.07) / 0.07) * (1 - smooth((t - pl.tp - 0.03) / 0.14)));
  if (floodOn) ram = Math.max(ram, 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * Math.min(16, 2 + 5 * (t - EV.flood))));
  const ramY = GEO.Y_PLATE + PLATE_H / 2 + 0.2 + 0.85 * (1 - ram);

  // ---- tube labels and lines (projected)
  const nUsd = D.n_usd as number[], nJpy = D.n_jpy as number[];
  const topY = (n: number) => GEO.FLOOR_Y + Math.ceil(n / GEO.PER_LAYER) * GEO.LAYER;
  const f = Math.min(D.fair.length - 1, Math.max(0, Math.round(t * FPS)));
  const fairN = (D.fair as number[])[f];
  const fairO = smooth((t - EV.fair) / 0.3) * (1 - smooth((t - EV.yen + 0.25) / 0.3));
  const fa = project(v3(TX[0] - TUBE_W / 2 - 0.3, topY(fairN), TUBE_D / 2), cam, W, H);
  const fb = project(v3(TX[8] + TUBE_W / 2 + 0.3, topY(fairN), TUBE_D / 2), cam, W, H);
  const ghostO = smooth((t - EV.ghost) / 0.3) * (1 - smooth((t - EV.drain) / 0.3));
  const ghosts = TX.map((x, i) => ({a: project(v3(x - TUBE_W / 2 - 0.15, topY(nUsd[i]), TUBE_D / 2), cam, W, H),
    b: project(v3(x + TUBE_W / 2 + 0.15, topY(nUsd[i]), TUBE_D / 2), cam, W, H)}));
  // the payoff: one glowing curve over the yen tops, drawn 1 -> 9
  const curveP = smoother((t - EV.payoff) / 0.7) * (1 - smooth((t - EV.drain) / 0.3));
  const tops = TX.map((x, i) => project(v3(x, topY(nJpy[i]) + 0.35, TUBE_D / 2), cam, W, H));
  let curveD = '';
  if (curveP > 0.001) {
    const pts: {x: number; y: number}[] = [];
    const n = 80;
    for (let s = 0; s <= n * curveP; s++) {
      const u = (s / n) * 8, i0 = Math.min(7, Math.floor(u)), fr = u - i0;
      const a = tops[Math.max(0, i0 - 1)], b = tops[i0], c2 = tops[i0 + 1], d2 = tops[Math.min(8, i0 + 2)];
      const cr = (p0: number, p1: number, p2: number, p3: number) => 0.5 * ((2 * p1) + (-p0 + p2) * fr + (2 * p0 - 5 * p1 + 4 * p2 - p3) * fr * fr + (-p0 + 3 * p1 - 3 * p2 + p3) * fr * fr * fr);
      pts.push({x: cr(a.x, b.x, c2.x, d2.x), y: cr(a.y, b.y, c2.y, d2.y)});
    }
    curveD = pts.map((q, i) => `${i ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`).join(' ');
  }
  const blaze = smooth((t - EV.payoff) / 0.3) * (1 - smooth((t - EV.drain) / 0.4)) * (0.75 + 0.25 * Math.sin((t - EV.payoff) * 6));

  // story labels (one at a time, >= 60 px)
  const labels: {text: string; a: number; b: number}[] = [
    {text: 'REAL 2023 GDPs', a: 0.15, b: 2.9},
    {text: '2,778 REAL MONEY NUMBERS', a: EV.flood, b: EV.fair - 0.1},
    {text: 'SAME MONEY, IN YEN', a: EV.yen, b: EV.landed + 0.5},
  ];
  const lab = labels.map((l) => ({...l, o: smooth((t - l.a) / 0.25) * (1 - smooth((t - l.b) / 0.25))})).find((l) => l.o > 0.01);

  return (
    <AbsoluteFill style={{background: BG}}>
      <div style={{position: 'absolute', inset: 0, filter: 'contrast(1.08) saturate(1.1)'}}>
        <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
          gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.95}}>
          <color attach="background" args={[BG]} />
          <Env intensity={0.55} />
          <Rig cam={cam} />
          <Sun />
          <hemisphereLight args={['#EEF4FF', '#8A7A62', 0.35]} />
          {/* hall: floor, back wall with the window band */}
          <mesh rotation-x={-Math.PI / 2} position={[0, -PLINTH_H, -10]} receiveShadow><planeGeometry args={[140, 80]} />
            <meshStandardMaterial map={floor} roughness={0.38} metalness={0} envMapIntensity={0.5} /></mesh>
          <mesh position={[0, 26, -46]}><planeGeometry args={[150, 75]} /><meshBasicMaterial map={wall} color="#E2DACB" toneMapped={false} /></mesh>
          {/* plinth with brass digit plaques */}
          <mesh position={[0, -PLINTH_H / 2, 0]} material={A.green} castShadow receiveShadow><boxGeometry args={[9 * GEO.PITCH + 1.4, PLINTH_H, PLINTH_D]} /></mesh>
          <mesh position={[0, -0.04, 0]} material={A.brass} receiveShadow><boxGeometry args={[9 * GEO.PITCH + 1.5, 0.08, PLINTH_D + 0.1]} /></mesh>
          {TX.map((x, i) => (
            <mesh key={`pq${i}`} position={[x, -PLINTH_H / 2 - 0.05, PLINTH_D / 2 + 0.06]}><planeGeometry args={[2.42, 3.0]} />
              <meshStandardMaterial map={A.plaques[i]} metalness={0.9} roughness={0.32} envMapIntensity={1.2} /></mesh>))}
          {/* the 9 deep glass tubes: panes + brass corner posts */}
          {TX.map((x, i) => (
            <group key={`tube${i}`} position={[x, 0, 0]}>
              <mesh position={[0, TUBE_H / 2, 0]} material={A.glass}><boxGeometry args={[TUBE_W, TUBE_H, TUBE_D]} /></mesh>
              {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz]) => (
                <mesh key={`${sx}${sz}`} position={[sx * TUBE_W / 2, TUBE_H / 2, sz * TUBE_D / 2]} material={A.brass} castShadow>
                  <boxGeometry args={[0.09, TUBE_H, 0.09]} /></mesh>))}
              <mesh position={[0, TUBE_H, TUBE_D / 2]} material={A.brass}><boxGeometry args={[TUBE_W + 0.09, 0.09, 0.09]} /></mesh>
              <mesh position={[0, TUBE_H, -TUBE_D / 2]} material={A.brass}><boxGeometry args={[TUBE_W + 0.09, 0.09, 0.09]} /></mesh>
              {blaze > 0.01 && i === 0 && <pointLight position={[0, topY(nJpy[0]) * 0.6, 2.5]} color="#FFC060" intensity={60 * blaze} distance={18} decay={2} />}
            </group>))}
          {/* press assembly: conveyor guide, rail, press (slides away right for the toss) */}
          <group position={[lift, 0, 0]}>
            <mesh position={[0.5, GEO.Y_PLATE - PLATE_H / 2 - 0.18, PLATE_Z]} material={A.greenDark} receiveShadow><boxGeometry args={[30, 0.3, 0.7]} /></mesh>
            {[-0.16, 0.16].flatMap((z) => [-11.9, GEO.X_R1].map((xe) => {
              const ye = railY(xe), len = Math.hypot(xe - GEO.X_R0, ye - GEO.Y_R0);
              return <mesh key={`${z}${xe}`} position={[(GEO.X_R0 + xe) / 2, (GEO.Y_R0 + ye) / 2 - 0.02, z]}
                rotation-z={Math.atan2(ye - GEO.Y_R0, xe - GEO.X_R0)} material={A.chrome} castShadow>
                <boxGeometry args={[len, 0.07, 0.06]} /></mesh>;
            }))}
            {TX.map((x, i) => <mesh key={`fn${i}`} position={[x, (railY(x) + GEO.TUBE_TOP) / 2, 0]} material={A.brass}>
              <cylinderGeometry args={[0.7, 0.55, Math.max(0.1, railY(x) - GEO.TUBE_TOP - 0.05), 24, 1, true]} /></mesh>)}
            {/* press: green cast frame behind the plate line, a chrome ram that stamps the first digit */}
            <mesh position={[GEO.X_PRESS - 0.3, GEO.Y_PLATE + 0.2, PLATE_Z - 0.9]} material={A.green} castShadow><boxGeometry args={[2.4, 4.4, 1.2]} /></mesh>
            <mesh position={[GEO.X_PRESS, GEO.Y_PLATE + PLATE_H / 2 + 1.75, PLATE_Z + 0.2]} material={A.green} castShadow><boxGeometry args={[2.4, 0.7, 2.0]} /></mesh>
            <mesh position={[GEO.X_PRESS, ramY + 0.55, PLATE_Z + 0.35]} material={A.chrome} castShadow><cylinderGeometry args={[0.32, 0.32, 1.1, 24]} /></mesh>
            <mesh position={[GEO.X_PRESS, ramY, PLATE_Z + 0.35]} material={A.chrome} castShadow><cylinderGeometry args={[0.62, 0.62, 0.4, 32]} /></mesh>
          </group>
          {plateNodes}
          <primitive object={A.rims} />
          {A.faces.map((fc, i) => <primitive key={`fc${i}`} object={fc.mesh} />)}
        </ThreeCanvas>
      </div>
      {/* soft depth for the hall behind the header */}
      <div style={{position: 'absolute', inset: 0, backdropFilter: `blur(${4 * k}px)`,
        maskImage: `linear-gradient(to bottom, black 0px, black ${380 * k}px, transparent ${560 * k}px)`,
        WebkitMaskImage: `linear-gradient(to bottom, black 0px, black ${380 * k}px, transparent ${560 * k}px)`}} />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {fairO > 0.01 && <g opacity={fairO}>
          <line x1={fa.x} y1={fa.y} x2={fb.x} y2={fb.y} stroke="rgba(18,50,40,0.6)" strokeWidth={11 * k} strokeLinecap="round" />
          <line x1={fa.x} y1={fa.y} x2={fb.x} y2={fb.y} stroke={CREAM} strokeWidth={5 * k} strokeDasharray={`${22 * k} ${14 * k}`} />
        </g>}
        {ghostO > 0.01 && ghosts.map((g, i) => <g key={i} opacity={ghostO}>
          <line x1={g.a.x} y1={g.a.y} x2={g.b.x} y2={g.b.y} stroke="rgba(18,50,40,0.55)" strokeWidth={10 * k} strokeLinecap="round" />
          <line x1={g.a.x} y1={g.a.y} x2={g.b.x} y2={g.b.y} stroke={GOLD} strokeWidth={(5 + 4 * pulse(t, EV.landed, 0.4)) * k} strokeLinecap="round"
            strokeDasharray={`${12 * k} ${8 * k}`} style={{filter: `drop-shadow(0 0 ${8 * k}px ${GOLD})`}} />
        </g>)}
        {curveD && <g>
          <path d={curveD} fill="none" stroke="rgba(30,20,5,0.45)" strokeWidth={16 * k} strokeLinecap="round" strokeLinejoin="round" />
          <path d={curveD} fill="none" stroke={GOLD} strokeWidth={(9 + 5 * pulse(t, EV.payoff, 0.5)) * k} strokeLinecap="round" strokeLinejoin="round"
            style={{filter: `drop-shadow(0 0 ${(14 + 26 * pulse(t, EV.payoff, 0.6)) * k}px ${GOLD})`}} />
        </g>}
      </svg>
      {fairO > 0.01 && <div style={{position: 'absolute', left: fb.x - 520 * k, top: fb.y - 80 * k, width: 510 * k, textAlign: 'right', opacity: fairO, whiteSpace: 'nowrap',
        fontFamily: LABEL_FONT, fontWeight: 700, fontSize: 62 * k, color: CREAM, textShadow: `0 ${3 * k}px ${12 * k}px rgba(10,30,24,0.95), 0 0 ${24 * k}px rgba(10,30,24,0.7)`}}>FAIR SHARE</div>}
      {lab && <div style={{position: 'absolute', left: (lab.text.startsWith('SAME') ? 105 : lab.text.startsWith('2,778') ? 20 : 50) * k, width: 870 * k, top: 880 * k, display: 'flex', justifyContent: 'center', opacity: lab.o}}>
        <div style={{fontFamily: LABEL_FONT, fontWeight: 700, fontSize: 64 * k, color: CREAM, background: INKGREEN, padding: `${10 * k}px ${26 * k}px`, borderRadius: 14 * k,
          transform: `translateY(${10 * (1 - lab.o) * k}px)`, whiteSpace: 'nowrap', letterSpacing: 1 * k}}>{lab.text}</div>
      </div>}
      {(() => { const pp = project(v3(GEO.X_PRESS, GEO.Y_PLATE, PLATE_Z + 0.4), cam, W, H); const o = Math.max(0, ...PL.ex.map((e) => pulse(t, e.tp, 0.09) * (t >= e.tp ? 1 : 0)));
        return o > 0.01 ? <div style={{position: 'absolute', left: pp.x - 140 * k, top: pp.y - 140 * k, width: 280 * k, height: 280 * k, borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(255,240,200,0.95), rgba(255,200,90,0.35) 35%, transparent 70%)', opacity: o, mixBlendMode: 'screen'}} /> : null; })()}
      {/* payoff bloom, vignette (no frame-0 flash: the loop is seamless) */}
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 18% 62%, ${GOLD}aa, transparent 50%)`,
        opacity: 0.55 * pulse(t, EV.payoff, 0.5) + 0.18 * blaze, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 48% 55%, transparent 52%, rgba(40,34,24,0.38) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Daylight through the hall windows (behind, upper left): warm key with soft shadows toward the camera, cool fill. */
const Sun: React.FC = () => {
  const l = React.useMemo(() => {
    const d = new THREE.DirectionalLight('#FFE2B8', 3.2);
    d.position.set(-22, 40, -18); d.castShadow = true;
    d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0003; d.shadow.normalBias = 0.03; d.shadow.radius = 4;
    const c = d.shadow.camera as THREE.OrthographicCamera; c.left = -22; c.right = 22; c.top = 30; c.bottom = -10; c.near = 1; c.far = 120;
    return d;
  }, []);
  return <><primitive object={l} /><primitive object={l.target} /><directionalLight color="#DCE8FF" intensity={0.9} position={[8, 12, 30]} /></>;
};
