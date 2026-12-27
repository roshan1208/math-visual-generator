/** pizza_size: the 3D hero. One dark walnut table under a warm pendant lamp, a navy night window behind; two 12-inch
 * pizzas (left) and one 18-inch (right), procedural and photoreal (glossy mottled cheese, sauce edge, cupped
 * pepperoni, basil, charred puffy rim, soft steam). Look preset core/looks/late_order.json.
 *
 * World units are INCHES. Table top is y = 0. Screen layout matches the 2D Manim table (scene.py LAYOUT, s = 0.27 Manim
 * units per inch): Manim (x, y) -> three (X = x / s, Z = -y / s). TOP (az 90, el 89.5, fov 30, dist 55.3) frames the
 * Manim frame exactly, so the hard cuts at count:Cut and ending:Back are match cuts.
 *
 * modes: open (0 -> count:Cut: hook + bet), crust (close-up of a rim), ending (top view -> opening angle, callback),
 * plates for the 2D scene: table_top (empty table, TOP, props.over x wider), pizza_top (hero pizza #which alone, transparent, TOP).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Cam, Rig, ShotProps, cue, project, rng, useT} from '../lib';
import D from './data/pizza_size.json';

const S = 0.27;                                       // Manim units per inch (scene.py)
const Y2 = 0.25;                                      // Manim y of the pizza row
export const PIZZAS: {d: number; x: number; seed: number}[] = [
  {d: 12, x: -5.15, seed: 11}, {d: 12, x: -1.75, seed: 23}, {d: 18, x: 3.75, seed: 37}];
const at3 = (x: number, y: number, h = 0) => new THREE.Vector3(x / S, h, -y / S);
const SERIF = "Constantia, Georgia, serif", SANS_F = "Corbel, 'Segoe UI', sans-serif";

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.4) => smooth((t - a) / f) * (1 - smooth((t - b) / f));

// ---------- camera ----------
type CP = {look: THREE.Vector3; dist: number; az: number; el: number; fov: number};
const camOf = (k: CP): Cam => {
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(k.dist).add(k.look),
    look: k.look.clone(), fov: k.fov};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({
  look: a.look.clone().lerp(b.look, k), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
export const TOP: CP = {look: new THREE.Vector3(0, 0, 0), dist: 4 / S / Math.tan(15 * Math.PI / 180), az: 90, el: 89.5, fov: 30};
/** The opening / thumbnail framing: big pizza vs two small, from the diner's side of the table. */
const HERO: CP = {look: new THREE.Vector3(-2.5, 0, 1.5), dist: 50, az: 90, el: 29, fov: 34};

// ---------- textures (seeded canvases) ----------
export const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D, r: () => number) => void, seed: number, srgb = true) => {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  draw(cv.getContext('2d')!, rng(seed));
  const t = new THREE.CanvasTexture(cv); t.anisotropy = 16;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
export const useWalnut = () => React.useMemo(() => {
  const t = canvasTex(2048, 2048, (g, r) => {
    const rows = 7, ph = 2048 / rows;
    for (let k = 0; k < rows; k++) {
      const l = 15 + r() * 5, hue = 22 + r() * 6;
      g.fillStyle = `hsl(${hue},38%,${l}%)`; g.fillRect(0, k * ph, 2048, ph);
      for (let n = 0; n < 90; n++) {                      // long grain
        const y = k * ph + r() * ph, a = 0.05 + r() * 0.12, dark = r() < 0.6;
        g.strokeStyle = dark ? `rgba(20,10,4,${a})` : `rgba(150,96,52,${a * 0.6})`; g.lineWidth = 0.6 + r() * 2.4;
        g.beginPath(); g.moveTo(0, y);
        const f = 0.002 + r() * 0.004, A = ph * (0.02 + r() * 0.06), p0 = r() * 6;
        for (let x = 0; x <= 2048; x += 32) g.lineTo(x, y + Math.sin(x * f + p0) * A);
        g.stroke();
      }
      g.fillStyle = 'rgba(8,4,2,0.7)'; g.fillRect(0, k * ph, 2048, 3);
    }
  }, 5);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2);
  return t;
}, []);
const cheeseDraw = (g: CanvasRenderingContext2D, r: () => number) => {
  const N = 1024;
  g.fillStyle = '#F2BE4C'; g.fillRect(0, 0, N, N);
  const blob = (x: number, y: number, rad: number, col: string) => {
    const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
  };
  for (let k = 0; k < 520; k++) blob(r() * N, r() * N, 14 + r() * 60, r() < 0.55 ? 'rgba(255,226,140,0.35)' : 'rgba(222,140,46,0.22)');
  for (let k = 0; k < 110; k++) blob(r() * N, r() * N, 5 + r() * 16, 'rgba(176,92,34,0.55)');      // browned blisters
  for (let k = 0; k < 40; k++) blob(r() * N, r() * N, 6 + r() * 22, 'rgba(196,58,28,0.35)');       // sauce showing through
  for (let k = 0; k < 160; k++) blob(r() * N, r() * N, 2 + r() * 5, 'rgba(255,246,210,0.6)');      // oil glints
};
export const useCheese = (seed: number) => React.useMemo(() => ({
  map: canvasTex(1024, 1024, cheeseDraw, seed), bump: canvasTex(1024, 1024, cheeseDraw, seed, false)}), [seed]);
export const useCrustTex = () => React.useMemo(() => canvasTex(2048, 256, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 256);           // v: tube angle; mid band = the top of the rim
  gr.addColorStop(0, '#B87838'); gr.addColorStop(0.35, '#D59A52'); gr.addColorStop(0.5, '#C9853E'); gr.addColorStop(0.7, '#E0AE68');
  gr.addColorStop(1, '#B87838');
  g.fillStyle = gr; g.fillRect(0, 0, 2048, 256);
  for (let k = 0; k < 900; k++) {
    const x = r() * 2048, y = 40 + r() * 170, rad = 2 + r() * 14, dark = r();
    g.fillStyle = dark < 0.2 ? `rgba(40,20,10,${0.5 + r() * 0.4})` : dark < 0.6 ? 'rgba(150,80,30,0.35)' : 'rgba(250,210,150,0.3)';
    g.beginPath(); g.ellipse(x, y, rad * 1.6, rad, 0, 0, Math.PI * 2); g.fill();
  }
}, 77), []);

// ---------- one pizza ----------
export const Pizza: React.FC<{d: number; pos: THREE.Vector3; seed: number}> = ({d, pos, seed}) => {
  const r = d / 2;
  const cheese = useCheese(seed);
  const crust = useCrustTex();
  const mats = React.useMemo(() => ({
    dough: new THREE.MeshStandardMaterial({color: '#C98E4C', roughness: 0.85}),
    sauce: new THREE.MeshStandardMaterial({color: '#8E2414', roughness: 0.4}),
    cheese: new THREE.MeshPhysicalMaterial({map: cheese.map, bumpMap: cheese.bump, bumpScale: 0.6, roughness: 0.42,
      clearcoat: 0.45, clearcoatRoughness: 0.32}),
    crust: new THREE.MeshStandardMaterial({map: crust, bumpMap: crust, bumpScale: 0.5, roughness: 0.78}),
    pep: new THREE.MeshPhysicalMaterial({color: '#9C2A1A', roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.25}),
    pepEdge: new THREE.MeshStandardMaterial({color: '#5E140C', roughness: 0.6}),
    basil: new THREE.MeshPhysicalMaterial({color: '#2E6A27', roughness: 0.45, clearcoat: 0.4, side: THREE.DoubleSide}),
  }), [cheese, crust]);
  const geo = React.useMemo(() => {
    const tor = new THREE.TorusGeometry(r - 0.55, 0.55, 28, 200); tor.rotateX(Math.PI / 2); tor.scale(1, 0.72, 1);
    const pts: [number, number, number][] = [];
    const R = rng(seed);
    const nP = Math.round(d * d / 10.5);
    for (let tries = 0; tries < 4000 && pts.length < nP; tries++) {
      const a = R() * Math.PI * 2, q = Math.sqrt(R()) * (r - 1.9);
      const p: [number, number, number] = [Math.cos(a) * q, Math.sin(a) * q, R() * Math.PI];
      if (pts.every((o) => Math.hypot(o[0] - p[0], o[1] - p[1]) > 1.55)) pts.push(p);
    }
    const leaf = new THREE.Shape(); leaf.moveTo(0, -0.7); leaf.quadraticCurveTo(0.42, -0.1, 0, 0.7); leaf.quadraticCurveTo(-0.42, -0.1, 0, -0.7);
    const leafG = new THREE.ShapeGeometry(leaf, 8); leafG.rotateX(-Math.PI / 2);
    const leaves = Array.from({length: Math.max(3, Math.round(d / 3))}, () => {
      const a = R() * Math.PI * 2, q = Math.sqrt(R()) * (r - 2.2);
      return [Math.cos(a) * q, Math.sin(a) * q, R() * Math.PI * 2, 0.8 + R() * 0.5] as const;
    });
    return {tor, pts, leafG, leaves};
  }, [d, r, seed]);
  return (
    <group position={pos}>
      <mesh position={[0, 0.14, 0]} castShadow receiveShadow material={mats.dough}><cylinderGeometry args={[r - 0.15, r - 0.05, 0.28, 128]} /></mesh>
      <mesh position={[0, 0.3, 0]} rotation-x={-Math.PI / 2} receiveShadow material={mats.sauce}><circleGeometry args={[r - 0.7, 128]} /></mesh>
      <mesh position={[0, 0.34, 0]} rotation-x={-Math.PI / 2} receiveShadow material={mats.cheese}><circleGeometry args={[r - 0.92, 128]} /></mesh>
      <mesh position={[0, 0.36, 0]} castShadow receiveShadow geometry={geo.tor} material={mats.crust} />
      {geo.pts.map(([x, z, a], i) => (
        <group key={i} position={[x, 0.39, z]} rotation-y={a}>
          <mesh castShadow receiveShadow material={mats.pep}><cylinderGeometry args={[0.66, 0.6, 0.07, 40]} /></mesh>
          <mesh position={[0, 0.03, 0]} rotation-x={Math.PI / 2} material={mats.pepEdge}><torusGeometry args={[0.63, 0.04, 8, 40]} /></mesh>
        </group>
      ))}
      {geo.leaves.map(([x, z, a, s], i) => (
        <mesh key={i} geometry={geo.leafG} material={mats.basil} position={[x, 0.45, z]} rotation-y={a} scale={s} castShadow />
      ))}
    </group>
  );
};

/** Soft steam: seeded sprites rising off each pizza (pure function of t). */
let _puff: THREE.Texture | null = null;
export const puffTex = () => {
  if (_puff) return _puff;
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); _puff = new THREE.CanvasTexture(c); return _puff;
};
const Steam: React.FC<{t: number; k: number}> = ({t, k}) => {
  const P = React.useMemo(() => {
    const R = rng(99);
    return PIZZAS.flatMap((pz) => Array.from({length: pz.d === 18 ? 9 : 6}, () => ({
      x: pz.x / S + (R() - 0.5) * pz.d * 0.6, z: -Y2 / S + (R() - 0.5) * pz.d * 0.6, ph: R() * 7, sp: 0.8 + R() * 0.6, sw: R() * 6})));
  }, []);
  if (k <= 0.01) return null;
  return <>{P.map((q, i) => {
    const a = ((t * q.sp * 0.16 + q.ph / 7) % 1);
    const y = 0.8 + a * 9, o = Math.sin(Math.PI * a) * 0.16 * k, s = 2.5 + a * 6;
    return (
      <sprite key={i} position={[q.x + Math.sin(t * 0.7 + q.sw) * a * 1.5, y, q.z]} scale={[s, s, 1]}>
        <spriteMaterial map={puffTex()} color="#FFF4E6" transparent opacity={o} depthWrite={false} />
      </sprite>
    );
  })}</>;
};

export const Env: React.FC<{intensity: number}> = ({intensity}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl); const t = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return t;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = intensity;
  return null;
};

/** The pendant: a warm spot from above (soft pool on the table), navy window fill from behind, faint ICE rim. */
const Lights: React.FC<{lit: number}> = ({lit}) => {
  const spot = React.useMemo(() => {
    const l = new THREE.SpotLight('#FFD9A0', 1, 0, 0.62, 0.85, 0);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0002; l.shadow.normalBias = 0.02; l.shadow.radius = 6;
    l.position.set(-1, 70, 12); l.target.position.set(-1, 0, -1);
    return l;
  }, []);
  spot.target.updateMatrixWorld();
  spot.intensity = 3.4 * lit;
  return (
    <>
      <primitive object={spot} />
      <primitive object={spot.target} />
      <directionalLight color="#7FD8FF" intensity={0.16 * lit} position={[-30, 10, -60]} />
      <hemisphereLight args={['#2B3A58', '#1A0F08', 0.5 * lit]} />
    </>
  );
};

export const useWindowTex = () => React.useMemo(() => canvasTex(2048, 1024, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, '#060B16'); gr.addColorStop(0.75, '#12213A'); gr.addColorStop(1, '#1B2B46');
  g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  for (let k = 0; k < 260; k++) { g.fillStyle = `rgba(230,235,255,${0.15 + r() * 0.5})`; g.fillRect(r() * 2048, r() * 700, 1.5, 1.5); }
  for (let k = 0; k < 70; k++) {                              // far city lights, blurred
    const x = r() * 2048, y = 820 + r() * 200, rad = 3 + r() * 8;
    const gl = g.createRadialGradient(x, y, 0, x, y, rad * 3); gl.addColorStop(0, `rgba(255,${180 + r() * 60},120,0.6)`); gl.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gl; g.fillRect(x - rad * 3, y - rad * 3, rad * 6, rad * 6);
  }
  g.fillStyle = '#05070C'; [0.33, 0.66].forEach((f) => g.fillRect(2048 * f - 14, 0, 28, 1024)); g.fillRect(0, 500, 2048, 22);
}, 3), []);

const RimGlow: React.FC<{pz: typeof PIZZAS[number]; color: string; k: number}> = ({pz, color, k}) => k <= 0.01 ? null : (
  <mesh position={at3(pz.x, Y2, 0.62)} rotation-x={Math.PI / 2}>
    <torusGeometry args={[pz.d / 2 - 0.2, 0.22, 12, 160]} />
    <meshBasicMaterial color={color} transparent opacity={k} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
  </mesh>
);

const Table: React.FC<{cam: Cam; W: number; H: number; t: number; steam: number; lit?: number; glow?: [number, number];
  alpha?: boolean; pizzas?: typeof PIZZAS; bg: string; amber: string; ice: string; table?: boolean}> =
  ({cam, W, H, t, steam, lit = 1, glow = [0, 0], alpha = false, pizzas = PIZZAS, bg, amber, ice, table = true}) => {
  const wood = useWalnut(), win3 = useWindowTex();
  return (
    <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
      gl={{antialias: true, alpha, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
      {!alpha && <color attach="background" args={[bg]} />}
      <Env intensity={0.22 * lit} />
      <Rig cam={cam} />
      <Lights lit={lit} />
      {table && <mesh rotation-x={-Math.PI / 2} receiveShadow><planeGeometry args={[220, 140]} />
        <meshStandardMaterial map={wood} roughness={0.5} metalness={0} /></mesh>}
      {table && <mesh position={[0, 40, -90]}><planeGeometry args={[260, 130]} /><meshBasicMaterial map={win3} toneMapped={false} /></mesh>}
      {pizzas.map((pz) => <Pizza key={pz.seed} d={pz.d} pos={at3(pz.x, Y2)} seed={pz.seed} />)}
      {pizzas === PIZZAS && <RimGlow pz={PIZZAS[2]} color={amber} k={glow[0]} />}
      {pizzas === PIZZAS && [0, 1].map((i) => <RimGlow key={i} pz={PIZZAS[i]} color={ice} k={glow[1]} />)}
      <Steam t={t} k={steam} />
    </ThreeCanvas>
  );
};

const pal = (p: ShotProps) => ({BG: p.palette.BG ?? '#0B0E14', INK: p.palette.INK ?? '#ECE8E1', DIM: p.palette.DIM ?? '#6F7889',
  AMBER: p.palette.AMBER ?? '#FFB13B', ICE: p.palette.ICE ?? '#7FD8FF', ROSE: p.palette.ROSE ?? '#FF5D73'});
const BG3 = '#0A1120';
const shadowTxt = (u: number) => `0 ${2 * u}px ${10 * u}px rgba(0,0,0,0.85), 0 0 ${24 * u}px rgba(0,0,0,0.6)`;
const CapScrim: React.FC = () => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: '28%',
    background: 'linear-gradient(to top, rgba(8,10,16,0.6) 0%, rgba(8,10,16,0.35) 50%, rgba(8,10,16,0) 100%)'}} />
);

/** A measuring tape across pizzas (3D endpoints projected), with a length label above its middle. */
const Tape: React.FC<{a: THREE.Vector3; b: THREE.Vector3; k: number; o: number; color: string; label: string; cam: Cam; W: number; H: number; u: number}> =
  ({a, b, k, o, color, label, cam, W, H, u}) => {
  if (o <= 0.01 || k <= 0) return null;
  const pa = project(a, cam, W, H), pb = project(a.clone().lerp(b, k), cam, W, H);
  return (
    <>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
        <line x1={pa.x} y1={pa.y} x2={pb.x} y2={pb.y} stroke="rgba(0,0,0,0.55)" strokeWidth={13 * u} strokeLinecap="round" />
        <line x1={pa.x} y1={pa.y} x2={pb.x} y2={pb.y} stroke={color} strokeWidth={6 * u} strokeLinecap="round" />
        {[pa, pb].map((q, i) => <line key={i} x1={q.x} y1={q.y - 16 * u} x2={q.x} y2={q.y + 16 * u} stroke={color} strokeWidth={5 * u} />)}
      </svg>
      {k > 0.95 && <div style={{position: 'absolute', left: (pa.x + pb.x) / 2, top: Math.min(pa.y, pb.y) - 70 * u, transform: 'translate(-50%,-50%)',
        fontFamily: SERIF, fontWeight: 700, fontSize: 52 * u, color, opacity: o * smooth((k - 0.95) / 0.05), textShadow: shadowTxt(u)}}>{label}</div>}
    </>
  );
};

// ---------- modes ----------
export const PizzaTable: React.FC<ShotProps> = (p) => {
  const m = p.mode as string;
  if (m === 'crust') return <Crust {...p} />;
  if (m === 'ending') return <Ending {...p} />;
  if (m === 'table_top' || m === 'pizza_top') return <Plate {...p} />;
  return <Open {...p} />;
};

/** Plates for the 2D scene: exact TOP framing; pizza_top = one 12-inch alone on a transparent background, centred. */
const Plate: React.FC<ShotProps> = (p) => {
  const P = pal(p);
  const one = p.mode === 'pizza_top';
  const pz = PIZZAS[Number((p as any).which ?? 0)];   // which hero pizza: shot from TOP (same highlights as the cut), cropped in Python
  const over = Number((p as any).over ?? 1);           // table_top: a wider view from the same camera (margin for 2D camera moves)
  const cam = camOf({...TOP, fov: 2 * Math.atan(over * Math.tan(15 * Math.PI / 180)) * 180 / Math.PI});
  return (
    <AbsoluteFill style={{background: one ? 'transparent' : BG3}}>
      <Table cam={cam} W={p.width} H={p.height} t={0} steam={0} alpha={one} table={!one}
        pizzas={one ? [pz] : []} bg={BG3} amber={P.AMBER} ice={P.ICE} />
    </AbsoluteFill>
  );
};

/** 0 -> count:Cut. Already moving at frame 0: a low glide across the table to the hero framing by ~3 s. "wrong": a
 * glimpse (< 1 s) of the 18-inch's leftover rim squares glowing AMBER. "Twelve plus twelve": an ICE tape runs across
 * the two 12s (24 in), an AMBER one across the 18 (18 in), "12 + 12 = 24 > 18" writes in; a ROSE WRONG stamp lands
 * between "less" and "So". bet: the camera rises; "big" / "smaller" light the rims; "Pause": BIG / TWO SMALL labels;
 * a slow push in the pause; "check": straight down to TOP (the 2D table) for the match cut. */
const Open: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tWrong = c('wrong', 1, 'hook'), tTw = c('Twelve', 1, 'hook'), tFour = c('twenty-four', 1, 'hook'), tEi = c('Eighteen', 1, 'hook');
  const tLess = c('less', 1, 'hook'), tSo = c('So', 1, 'bet'), tBet = c('bet', 1, 'bet'), tBig = c('big', 1, 'bet');
  const tSm = c('smaller', 1, 'bet'), tPause = c('Pause', 1, 'bet'), tGot = c('Got', 1, 'bet'), tCheck = c('check', 1, 'bet');
  const START: CP = {look: at3(PIZZAS[2].x - 1.2, Y2 + 0.3, 0.5), dist: 30, az: 118, el: 11, fov: 32};
  const RISE: CP = {look: new THREE.Vector3(-1, 0, 0), dist: 62, az: 90, el: 56, fov: 34};
  const PUSH: CP = {look: at3(0.9, Y2 - 0.2), dist: 58, az: 90, el: 62, fov: 34};
  let k = mixCP(START, HERO, smoother(t / 3.2));
  k = mixCP(k, RISE, smoother((t - tBet + 0.3) / 2.2));
  k = mixCP(k, PUSH, smooth((t - tPause - 0.4) / Math.max(1, tGot - tPause)));
  k = mixCP(k, TOP, smoother((t - tCheck + 0.25) / Math.max(1, p.dur - tCheck + 0.15)));
  const cam = camOf(k);
  const A = PIZZAS[0], B = PIZZAS[1], C = PIZZAS[2];
  const tapeO = smooth((t - tTw + 0.2) / 0.3) * (1 - smooth((t - tSo - 0.2) / 0.5));
  const eqO = tapeO;
  const stampT = (tLess + tSo) / 2 + 0.2;
  const stamp = smooth((t - stampT) / 0.12);
  const glimpse = win(t, tWrong - 0.15, tWrong + 0.75, 0.12);
  const glowBig = 0.85 * win(t, tBig - 0.1, tCheck, 0.4), glowSm = 0.85 * win(t, tSm - 0.1, tCheck, 0.4);
  const lab = win(t, tPause - 0.2, tCheck - 0.1, 0.35);
  const toLeft = (pz: typeof A) => at3(pz.x - pz.d / 2 * S, Y2 + 0.1, 0.9), toRight = (pz: typeof A) => at3(pz.x + pz.d / 2 * S, Y2 + 0.1, 0.9);
  const cProj = (x: number, y: number) => project(at3(C.x + x * S, Y2 + y * S, 0.75), cam, W, H);
  const labPos = (pz: typeof A, dy: number) => project(at3(pz.x, Y2 - pz.d / 2 * S - dy, 0.5), cam, W, H);
  const pBig = labPos(C, 0.35), pSm = project(at3((A.x + B.x) / 2, Y2 - A.d / 2 * S - 0.35, 0.5), cam, W, H);
  return (
    <AbsoluteFill style={{background: BG3}}>
      <Table cam={cam} W={W} H={H} t={t} steam={1 - smooth((t - tCheck) / 1.2)} glow={[glowBig, glowSm]} bg={BG3} amber={P.AMBER} ice={P.ICE} />
      {glimpse > 0.01 && (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: glimpse}}>
          {(D.left as number[][][]).map((poly, i) => (
            <polygon key={i} points={poly.map(([x, y]) => { const q = cProj(x, y); return `${q.x},${q.y}`; }).join(' ')}
              fill={P.AMBER} fillOpacity={0.85} stroke="#FFE2A8" strokeWidth={2.5 * u} style={{filter: `drop-shadow(0 0 ${8 * u}px ${P.AMBER})`}} />
          ))}
        </svg>
      )}
      <Tape a={toLeft(A)} b={toRight(B)} k={smoother((t - tTw) / Math.max(0.6, tFour - tTw + 0.3))} o={tapeO} color={P.ICE} label="24 in" cam={cam} W={W} H={H} u={u} />
      <Tape a={toLeft(C)} b={toRight(C)} k={smoother((t - tEi + 0.1) / 0.7)} o={tapeO} color={P.AMBER} label="18 in" cam={cam} W={W} H={H} u={u} />
      {eqO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.085, textAlign: 'center', opacity: eqO,
          fontFamily: SERIF, fontWeight: 700, fontSize: 84 * u, color: P.INK, letterSpacing: 1 * u, textShadow: shadowTxt(u)}}>
          <span style={{color: P.ICE}}>12 + 12 = 24</span>
          <span style={{opacity: smooth((t - tEi) / 0.3)}}> {'>'} <span style={{color: P.AMBER}}>18</span></span>
          <div style={{position: 'relative', marginTop: 14 * u, fontSize: 54 * u, fontFamily: SANS_F, fontWeight: 700, letterSpacing: 3 * u,
            opacity: smooth((t - tLess + 0.1) / 0.3)}}>
            so <span style={{color: P.ICE}}>TWO SMALL</span> = MORE PIZZA
            {stamp > 0 && (
              <div style={{position: 'absolute', left: '50%', top: '50%', transform: `translate(-50%,-50%) rotate(-7deg) scale(${lerp(1.7, 1, stamp)})`,
                opacity: stamp, border: `${7 * u}px solid ${P.ROSE}`, borderRadius: 12 * u, padding: `${0 * u}px ${30 * u}px`,
                fontSize: 92 * u, letterSpacing: 10 * u, color: P.ROSE,
                background: 'rgba(11,14,20,0.55)', boxShadow: `0 0 ${30 * u}px rgba(255,93,115,0.45)`}}>WRONG</div>
            )}
          </div>
        </div>
      )}
      {lab > 0.01 && [[pBig, 'BIG', P.AMBER], [pSm, 'TWO SMALL', P.ICE]].map(([q, s, col], i) => (
        <div key={i} style={{position: 'absolute', left: (q as {x: number}).x, top: (q as {y: number}).y, transform: 'translate(-50%,0)',
          opacity: lab, fontFamily: SANS_F, fontWeight: 700, fontSize: 46 * u, letterSpacing: 6 * u, color: col as string, textShadow: shadowTxt(u)}}>{s as string}</div>
      ))}
      <CapScrim />
    </AbsoluteFill>
  );
};

/** crust:Look -> crust:Say: a low close-up skimming the 12-inch's charred, puffy rim under the lamp. */
const Crust: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height;
  const B = PIZZAS[1];
  const look = at3(B.x, Y2 - B.d / 2 * S * 0.92, 0.5);
  const k = smooth(t / Math.max(1, p.dur));
  const cam = camOf({look, dist: lerp(11, 8.5, k), az: lerp(68, 98, k), el: lerp(22, 17, k), fov: 30});
  return (
    <AbsoluteFill style={{background: BG3}}>
      <Table cam={cam} W={W} H={H} t={t + 200} steam={0.8} bg={BG3} amber={P.AMBER} ice={P.ICE} />
      <CapScrim />
    </AbsoluteFill>
  );
};

/** ending: TOP (the 2D table) tilts back to the opening HERO framing; "Twenty-four ... against eighteen" the opening
 * line returns and is struck through; "Nine" faint 6-inch block outlines: 2x2 ICE on each 12, 3x3 AMBER on the 18,
 * with "8 < 9"; hold on the opening composition; from "Squaring" the frame dims for the end screen. */
const Ending: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'ending');
  const tTable = c('table'), tTwenty = c('Twenty-four'), tLess = c('Less'), tNine = c('Nine'), tSq = c('Squaring');
  let k = mixCP(TOP, HERO, smoother((t - tTable + 0.3) / 3.2));
  k = mixCP(k, {...HERO, dist: HERO.dist * 0.94, az: 86}, smooth((t - tTable - 3) / Math.max(1, p.dur - tTable - 3)));
  const cam = camOf(k);
  const line = smooth((t - tTwenty + 0.2) / 0.4), strike = smooth((t - tLess + 0.1) / 0.45);
  const blocks = smooth((t - tNine + 0.4) / 0.8);
  const dim = 0.55 * smooth((t - tSq - 0.3) / 1.0);
  const sq = (cx: number, cy: number, half: number) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => project(at3(cx + a * half, cy + b * half, 0.95), cam, W, H));
  const grid = (pz: typeof PIZZAS[number], n: number) => {
    const half = pz.d / 2 * S, step = 6 * S, out: {x: number; y: number}[][] = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++)
      out.push(sq(pz.x - half + (i + 0.5) * step, Y2 - half + (j + 0.5) * step, step / 2 * 0.94));
    return out;
  };
  const polys = [...grid(PIZZAS[0], 2).map((q) => [q, P.ICE] as const), ...grid(PIZZAS[1], 2).map((q) => [q, P.ICE] as const),
    ...grid(PIZZAS[2], 3).map((q) => [q, P.AMBER] as const)];
  return (
    <AbsoluteFill style={{background: BG3}}>
      <Table cam={cam} W={W} H={H} t={t + 50} steam={smooth((t - tTable) / 2)} glow={[0.5 * blocks, 0.5 * blocks]} bg={BG3} amber={P.AMBER} ice={P.ICE} />
      {blocks > 0.01 && (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 0.85 * blocks}}>
          {polys.map(([q, col], i) => <polygon key={i} points={q.map((v) => `${v.x},${v.y}`).join(' ')} fill={col} fillOpacity={0.1}
            stroke={col} strokeWidth={3 * u} strokeLinejoin="round" />)}
        </svg>
      )}
      {line > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.085, textAlign: 'center', opacity: line,
          fontFamily: SERIF, fontWeight: 700, fontSize: 84 * u, color: P.INK, textShadow: shadowTxt(u)}}>
          <span style={{opacity: 1 - 0.6 * strike}}><span style={{fontFamily: SANS_F, fontSize: 40 * u, letterSpacing: 4 * u, color: P.DIM}}>WIDTH </span>
            <span style={{color: P.ICE}}>24</span> {'>'} <span style={{color: P.AMBER}}>18</span></span>
          <span style={{opacity: blocks, marginLeft: 70 * u}}><span style={{fontFamily: SANS_F, fontSize: 40 * u, letterSpacing: 4 * u, color: P.DIM}}>PIZZA </span><span style={{color: P.ICE}}>8</span> {'<'} <span style={{color: P.AMBER}}>9</span></span>
        </div>
      )}
      <div style={{position: 'absolute', inset: 0, background: '#05070B', opacity: dim}} />
      <CapScrim />
    </AbsoluteFill>
  );
};
