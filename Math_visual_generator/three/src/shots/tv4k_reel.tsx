/** tv_4k reel hero (vertical 1080x1920): "See 4K from 9 ft?" (REELS_PLANS #45).
 * Frame 0: behind the viewer on the sofa, the 55-inch TV glowing with the real frame; a tape measure stretched from
 * the viewer's eye to the TV reads 9 FT. A lens drops onto the screen's real pixels. "Delete 6 in 10": the lens and
 * the screen swap to the real rebuild at the eye's limit (2391x1345); from the sofa nothing changes. Why: sight lines
 * fan from the eye, the lens shows the eye's holes, each 1.61 pixels wide. Walk: one foot per two beats along the
 * tape (9 -> 8 -> 7 -> 6 -> 5.6 ft), the holes shrink in the lens until one hole = one pixel at the 4K line (1.707 m);
 * the line flares. Lift to a high crane: the 4K zone floods the floor in front of the TV, the sofa far outside it
 * (payoff, held). Hard cut back to frame 0 (answer -> bet). Times come from shots.json events (vars).
 * World/models: tv4k_common.tsx (the long video's room at real scale). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {Cam} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {EYE, Lines, LightHit, Pal, Px, Room, RoomEnv, RigN, S_Z, SEAT, SERIF, LABEL, SOFA, SceneBgColor, TV55, TvGlow, Zone, d4k, lerp,
  mixCam, pal, projectN, screenPt, shake, shakeCam, smooth, smoother, tvSize, usePhotos} from './tv4k_common';

const FT = 0.3048;
const TV_COL = '#b4a2b8';
const TAPE_Y = '#F2C230';
const HOLE0 = 1.606;                                   // hole width in 4K pixels from the sofa (151 / 94 ppd, verify.py)
const DRAWN = 0.055;                                   // drawn hole on the screen from the sofa (m): NOT TO SCALE (real 0.51 mm)
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const cam = (pos: THREE.Vector3, look: THREE.Vector3, fov: number): Cam => ({pos, look, fov});

// camera: trails the viewer's eye (same offset all the way), looking at the screen; then a high crane over the floor
const OFF = v3(-0.45, 1.42, 1.78);                   // high three-quarter, behind and left of the viewer
const lookAt = (d: number) => v3(0.05 + 0.3 * (SEAT - d), 0.8, S_Z + 0.42 * d);   // pans with the walker: the case stays clear of the right edge
const CRANE_A = cam(v3(-0.2, 7.6, 5.5), v3(0.3, 0.0, 1.5), 48);    // the whole zone left of the right-hand UI strip
const CRANE_B = cam(v3(-0.1, 7.2, 5.2), v3(0.3, 0.0, 1.5), 48);

const usePxPair = (): [Px, Px] | null => {
  const [d, setD] = React.useState<[Px, Px] | null>(null);
  const [h] = React.useState(() => delayRender('tv4k px pair'));
  React.useEffect(() => {
    Promise.all(['tv4k_px.json', 'tv4k_px_rebuilt.json'].map((f) => fetch(staticFile(f)).then((r) => r.json())))
      .then((r) => setD([r[0], r[1]])).catch((e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (d) continueRender(h); }, [d, h]);
  return d;
};

let _tape: THREE.Texture | null = null;
/** Tape blade 0..3.2 m from the hook (the screen end): inch ticks, foot numbers, a red mark every foot. */
const tapeTex = () => {
  if (_tape) return _tape;
  const L = 3.2, PXM = 1400, c = document.createElement('canvas');
  c.width = 96; c.height = Math.round(L * PXM);
  const g = c.getContext('2d')!;
  g.fillStyle = TAPE_Y; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = '#1a1408';
  for (let i = 1; i * 0.0254 < L; i++) {
    const y = i * 0.0254 * PXM, big = i % 12 === 0, half = i % 6 === 0;
    const len = big ? 60 : half ? 34 : 20;
    g.fillRect(0, y - 1.5, len, 3); g.fillRect(c.width - len, y - 1.5, len, 3);
    if (big) {
      g.save(); g.translate(c.width / 2, y - 14); g.rotate(Math.PI / 2);
      g.font = 'bold 44px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillStyle = '#c4161c'; g.fillText(String(i / 12), 0, 0); g.restore(); g.fillStyle = '#1a1408';
    }
  }
  _tape = new THREE.CanvasTexture(c); _tape.colorSpace = THREE.SRGBColorSpace; _tape.anisotropy = 16;
  return _tape;
};

/** A stretched tape blade from the hook (a) to the case (b), face up; printed metres = distance from the hook. */
const Tape: React.FC<{a: THREE.Vector3; b: THREE.Vector3; o: number}> = ({a, b, o}) => {
  const geo = React.useMemo(() => new THREE.PlaneGeometry(0.032, 1, 1, 1), []);
  if (o < 0.01) return null;
  const L = a.distanceTo(b);
  // canvas row 0 = 0 m and flipY puts v = 1 there; local +y points case -> hook, so the top vertices (0, 1) are the hook
  const uv = geo.attributes.uv as THREE.BufferAttribute;
  uv.setXY(0, 0, 1); uv.setXY(1, 1, 1); uv.setXY(2, 0, 1 - L / 3.2); uv.setXY(3, 1, 1 - L / 3.2); uv.needsUpdate = true;
  const dir = a.clone().sub(b).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), dir);
  const n = v3(0, 0, 1).applyQuaternion(q), want = v3(0, 1, 0).sub(dir.clone().multiplyScalar(dir.y)).normalize();
  q.premultiply(new THREE.Quaternion().setFromAxisAngle(dir, Math.atan2(n.clone().cross(want).dot(dir), n.dot(want))));
  return <mesh geometry={geo} position={a.clone().add(b).multiplyScalar(0.5)} quaternion={q} scale={[1, L, 1]}>
    <meshStandardMaterial map={tapeTex()} side={THREE.DoubleSide} roughness={0.35} metalness={0.2} transparent opacity={o} />
  </mesh>;
};

/** The tape case held at the eye: rounded yellow shell, black side panel, a chrome hook end at the blade. */
const TapeCase: React.FC<{at: THREE.Vector3; dir: THREE.Vector3; o: number}> = ({at, dir, o}) => {
  if (o < 0.01) return null;
  const yaw = Math.atan2(dir.x, dir.z);
  return <group position={at} rotation={[0, yaw, 0]}>
    <mesh><boxGeometry args={[0.04, 0.075, 0.075]} /><meshPhysicalMaterial color={TAPE_Y} roughness={0.4} clearcoat={0.6} /></mesh>
    <mesh position={[0.0205, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.03, 0.03, 0.002, 32]} /><meshStandardMaterial color="#15161a" roughness={0.5} /></mesh>
    <mesh position={[-0.0205, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.03, 0.03, 0.002, 32]} /><meshStandardMaterial color="#15161a" roughness={0.5} /></mesh>
  </group>;
};

/** A patch of the eye's net: rays from the eye to the corners of an n x n grid of holes (hole = h m on the screen,
 * centred at c), two slices of the same grid part-way (smaller: the holes grow as they travel). */
const netPairs = (eye: THREE.Vector3, c: THREE.Vector3, h: number, n: number, reach: number) => {
  const out: THREE.Vector3[] = [], half = (n * h) / 2, z = c.z;
  const node = (i: number, j: number) => v3(c.x - half + i * h, c.y - half + j * h, z);
  const at = (p: THREE.Vector3, f: number) => eye.clone().lerp(p, f * reach);
  for (const [i, j] of [[0, 0], [n, 0], [n, n], [0, n], [n / 2, n / 2]]) out.push(eye.clone(), at(node(i, j), 1));
  const ring: THREE.Vector3[] = [];
  for (const f of [0.4, 0.7, 1.0].filter((f) => f <= reach + 1e-6)) {
    for (let i = 0; i <= n; i++) ring.push(at(node(i, 0), f / reach), at(node(i, n), f / reach));
    for (let j = 0; j <= n; j++) ring.push(at(node(0, j), f / reach), at(node(n, j), f / reach));
  }
  return {rays: out, grid: ring};
};

/** The lens: real 4K pixels (crossfaded to the rebuilt frame's pixels by `del`), the eye's hole grid (hp pixels wide,
 * anchored on a pixel corner so hp = 1 lands exactly on the pixel grid). */
const ReelLens: React.FC<{px: [Px, Px]; x: number; y: number; r: number; o: number; n: number; del: number; hp: number; holes: number;
  snap: number; P: Pal; k: number; ax: number; ay: number; drop: number; off: number}> = ({px, x, y, r, o, n, del, hp, holes, snap, P, k, ax, ay, drop, off}) => {
  if (o < 0.01) return null;
  const [A, B] = px, s = (2 * r) / n, cx = Math.floor(A.w / 2), cy = Math.floor(A.h / 2);
  const yy = y - drop;
  const col = (i: number, j: number) => {
    const ii = Math.max(0, Math.min(A.w - 1, i)), jj = Math.max(0, Math.min(A.h - 1, j)), a = A.rgb[jj * A.w + ii], b = B.rgb[jj * A.w + ii];
    return `rgb(${a.map((v, q) => Math.round(v + (b[q] - v) * del)).join(',')})`;
  };
  const toX = (i: number) => x + (i - cx) * s, toY = (j: number) => yy + (j - cy) * s;
  const pix: React.ReactNode[] = [];
  for (let j = Math.floor(cy - n / 2 - 1); j <= Math.ceil(cy + n / 2 + 1); j++) for (let i = Math.floor(cx - n / 2 - 1); i <= Math.ceil(cx + n / 2 + 1); i++)
  {
    // "delete 6 in 10": a sweep switches 61% of the pixels off (fixed random pick), then the rebuild (del) fills in
    const hsh = ((Math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1 + 1) % 1;
    const sweep = (i - (cx - n / 2)) / n;
    const dark = hsh < 0.612 && off > sweep && del < 0.5 ? 1 : 0;
    pix.push(<rect key={`${i}_${j}`} x={toX(i) + 0.07 * s} y={toY(j) + 0.07 * s} width={0.86 * s} height={0.86 * s} rx={0.06 * s}
      fill={dark ? '#07080b' : col(i, j)} stroke={dark ? '#1b2233' : 'none'} strokeWidth={1.5 * k} />);
  }
  const grid: React.ReactNode[] = [];
  if (holes > 0.01) {
    const m = Math.ceil(n / 2 / hp) + 2;
    for (let a = -m; a <= m; a++) {
      grid.push(<line key={`x${a}`} x1={toX(cx + a * hp)} y1={yy - r} x2={toX(cx + a * hp)} y2={yy + r} />);
      grid.push(<line key={`y${a}`} x1={x - r} y1={toY(cy + a * hp)} x2={x + r} y2={toY(cy + a * hp)} />);
    }
  }
  const ex = x + (ax - x) * r / Math.hypot(ax - x, ay - yy), ey = yy + (ay - yy) * r / Math.hypot(ax - x, ay - yy);
  return (
    <svg style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', opacity: o, pointerEvents: 'none'}}>
      <defs><clipPath id="rlens"><circle cx={x} cy={yy} r={r} /></clipPath>
        <radialGradient id="rlensG" cx="35%" cy="30%" r="75%"><stop offset="0%" stopColor="#ffffff" stopOpacity="0.16" /><stop offset="55%" stopColor="#ffffff" stopOpacity="0" /></radialGradient></defs>
      <line x1={ax} y1={ay} x2={ex} y2={ey} stroke={P.INK} strokeWidth={3 * k} opacity={0.75} />
      <circle cx={ax} cy={ay} r={7 * k} fill="none" stroke={P.INK} strokeWidth={3 * k} />
      <circle cx={x} cy={yy + 14 * k} r={r + 16 * k} fill="rgba(0,0,0,0.5)" style={{filter: `blur(${14 * k}px)`}} />
      <g clipPath="url(#rlens)">
        <rect x={x - r} y={yy - r} width={2 * r} height={2 * r} fill="#040507" />
        {pix}
        <g stroke={P.AMBER} strokeWidth={(3.2 + 2.5 * snap) * k} opacity={holes} style={{filter: `drop-shadow(0 0 ${(5 + 10 * snap) * k}px ${P.AMBER})`}}>{grid}</g>
        <circle cx={x} cy={yy} r={r} fill="url(#rlensG)" />
      </g>
      <circle cx={x} cy={yy} r={r} fill="none" stroke="#e4eaf4" strokeWidth={7 * k} />
      <circle cx={x} cy={yy} r={r + 9 * k} fill="none" stroke="#070a10" strokeWidth={5 * k} />
    </svg>
  );
};

/** Holds the frame until the screen textures are on the GPU and drawn: the canvas only redraws on a frame change, so
 * a tab's first frame kept the picture drawn before the 4K photo arrived (a black TV on frames 0, 1 and 3 of the first
 * HD render). Upload, redraw once with the screen in place, then release. */
const TexReady: React.FC<{tex: Record<string, THREE.Texture> | null}> = ({tex}) => {
  const {gl, scene, camera} = useThree();
  const [h] = React.useState(() => delayRender('tv4k texture upload'));
  React.useEffect(() => {
    if (!tex) return;
    Object.values(tex).forEach((x) => gl.initTexture(x));
    const id = requestAnimationFrame(() => { gl.render(scene, camera); requestAnimationFrame(() => continueRender(h)); });
    return () => cancelAnimationFrame(id);
  }, [tex, gl, scene, camera, h]);
  return null;
};

export const Tv4kReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const P = pal({});
  const tex = usePhotos(['tv4k_frame.jpg', 'tv4k_rebuilt.jpg']);
  const px = usePxPair();

  // ---- the viewer's eye distance: sofa, then one foot per step along the tape (each step lands on its beat)
  const steps: [number, number][] = [[v.f8, 8 * FT], [v.f7, 7 * FT], [v.f6, 6 * FT], [v.line, d4k()]];
  let d = SEAT;
  for (const [tk, dk] of steps) d = lerp(d, dk, smoother((t - tk + 0.75) / 0.75));
  const walking = steps.reduce((a, [tk]) => a + Math.exp(-(((t - tk + 0.38) / 0.3) ** 2)), 0);
  const eye = v3(0, EYE.y + 0.018 * walking, S_Z + d);
  const hp = HOLE0 * d / SEAT;                         // hole width in pixels at this distance (1.0 at the line)

  // ---- camera
  const drift = v3(0.04 * Math.sin(t * 0.37), 0.025 * Math.sin(t * 0.29 + 1), 0);
  const push = 0.22 * smooth(t / v.walk);              // slow push in while seated (frame 0 already moving)
  const trail = cam(eye.clone().add(OFF).add(v3(0, -0.1 * push, -push)).add(drift), lookAt(d).add(v3(0, 0.02 * walking, 0)), 50);
  const lift = smoother((t - v.lift) / (v.zone - v.lift));
  const crane = mixCam(CRANE_A, CRANE_B, smooth((t - v.zone) / (v.dur - v.zone)));
  let c = mixCam(trail, {...crane, pos: crane.pos.clone().add(drift.clone().multiplyScalar(0.5))}, lift);
  c = shakeCam(c, shake(t, v.bet, 0.012).add(shake(t, v.zap, 0.012)).add(shake(t, v.line, 0.018)).add(shake(t, v.zone, 0.05)));

  // ---- the screen: real frame, swapped to the rebuild (scan wipe) and back while the holes are explained
  const fillAt = v.zap + 1.2;
  const off = t < fillAt + 0.3 ? smooth((t - v.zap) / 0.6) * 1.05 : 0;   // the delete sweep (lens), only until the rebuild fills in
  const del = smoother((t - fillAt) / 0.6) * (1 - smoother((t - v.holes - 0.2) / 1.0));
  const scanY = (t - fillAt) / 0.6;
  const tvOn = 1 + 0.45 * Math.exp(-t / 0.22);
  const s = tvSize();
  const screen = tex ? <>
    <mesh position={[0, s.cy, S_Z + 0.0005]}><planeGeometry args={[s.w, s.h]} />
      <meshBasicMaterial map={tex['tv4k_frame.jpg']} color={new THREE.Color(0.94 * tvOn, 0.94 * tvOn, 0.94 * tvOn)} toneMapped={false} /></mesh>
    {del > 0.001 && <mesh position={[0, s.cy, S_Z + 0.0008]}><planeGeometry args={[s.w, s.h]} />
      <meshBasicMaterial map={tex['tv4k_rebuilt.jpg']} color={new THREE.Color(0.94, 0.94, 0.94)} transparent opacity={del} toneMapped={false} /></mesh>}
    {scanY > 0 && scanY < 1 && <mesh position={[0, s.cy + s.h / 2 - scanY * s.h, S_Z + 0.0012]}><planeGeometry args={[s.w, 0.012]} />
      <meshBasicMaterial color={P.AMBER} transparent opacity={0.9 * Math.sin(Math.PI * scanY)} toneMapped={false} blending={THREE.AdditiveBlending} /></mesh>}
  </> : null;

  // ---- tape (hook at the bezel's bottom centre, case at the eye), the eye, the net patch
  const hook = v3(0, s.cy - s.h / 2 - 0.006, S_Z + 0.012);
  const caseAt = eye.clone().add(v3(0.0, -0.075, 0));
  const tapeO = 1;
  const pc = px ? screenPt(px[0].centre[0] / 3840, px[0].centre[1] / 2160) : screenPt(0.59, 0.51);
  const netO = smooth((t - v.why) / 0.5) * (1 - smooth((t - v.lift - 0.2) / 0.5));
  const reach = smoother((t - v.why) / 0.9);
  const hDrawn = DRAWN * d / SEAT;
  const net = netPairs(eye, v3(pc.x, pc.y, S_Z + 0.004), hDrawn, 4, Math.max(0.001, reach));
  const holesO = smooth((t - v.holes + 0.25) / 0.4) * (1 - smooth((t - v.lift) / 0.5));
  const snap = Math.exp(-Math.max(0, t - v.line) / 0.6) * smooth((t - v.line + 0.05) / 0.1);

  // ---- floor: the 4K line flares at the line, the zone floods at the payoff
  const lineO = smooth((t - v.f6) / 0.6);
  const zone = smooth((t - v.zone + 0.1) / 0.35);
  const pulse = Math.exp(-Math.max(0, t - v.zone) / 0.5) * smooth((t - v.zone + 0.05) / 0.1);
  const breath = 0.92 + 0.08 * Math.sin((t - v.zone) * 2.4);
  const edge = Math.max(lineO * (0.7 + 0.8 * snap), zone * (1 + 0.8 * pulse));

  // ---- HUD
  const lensO = smooth((t - v.lens + 0.05) / 0.25) * (1 - smooth((t - v.lift - 0.1) / 0.4));
  const drop = (1 - smoother((t - v.lens + 0.05) / 0.35)) * 90 * k;
  const pa = projectN(pc, c, W, H);
  const feet = d / FT;
  const ftTxt = t >= v.line - 0.02 ? '5.6' : (Math.round(feet * 10) / 10).toFixed(Math.abs(feet - Math.round(feet)) < 0.02 ? 0 : 1);
  const ctrO = (1 - smooth((t - v.lift) / 0.4));
  const ctrPop = 1 + 0.12 * steps.reduce((a, [tk]) => a + Math.exp(-Math.max(0, t - tk) / 0.15) * (t >= tk ? 1 : 0), 0);
  const caseP = projectN(caseAt, c, W, H);
  const ctrSide = smooth((700 * k - caseP.x) / (90 * k));   // counter left of the case, then right of it once the case nears the lens
  const lineP = projectN(v3(-d4k() * Math.sin(0.5), 0, S_Z + d4k() * Math.cos(0.5)), c, W, H);
  const sofaP = projectN(v3(-0.55, 0.62, (SOFA.zf + SOFA.zb) / 2), c, W, H);
  const zc = projectN(v3(0, 0, S_Z + d4k() * 0.5), c, W, H);
  const tagO = smooth((t - v.zone - 0.15) / 0.35) * (1 - smooth((t - v.dur + 0.4) / 0.3));
  const tag = (x: number, y: number, txt: string, col: string, o: number, big = false) => o < 0.01 ? null : (
    <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%,-50%)', opacity: o, whiteSpace: 'nowrap',
      padding: `${10 * k}px ${22 * k}px`, borderRadius: 14 * k, background: 'rgba(8,12,22,0.72)', border: `${3 * k}px solid ${col}`,
      fontFamily: LABEL, fontWeight: 600, fontSize: (big ? 50 : 44) * k, letterSpacing: 2 * k, color: col,
      boxShadow: `0 ${8 * k}px ${26 * k}px rgba(0,0,0,0.55), 0 0 ${22 * k}px ${col}55`}}>{txt}</div>);

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.2}} shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBgColor color="#06080d" />
        <RoomEnv tvCol={TV_COL} />
        <TexReady tex={tex} />
        <RigN cam={c} />
        <Room P={P} tvBright={0.62 * tvOn} screenOverride={screen} ceil={0.3} />
        <TvGlow col={TV_COL} o={tvOn * (1 + 0.3 * pulse)} />
        <Zone fill={zone * (2.4 + 1.2 * pulse) * breath} edge={edge * 1.4} fall={zone * (1.6 + 0.8 * pulse)} col={P.AMBER} />
        <Tape a={hook} b={caseAt} o={tapeO} />
        <TapeCase at={caseAt} dir={hook.clone().sub(caseAt)} o={tapeO} />
        <mesh position={eye} renderOrder={13}><sphereGeometry args={[0.016, 24, 16]} />
          <meshBasicMaterial color={P.AMBER} transparent opacity={0.95 * tapeO} toneMapped={false} /></mesh>
        <Lines pairs={[eye, v3(eye.x, 0.005, eye.z)]} color={P.INK} width={2 * W / 1080} o={0.35 * smooth((t - v.walk) / 0.5)} W={W} H={H} />
        <Lines pairs={net.rays} color={P.AMBER} width={2.2 * W / 1080} o={0.55 * netO} W={W} H={H} />
        <Lines pairs={net.grid} color={P.AMBER} width={2.4 * W / 1080} o={0.8 * netO} W={W} H={H} order={11} />
      </ThreeCanvas>
      {px && <ReelLens px={px} x={300 * k} y={1100 * k} r={215 * k} o={lensO} n={9} del={del} hp={Math.max(1, hp)} holes={holesO} snap={snap} P={P} k={k}
        ax={pa.x} ay={pa.y} drop={drop} off={off} />}
      {ctrO > 0.01 && caseP.vis && <div style={{position: 'absolute', left: caseP.x + lerp(-40, 50, ctrSide) * k, top: Math.min(caseP.y + 50 * k, 1420 * k),
        transform: `translate(${lerp(-100, 0, ctrSide)}%,-50%) scale(${ctrPop})`, transformOrigin: `${lerp(100, 0, ctrSide)}% 50%`, opacity: ctrO, fontFamily: SERIF, fontSize: 120 * k, lineHeight: 1, color: '#FFE08A', whiteSpace: 'nowrap',
        textShadow: `0 ${4 * k}px ${18 * k}px rgba(0,0,0,0.9), 0 0 ${30 * k}px rgba(242,194,48,0.45)`}}>
        {ftTxt}<span style={{fontFamily: LABEL, fontWeight: 600, fontSize: 52 * k, letterSpacing: 3 * k, marginLeft: 12 * k}}>FT</span></div>}
      <LightHit t={t} t0={v.line} x={pa.x} y={pa.y} color={P.AMBER} W={W} H={H} />
      <LightHit t={t} t0={v.zone} x={zc.x} y={zc.y} color={P.AMBER} W={W} H={H} />
      {tag(lineP.x, lineP.y, '4K ZONE · 5.6 FT', P.AMBER, tagO, true)}
      {tag(sofaP.x, sofaP.y, 'SOFA · 9 FT', P.INK, tagO)}
      {/* a soft fade over the bottom 420 px (Shorts captions/UI): calms the sofa foreground there */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1360 * k, bottom: 0,
        background: 'linear-gradient(to bottom, rgba(6,8,13,0) 0%, rgba(6,8,13,0.55) 45%, rgba(6,8,13,0.82) 100%)'}} />
      {/* TV-on flash on frame 0's hit */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 38%, rgba(220,230,255,0.5), transparent 60%)',
        opacity: Math.exp(-t / 0.2) * 0.8, mixBlendMode: 'screen'}} />
      {/* the payoff bloom */}
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${zc.x}px ${zc.y}px, ${P.AMBER}88, transparent 55%)`,
        opacity: 0.55 * pulse, mixBlendMode: 'screen'}} />
    </AbsoluteFill>
  );
};
