/** minus_twelfth reel hero (vertical 1080x1920): "New cup order: same level?" (REELS_PLANS #61, planned blind 2026-12-24).
 * A sunlit café juice bar (look juice_bar): two glass juice dispensers on oak risers, each fed by an endless queue of
 * ever-smaller cups running back along the counter (cup k holds 1/k of a cup). Odd k: FULL cups, poured in at the top;
 * even k: EMPTY cups, filled at the spigot (juice out). L takes them in turn, R as full, empty, empty (its cups hop into
 * that order at frame 0). Eight cups on the beat, then a fast-forward to a million: L settles at ln 2, R at exactly half
 * (a mint ghost of R's column stacks onto itself up to L's line). Then a pull-back: two more jars slide in with target
 * lines; their queues hop into the greedy order and the same cups land on each line (Riemann). Levels are baked in
 * reel/make_spec.py -> data/minus_twelfth_reel.json (true running totals); times from the events.
 * World units: a jar's level rises 1.0 per cup; counter top y = 0; the camera looks toward -z. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, Rig, project, rng} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Env, canvasTex} from './pizza_table';
import D from './data/minus_twelfth_reel.json';

type JarId = 'L' | 'R' | 'G1' | 'G2';
const JUICE = '#FF9A1F', MINT = '#3FE0C5', INK = '#FFFFFF', BG = '#EFE6D6';
const HEAD_FONT = "'Rockwell Extra Bold', Rockwell, Georgia, serif";
const FPS = D.fps, CAP = D.cap;
const RO = 0.43, RI = 0.40, BASE = 0.06, JAR_H = CAP + 0.18;      // jar outer/inner radius, glass base, wall height
const RH = 0.8, RP = 0.455;                                       // oak pedestal height / radius
const LIQ0 = RH + BASE;                                           // the liquid's floor
const RIM = LIQ0 + JAR_H - BASE;
const NOZ = {y: RH + 0.06, z: 0.98};                              // spigot nozzle tip (relative to the jar)
const CUP_R1 = 0.535, CUP_H = 1.7;                                // cup 1: top radius 0.48, height 1.7 r (holds one jar-cup)
const ZHEAD = 0.98;                                               // queue head and the spigot spot, z
const X_LR = 0.64, X_G = 1.52, X_LR2 = 0.505;   // phase 2: the row closes up (jars 1.01 apart)

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// ---------- the queues: denominators in pour order ----------
const oneTwo = (k: number) => { const j = Math.floor((k - 1) / 3) + 1, m = (k - 1) % 3; return m === 0 ? 2 * j - 1 : m === 1 ? 4 * j - 2 : 4 * j; };
const gwin = D.gwin as Record<string, Record<string, number[]>>;
const gden = D.gden as Record<string, number[]>;
const denOf = (id: JarId, k: number, f: number): number => {
  if (id === 'L') return k;
  if (id === 'R') return oneTwo(k);
  if (k <= gden[id].length) return gden[id][k - 1];
  const w = gwin[id][String(f)];
  if (w) { const h0 = Math.ceil((D.head as Record<string, number[]>)[id][f]); const i = k - h0; if (i >= 0 && i < w.length) return w[i]; }
  return k % 2 === 0 ? k : k + 1;                                // beyond the stored window: sub-pixel dust, kind only
};
const cupR = (d: number) => CUP_R1 * Math.pow(d, -1 / 3);
const gap = (a: number, b: number) => cupR(a) + cupR(b) + 0.05;

type Jar = {id: JarId; x: number; side: number};
const JARS: Jar[] = [{id: 'L', x: -X_LR, side: -1}, {id: 'R', x: X_LR, side: 1}, {id: 'G1', x: -X_G, side: -1}, {id: 'G2', x: X_G, side: 1}];
const qx = (j: Jar) => j.x + j.side * 1.0;                       // the queue line, outside the riser

// ---------- textures ----------
const useTerrazzo = () => React.useMemo(() => {
  const t = canvasTex(2048, 2048, (g, r) => {
    g.fillStyle = '#DCCDB4'; g.fillRect(0, 0, 2048, 2048);
    for (let i = 0; i < 26000; i++) {
      const x = r() * 2048, y = r() * 2048, s = 1.5 + r() ** 3 * 16;
      const c = r();
      g.fillStyle = c < 0.35 ? `hsl(28,${20 + r() * 20}%,${62 + r() * 18}%)` : c < 0.6 ? `hsl(200,8%,${55 + r() * 25}%)`
        : c < 0.75 ? `hsl(14,45%,${55 + r() * 15}%)` : `hsl(40,15%,${80 + r() * 12}%)`;
      g.beginPath(); g.ellipse(x, y, s, s * (0.5 + r() * 0.5), r() * 3, 0, Math.PI * 2); g.fill();
    }
  }, 11);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(5, 5);
  return t;
}, []);
const useWall = () => React.useMemo(() => canvasTex(4096, 2048, (g, r) => {
  // white glazed tiles (offset rows), soft grout, a big window on the left; morning light falls across the tiles
  g.fillStyle = '#F4EFE6'; g.fillRect(0, 0, 4096, 2048);
  const tw = 96, th = 48;
  for (let row = 0; row * th < 2048; row++) {
    for (let col = -1; col * tw < 4096; col++) {
      const x = col * tw + (row % 2) * tw / 2, y = row * th;
      const l = 93 + r() * 4;
      g.fillStyle = `hsl(40,${18 + r() * 10}%,${l}%)`; g.fillRect(x + 2, y + 2, tw - 4, th - 4);
      const gr = g.createLinearGradient(x, y, x, y + th); gr.addColorStop(0, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(0,0,0,0.04)');
      g.fillStyle = gr; g.fillRect(x + 2, y + 2, tw - 4, th - 4);
    }
  }
  // window: bright sky, mullions
  const wx = 380, wy = 260, ww = 1250, wh = 1100;
  const sky = g.createLinearGradient(0, wy, 0, wy + wh); sky.addColorStop(0, '#CFE6F7'); sky.addColorStop(1, '#FFF6E6');
  g.fillStyle = sky; g.fillRect(wx, wy, ww, wh);
  g.fillStyle = 'rgba(120,150,110,0.35)';
  for (let i = 0; i < 40; i++) { g.beginPath(); g.ellipse(wx + r() * ww, wy + wh * (0.75 + r() * 0.3), 60 + r() * 120, 40 + r() * 80, 0, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = '#E9E1D2';
  for (let i = 0; i <= 3; i++) g.fillRect(wx + i * (ww / 3) - 14, wy, 28, wh);
  for (let i = 0; i <= 2; i++) g.fillRect(wx, wy + i * (wh / 2) - 14, ww, 28);
  // sun patches thrown across the tiles to the right (window light, warm)
  g.globalCompositeOperation = 'screen';
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) {
    const x0 = 1900 + i * 520, y0 = 520 + j * 520;
    const gr = g.createRadialGradient(x0 + 220, y0 + 220, 30, x0 + 220, y0 + 220, 420);
    gr.addColorStop(0, 'rgba(255,214,150,0.55)'); gr.addColorStop(1, 'rgba(255,214,150,0)');
    g.fillStyle = gr; g.fillRect(x0 - 200, y0 - 200, 840, 840);
  }
  g.globalCompositeOperation = 'source-over';
}, 23), []);
const useOak = () => React.useMemo(() => canvasTex(1024, 1024, (g, r) => {
  g.fillStyle = '#C89A63'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 260; i++) {
    const y = r() * 1024, a = 0.05 + r() * 0.12;
    g.strokeStyle = r() < 0.5 ? `rgba(110,70,35,${a})` : `rgba(240,205,150,${a})`; g.lineWidth = 1 + r() * 4;
    g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (r() - 0.5) * 3);
    g.stroke();
  }
}, 31), []);

const juiceTex = (() => {
  if (typeof document === 'undefined') return null;
  return canvasTex(16, 512, (g) => {
    const gr = g.createLinearGradient(0, 512, 0, 0);          // canvas y down = texture v up: bottom deep, top bright
    gr.addColorStop(0, '#D25A06'); gr.addColorStop(0.55, '#F58A14'); gr.addColorStop(0.92, '#FFA22E'); gr.addColorStop(1, '#FFC055');
    g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
  }, 1);
})();
// ---------- materials ----------
const useMats = () => React.useMemo(() => ({
  glass: new THREE.MeshPhysicalMaterial({color: '#EAF6F4', metalness: 0, roughness: 0.03, clearcoat: 1, clearcoatRoughness: 0.02,
    transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 2.4, ior: 1.5}),
  edge: new THREE.MeshBasicMaterial({color: '#5F7A76', transparent: true, opacity: 0.34, depthWrite: false, side: THREE.BackSide}),
  rim: new THREE.MeshPhysicalMaterial({color: '#F4FFFC', roughness: 0.03, clearcoat: 1, transparent: true, opacity: 0.8, depthWrite: false, envMapIntensity: 2.5}),
  juice: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', map: juiceTex, roughness: 0.07, clearcoat: 1, clearcoatRoughness: 0.04,
    emissive: '#FF6A00', emissiveIntensity: 0.06, envMapIntensity: 1.6, sheen: 0.4, sheenColor: new THREE.Color('#FFD08A')}),
  juiceTop: new THREE.MeshPhysicalMaterial({color: '#FFA436', roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, emissive: '#FF7A10',
    emissiveIntensity: 0.12, envMapIntensity: 2.2}),
  menis: new THREE.MeshBasicMaterial({color: '#FFE2A6', toneMapped: false, transparent: true, opacity: 0.85}),
  hl: new THREE.MeshBasicMaterial({color: '#FFFFFF', toneMapped: false, transparent: true, opacity: 0.13, depthWrite: false, blending: THREE.AdditiveBlending}),
  stream: new THREE.MeshPhysicalMaterial({color: '#FFB142', roughness: 0.1, clearcoat: 0.6, emissive: '#FF6A00', emissiveIntensity: 0.3}),
  chrome: new THREE.MeshStandardMaterial({color: '#F2F2F2', metalness: 1, roughness: 0.12}),
  oakTop: new THREE.MeshStandardMaterial({color: '#7A4E2A', roughness: 0.45}),
  mint: new THREE.MeshBasicMaterial({color: MINT, toneMapped: false, transparent: true, depthWrite: false}),
  mintGlow: new THREE.MeshBasicMaterial({color: MINT, toneMapped: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}),
  ghost: new THREE.MeshBasicMaterial({color: MINT, toneMapped: false, transparent: true, depthWrite: false}),
}), []);
type Mats = ReturnType<typeof useMats>;

// ---------- geometry ----------
const cupGeo = (() => {
  const P = [[0, 0.0], [0.8, 0.0], [0.86, 0.05], [1.0, CUP_H], [0.95, CUP_H + 0.025], [0.9, CUP_H], [0.76, 0.18], [0, 0.18]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  return new THREE.LatheGeometry(P, 48);
})();
const cupJuiceGeo = (() => { const g = new THREE.CylinderGeometry(0.9, 0.79, 1, 40); g.translate(0, 0.5, 0); return g; })();   // unit tall, base at 0
const SEG = 72, RINGS = 10;
/** A liquid column whose top follows a surface function (slosh + ripple). */
const makeColumn = () => {
  const side = new THREE.CylinderGeometry(RI - 0.004, RI - 0.004, 1, SEG, 1, true);
  const top = new THREE.RingGeometry(0.0001, RI - 0.004, SEG, RINGS); top.rotateX(-Math.PI / 2);
  return {side, top, side0: Float32Array.from(side.attributes.position.array), top0: Float32Array.from(top.attributes.position.array)};
};
type Surf = (x: number, z: number) => number;
const shapeColumn = (c: ReturnType<typeof makeColumn>, h: number, surf: Surf) => {
  const sp = c.side.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < sp.count; i++) {
    const x = c.side0[3 * i], y0 = c.side0[3 * i + 1], z = c.side0[3 * i + 2];
    sp.setY(i, y0 > 0 ? h + surf(x, z) : 0);
  }
  sp.needsUpdate = true; c.side.computeBoundingSphere();
  const tp = c.top.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < tp.count; i++) { const x = c.top0[3 * i], z = c.top0[3 * i + 2]; tp.setY(i, h + surf(x, z)); }
  tp.needsUpdate = true; c.top.computeVertexNormals(); c.top.computeBoundingSphere();
};

/** A juice stream: a tapered tube from a to b. */
const Stream: React.FC<{a: THREE.Vector3; b: THREE.Vector3; r: number; mat: THREE.Material}> = ({a, b, r, mat}) => {
  if (r < 0.002) return null;
  const d = b.clone().sub(a), len = d.length();
  if (len < 1e-3) return null;
  const q = new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), d.clone().normalize());
  return <mesh position={a.clone().add(b).multiplyScalar(0.5)} quaternion={q} material={mat}>
    <cylinderGeometry args={[r, r * 0.8, len, 14, 1, true]} /></mesh>;
};

// ---------- one dispenser ----------
const Dispenser: React.FC<{x: number; level: number; surf: Surf; mats: Mats; oak: THREE.Texture; o: number}> = ({x, level, surf, mats, oak, o}) => {
  const col = React.useMemo(makeColumn, []);
  const h = Math.max(0.0005, level);
  shapeColumn(col, h, surf);
  if (o <= 0.01) return null;
  return (
    <group position={[x, 0, 0]}>
      <mesh position={[0, RH / 2, 0]} castShadow receiveShadow><cylinderGeometry args={[RP, RP + 0.03, RH, 64]} />
        <meshStandardMaterial map={oak} roughness={0.5} /></mesh>
      <mesh position={[0, RH - 0.015, 0]} material={mats.oakTop} receiveShadow><cylinderGeometry args={[RP + 0.015, RP + 0.015, 0.03, 64]} /></mesh>
      {/* liquid */}
      <group position={[0, LIQ0, 0]}>
        <mesh geometry={col.side} material={mats.juice} castShadow />
        <mesh geometry={col.top} material={mats.juiceTop} />
        <mesh position={[0, h + surf(0, 0), 0]} rotation={[Math.PI / 2 + surf(0, 1) - surf(0, 0), 0, -(surf(1, 0) - surf(0, 0))]} material={mats.menis}>
          <torusGeometry args={[RI - 0.012, 0.01, 6, 96]} /></mesh>
      </group>
      {/* studio-style highlight strips on the glass (the window's reflection) */}
      <mesh position={[-RO * 0.55, RH + JAR_H * 0.52, RO * 0.84]} rotation-y={-0.58} material={mats.hl}><planeGeometry args={[0.07, JAR_H * 0.86]} /></mesh>
      <mesh position={[-RO * 0.3, RH + JAR_H * 0.52, RO * 0.96]} rotation-y={-0.3} material={mats.hl} scale={[0.4, 1, 1]}><planeGeometry args={[0.07, JAR_H * 0.8]} /></mesh>

      {/* glass: wall, base, rim, a faint dark back edge so it reads on the bright wall */}
      <mesh position={[0, RH + JAR_H / 2, 0]} material={mats.glass}><cylinderGeometry args={[RO, RO, JAR_H, 96, 1, true]} /></mesh>
      <mesh position={[0, RH + JAR_H / 2, 0]} material={mats.edge} scale={[1.004, 1, 1.004]}><cylinderGeometry args={[RO, RO, JAR_H, 96, 1, true]} /></mesh>
      <mesh position={[0, RH + BASE / 2, 0]} material={mats.rim}><cylinderGeometry args={[RO, RO, BASE, 96]} /></mesh>
      <mesh position={[0, RH + JAR_H, 0]} rotation-x={Math.PI / 2} material={mats.rim}><torusGeometry args={[RO - 0.015, 0.018, 10, 96]} /></mesh>
      {/* spigot */}
      <mesh position={[0, NOZ.y + 0.1, (RO + NOZ.z) / 2]} rotation-x={Math.PI / 2} material={mats.chrome} castShadow><cylinderGeometry args={[0.045, 0.05, NOZ.z - RO, 20]} /></mesh>
      <mesh position={[0, NOZ.y + 0.05, NOZ.z]} material={mats.chrome} castShadow><cylinderGeometry args={[0.04, 0.03, 0.12, 20]} /></mesh>
      <mesh position={[0, NOZ.y + 0.19, RO + 0.3]} rotation-z={0.3} material={mats.chrome} castShadow><boxGeometry args={[0.04, 0.16, 0.05]} /></mesh>
    </group>
  );
};

/** One cup: glass + juice fill (0..1 of its height), base at the origin. */
const Cup: React.FC<{d: number; pos: THREE.Vector3; rotZ?: number; fill: number; o?: number; mats: Mats}> = ({d, pos, rotZ = 0, fill, o = 1, mats}) => {
  const s = cupR(d);
  if (o <= 0.01 || s < 0.004) return null;
  return (
    <group position={pos} rotation-z={rotZ} scale={[s, s, s]}>
      <mesh geometry={cupGeo} material={mats.glass} />
      <mesh geometry={cupGeo} material={mats.edge} />
      {fill > 0.01 && <mesh geometry={cupJuiceGeo} material={mats.juiceTop} position={[0, 0.18, 0]} scale={[1, fill * (CUP_H - 0.2), 1]} castShadow={s > 0.05} />}
    </group>
  );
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
const K0: CP = {look: v3(0.2, 1.85, 0.0), dist: 13.0, az: 84, el: 19, fov: 30};
const K1: CP = {look: v3(0.2, 1.8, 0.0), dist: 12.3, az: 97, el: 18, fov: 30};
const KH: CP = {look: v3(0.12, 1.7, 0.3), dist: 10.2, az: 92, el: 15, fov: 30};
const KR: CP = {look: v3(0.24, 1.15, -0.2), dist: 17.4, az: 90, el: 20, fov: 30};
const KP: CP = {look: v3(0.24, 1.3, 0.0), dist: 16.6, az: 90, el: 17, fov: 30};

type Arr = Record<string, number[]>;
const LEVEL = D.level as Arr, HEADS = D.head as Arr;
const CUPS = D.cups as Record<string, {k: number; d: number; t: number}[]>;

export const MinusTwelfthReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const mats = useMats();
  const terr = useTerrazzo(), wall = useWall(), oak = useOak();
  const f = Math.min(LEVEL.L.length - 1, Math.max(0, Math.round(t * FPS)));

  // ---- camera: a low slider between the jars; a push to the levels at the lock; a pull-back for the row
  let cp = mixCP(K0, K1, smooth(t / v.lock));
  cp = mixCP(cp, KH, smoother((t - v.lock) / (v.half + 0.6 - v.lock)));
  cp = mixCP(cp, KR, smoother((t - v.bet2) / (v.shuf2 - v.bet2)));
  cp = mixCP(cp, KP, smooth((t - v.shuf2) / (v.payoff - v.shuf2)));
  cp = {...cp, dist: cp.dist * (1 - 0.02 * smooth((t - v.payoff) / 3.5)), el: cp.el + 2 * smooth((t - v.payoff) / 3.5)};
  const open = 1 - smoother(t / 1.0);                      // frame 0 already pushing in
  cp = {...cp, dist: cp.dist * (1 + 0.07 * open), el: cp.el + 2 * open};
  const punch = 0.03 * (pulse(t, v.half, 0.22) * smooth((t - v.half + 0.04) / 0.04) + pulse(t, v.payoff, 0.22) * smooth((t - v.payoff + 0.04) / 0.04));
  cp = {...cp, dist: cp.dist * (1 - punch)};
  const cam = camOf(cp);

  // the two new jars slide in from the sides with their queues
  const slideIn = smoother((t - v.bet2 - 0.25) / 1.0);
  const jarX = (j: Jar) => (j.id === 'G1' || j.id === 'G2') ? j.x + j.side * 6 * (1 - slideIn) : lerp(j.x, j.side * X_LR2, slideIn);
  const jarOn = (j: Jar) => (j.id === 'G1' || j.id === 'G2') ? (t > v.bet2 + 0.2 ? 1 : 0) : 1;

  // ---- per jar: slosh surface, queue, transfers, streams
  const scene: React.ReactNode[] = [];
  const overlays: {x: number; y: number; text: string; o: number}[] = [];
  const ringData: {j: Jar; y: number; o: number; flash: number}[] = [];
  for (const j of JARS) {
    if (!jarOn(j)) continue;
    const X = jarX(j), dx = X - j.x;
    const lv = LEVEL[j.id][f];
    const head = HEADS[j.id][f];
    const cups = CUPS[j.id];
    const phase2 = j.id === 'G1' || j.id === 'G2';
    const Dur = (D.D as Record<string, number>)[j.id];
    const appr = phase2 ? 0.15 : 0.3, exitT = phase2 ? 0.2 : 0.35;
    const [ff0, ff1] = (D.ff as Record<string, number[]>)[j.id];
    const inFF = t >= ff0 && t < ff1;

    // slosh: each explicit cup kicks a damped tilt; the fast-forward keeps a small shiver that dies as the cups shrink
    let tiltX = 0, tiltZ = 0;
    const rip: {t0: number; a: number; x: number}[] = [];
    for (const c of cups) {
      if (t < c.t) continue;
      const dt = t - c.t, vol = 1 / c.d, pour = c.d % 2 === 1;
      const a = 0.16 * vol * Math.exp(-dt / 0.55) * Math.sin(2 * Math.PI * 1.7 * dt);
      tiltX += (pour ? -j.side : 0.25) * a; tiltZ += (pour ? 0.2 : 0.8) * a;
      if (pour) rip.push({t0: c.t, a: 0.035 * Math.sqrt(vol), x: j.side * 0.22});
    }
    if (t >= ff0) {
      const amp = 0.05 / Math.sqrt(Math.max(1, head)) * (t < ff1 ? 1 : Math.exp(-(t - ff1) / 0.3));
      tiltX += amp * Math.sin(t * 23.0 + j.x); tiltZ += amp * Math.cos(t * 19.0 + j.x * 2);
    }
    const surf: Surf = (x, z) => {
      let y = tiltX * x + tiltZ * z;
      for (const r of rip) {
        const dt = t - r.t0; if (dt > 1.6) continue;
        const rr = Math.hypot(x - r.x, z);
        y += r.a * Math.exp(-dt / 0.5) * Math.sin(16 * rr - 20 * dt) * Math.exp(-rr * 1.5) * smooth((dt * 20 - rr * 16 + 3) / 3);
      }
      return y;
    };
    scene.push(<Dispenser key={`jar${j.id}`} x={X} level={lv} surf={surf} mats={mats} oak={oak} o={1} />);
    const levelY = LIQ0 + lv;
    if (j.id === 'L') {                                       // the rules, where they happen: juice IN at the top, OUT at the spigot
      const o = smooth((t - 1.75) / 0.25) * (1 - smooth((t - 3.75) / 0.25));
      if (o > 0.01) {
        const a = project(v3(X + 0.12, RIM + 0.5, 0.2), cam, W, H), b = project(v3(X + 0.62, 0.5, ZHEAD + 0.15), cam, W, H);
        overlays.push({x: a.x, y: a.y, text: 'IN', o}, {x: b.x, y: b.y, text: 'OUT', o});
      }
    }

    // which cups have left the queue: explicit cups leave at t_k - approach (eased); the fast-forward uses the head
    // hq = n + e: cups 1..n have gone, cup n + 1 is in transit (e = how far the queue has slid up behind it)
    let hq: number;
    if (t >= ff0) hq = Math.max(0, head - 1);
    else {
      hq = j.id === 'L' || j.id === 'R' ? 1 : 0;
      for (const c of cups) hq += smooth((t - (c.t - appr)) / 0.22);
    }
    // the shuffle: R hops at frame 0 (-0.3 .. 1.0), G1/G2 at shuf2; positions in the plain order -> the new order
    const hopT0 = phase2 ? v.shuf2 : -0.3, hopDur = 1.2;
    const hopping = j.id !== 'L' && t < hopT0 + hopDur + 0.5;
    const n0 = Math.floor(hq);
    const e = hq - n0;
    const QN = phase2 && t < v.go2 ? 30 : 34;
    // queue positions (z) for the new order from the head
    const zNew: Record<number, number> = {};
    {
      let z = ZHEAD, prev = -1;
      const moving = e > 1e-4;
      const first = moving ? n0 + 2 : n0 + 1;
      for (let kk = first; kk < first + QN; kk++) {
        const d = denOf(j.id, kk, f);
        if (kk === first) z = moving ? ZHEAD - (1 - e) * gap(denOf(j.id, n0 + 1, f), d) : ZHEAD;
        else z -= gap(prev, d);
        zNew[d] = z; prev = d;
        if (z < -12.5) break;
      }
    }
    // plain-order positions (before the hop): denominators in order from the same head
    const zOld: Record<number, number> = {};
    if (hopping) {
      let z = ZHEAD, prev = -1;
      const start = phase2 ? 1 : 2;
      for (let d = start; d < start + QN + 12; d++) {
        if (d !== start) z -= gap(prev, d);
        zOld[d] = z; prev = d;
        if (z < -12.5) break;
      }
    }
    const QX = qx(j) + dx;
    for (const key of Object.keys(zNew)) {
      const d = Number(key);
      let pos = v3(QX, 0, zNew[d]);
      if (hopping && zOld[d] !== undefined) {
        const slot = Object.keys(zNew).indexOf(key);
        const u = smoother((t - hopT0 - 0.03 * slot) / 0.5);
        const from = v3(QX, 0, zOld[d]);
        pos = from.lerp(pos, u);
        pos.y += (0.6 + 0.5 * cupR(d)) * 4 * u * (1 - u) * (zOld[d] !== zNew[d] ? 1 : 0);
        pos.x += j.side * 0.18 * 4 * u * (1 - u) * (zOld[d] !== zNew[d] ? (d % 2 ? 1 : -1) : 0);
      }
      scene.push(<Cup key={`q${j.id}${d}`} d={d} pos={pos} fill={d % 2 === 1 ? 0.85 : 0} mats={mats} />);
      // IN / OUT pins on L's first full and first empty cup

    }

    // explicit transfers (and, in the fast-forward, the head cup strobing through its pose)
    const actives: {d: number; u0: number; u1: number; u2: number}[] = [];
    for (const c of cups) {
      if (t < c.t - appr || t > c.t + Dur + exitT) continue;
      actives.push({d: c.d, u0: smoother((t - (c.t - appr)) / appr), u1: clamp01((t - c.t) / Dur), u2: smooth((t - c.t - Dur) / exitT)});
    }
    if (inFF) {
      const kk = Math.floor(head);
      actives.push({d: denOf(j.id, kk, f), u0: 1, u1: head - kk, u2: 0});
    }
    for (const a of actives) {
      const r = cupR(a.d), h = CUP_H * r, pour = a.d % 2 === 1;
      const startP = v3(QX, 0, ZHEAD);
      if (pour) {
        const pivot = v3(X + j.side * (0.25 + 0.95 * h), RIM + 0.2 + 0.32 * h, 0);
        const exitP = pivot.clone().add(v3(j.side * 1.4, 1.6, 0.4));
        let pos = startP.clone().lerp(pivot, a.u0); pos.y += 0.8 * 4 * a.u0 * (1 - a.u0) * (1 - a.u2);
        if (a.u2 > 0) pos = pivot.clone().lerp(exitP, a.u2);
        const tilt = smooth(a.u0 * 1.2 - 0.2) * (1 - smooth(a.u2 * 2));
        const rot = j.side * 1.9 * tilt;
        const fill = 0.85 * (1 - smooth(a.u1));
        scene.push(<Cup key={`a${j.id}${a.d}`} d={a.d} pos={pos} rotZ={rot} fill={fill} o={1 - a.u2} mats={mats} />);
        if (a.u1 > 0 && a.u1 < 1 && a.u0 >= 1) {
          const lip = pos.clone().add(v3(-Math.sin(rot) * h, Math.cos(rot) * h, 0));
          const sr = 0.07 * Math.sqrt(1 / a.d) * Math.sin(Math.PI * Math.min(1, a.u1 * 1.15)) ** 0.5;
          scene.push(<Stream key={`s${j.id}${a.d}`} a={lip} b={v3(X + j.side * 0.2, levelY, 0)} r={sr} mat={mats.stream} />);
        }
      } else {
        const under = v3(X, 0, ZHEAD);
        const exitP = v3(X + j.side * 0.5, 0, 2.6);
        let pos = startP.clone().lerp(under, a.u0);
        if (a.u2 > 0) pos = under.clone().lerp(exitP, a.u2);
        const fill = 0.85 * smooth(a.u1);
        scene.push(<Cup key={`a${j.id}${a.d}`} d={a.d} pos={pos} fill={fill} o={1 - a.u2} mats={mats} />);
        if (a.u1 > 0 && a.u1 < 1 && a.u0 >= 1) {
          const sr = 0.045 * Math.sqrt(2 / a.d) * Math.sin(Math.PI * Math.min(1, a.u1 * 1.1)) ** 0.5;
          scene.push(<Stream key={`s${j.id}${a.d}`} a={v3(X, NOZ.y, NOZ.z)} b={v3(X, 0.18 * r + fill * (CUP_H - 0.2) * r, ZHEAD)} r={sr} mat={mats.stream} />);
        }
      }
    }

    // target / result lines (mint rings): L and R at the half payoff, G1/G2 from 'rings'
    if (!phase2) {
      const o = smooth((t - v.half) / 0.3);
      if (o > 0.01) ringData.push({j: {...j, x: X}, y: levelY, o, flash: pulse(t, v.half, 0.35) + pulse(t, v.payoff, 0.4)});
    } else {
      const tg = (D.targets as Record<string, number>)[j.id], lk = (D.lock as Record<string, number>)[j.id];
      const o = smooth((t - v.rings - (j.id === 'G2' ? 0.25 : 0)) / 0.25);
      if (o > 0.01) ringData.push({j: {...j, x: X}, y: LIQ0 + tg, o, flash: pulse(t, v.rings + (j.id === 'G2' ? 0.25 : 0), 0.3) + 2.0 * pulse(t, lk, 0.45) + 1.2 * pulse(t, v.payoff, 0.5) + (t > lk ? 0.35 : 0)});
    }
  }

  // ---- the half proof: a mint ghost of R's column rises and stacks on top of itself, up to L's line
  const ghostIn = smoother((t - v.ghost) / 0.7), ghostOut = 1 - smooth((t - v.bet2) / 0.4);
  const lvR = LEVEL.R[f], lvL = LEVEL.L[f];
  mats.ghost.opacity = 0.38 * ghostOut * smooth((t - v.ghost) / 0.15);
  mats.mint.opacity = ghostOut * smooth((t - v.ghost) / 0.15);
  const ghost = ghostIn > 0.001 && ghostOut > 0.01 ? (
    <mesh position={[X_LR, LIQ0 + lvR * (0.5 + ghostIn) , 0]} material={mats.ghost}>
      <cylinderGeometry args={[RI - 0.004, RI - 0.004, lvR, 64]} />
      {[-0.5, 0.5].map((q) => <mesh key={q} position={[0, q * lvR, 0]} rotation-x={Math.PI / 2} material={mats.mint}>
        <torusGeometry args={[RI - 0.004, 0.012, 6, 96]} /></mesh>)}</mesh>) : null;
  const dashO = 0.9 * smooth((t - v.ghost - 0.2) / 0.3) * ghostOut;

  // ---- overlays: projected lines and labels
  const ringsSvg = ringData.map(({j, y, o, flash}, i) => {
    const a = project(v3(j.x - RO - 0.08, y, 0), cam, W, H), b = project(v3(j.x + RO + 0.08, y, 0), cam, W, H);
    const fl = Math.min(1.5, flash);
    return <g key={i} opacity={o}>
      <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="rgba(10,40,36,0.55)" strokeWidth={14 * k} strokeLinecap="round" />
      <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={MINT} strokeWidth={(7 + 5 * fl) * k} strokeLinecap="round"
        style={{filter: `drop-shadow(0 0 ${(10 + 26 * fl) * k}px ${MINT})`}} />
    </g>;
  });
  const dL = project(v3(-X_LR + RO + 0.1, LIQ0 + lvL, 0), cam, W, H), dR = project(v3(X_LR - RO - 0.1, LIQ0 + lvL, 0), cam, W, H);
  const ffO = Math.max(...JARS.map((j) => { const [a, b] = (D.ff as Record<string, number[]>)[j.id]; return smooth((t - a) / 0.2) * (1 - smooth((t - b) / 0.2)); }));
  const sunO = 1;

  return (
    <AbsoluteFill style={{background: BG}}>
      <div style={{position: 'absolute', inset: 0, filter: 'contrast(1.14) saturate(1.12) brightness(0.98)'}}>
      <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.92}}>
        <color attach="background" args={[BG]} />
        <Env intensity={0.42} />
        <Rig cam={cam} />
        <Sun o={sunO} />
        <hemisphereLight args={['#EAF3FF', '#9C7650', 0.32]} />
        <mesh rotation-x={-Math.PI / 2} position={[0, 0, -5]} receiveShadow><planeGeometry args={[40, 26]} />
          <meshStandardMaterial map={terr} roughness={0.32} metalness={0} envMapIntensity={0.45} /></mesh>
        <mesh position={[0, 6.5, -15]}><planeGeometry args={[46, 23]} /><meshBasicMaterial map={wall} color="#D8CDBD" toneMapped={false} /></mesh>
        {scene}
        {ghost}
      </ThreeCanvas>
      </div>
      {/* soft depth: the far counter and the wall fall out of focus (the header sits over them) */}
      <div style={{position: 'absolute', inset: 0, backdropFilter: `blur(${5 * k}px)`,
        maskImage: `linear-gradient(to bottom, black 0px, black ${300 * k}px, transparent ${560 * k}px)`,
        WebkitMaskImage: `linear-gradient(to bottom, black 0px, black ${300 * k}px, transparent ${560 * k}px)`}} />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {ringsSvg}
        {dashO > 0.01 && <line x1={dL.x} y1={dL.y} x2={dR.x} y2={dR.y} stroke={MINT} strokeWidth={5 * k} strokeDasharray={`${16 * k} ${12 * k}`} opacity={dashO} />}
      </svg>
      {overlays.map((q, i) => (
        <div key={i} style={{position: 'absolute', left: q.x, top: q.y, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * q.o})`, opacity: q.o,
          fontFamily: HEAD_FONT, fontSize: 64 * k, color: INK, padding: `${4 * k}px ${18 * k}px`, borderRadius: 14 * k,
          background: q.text === 'IN' ? 'rgba(214,104,0,0.82)' : 'rgba(46,28,16,0.72)', whiteSpace: 'nowrap'}}>{q.text}</div>
      ))}
      {ffO > 0.01 && <div style={{position: 'absolute', left: 50 * k, width: 870 * k, top: 1440 * k, textAlign: 'center', opacity: ffO,
        fontFamily: "'Segoe UI Semibold', 'Segoe UI', sans-serif", fontWeight: 600, fontSize: 46 * k, letterSpacing: 6 * k, color: INK,
        textShadow: `0 ${2 * k}px ${10 * k}px rgba(40,20,5,0.8)`}}>▶▶ FAST-FORWARD</div>}
      {/* frame-0 hit, payoff blooms, soft vignette, calm bands for the Shorts UI */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(255,245,225,0.5), transparent 62%)',
        opacity: pulse(t, 0, 0.12) * 0.5, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 58%, ${MINT}88, transparent 55%)`,
        opacity: 0.45 * (pulse(t, v.half, 0.35) + pulse(t, v.payoff, 0.4)), mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 48% 55%, transparent 50%, rgba(60,36,16,0.42) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1460 * k, bottom: 0,
        background: 'linear-gradient(to bottom, rgba(60,40,20,0) 0%, rgba(60,40,20,0.18) 60%, rgba(60,40,20,0.3) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Morning sun from the window (left, behind): warm key with soft shadows that fall toward the camera. */
const Sun: React.FC<{o: number}> = ({o}) => {
  const l = React.useMemo(() => {
    const d = new THREE.DirectionalLight('#FFDDB0', 3.8);
    d.position.set(-7, 10, -6); d.castShadow = true;
    d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0003; d.shadow.normalBias = 0.02; d.shadow.radius = 5;
    const c = d.shadow.camera as THREE.OrthographicCamera; c.left = -8; c.right = 8; c.top = 8; c.bottom = -8; c.near = 1; c.far = 40;
    return d;
  }, []);
  l.intensity = 3.8 * o;
  return <><primitive object={l} /><primitive object={l.target} /><directionalLight color="#DDEBFF" intensity={0.5} position={[6, 5, 8]} /></>;
};

void rng; void hash;
