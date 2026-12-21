/** moving_sofa reel hero (vertical 1080x1920): "Can this sofa turn the corner?" (REELS_PLANS #47).
 * Hammersley's sofa (exact, reel/bake.py -> data/moving_sofa_reel.json) in the long video's 1 m L-hallway.
 * Frame 0: the UNCUT sofa (the bite filled) flush in the first arm; it cannot turn (verify.py: 0.18 deg of rotation
 * fits). Slams on the walls, a 1 m square just slides round, then the camera cranes top-down: a plan ghost of the
 * sofa turns while the hallway's inner corner rides its half circle (ICE) through the part in the way (ROSE).
 * The piece is cut out (the counter drops), and the bitten sofa slides in, swings round and slides out (payoff).
 * A top-down hold beside the 1 m square. Hard cut back to frame 0. Times come from shots.json events (vars).
 * Frames: hallway-local (x, y) -> three (X = x, Z = y); the sofa at pose (a, c, d) is p -> R(-a)(p - c) + d. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {Cam, Rig, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Env, Hallway, Lights, useWoodTex} from './moving_sofa_hall';
import D from './data/moving_sofa_reel.json';

type V2 = [number, number];
const LIME = '#C6F432', ROSE = '#FF6B5B', ICE = '#6FD3FF', CREAM = '#F4EFE2', SLAB = '#2A3036';
const FABRIC = '#9CBA30', FABRIC_D = '#7E9826', PIPE = '#6D8424', WOOD_LEG = '#4E3320';
const SERIF = "Rockwell, 'Rockwell Nova', Georgia, serif";
const H_BASE0 = 0.065, H_SEAT = 0.25, H_CUSH = 0.42, H_BACK = 0.72, TOPY = 1.04;
const RB = 2 / Math.PI;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const R = (a: number, [x, y]: V2): V2 => [Math.cos(a) * x - Math.sin(a) * y, Math.sin(a) * x + Math.cos(a) * y];
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);

type Place = {a: number; d: V2};
/** Hammersley's motion: the inner corner rides the bite's half circle, c(a) = (2/pi)(cos 2a, sin 2a). */
const cOf = (a: number): V2 => [RB * Math.cos(2 * a), RB * Math.sin(2 * a)];

// ---------- geometry (copied from moving_sofa_hall: upholstered extrusions) ----------
const shapeOf = (pts: V2[]) => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, -y)));
const block = (pts: V2[], y0: number, y1: number, bev: number, segs = 5) => {
  const g = new THREE.ExtrudeGeometry(shapeOf(pts), {depth: Math.max(0.001, y1 - y0 - 2 * bev), bevelEnabled: true,
    bevelThickness: bev, bevelSize: bev, bevelSegments: segs, curveSegments: 4, steps: 1});
  g.rotateX(-Math.PI / 2); g.translate(0, y0 + bev, 0);
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  const m = mergeVertices(g, 1e-5); m.computeVertexNormals(); g.dispose();
  return m;
};
const flat = (pts: V2[]) => { const g = new THREE.ShapeGeometry(shapeOf(pts)); g.rotateX(-Math.PI / 2); return g; };
const tube = (pts: V2[], h: number, r: number, closed: boolean) => {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => v3(p[0], h, p[1])), closed, 'centripetal');
  return new THREE.TubeGeometry(curve, Math.max(24, pts.length * 3), r, 8, closed);
};
const fabricMat = (color: string) => new THREE.MeshPhysicalMaterial({color, roughness: 0.86, metalness: 0,
  sheen: 1, sheenColor: new THREE.Color('#F2FFB8'), sheenRoughness: 0.5});
const squarePts = (s: number, r = 0.04): V2[] => {
  const h = s / 2, out: V2[] = [];
  for (const [cx, cy, a0] of [[h - r, h - r, 0], [-h + r, h - r, 90], [-h + r, -h + r, 180], [h - r, -h + r, 270]] as [number, number, number][])
    for (let i = 0; i <= 6; i++) { const a = (a0 + 15 * i) * Math.PI / 180; out.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
  return out;
};

const useGeo = () => React.useMemo(() => {
  const bv = D.bev;
  return {
    base: block(D.base as V2[], H_BASE0, H_SEAT, bv.base, 3),
    back: block(D.back as V2[], H_SEAT - 0.02, H_BACK, bv.back, 6),
    cushions: (D.cushions as V2[][]).map((c) => block(c, H_SEAT, H_CUSH, bv.cushion, 6)),
    piping: tube(D.piping as V2[], H_SEAT, 0.008, true),
    piece: block(D.piece as V2[], H_BASE0 + 0.004, H_CUSH - 0.004, 0.025, 4),
    leg: new THREE.CylinderGeometry(0.02, 0.026, H_BASE0 + 0.01, 16).translate(0, (H_BASE0 + 0.01) / 2, 0),
    square: block(squarePts(0.97), 0.0, 0.42, 0.03, 4),
    outlineFill: flat(D.outline as V2[]), pieceFill: flat(D.piece_plan as V2[]),
    outlineLine: tube(D.outline as V2[], 0.0, 0.011, true),
    pieceLine: tube([...(D.piece_plan as V2[]), (D.piece_plan as V2[])[0]], 0.0, 0.008, false),
  };
}, []);

// ---------- the real sofa (piece = the part in the way, present while it is the uncut shape) ----------
type Piece = {o: number; lift: number; rose: number};
const Sofa: React.FC<{pl: Place; piece: Piece; glow: number; arcN: number}> = ({pl, piece, glow, arcN}) => {
  const g = useGeo();
  const mats = React.useMemo(() => ({
    fabric: fabricMat(FABRIC), base: fabricMat(FABRIC_D),
    pipe: new THREE.MeshStandardMaterial({color: PIPE, roughness: 0.6}),
    leg: new THREE.MeshStandardMaterial({color: WOOD_LEG, roughness: 0.45}),
    piece: Object.assign(fabricMat(FABRIC), {transparent: true}),
    bite: new THREE.MeshBasicMaterial({color: ICE, toneMapped: false, transparent: true}),
    halo: new THREE.MeshBasicMaterial({color: ICE, toneMapped: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}),
  }), []);
  mats.piece.opacity = piece.o; mats.piece.color.set(FABRIC).lerp(new THREE.Color(ROSE), 0.85 * piece.rose);
  mats.piece.emissive.set(ROSE); mats.piece.emissiveIntensity = 0.25 * piece.rose;
  mats.bite.opacity = glow; mats.halo.opacity = 0.4 * glow;
  const arc = React.useMemo(() => {
    const n = Math.round(arcN * 60);
    if (n < 2) return null;
    const pts = (D.corner_path as V2[]).slice(0, n + 1);
    return {line: tube(pts, H_CUSH - 0.04, 0.012, false), halo: tube(pts, H_CUSH - 0.04, 0.04, false)};
  }, [Math.round(arcN * 60)]);
  const [rx, ry] = R(-pl.a, cOf(pl.a));
  return (
    <group position={[-rx + pl.d[0], 0, -ry + pl.d[1]]} rotation={[0, pl.a, 0]}>
      {(D.legs as V2[]).map(([x, y], i) => <mesh key={i} geometry={g.leg} material={mats.leg} position={[x, 0, y]} castShadow />)}
      <mesh geometry={g.base} material={mats.base} castShadow receiveShadow />
      <mesh geometry={g.piping} material={mats.pipe} castShadow />
      <mesh geometry={g.back} material={mats.fabric} castShadow receiveShadow />
      {g.cushions.map((c, i) => <mesh key={i} geometry={c} material={mats.fabric} castShadow receiveShadow />)}
      {piece.o > 0.005 && <mesh geometry={g.piece} material={mats.piece} position={[0, piece.lift, 0]} castShadow={piece.lift < 0.01} />}
      {glow > 0.005 && arc && <mesh geometry={arc.line} material={mats.bite} renderOrder={5} />}
      {glow > 0.005 && arc && <mesh geometry={arc.halo} material={mats.halo} renderOrder={6} />}
    </group>
  );
};

/** The plan ghost: the sofa's exact outline over the slab (LIME), the part in the way (ROSE), the corner's path (ICE). */
const Plan: React.FC<{pl: Place; o: number; rose: number; pieceO: number; lift: number; arcN: number}> = ({pl, o, rose, pieceO, lift, arcN}) => {
  const g = useGeo();
  const mats = React.useMemo(() => {
    const m = (color: string, order: number, add = false) => new THREE.MeshBasicMaterial({color, toneMapped: false, transparent: true,
      depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, side: THREE.DoubleSide, polygonOffset: true,
      polygonOffsetFactor: -order, polygonOffsetUnits: -order});
    return {fill: m(LIME, 1), line: m(LIME, 3), pFill: m(FABRIC, 2), pLine: m(FABRIC, 4), arc: m(ICE, 5, true), arcHalo: m(ICE, 4, true)};
  }, []);
  mats.fill.opacity = 0.34 * o; mats.line.opacity = 0.95 * o;
  mats.pFill.color.set(LIME).lerp(new THREE.Color(ROSE), rose); mats.pFill.opacity = (0.34 + 0.3 * rose) * pieceO * o;
  mats.pLine.color.set(LIME).lerp(new THREE.Color(ROSE), rose); mats.pLine.opacity = 0.95 * pieceO * o;
  mats.arc.opacity = 0.95 * o; mats.arcHalo.opacity = 0.35 * o;
  const arc = React.useMemo(() => {
    const n = Math.round(arcN * 60);
    if (n < 2) return null;
    const pts = (D.corner_path as V2[]).slice(0, n + 1);
    return {line: tube(pts, 0.0, 0.016, false), halo: tube(pts, 0.0, 0.05, false)};
  }, [Math.round(arcN * 60)]);
  if (o < 0.01) return null;
  const [rx, ry] = R(-pl.a, cOf(pl.a));
  return (
    <group position={[-rx + pl.d[0], TOPY, -ry + pl.d[1]]} rotation={[0, pl.a, 0]}>
      <mesh geometry={g.outlineFill} material={mats.fill} renderOrder={20} />
      <mesh geometry={g.outlineLine} material={mats.line} renderOrder={23} />
      <group position={[0, lift, 0]} scale={[1 - 0.15 * Math.min(1, lift / 1.2), 1, 1 - 0.15 * Math.min(1, lift / 1.2)]}>
        <mesh geometry={g.pieceFill} material={mats.pFill} renderOrder={21} />
        <mesh geometry={g.pieceLine} material={mats.pLine} renderOrder={24} />
      </group>
      {arc && <mesh geometry={arc.line} material={mats.arc} position={[0, 0.012, 0]} renderOrder={25} />}
      {arc && <mesh geometry={arc.halo} material={mats.arcHalo} position={[0, 0.01, 0]} renderOrder={22} />}
    </group>
  );
};

/** The hallway's inner corner: an ICE edge light up the wall's corner, and a dot at the sofa's height or on the slab. */
const CornerMark: React.FC<{o: number; dotY: number; rose: number}> = ({o, dotY, rose}) => {
  const m = React.useMemo(() => ({
    pole: new THREE.MeshBasicMaterial({color: ICE, toneMapped: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}),
    dot: new THREE.MeshBasicMaterial({color: '#EAFBFF', toneMapped: false, transparent: true, depthTest: false}),
    halo: new THREE.MeshBasicMaterial({color: ICE, toneMapped: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false}),
  }), []);
  m.pole.color.set(ICE).lerp(new THREE.Color(ROSE), rose);
  m.pole.opacity = 0.9 * o; m.dot.opacity = o; m.halo.opacity = 0.5 * o;
  if (o < 0.01) return null;
  return (
    <>
      <mesh material={m.pole} position={[0, 0.5, 0]}><boxGeometry args={[0.022, 1.0, 0.022]} /></mesh>
      <mesh material={m.dot} position={[0, dotY, 0]} renderOrder={30}><sphereGeometry args={[0.045, 24, 16]} /></mesh>
      <mesh material={m.halo} position={[0, dotY, 0]} renderOrder={29}><sphereGeometry args={[0.12, 24, 16]} /></mesh>
    </>
  );
};

/** ROSE contact flashes where the sofa slams the walls. */
const Contacts: React.FC<{o: number}> = ({o}) => {
  const m = React.useMemo(() => new THREE.MeshBasicMaterial({color: ROSE, toneMapped: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}), []);
  m.opacity = clamp01(o);
  if (o < 0.01) return null;
  return (
    <>
      <mesh material={m} position={[0.985, 0.32, 0.5]}><boxGeometry args={[0.03, 0.62, 0.9]} /></mesh>
      <mesh material={m} position={[-1.0, 0.18, 0.012]}><boxGeometry args={[2.4, 0.34, 0.03]} /></mesh>
      <mesh material={m} position={[-1.0, 0.18, 0.988]}><boxGeometry args={[2.4, 0.34, 0.03]} /></mesh>
    </>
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
const K_HOOK0: CP = {look: v3(-1.25, 0.2, -0.45), dist: 12.4, az: 70, el: 64, fov: 36};
const K_HOOK1: CP = {look: v3(-0.8, 0.2, -0.4), dist: 10.2, az: 66, el: 60, fov: 36};
const K_TOP: CP = {look: v3(-0.62, 0, -0.62), dist: 13.5, az: 90, el: 89.4, fov: 30};
const K_SWING0: CP = {look: v3(-0.5, 0.2, -0.3), dist: 8.4, az: 60, el: 58, fov: 36};
const K_SWING1: CP = {look: v3(0.0, 0.2, -0.9), dist: 8.0, az: 66, el: 56, fov: 36};
const K_OUT: CP = {look: v3(0.2, 0.2, -1.7), dist: 8.2, az: 70, el: 56, fov: 36};
const K_HOLD: CP = {look: v3(-0.7, 0, -1.2), dist: 18.5, az: 0.5, el: 89.4, fov: 31};

const Tag: React.FC<{x: number; y: number; text: string; color: string; o: number; k: number}> = ({x, y, text, color, o, k}) => o < 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${0.92 + 0.08 * o})`, opacity: o, whiteSpace: 'nowrap',
    padding: `${8 * k}px ${22 * k}px`, borderRadius: 14 * k, background: 'rgba(16,20,24,0.78)', border: `${3 * k}px solid ${color}`,
    fontFamily: SERIF, fontWeight: 700, fontSize: 56 * k, letterSpacing: 1 * k, color,
    boxShadow: `0 ${8 * k}px ${26 * k}px rgba(0,0,0,0.5), 0 0 ${22 * k}px ${color}55`}}>{text}</div>
);

export const MovingSofaReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const wood = useWoodTex();
  const g = useGeo();

  // ---- the real sofa: shoves against the end wall (frame 0 is already flush), leaves left, returns bitten
  const shove = (T: number, A: number) => {
    const pull = smooth((t - (T - 0.5)) / 0.4), slam = smooth((t - (T - 0.1)) / 0.1);
    return t < T - 0.5 ? 0 : t < T ? -A * pull * (1 - slam) : 0;
  };
  const away = smooth((t - v.away) / 0.9);
  const settle = 0;
  const dxA = settle + shove(v.slam1, 0.22) + shove(v.slam2, 0.36) - 5.6 * away * away;
  const bit = t >= v.reset;                                   // the bitten sofa from the reset on
  const turn = smoother((t - v.swing) / (v.payoff - v.swing));
  const aR = bit ? (Math.PI / 2) * turn : 0;
  const slideIn = 1 - smooth((t - v.reset) / (v.swing - v.reset));
  const outK = smoother((t - v.payoff) / 1.6);
  const plReal: Place = bit ? {a: aR, d: turn < 1 ? [-3.4 * slideIn, 0] : [0, -1.3 * outK]} : {a: 0, d: [dxA, 0]};
  const realVis = bit || t < v.away + 1.2;
  const cutO = bit ? 0 : 1;
  const realPiece: Piece = {o: cutO, lift: 0, rose: 0};
  const swingGlow = bit ? win(t, v.swing - 0.2, v.payoff + 0.4, 0.3) : 0;
  const arcN = bit ? clamp01(turn) : 0;

  // ---- the 1 m square just slides round: no turning needed
  const sq = clamp01((t - v.square) / (v.square2 - v.square));
  const sqE = smoother(sq);
  const sqPos: V2 = sqE < 0.5 ? [lerp(-3.6, 0.5, smoother(sqE * 2)), 0.5] : [0.5, lerp(0.5, -4.2, smoother((sqE - 0.5) * 2))];
  const squareVis = t >= v.square - 0.05 && t < v.square2 + 0.1;
  // the end hold: the square sits in the corner cell beside the sofa
  const hold = smoother((t - v.hold) / 0.5);

  // ---- the plan ghost: slides in, turns through the corner (the dot rides its half circle), the part in the way is cut
  const gTurn = smoother((t - v.corner) / (v.cut - v.corner));
  const plPlan: Place = {a: (Math.PI / 2) * gTurn, d: [-3.4 * (1 - smooth((t - v.ghost) / (v.corner - v.ghost))), 0]};
  const planO = win(t, v.ghost, v.reset + 0.4, 0.5);
  const rose = smooth((t - v.corner + 0.1) / 0.35);
  const lift = 1.3 * smoother((t - v.cut) / 1.0);
  const pieceO = 1 - smooth((t - v.cut - 0.55) / 0.55);
  const cornerO = Math.max(win(t, v.corner - 0.3, v.cut + 0.2, 0.3), swingGlow);

  // ---- camera
  let cp = mixCP(K_HOOK0, K_HOOK1, smooth(t / v.crane));
  cp = mixCP(cp, K_TOP, smoother((t - v.crane) / (v.ghost - v.crane + 0.6)));
  cp = mixCP(cp, K_SWING0, smoother((t - v.cut - 0.6) / (v.reset + 0.7 - v.cut - 0.6)));
  cp = mixCP(cp, K_SWING1, smooth((t - v.swing) / (v.payoff - v.swing)));
  cp = mixCP(cp, K_OUT, smooth((t - v.payoff) / 1.2));
  cp = mixCP(cp, K_HOLD, smoother((t - v.lift) / (v.hold - v.lift)));
  cp = {...cp, dist: cp.dist * (1 + 0.1 * (1 - smoother(t / 0.7))), az: cp.az - 8 * (1 - smoother(t / 0.7))};
  const sh = pulse(t, v.slam1, 0.12) * 0.05 + pulse(t, v.slam2, 0.14) * 0.09 + pulse(t, v.payoff, 0.16) * 0.07 + pulse(t, v.bet, 0.1) * 0.05;
  const cam = camOf(cp);
  cam.pos.add(v3(Math.sin(t * 61) * sh, Math.cos(t * 47) * sh, Math.sin(t * 53) * sh * 0.5));
  const dotY = planO > 0.05 ? TOPY + 0.05 : H_CUSH + 0.02;

  // ---- flashes and tags
  const contacts = Math.max(pulse(t, 0.28, 0.3) * 0.9, pulse(t, v.slam1, 0.35), pulse(t, v.slam2, 0.55) * 1.2);
  const proj = (x: number, y: number, z: number) => project(v3(x, y, z), cam, W, H);
  const pSofa = proj(0.0, TOPY, -1.9), pSq = proj(-0.55, 1.0, 0.5);
  const tagO = smooth((t - v.hold - 0.3) / 0.4) * (1 - smooth((t - v.dur + 0.5) / 0.3));
  const burst = pulse(t, v.payoff, 0.3) * smooth((t - v.payoff + 0.05) / 0.06);
  const pb = proj(0.5, 0.4, -0.3);

  return (
    <AbsoluteFill style={{background: SLAB}}>
      <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
        <color attach="background" args={[SLAB]} />
        <fog attach="fog" args={[SLAB, 14, 34]} />
        <Env intensity={0.35} />
        <Rig cam={cam} />
        <Lights lit={1} focus={v3(-0.5, 0, 0.5)} />
        <Hallway wh={1} wood={wood} slab="#3A434C" />
        {realVis && <Sofa pl={plReal} piece={realPiece} glow={swingGlow} arcN={arcN} />}
        {squareVis && <mesh geometry={g.square} position={[sqPos[0], 0, sqPos[1]]} castShadow receiveShadow>
          <meshPhysicalMaterial color={CREAM} roughness={0.8} sheen={1} sheenColor={new THREE.Color('#FFFFFF')} sheenRoughness={0.5} /></mesh>}
        {hold > 0.01 && <mesh geometry={g.square} position={[0.5, (1 - hold) * 1.6, 0.5]} castShadow receiveShadow>
          <meshPhysicalMaterial color={CREAM} roughness={0.8} sheen={1} sheenColor={new THREE.Color('#FFFFFF')} sheenRoughness={0.5} /></mesh>}
        <Plan pl={plPlan} o={planO} rose={rose} pieceO={pieceO} lift={lift} arcN={clamp01(gTurn)} />
        <CornerMark o={cornerO} dotY={dotY} rose={0} />
        <Contacts o={contacts} />
      </ThreeCanvas>
      <Tag x={pSofa.x} y={pSofa.y} text="2.2 m²" color={LIME} o={tagO} k={k} />
      <Tag x={pSq.x} y={pSq.y} text="1 m²" color={CREAM} o={tagO} k={k} />
      {/* frame-0 hit flash and the payoff bloom */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, rgba(255,255,240,0.4), transparent 62%)',
        opacity: pulse(t, 0, 0.12) * 0.5, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${pb.x}px ${pb.y}px, ${LIME}aa, transparent 55%)`,
        opacity: 0.7 * burst, mixBlendMode: 'screen'}} />
      {/* warm window light from the upper left */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 18% 30%, rgba(255,214,160,0.22), transparent 55%)', mixBlendMode: 'screen'}} />
      {/* soft fades keep the top 220 px and the right 140 px calm for the Shorts UI */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 250 * k, background: 'linear-gradient(to bottom, rgba(16,20,24,0.9) 0%, rgba(16,20,24,0.55) 60%, rgba(16,20,24,0) 100%)'}} />
      <div style={{position: 'absolute', top: 0, bottom: 0, right: 0, width: 200 * k, background: 'linear-gradient(to left, rgba(16,20,24,0.95) 0%, rgba(16,20,24,0.8) 45%, rgba(16,20,24,0) 100%)'}} />
      {/* a soft fade over the bottom 420 px (Shorts UI) */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1360 * k, bottom: 0,
        background: 'linear-gradient(to bottom, rgba(16,20,24,0) 0%, rgba(16,20,24,0.5) 45%, rgba(16,20,24,0.78) 100%)'}} />
    </AbsoluteFill>
  );
};
