/** moving_sofa: the 3D hallway hero. Gerver's sofa (exact plan from build/sofa_geom.json, baked by
 * videos/moving_sofa/bake3d.py) upholstered and extruded, in a pale daylit 1 m L-hallway (paper_lab light: warm side
 * light down the first arm, soft shadows, 1 m cut-away walls with dark section caps).
 *
 * Frames: hallway-local (x, y) -> three (X = x, Z = y), inner corner at the origin; first arm x <= 1, 0 <= y <= 1;
 * second arm 0 <= x <= 1, y <= 1. The sofa at pose (a, c) is p -> R(-a)(p - c), i.e. a group with rotation.y = a.
 * A top-down camera at azimuth 90 shows the 2D canvas's rules station (screen up = -Z: the hallway turns UP).
 *
 * modes: hook (0 -> rules:A shutter), swing (champion:watch -> About), wonder (frozen mid-turn, bite glowing),
 * ending (top-down; ghost hallways fan out while their inner corner traces the bite; title card; end-screen dim).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {Cam, Rig, ShotProps, cue, project, useT} from '../lib';
import D from './data/moving_sofa.json';

type V2 = [number, number];
const ARM = 7.5, WALL_T = 0.12;
const H_BASE0 = 0.065, H_SEAT = 0.25, H_CUSH = 0.42, H_BACK = 0.72;
const SLAB = '#2A3036', FABRIC = '#9CBA30', FABRIC_D = '#7E9826', PIPE = '#6D8424', WOOD_LEG = '#4E3320';
const SERIF = "Rockwell, 'Rockwell Nova', Georgia, serif", MONO_F = "Consolas, 'Courier New', monospace";

// ---------- maths ----------
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const R = (a: number, [x, y]: V2): V2 => [Math.cos(a) * x - Math.sin(a) * y, Math.sin(a) * x + Math.cos(a) * y];

type Pose = {a: number; c: V2};
const POSES = D.poses as [number, number, number][];
const NP = POSES.length - 1;                       // 61: index 0 = a 0 (slide phase), 61 = a pi/2
/** Continuous index s in [0, NP] -> pose (linear between the optimised poses). */
const poseAt = (s: number): Pose => {
  const x = Math.min(NP, Math.max(0, s)), i = Math.min(NP - 1, Math.floor(x)), f = x - i;
  const p = POSES[i], q = POSES[i + 1];
  return {a: lerp(p[0], q[0], f), c: [lerp(p[1], q[1], f), lerp(p[2], q[2], f)]};
};
type Place = Pose & {d: V2};                       // d: extra slide in world (x, y)
/** Sofa frame -> hallway-local world (x, y). */
export const toWorld = (pl: Place, p: V2): V2 => {
  const [x, y] = R(-pl.a, [p[0] - pl.c[0], p[1] - pl.c[1]]);
  return [x + pl.d[0], y + pl.d[1]];
};
const v3 = (p: V2, h = 0) => new THREE.Vector3(p[0], h, p[1]);
export const APEX: V2 = (D.bite as V2[]).reduce((m, q) => (q[1] > m[1] ? q : m), [0, 0] as V2);

// camera: spherical keyframes, interpolated per parameter
type CP = {look: THREE.Vector3; dist: number; az: number; el: number; fov: number};
const camOf = (k: CP): Cam => {
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(k.dist).add(k.look),
    look: k.look.clone(), fov: k.fov};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({
  look: a.look.clone().lerp(b.look, k), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
/** The 2D canvas's rules-station frame at t = 13.3 s (centre (x0 + 0.9, -0.25), zoom 1.1, S = 1.5, mirrored). */
const TOP_RULES: CP = {look: new THREE.Vector3(-0.4, 0, -0.433), dist: 12.47, az: 90, el: 89.5, fov: 22};

// ---------- geometry ----------
const shapeOf = (pts: V2[]) => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, -y)));
/** Plan polygon (sofa frame) -> upholstered block from y0 to y1 with a rounded bevel, smooth normals. */
const block = (pts: V2[], y0: number, y1: number, bev: number, segs = 5) => {
  const g = new THREE.ExtrudeGeometry(shapeOf(pts), {depth: Math.max(0.001, y1 - y0 - 2 * bev), bevelEnabled: true,
    bevelThickness: bev, bevelSize: bev, bevelSegments: segs, curveSegments: 4, steps: 1});
  g.rotateX(-Math.PI / 2); g.translate(0, y0 + bev, 0);
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  const m = mergeVertices(g, 1e-5); m.computeVertexNormals(); g.dispose();
  return m;
};
const tube = (pts: V2[], h: number, r: number, closed: boolean) => {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => v3(p, h)), closed, 'centripetal');
  return new THREE.TubeGeometry(curve, Math.max(64, pts.length * 3), r, 10, closed);
};

const useSofaGeo = () => React.useMemo(() => {
  const bv = D.bev;
  return {
    base: block(D.base as V2[], H_BASE0, H_SEAT, bv.base, 3),
    back: block(D.back as V2[], H_SEAT - 0.02, H_BACK, bv.back, 6),
    cushions: (D.cushions as V2[][]).map((c) => block(c, H_SEAT, H_CUSH, bv.cushion, 6)),
    piping: tube(D.piping as V2[], H_SEAT, 0.008, true),
    bite: tube(D.bite as V2[], H_CUSH - 0.05, 0.011, false),
    biteHalo: tube(D.bite as V2[], H_CUSH - 0.05, 0.034, false),
    piece: block(D.piece as V2[], H_BASE0 + 0.004, H_CUSH - 0.004, 0.025, 4),
    leg: new THREE.CylinderGeometry(0.02, 0.026, H_BASE0 + 0.01, 16).translate(0, (H_BASE0 + 0.01) / 2, 0),
  };
}, []);

const fabricMat = (color: string) => new THREE.MeshPhysicalMaterial({color, roughness: 0.86, metalness: 0,
  sheen: 1, sheenColor: new THREE.Color('#F2FFB8'), sheenRoughness: 0.5});

/** Oak planks along X, 2 m x 2 m per tile (uv = metres / 2). */
export const useWoodTex = () => React.useMemo(() => {
  const N = 2048, cv = document.createElement('canvas'); cv.width = cv.height = N;
  const g = cv.getContext('2d')!;
  let s = 9; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const plank = N / 10;
  for (let r = 0; r < 10; r++) {
    let x = -rnd() * N * 0.6;
    while (x < N) {
      const len = N * (0.45 + rnd() * 0.5);
      const l = 66 + rnd() * 9, hue = 32 + rnd() * 5, sat = 34 + rnd() * 10;
      g.fillStyle = `hsl(${hue},${sat}%,${l}%)`; g.fillRect(x, r * plank, len, plank);
      for (let k = 0; k < 26; k++) {                               // grain
        const y = r * plank + rnd() * plank, a = 0.04 + rnd() * 0.07;
        g.strokeStyle = `rgba(110,72,38,${a})`; g.lineWidth = 0.6 + rnd() * 1.6;
        g.beginPath(); g.moveTo(x, y);
        for (let u = 0; u <= len; u += 64) g.lineTo(x + u, y + Math.sin(u * 0.004 + k) * plank * 0.05);
        g.stroke();
      }
      g.fillStyle = 'rgba(70,45,25,0.35)'; g.fillRect(x, r * plank, 2, plank);      // end joint
      x += len;
    }
    g.fillStyle = 'rgba(70,45,25,0.38)'; g.fillRect(0, r * plank, N, 2);           // long joint
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.5, 0.5); t.anisotropy = 16; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}, []);

export const Env: React.FC<{intensity: number}> = ({intensity}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl); const t = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return t;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = intensity;
  return null;
};

/** Warm daylight down the first arm (from far -X, a little from the inner side), soft fill. `lit` dims it all. */
export const Lights: React.FC<{lit: number; focus: THREE.Vector3}> = ({lit, focus}) => {
  const key = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#FFE3C0', 3.0);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0003; l.shadow.normalBias = 0.015;
    return l;
  }, []);
  const dir = new THREE.Vector3(0.85, 1.7, 0.2).normalize();
  key.position.copy(focus.clone().add(dir.multiplyScalar(12))); key.target.position.copy(focus); key.target.updateMatrixWorld();
  const c = key.shadow.camera as THREE.OrthographicCamera;
  c.left = -6; c.right = 6; c.top = 6; c.bottom = -6; c.near = 1; c.far = 30; c.updateProjectionMatrix();
  key.intensity = 3.0 * lit;
  return (
    <>
      <primitive object={key} />
      <primitive object={key.target} />
      <hemisphereLight args={['#F6F2EA', '#C9B99C', 1]} intensity={0.62 * lit} />
      <ambientLight intensity={0.12 * lit} />
    </>
  );
};

/** The hallway as a 1 m trench cut into a solid slab: pale plaster sides, oak floor, dark matte top (reads as a plan
 * from above, like the 2D canvas). wh sinks the slab (ending: the walls become plan lines). */
export const Hallway: React.FC<{wh: number; wood: THREE.Texture; floorK?: number; slab?: string}> = ({wh, wood, floorK = 1, slab = SLAB}) => {
  const floor = React.useMemo(() => {
    const L: V2[] = [[-ARM, 0], [0, 0], [0, -ARM], [1, -ARM], [1, 1], [-ARM, 1]];
    const g = new THREE.ShapeGeometry(shapeOf(L)); g.rotateX(-Math.PI / 2);
    return g;
  }, []);
  const mats = React.useMemo(() => {
    const wall = new THREE.MeshStandardMaterial({color: '#F2EEE6', roughness: 0.93});
    const top = new THREE.MeshStandardMaterial({color: slab, roughness: 0.9});
    return {floor: new THREE.MeshStandardMaterial({map: wood, roughness: 0.55, metalness: 0}),
      block: [wall, wall, top, wall, wall, wall], skirt: new THREE.MeshStandardMaterial({color: '#FBFAF6', roughness: 0.4})};
  }, [wood, slab]);
  mats.floor.color.setScalar(floorK);
  const B = 8;
  // slab blocks as [x0, x1, z0, z1]: the inner corner block, the outer L (two)
  const blocks: [number, number, number, number][] = [[-ARM, 0, -ARM, 0], [-ARM, 1 + B, 1, 1 + B], [1, 1 + B, -ARM, 1]];
  const sk = 0.012, skH = 0.075;
  const skirts: [number, number, number, number][] = [
    [-ARM, 0, 0, sk], [0, sk, -ARM, 0], [-ARM, 1, 1 - sk, 1], [1 - sk, 1, -ARM, 1 - sk],
  ];
  const H = Math.max(0.015, wh);
  return (
    <>
      <mesh geometry={floor} material={mats.floor} receiveShadow />
      {blocks.map(([x0, x1, z0, z1], i) => (
        <mesh key={i} position={[(x0 + x1) / 2, H / 2, (z0 + z1) / 2]} material={mats.block} castShadow receiveShadow>
          <boxGeometry args={[x1 - x0, H, z1 - z0]} />
        </mesh>
      ))}
      {wh > 0.1 && skirts.map(([x0, x1, z0, z1], i) => (
        <mesh key={i} position={[(x0 + x1) / 2, skH / 2, (z0 + z1) / 2]} material={mats.skirt} castShadow receiveShadow>
          <boxGeometry args={[x1 - x0, skH, z1 - z0]} />
        </mesh>
      ))}
    </>
  );
};

/** The sofa, placed. glow: the bite edge in LIME; emit: fabric self-light for the dark ending. */
type Piece = {o: number; lift: number; rose: number};
export const Sofa: React.FC<{pl: Place; glow: number; emit: number; lime: string; piece?: Piece; rose?: string}> =
  ({pl, glow, emit, lime, piece, rose = '#FF6B5B'}) => {
  const g = useSofaGeo();
  const mats = React.useMemo(() => ({
    fabric: fabricMat(FABRIC), base: fabricMat(FABRIC_D),
    pipe: new THREE.MeshStandardMaterial({color: PIPE, roughness: 0.6}),
    leg: new THREE.MeshStandardMaterial({color: WOOD_LEG, roughness: 0.45}),
    piece: Object.assign(fabricMat(FABRIC), {transparent: true, depthWrite: true}),
    bite: new THREE.MeshBasicMaterial({color: lime, toneMapped: false, transparent: true}),
    halo: new THREE.MeshBasicMaterial({color: lime, toneMapped: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}),
  }), [lime]);
  for (const m of [mats.fabric, mats.base]) { m.emissive.set(lime); m.emissiveIntensity = 0.22 * emit; }
  mats.bite.opacity = glow; mats.halo.opacity = 0.35 * glow;
  if (piece) {
    mats.piece.opacity = piece.o; mats.piece.color.set(FABRIC).lerp(new THREE.Color(rose), 0.85 * piece.rose);
    mats.piece.emissive.set(rose); mats.piece.emissiveIntensity = 0.25 * piece.rose;
  }
  const [rx, ry] = R(-pl.a, pl.c);
  return (
    <group position={[-rx + pl.d[0], 0, -ry + pl.d[1]]} rotation={[0, pl.a, 0]}>
      {(D.legs as V2[]).map(([x, y], i) => <mesh key={i} geometry={g.leg} material={mats.leg} position={[x, 0, y]} castShadow />)}
      <mesh geometry={g.base} material={mats.base} castShadow receiveShadow />
      <mesh geometry={g.piping} material={mats.pipe} castShadow />
      <mesh geometry={g.back} material={mats.fabric} castShadow receiveShadow />
      {g.cushions.map((c, i) => <mesh key={i} geometry={c} material={mats.fabric} castShadow receiveShadow />)}
      {piece && piece.o > 0.005 && <mesh geometry={g.piece} material={mats.piece} position={[0, piece.lift, 0]} />}
      {glow > 0.005 && <mesh geometry={g.bite} material={mats.bite} renderOrder={5} />}
      {glow > 0.005 && <mesh geometry={g.biteHalo} material={mats.halo} renderOrder={6} />}
    </group>
  );
};

const Scene: React.FC<{cam: Cam; pl: Place; glow: number; wh?: number; lit?: number; emit?: number; bg?: string; lime: string;
  W: number; H: number; piece?: Piece; rose?: string}> = ({cam, pl, glow, wh = 1, lit = 1, emit = 0, bg = SLAB, lime, W, H, piece, rose}) => {
  const wood = useWoodTex();
  const focus = v3(toWorld(pl, [0, 0.5]));
  return (
    <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
      gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
      <color attach="background" args={[bg]} />
      <fog attach="fog" args={[bg, 14, 34]} />
      <Env intensity={0.35 * lit} />
      <Rig cam={cam} />
      <Lights lit={lit} focus={focus} />
      <Hallway wh={wh} wood={wood} floorK={1 - 0.88 * (1 - lit) / 0.72} />
      <Sofa pl={pl} glow={glow} emit={emit} lime={lime} piece={piece} rose={rose} />
    </ThreeCanvas>
  );
};

// ---------- 2D overlays ----------
/** Soft dark band under the burned-in captions (they sit in the bottom ~18%): keeps them readable on lime and wood. */
const CapScrim: React.FC = () => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: '30%',
    background: 'linear-gradient(to top, rgba(16,20,24,0.62) 0%, rgba(16,20,24,0.42) 45%, rgba(16,20,24,0) 100%)'}} />
);
const CornerNote: React.FC<{text: string; o: number; u: number; color: string}> = ({text, o, u, color}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', top: 34 * u, right: 44 * u, fontFamily: MONO_F, fontSize: 22 * u, letterSpacing: 3 * u,
    color, opacity: o, textShadow: `0 0 ${6 * u}px rgba(16,20,24,0.9), 0 ${1 * u}px ${2 * u}px rgba(16,20,24,0.9)`}}>{text}</div>
);
const Pill: React.FC<{x: number; y: number; text: string; o: number; u: number; color: string; bg: string; size?: number}> =
  ({x, y, text, o, u, color, bg, size = 40}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${0.9 + 0.1 * o})`, opacity: o,
    fontFamily: SERIF, fontSize: size * u, color, background: bg, padding: `${6 * u}px ${20 * u}px`, borderRadius: 40 * u,
    whiteSpace: 'nowrap', boxShadow: `0 ${4 * u}px ${18 * u}px rgba(0,0,0,0.25)`}}>{text}</div>
);
const Leader: React.FC<{a: {x: number; y: number}; b: {x: number; y: number}; o: number; u: number; color: string; W: number; H: number}> =
  ({a, b, o, u, color, W, H}) => o <= 0.01 ? null : (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
    <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={color} strokeWidth={3 * u} />
    <circle cx={b.x} cy={b.y} r={6 * u} fill={color} />
  </svg>
);

const pal = (p: ShotProps) => ({BG: p.palette.BG ?? '#101418', INK: p.palette.INK ?? '#E6EAED', DIM: p.palette.DIM ?? '#7D8A94',
  LIME: p.palette.LIME ?? '#C6F432', ICE: p.palette.ICE ?? '#6FD3FF', ROSE: p.palette.ROSE ?? '#FF6B5B'});
const NOTE = 'HALLWAY 1 M WIDE';
const NOTE_C = 'rgba(176,186,194,0.85)';
export const place = (s: number, d: V2 = [0, 0]): Place => ({...poseAt(s), d});

// ---------- modes ----------
export const MovingSofaHall: React.FC<ShotProps> = (p) => {
  const m = p.mode as string;
  if (m === 'swing') return <Swing {...p} />;
  if (m === 'wonder') return <Wonder {...p} />;
  if (m === 'ending') return <Ending {...p} />;
  return <Hook {...p} />;
};

/** 0 -> rules:A. Extreme close-up on the bite's upholstered edge, pulling back and up to the hero framing by ~3 s
 * (the corner of the walls sitting in the bite); "bite" lights the edge; "smaller": a <1 s glimpse of the swing;
 * "reason": the camera rises to straight down, framed as the 2D rules station, so the shutter cuts on a match. */
const Hook: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'hook');
  const tBite = c('bite'), tCut = c('Cut'), tOut = c('out', 2), tSmall = c('smaller'), tReason = c('reason');
  // the sofa is already turning at frame 0 ("can turn a corner"), parks with the wall corner in its bite by ~3 s
  const s0 = 23, s1 = 40;
  const sNow = t < tSmall - 0.2 ? lerp(10, s0, smooth(t / 3.0)) : lerp(s0, s1, smoother((t - tSmall + 0.1) / 0.9));
  const pl = place(sNow);
  const pl0 = place(s0);
  const apex = v3(toWorld(pl0, APEX), H_CUSH - 0.08);
  const mid = v3(toWorld(pl0, [0, 0.42]), 0.25);
  // whole sofa readable from frame 0, easing out to the hero framing, then a slow orbit through "backwards"
  const K0: CP = {look: mid, dist: 4.1, az: 38, el: 50, fov: 34};
  const K1: CP = {look: mid, dist: 4.5, az: 48, el: 53, fov: 34};
  const K2: CP = {look: mid, dist: 4.1, az: 76, el: 58, fov: 34};
  let k = mixCP(K0, K1, smooth(t / 3.2));
  k = mixCP(k, K2, smooth((t - 3.2) / Math.max(1, tReason - 3.8)));
  k = mixCP(k, TOP_RULES, smoother((t - tReason + 0.3) / 1.7));
  const cam = camOf(k);
  // "Cut a piece out": the missing piece fills the bite, turns ROSE and lifts out by "smaller"
  const piece = {o: smooth((t - tCut + 0.05) / 0.3) * (1 - smooth((t - tOut - 0.55) / 0.5)),
    lift: 0.9 * smoother((t - tOut) / 1.0), rose: smooth((t - tOut + 0.1) / 0.25)};
  const glow = smooth((t - tBite + 0.1) / 0.35) * (1 - 0.6 * smooth((t - tBite - 1.6) / 0.8)) * (1 - smooth((t - tCut + 0.1) / 0.3))
    * (1 - smooth((t - tReason) / 0.8));
  const lab = smooth((t - tBite) / 0.3) * (1 - smooth((t - tBite - 1.9) / 0.4));
  const ap = project(apex, cam, W, H);
  return (
    <AbsoluteFill style={{background: SLAB}}>
      <Scene cam={cam} pl={pl} glow={glow} lime={P.LIME} W={W} H={H} piece={piece} rose={P.ROSE} />
      <Leader a={{x: ap.x - 150 * u, y: ap.y - 150 * u}} b={ap} o={lab} u={u} color={P.LIME} W={W} H={H} />
      <Pill x={ap.x - 150 * u} y={ap.y - 150 * u} text="the bite" o={lab} u={u} color={P.LIME} bg={P.BG} />
      <CornerNote text={NOTE} o={smooth((t - 1.0) / 0.6)} u={u} color={NOTE_C} />
      <CapScrim />
    </AbsoluteFill>
  );
};

/** champion:watch -> About: top three-quarter view of the whole L. "bite": the edge lights; "slides in", "swings
 * round", "slides out": Gerver's motion (slide at a = 0, the optimised poses, slide at a = pi/2), eased. */
const Swing: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'champion');
  const tBite = c('bite'), tIt = c('It'), tSw = c('swings'), tOut = c('slides', 2);
  const kin = smoother((t - tIt + 0.05) / Math.max(0.6, tSw - 0.45 - tIt));
  const ksw = smoother((t - tSw + 0.45) / Math.max(0.6, tOut - tSw + 0.6));
  const kout = smoother((t - tOut - 0.15) / Math.max(0.6, p.dur - tOut - 0.35));
  const pl = place(NP * ksw, ksw < 1 ? [-3.1 * (1 - kin), 0] : [0, -2.7 * kout]);
  const A: CP = {look: new THREE.Vector3(-0.6, 0, -0.45), dist: 8.5, az: 82, el: 69, fov: 34};
  const B: CP = {look: new THREE.Vector3(-0.4, 0, -0.55), dist: 7.8, az: 96, el: 72, fov: 34};
  const cam = camOf(mixCP(A, B, smooth(t / p.dur)));
  const glow = smooth((t - tBite + 0.1) / 0.3) * (1 - 0.55 * smooth((t - tBite - 1.2) / 0.6));
  return (
    <AbsoluteFill style={{background: SLAB}}>
      <Scene cam={cam} pl={pl} glow={glow} lime={P.LIME} W={W} H={H} />
      <CornerNote text={NOTE} o={1} u={u} color={NOTE_C} />
      <CapScrim />
    </AbsoluteFill>
  );
};

/** wonder -> wonder:Cutting: frozen mid-turn (GPOSES[30], as the 2D wonder frame), bite glowing, slow push. */
const Wonder: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height, u = W / 1920;
  const pl = place(31);
  const apex = v3(toWorld(pl, APEX), 0.3);
  const mid = v3(toWorld(pl, [0, 0.45]), 0.25);
  const A: CP = {look: mid, dist: 4.5, az: 54, el: 57, fov: 34};
  const B: CP = {look: mid.clone().lerp(apex, 0.6), dist: 3.0, az: 44, el: 55, fov: 34};
  const cam = camOf(mixCP(A, B, smooth(t / p.dur)));
  const glow = 0.75 + 0.25 * Math.sin(t * 3.2);
  return (
    <AbsoluteFill style={{background: SLAB}}>
      <Scene cam={cam} pl={pl} glow={glow} lime={P.LIME} W={W} H={H} />
      <CornerNote text={NOTE} o={1} u={u} color={NOTE_C} />
      <CapScrim />
    </AbsoluteFill>
  );
};

/** ending: "Back to the hallway": the hero angle, then up to straight down in the sofa's own frame (flat side up,
 * like the 2D carving station) while the walls sink to plan lines and the light drops toward the BG. "path": the
 * 60 ghost hallways (ICE) fan out around the parked sofa as their inner corner traces the bite. "needs": one-line
 * title card; the [2.4] holds; "One": the card goes, the frame dims under the end screen. */
const Ending: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = pal(p), W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'ending');
  const tHall = c('hallway'), tPath = c('path'), tSofa = c('sofa'), tNeeds = c('needs'), tOne = c('One');
  const MID = 31;
  const pl = place(MID);
  const look = v3(toWorld(pl, [0, 0.78]), 0);
  const topAz = 90 - pl.a * 180 / Math.PI;
  const A: CP = {look: v3(toWorld(pl, [0, 0.45]), 0.2), dist: 5.4, az: 52, el: 50, fov: 34};
  const T1: CP = {look, dist: 8.9, az: topAz, el: 89.5, fov: 24};
  const T2: CP = {...T1, dist: 8.1};
  let k = mixCP(A, T1, smoother((t - tHall - 0.1) / 2.6));
  k = mixCP(k, T2, smooth((t - tHall - 2.7) / Math.max(1, p.dur - tHall - 2.7)));
  const cam = camOf(k);
  const down = smooth((t - tHall) / 2.4);
  const dusk = smooth((t - tPath + 1.2) / 2.2);
  const bg = '#' + new THREE.Color(SLAB).lerp(new THREE.Color(P.BG), dusk).getHexString();
  const trace = smooth((t - tPath) / Math.max(1.5, tSofa + 0.6 - tPath));
  const card = smooth((t - tNeeds + 0.1) / 0.45) * (1 - smooth((t - tOne + 0.2) / 0.6));
  const dim = 0.5 * smooth((t - tOne + 0.2) / 1.2);

  // ghosts: pose i of the hallway in the sofa frame (corner c_i, turned a_i) -> world through the parked sofa
  const proj = (q: V2) => project(v3(toWorld(pl, q), H_CUSH), cam, W, H);
  const LA = 2.4;
  const ghostPath = (i: number) => {
    const [a, cx, cy] = POSES[i];
    const s = (q: V2): V2 => { const r = R(a, q); return [r[0] + cx, r[1] + cy]; };
    const line = (qs: V2[]) => qs.map((q, j) => { const v = proj(s(q)); return `${j ? 'L' : 'M'}${v.x.toFixed(1)},${v.y.toFixed(1)}`; }).join('');
    return line([[-LA, 0], [0, 0], [0, -LA]]) + line([[-LA, 1], [1, 1], [1, -LA]]);
  };
  const nG = trace * NP;
  const cp = D.corner_path as V2[];
  const nC = Math.max(2, Math.round(trace * (cp.length - 1)) + 1);
  const cpts = cp.slice(0, nC).map(proj);
  const head = cpts[cpts.length - 1];
  return (
    <AbsoluteFill style={{background: bg}}>
      <Scene cam={cam} pl={pl} glow={0.35 * smooth((t - tPath) / 0.6)} wh={1 - 0.97 * down} lit={1 - 0.72 * dusk}
        emit={dusk} bg={bg} lime={P.LIME} W={W} H={H} />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <filter id="ms-glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={5 * u} /></filter>
        </defs>
        {trace > 0 && Array.from({length: Math.min(NP - 1, Math.ceil(nG))}, (_, j) => j + 1).map((i) => {
          const age = nG - i, o = clamp01(age + 1) * (0.16 + 0.6 * Math.exp(-Math.max(0, age) / 4));
          return <path key={i} d={ghostPath(i)} fill="none" stroke={P.ICE} strokeWidth={1.6 * u} opacity={o * (1 - 0.5 * dim)} />;
        })}
        {trace > 0 && (
          <>
            <polyline points={cpts.map((v) => `${v.x},${v.y}`).join(' ')} fill="none" stroke={P.ICE} strokeWidth={12 * u}
              opacity={0.45} filter="url(#ms-glow)" />
            <polyline points={cpts.map((v) => `${v.x},${v.y}`).join(' ')} fill="none" stroke={P.ICE} strokeWidth={4.5 * u}
              strokeLinecap="round" />
            <circle cx={head.x} cy={head.y} r={11 * u} fill={P.ICE} />
            <circle cx={head.x} cy={head.y} r={24 * u} fill={P.ICE} opacity={0.3} filter="url(#ms-glow)" />
          </>
        )}
      </svg>
      <div style={{position: 'absolute', inset: 0, background: P.BG, opacity: dim}} />
      {card > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.1, textAlign: 'center', opacity: card,
          transform: `translateY(${(1 - card) * 14 * u}px)`, fontFamily: SERIF, fontSize: 64 * u, color: P.INK, letterSpacing: 1.5 * u,
          textShadow: `0 ${3 * u}px ${18 * u}px rgba(0,0,0,0.85)`}}>
          The bite is the <span style={{color: P.ICE}}>corner's path</span>
        </div>
      )}
      <CornerNote text={NOTE} o={(1 - smooth((t - tPath + 1) / 0.6)) * smooth(t / 0.6)} u={u} color={NOTE_C} />
      <CapScrim />
    </AbsoluteFill>
  );
};
