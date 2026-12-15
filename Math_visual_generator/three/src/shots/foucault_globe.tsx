/** foucault: the turning globe with three floor discs (North Pole, Paris, equator), and Act 2's walk with an arrow.
 * One timeline for every 3D stretch: the branch is picked by the section playing (p.sections), so any shots3d span
 * between "cold" and "check" can use this comp. props.mode 'cold' = the 2 s payoff-first open (before "hook").
 *
 * Physics, not keyed angles: each disc rides the globe (Earth group turns by `spin` about +Y, west to east), and its
 * swing direction, measured against its own floor, turns clockwise by sin(lat) x spin (parallel transport along the
 * latitude circle; 360 deg x sin(lat) per sidereal day). So the pole swing stays fixed in space, the equator swing
 * never turns against its floor, and in Paris the swing ends a carried day a quarter turn (360 x (1 - sin 48.85 deg)
 * = 89 deg) from where it started in space: the same numbers verify.py checks.
 */
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, fresnelMat, useT} from '../lib';
import {Glow, RigS, SceneBg, Sky, clamp01, lerp, pt, smooth, smoother, useEarthTex, useSky} from './sunlight_age_common';

const R = 1.6, D2R = Math.PI / 180, TAU = Math.PI * 2;
const SERIF = "Cambria, Georgia, serif", MONO_F = "Consolas, 'Courier New', monospace";
const LAT = [90, 48.85, 0], LON = [0, 2.35, 2.35];
const SIN = LAT.map((l) => Math.sin(l * D2R));
const RD = 0.3, LIFT = 0.025;
const STONE = '#3b2b22', BRASS = '#c9a25a', WARM_KEY = '#fff1dc';

// ---------- geometry on the globe (Earth frame: +Y north, lon 0 at +x, east toward -z; matches SphereGeometry UVs) ----------
export const geo = (lat: number, lon: number, r = 1) => {
  const a = lat * D2R, b = lon * D2R;
  return new THREE.Vector3(r * Math.cos(a) * Math.cos(b), r * Math.sin(a), -r * Math.cos(a) * Math.sin(b));
};
const east = (lon: number) => new THREE.Vector3(-Math.sin(lon * D2R), 0, -Math.cos(lon * D2R));
const north = (lat: number, lon: number) => geo(lat, lon).cross(east(lon)).normalize();
/** Local frame of a floor at (lat, lon): x east, y north, z up. */
const floorBasis = (lat: number, lon: number) => new THREE.Matrix4().makeBasis(east(lon), north(lat, lon), geo(lat, lon));
const ry = (v: THREE.Vector3, a: number) => v.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), a);

const useGeo = <G extends THREE.BufferGeometry>(make: () => G, deps: unknown[]): G => {
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const g = React.useMemo(make, deps);
  React.useEffect(() => () => g.dispose(), [g]);
  return g;
};
/** Thin flat quads (crisp at 1080p, unlike 1 px GL lines): ticks of a floor ring, in the disc's xy plane. */
const tickGeo = (n: number, r0: number, r1: number, w: number) => {
  const pos: number[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU, major = i === 0, rr0 = major ? r0 - (r1 - r0) * 1.4 : i % 6 === 0 ? r0 - (r1 - r0) * 0.5 : r0;
    const d = [Math.sin(a), Math.cos(a)], q = [Math.cos(a) * w * (major ? 1.6 : 1) / 2, -Math.sin(a) * w * (major ? 1.6 : 1) / 2];
    const P = (r: number, s: number) => [d[0] * r + q[0] * s, d[1] * r + q[1] * s, 0];
    const A = P(rr0, -1), B = P(r1, -1), C = P(r1, 1), D = P(rr0, 1);
    pos.push(...A, ...B, ...C, ...A, ...C, ...D);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); return g;
};
/** A ribbon along a polyline lying on the sphere (normal = radial): trails, latitude circles, walked paths. */
const ribbonGeo = (pts: THREE.Vector3[], w: number) => {
  const pos: number[] = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const a = pts[i], b = pts[i + 1], t = b.clone().sub(a), n = a.clone().normalize();
    if (t.lengthSq() < 1e-12) continue;
    const s = t.clone().cross(n).normalize().multiplyScalar(w / 2);
    const A = a.clone().add(s), B = b.clone().add(s), C = b.clone().sub(s), D = a.clone().sub(s);
    pos.push(A.x, A.y, A.z, B.x, B.y, B.z, C.x, C.y, C.z, A.x, A.y, A.z, C.x, C.y, C.z, D.x, D.y, D.z);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); return g;
};
const flat = (color: string, o: number, extra: Partial<THREE.MeshBasicMaterialParameters> = {}) =>
  ({color, transparent: true, opacity: o, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, ...extra});

// ---------- real photos (shared with foucault_real.tsx): grade toward the ember palette, the floor push-in ----------
export const GRADE = 'sepia(0.28) saturate(1.12) contrast(1.06) brightness(0.92)';
export const Vignette: React.FC<{o?: number}> = ({o = 1}) =>
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 55%, rgba(8,5,4,0.6) 100%)', opacity: o}} />;
/** Panthéon floor (fc_floor.jpg, 1920x1440; the pendulum's centre under the glass table at ~(960, 560)). k 0..1 = push-in;
 * k = 1 is the framing the 3D Paris disc close-up dissolves from/into. Starts at 1.25x so the visitors' feet stay out. */
export const FloorPhoto: React.FC<{k: number; o: number; W: number; H: number}> = ({k, o, W, H}) => {
  if (o <= 0.003) return null;
  const z = lerp(1.25, 2.1, k) * W / 1920, cx = 960, cy = lerp(600, 560, k);
  return <>
    <Img src={staticFile('fc_floor.jpg')} style={{position: 'absolute', left: W / 2 - cx * z, top: H / 2 - cy * z, width: 1920 * z, height: 1440 * z,
      opacity: o, filter: GRADE}} />
    <Vignette o={o} />
  </>;
};
/** The video's one transition kind: a slanted wipe with a thin AMBER edge. k 0..1 reveals `children` left to right. */
export const Wipe: React.FC<{k: number; W: number; color: string; children: React.ReactNode}> = ({k, W, color, children}) => {
  if (k <= 0.001) return null;
  const x = lerp(-18, 118, smoother(k)), sl = 18;
  return <>
    <AbsoluteFill style={{clipPath: `polygon(0 0, ${x}% 0, ${x - sl}% 100%, 0 100%)`}}>{children}</AbsoluteFill>
    {k < 0.999 && <div style={{position: 'absolute', left: `${x - sl / 2}%`, top: '-10%', width: 4 * W / 1920, height: '120%', background: color,
      transform: `rotate(${Math.atan2(sl * W / 100, 1080 * W / 1920) / D2R}deg)`, boxShadow: `0 0 ${18 * W / 1920}px ${color}`}} />}
  </>;
};

// ---------- one floor disc riding the globe ----------
type DiscState = {o: number; psi: number; fan: number; fanFrom: number; fanColor: string; glow: number; ghost?: number; arrow?: number; bob: number};
const Disc: React.FC<{i: number; s: DiscState; P: Record<string, string>; t: number}> = ({i, s, P, t}) => {
  const ticks = useGeo(() => tickGeo(24, RD * 0.8, RD * 0.93, 0.011), []);
  const rim = useGeo(() => new THREE.RingGeometry(RD * 0.955, RD, 96), []);
  const fanA = useGeo(() => new THREE.CircleGeometry(RD * 0.78, 96, Math.PI / 2 - s.fanFrom - s.fan, Math.max(1e-4, s.fan)),
    [Math.round(s.fan * 2000), Math.round(s.fanFrom * 2000)]);
  const m = React.useMemo(() => floorBasis(LAT[i], LON[i]), [i]);
  const pos = geo(LAT[i], LON[i], R + LIFT);
  if (s.o <= 0.003) return null;
  const swing = Math.sin(t * TAU / 1.6) * RD * 0.62 * s.bob;   // the bob's swing, drawn at a watchable 1.6 s
  const dir = new THREE.Vector3(Math.sin(s.psi), Math.cos(s.psi), 0);
  return (
    <group position={pos} quaternion={new THREE.Quaternion().setFromRotationMatrix(m)}>
      <mesh renderOrder={2} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[RD, RD * 1.02, 0.03, 96]} /><meshStandardMaterial color={STONE} roughness={0.85} transparent opacity={s.o} /></mesh>
      <mesh geometry={rim} position={[0, 0, 0.0165]} renderOrder={3}><meshBasicMaterial {...flat(P.LIME, 0.55 * s.o)} /></mesh>
      <mesh geometry={ticks} position={[0, 0, 0.017]} renderOrder={3}><meshBasicMaterial {...flat(P.LIME, 0.95 * s.o)} /></mesh>
      {s.fan > 0.002 && <group position={[0, 0, 0.018]}>
        <mesh geometry={fanA} renderOrder={4}><meshBasicMaterial {...flat(s.fanColor, 0.38 * s.o)} /></mesh>
        <mesh geometry={fanA} rotation={[0, 0, Math.PI]} renderOrder={4}><meshBasicMaterial {...flat(s.fanColor, 0.38 * s.o)} /></mesh>
      </group>}
      {(s.ghost ?? 0) > 0.01 && <mesh position={[0, 0, 0.019]} rotation={[0, 0, -s.fanFrom]} renderOrder={5}>
        <planeGeometry args={[0.012, RD * 1.6]} /><meshBasicMaterial {...flat(P.ICE, 0.45 * (s.ghost ?? 0) * s.o)} /></mesh>}
      <mesh position={[0, 0, 0.02]} rotation={[0, 0, -s.psi]} renderOrder={6}>
        <planeGeometry args={[0.02, RD * 1.62]} /><meshBasicMaterial {...flat(P.ICE, s.o)} /></mesh>
      {(s.arrow ?? 0) > 0.01 && <mesh position={dir.clone().multiplyScalar(RD * 0.86).setZ(0.021)} rotation={[0, 0, -s.psi]} renderOrder={7}>
        <circleGeometry args={[0.055 * (s.arrow ?? 0), 3, Math.PI / 2]} /><meshBasicMaterial {...flat(P.ICE, s.o)} /></mesh>}
      <mesh position={dir.clone().multiplyScalar(swing).setZ(0.06)}><sphereGeometry args={[0.03, 24, 16]} />
        <meshStandardMaterial color={BRASS} metalness={1} roughness={0.28} transparent opacity={s.o} /></mesh>
      <mesh position={dir.clone().multiplyScalar(swing * 0.5).setZ(0.185)}
        quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-dir.x * swing, -dir.y * swing, 0.25).normalize())}>
        <cylinderGeometry args={[0.002, 0.002, Math.hypot(swing, 0.25), 6]} /><meshBasicMaterial {...flat(P.DIM, 0.6 * s.o)} /></mesh>
      {s.glow > 0.01 && <Glow pos={new THREE.Vector3(0, 0, 0.05)} scale={RD * 3.2 * s.glow} color={P.AMBER} o={0.55 * s.glow * s.o} />}
    </group>
  );
};

// ---------- the walker (Act 2): a small figure carrying an arrow that is never turned ----------
type WalkerState = {o: number; at: THREE.Vector3; head: THREE.Vector3; arrow: THREE.Vector3; ao: number};
const Walker: React.FC<{w: WalkerState; P: Record<string, string>}> = ({w, P}) => {
  if (w.o <= 0.003) return null;
  const up = w.at.clone().normalize(), f = w.head.clone().normalize(), x = f.clone().cross(up).normalize();
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, up, f.clone().negate()));
  const qa = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), w.arrow.clone().normalize());
  const base = w.at.clone().normalize().multiplyScalar(R + 0.004), h = 0.17;
  const chest = base.clone().add(up.clone().multiplyScalar(h * 0.62));
  return (<group>
    <group position={base} quaternion={q}>
      <mesh position={[0, h * 0.34, 0]}><capsuleGeometry args={[h * 0.15, h * 0.38, 4, 12]} /><meshStandardMaterial color={P.INK} roughness={0.6} transparent opacity={w.o} /></mesh>
      <mesh position={[0, h * 0.82, 0]}><sphereGeometry args={[h * 0.13, 16, 12]} /><meshStandardMaterial color={P.INK} roughness={0.6} transparent opacity={w.o} /></mesh>
    </group>
    {w.ao > 0.01 && <group position={chest.clone().add(w.arrow.clone().normalize().multiplyScalar(0.13))} quaternion={qa}>
      <mesh><cylinderGeometry args={[0.015, 0.015, 0.24, 10]} /><meshBasicMaterial {...flat(P.ICE, w.ao * w.o)} /></mesh>
      <mesh position={[0, 0.165, 0]}><coneGeometry args={[0.045, 0.09, 16]} /><meshBasicMaterial {...flat(P.ICE, w.ao * w.o)} /></mesh>
    </group>}
  </group>);
};

// ---------- walk path: pole -> (0,0) -> (0,90E) -> pole, with the parallel-transported arrow ----------
/** u in [0,3]: leg 1 south on lon 0, leg 2 east on the equator, leg 3 north on lon 90 E. Arrow: ahead on leg 1, and
 * never turned, so it is "south" on legs 2 and 3 (a great circle keeps the angle between the arrow and the path). */
const walkAt = (u: number, span = 90) => {
  const k = clamp01(u - Math.floor(Math.min(u, 2.9999))), leg = Math.min(2, Math.floor(Math.min(u, 2.9999)));
  if (leg === 0) { const lat = 90 - 90 * k; return {at: geo(lat, 0, R), head: north(Math.min(lat, 89.9), 0).negate(), arrow: north(Math.min(lat, 89.9), 0).negate()}; }
  if (leg === 1) { const lon = span * k; return {at: geo(0, lon, R), head: east(lon), arrow: new THREE.Vector3(0, -1, 0)}; }
  const lat = 90 * k; return {at: geo(lat, span, R), head: north(Math.min(lat, 89.9), span), arrow: north(Math.min(lat, 89.9), span).negate()};
};
const pathPts = (u: number, span = 90, n = 120) => {
  const pts: THREE.Vector3[] = []; const N = Math.max(2, Math.ceil(n * u / 3));
  for (let i = 0; i <= N; i++) pts.push(walkAt((u * i) / N, span).at.clone().multiplyScalar(1.004));
  return pts;
};
const latCircle = (lat: number, upto = TAU, n = 180) =>
  Array.from({length: n + 1}, (_, i) => geo(lat, (upto * i / n) / D2R, R * 1.004));

// ---------- 2D overlays ----------
const Lbl: React.FC<{x: number; y: number; text: string; o: number; color: string; u: number; size?: number; font?: string}> =
  ({x, y, text, o, color, u, size = 46, font = SERIF}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, opacity: o, transform: `translate(-50%,-50%) translateY(${(1 - o) * 12 * u}px)`,
    fontFamily: font, fontWeight: 700, fontSize: size * u, color, letterSpacing: 1.5 * u, whiteSpace: 'nowrap',
    textShadow: `0 ${3 * u}px ${18 * u}px rgba(0,0,0,0.9)`}}>{text}</div>);
const Note: React.FC<{text: string; o: number; P: Record<string, string>; u: number; right?: boolean}> = ({text, o, P, u, right}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', [right ? 'right' : 'left']: 48 * u, top: 40 * u, opacity: o * 0.85, fontFamily: MONO_F,
    fontSize: 22 * u, letterSpacing: 3 * u, color: P.DIM, textTransform: 'uppercase'}}>{text}</div>);
/** 'ring' hit (identity hits: crisp shockwave rings, no sparks or flash). */
const Ring: React.FC<{t: number; t0: number; x: number; y: number; color: string; u: number}> = ({t, t0, x, y, color, u}) => {
  const k = (t - t0) / 0.8; if (k < 0 || k > 1) return null;
  return <>{[0, 0.18].map((d) => { const kk = clamp01((k - d) / (1 - d)), r = (40 + 520 * smooth(kk)) * u; return kk <= 0 ? null :
    <div key={d} style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%',
      border: `${(5 - 3 * kk) * u}px solid ${color}`, opacity: (1 - kk) * 0.9}} />; })}</>;
};

// ---------- the timeline ----------
type View = {az: number; el: number; dist: number; fov: number; look: THREE.Vector3};
type State = {
  spin: number; ground: number; view: View; disc: DiscState[]; earthO: number; axis: number;
  walker: WalkerState; trail: THREE.Vector3[]; trailO: number; lat: {lat: number; upto: number; o: number}[];
  caps: {lat0: number; lat1: number; lon0: number; lon1: number; o: number; color: string}[];
  ghostArrow: number; arc: number; arcAngle: number; arcSpan: number;
  labels: {at?: THREE.Vector3; disc?: number; x?: number; y?: number; text: string; o: number; color: string; size?: number}[];
  notes: string[]; noteO: number; hits: number[]; push: number; strike: number; cut: number;
  floor: number; floorK: number; wipe: number;
};
const V = (az: number, el: number, dist: number, fov = 32, look = new THREE.Vector3(0, 0.12, 0)): View => ({az, el, dist, fov, look});
const mixV = (a: View, b: View, k: number): View => k <= 0 ? a : k >= 1 ? b :
  ({az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), dist: lerp(a.dist, b.dist, k), fov: lerp(a.fov, b.fov, k), look: a.look.clone().lerp(b.look, k)});
const WIDE = V(24, 34, 8.4, 30, new THREE.Vector3(0, 0.3, 0)), WALKV = V(-45, 36, 7.6, 30, new THREE.Vector3(0, 0.45, 0)), TOP = V(-45, 84, 3.2, 32, new THREE.Vector3(0, R * 0.92, 0));
const CLOSE = (dist: number) => V(18, 62, dist, 30, geo(LAT[1], LON[1], R).add(north(LAT[1], LON[1]).multiplyScalar(0.02)));
const MID = V(22, 46, 6.6, 30, new THREE.Vector3(0, 0.5, 0));
/** Follow the walker: look between the globe's centre and the walker, from above it and a little toward WALKV, so the
 * figure and its arrow read large while the curved ground and the limb stay in frame. */
const followV = (at: THREE.Vector3): View => {
  const n = at.clone().normalize(), w = new THREE.Vector3(Math.cos(36 * D2R) * Math.cos(-45 * D2R), Math.sin(36 * D2R), Math.cos(36 * D2R) * Math.sin(-45 * D2R));
  const d = n.multiplyScalar(0.75).add(w.multiplyScalar(0.55)).normalize();
  return V(Math.atan2(d.z, d.x) / D2R, Math.asin(d.y) / D2R, 4.4, 30, at.clone().normalize().multiplyScalar(R * 0.6));
};
const discs = (o: number[], psi0 = [0, 0, 0]): DiscState[] => o.map((oo, i) => ({o: oo, psi: psi0[i], fan: 0, fanFrom: psi0[i], fanColor: '#FFD08A', glow: 0, bob: 1}));
/** Swing against its floor, as a function of the Earth's turn (rad): clockwise by sin(lat) per radian. */
const setSwing = (d: DiscState[], spin: number, from = 0, fans = false, P?: Record<string, string>) => d.forEach((s, i) => {
  s.psi = s.fanFrom + SIN[i] * spin; if (fans) { s.fan = SIN[i] * Math.max(0, spin - from); s.fanFrom = s.fanFrom + SIN[i] * from; s.psi = s.fanFrom + s.fan; }
  if (P) s.fanColor = i === 1 ? P.AMBER : P.ICE;
});

const DAY = 86164;  // sidereal day, s

const timeline = (p: ShotProps, t: number, P: Record<string, string>): State => {
  const S = p.sections, sec = Object.entries(S).filter(([, v]) => v <= t + 1e-6).sort((a, b) => b[1] - a[1])[0]?.[0] ?? 'cold';
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s ?? sec);
  const st: State = {spin: 0, ground: 0, view: WIDE, disc: discs([1, 1, 1]), earthO: 1, axis: 0,
    walker: {o: 0, at: geo(90, 0, R), head: new THREE.Vector3(1, 0, 0), arrow: new THREE.Vector3(1, 0, 0), ao: 0}, trail: [], trailO: 0, lat: [], caps: [],
    ghostArrow: 0, arc: 0, arcAngle: 0, arcSpan: 0, labels: [], notes: [], noteO: 1, hits: [], push: 0, strike: 0, cut: 0,
    floor: 0, floorK: 1, wipe: 0};
  const mode = (p.mode as string) ?? sec;

  if (mode === 'cold') {  // payoff image first: mid-day of the proof, fans part-swept, unexplained
    st.ground = 1; st.spin = TAU * (0.72 + 0.04 * t / p.dur);
    setSwing(st.disc, st.spin, 0, true, P);
    st.view = mixV(V(30, 36, 8.9, 30, WIDE.look), WIDE, smooth(t / p.dur));
    st.notes = ['DISCS NOT TO SCALE']; st.wipe = clamp01((t - (p.dur - 0.45)) / 0.45);
  } else if (sec === 'hook') {  // close on the Paris floor: the swing creeps clockwise against the floor ticks
    const t0 = c('creep'), rate = TAU / DAY * 3600;  // TIME-LAPSE x3600: 1 s of screen = 1 h
    st.ground = 1; st.disc = discs([0, 1, 0]);
    st.spin = Math.max(0, t - t0) * rate; setSwing(st.disc, st.spin, 0, true, {...P, AMBER: P.ICE});
    st.view = CLOSE(lerp(1.95, 1.7, smooth(t / 4))); st.disc[1].ghost = smooth((t - t0) / 0.6);
    st.floor = 1 - smooth(t / 0.6);
    st.notes = [t > t0 ? 'TIME-LAPSE ×3600 · 1 s = 1 h' : '']; st.noteO = smooth((t - t0) / 0.4);
  } else if (sec === 'loop' || sec === 'wonder') {
    const L = S.loop, SP0 = -19.7;  // offset: Paris sits just left of centre on "Three"
    st.ground = 0.95; st.spin = (t - cue(p, 'Three', 1, 'loop')) * TAU / 20 + SP0;  // 1 day in 20 s; the camera drifts 5% behind
    if (sec === 'loop') {
      const tS = c('spin'), tT = c('Three'), tW = c('walk');
      st.disc = discs([0, 1, 2].map((i) => smoother((t - tT - 0.25 * i) / 0.45)));
      st.axis = smooth((t - tS + 0.1) / 0.5);
      st.view = mixV(V(10, 18, 7.4), WIDE, smoother((t - L) / 3.5));
      const k = clamp01((t - tW) / 1.0); const wo = Math.min(smooth(k * 4), 1 - smooth((k - 0.75) * 4));
      const a = walkAt(0.55 + 0.18 * k); st.walker = {o: wo, ...a, ao: 1};  // tease only: unexplained
      st.labels = [0, 1, 2].map((i) => ({at: geo(LAT[i], LON[i] + 0, R + 0.32), text: '?', o: smooth((t - tT - 0.25 * i - 0.3) / 0.4), color: P.INK, size: 60}));
    } else {
      const tN = c('nothing'), tSide = c('sideways');
      st.view = V(24 + (t - S.wonder) * 2.2, 22, 6.0);
      st.labels = [0, 1, 2].map((i) => ({at: geo(LAT[i], LON[i], R + 0.32), text: '?', o: 1 - smooth((t - tN) / 0.6) * 0.4, color: P.INK, size: 60}));
      st.push = smooth((t - tN) / 0.4); st.strike = smooth((t - tSide - 0.15) / 0.3); st.hits = [c('why')];
    }
    setSwing(st.disc, st.spin - SP0 + 0.6);
    st.notes = ['DISCS NOT TO SCALE'];
  } else if (sec === 'pole' || sec === 'falsewin' || sec === 'equator') {
    const tSp = cue(p, 'spins', 1, 'pole'), tSeen = cue(p, 'seen', 1, 'pole');
    const rate = TAU / 8;  // 1 day in 8 s
    st.spin = Math.max(0, t - tSp) * rate;
    const pv = V(20, 52, 2.4, 30, geo(90, 0, R));
    const g = smooth((t - tSeen) / 1.2), spinSeen = Math.max(0, t - tSeen) * rate;
    st.disc = discs([1, 0, 0]); st.notes = ['1 DAY IN 8 s', 'DISCS NOT TO SCALE'];
    st.view = {...pv, az: pv.az - g * spinSeen / D2R};
    if (sec === 'pole') {
      const z1 = smoother((t - 0.45) / 1.9), z2 = smoother((t - 2.0) / 1.5), sw = smooth((t - 1.6) / 0.6);
      st.floor = 1 - smooth((t - 0.1) / 0.5);
      st.view = mixV(mixV(CLOSE(1.95), MID, z1), st.view, z2);
      st.disc = discs([sw, 1 - sw, 0]); st.noteO = smooth((t - 2.4) / 0.5);
      st.labels = [{at: geo(90, 0, R + 0.55), text: 'SEEN FROM THE ICE', o: g * (1 - smooth((t - S.falsewin + 0.6) / 0.4)), color: P.LIME, size: 34}];
    } else {
      const tO = cue(p, 'Only', 1, 'falsewin');
      const back = smoother((t - S.falsewin) / 1.6);
      st.disc = discs([1, back, back]);
      st.view = mixV({...pv, az: pv.az - spinSeen / D2R}, {...WIDE, az: -12 - st.spin / D2R}, back);
      const dim = smooth((t - tO) / 0.4);
      st.disc[1].o *= 1 - 0.75 * dim; st.disc[2].o *= 1 - 0.75 * dim; st.disc[0].glow = dim;
      st.hits = [tO];
      if (sec === 'equator') {  // inertial again, at the equator: the floor tumbles over the limb, never twists
        const E = S.equator, k = smoother((t - E) / 1.4);
        st.disc = discs([1 - k, 1 - k * 0.0, 1]); st.disc[1].o = (1 - k) * 0.25;
        st.spin = lerp(st.spin, (t - E) * TAU / 14 - 0.95, k);
        st.view = mixV(st.view, V(-6, 8, 3.7, 30, geo(0, 0, R * 0.92)), k);
        st.notes = ['1 DAY IN 14 s', 'DISCS NOT TO SCALE'];
      }
    }
    setSwing(st.disc, st.spin);
  } else if (sec === 'proof' || sec === 'stranger' || sec.startsWith('walk')) {
    const tW = cue(p, 'Watch', 1, 'proof'), t1 = cue(p, 'One', 1, 'proof'), t2 = cue(p, 'degree', 1, 'proof');
    const D = t2 - t1;
    st.ground = 1; st.spin = TAU * smoother((t - t1) / D) ; st.hits = [tW];
    setSwing(st.disc, st.spin, 0, true, P);
    st.notes = [`1 DAY IN ${Math.round(D)} s`, 'DISCS NOT TO SCALE'];
    st.view = mixV(V(30, 36, 9.0, 30, WIDE.look), WIDE, smooth((t - S.proof) / 2));
    st.view = {...st.view, az: st.view.az - 2.2 * Math.max(0, t - t2 + 1.5)};  // slow orbit while the result holds
    const lab = (w: string, i: number, text: string, color: string) =>
      ({at: geo(LAT[i], LON[i], R + LIFT), disc: i, text, o: smooth((t - cue(p, w, 1, 'proof')) / 0.35), color, size: 40});
    st.labels = [lab('full', 0, 'FULL TURN', P.ICE), lab('quarters', 1, '3/4 TURN', P.AMBER), lab('degree', 2, '0°', P.INK)];
    if (sec !== 'proof') {  // the stranger picture: no spinning at all, just a round Earth and an arrow
      const tNo = cue(p, 'no', 1, 'stranger'), tAr = cue(p, 'arrow', 1, 'stranger');
      const f = smooth((t - tNo) / 0.8);
      st.disc.forEach((d) => (d.o *= 1 - f)); st.labels.forEach((l) => (l.o *= 1 - f)); st.noteO = 1 - f;
      st.view = mixV(st.view, WALKV, smoother((t - tNo) / 2.2));
      st.walker = {o: smooth((t - tAr) / 0.5), ...walkAt(0), ao: smooth((t - tAr - 0.2) / 0.5)};
      if (sec.startsWith('walk')) {
        const a1 = cue(p, 'Walk', 1, 'walk1'), b1 = S.walk2 - 0.2;
        let u = 0;
        if (sec === 'walk1') u = smoother((t - a1) / (b1 - a1));
        if (sec === 'walk2') { const l = cue(p, 'left', 1, 'walk2'), a = cue(p, 'Walk', 1, 'walk2'); u = 1 + smoother((t - a) / (S.walk3 - 0.2 - a)); if (t < a) u = 1 + 1e-4 * smooth((t - l) / 0.5); }
        if (sec === 'walk3') {
          const a = cue(p, 'walk', 1, 'walk3'), b = cue(p, 'never', 1, 'walk3') - 0.15; u = 2 + smoother((t - a) / (b - a)); if (t < a) u = 2 + 1e-4;
          const tWh = cue(p, 'where', 1, 'walk3'); st.ghostArrow = smooth((t - tWh) / 0.5); st.arc = smooth((t - tWh - 0.3) / 0.8); st.arcSpan = Math.PI / 2;
        }
        const w = walkAt(u); st.walker = {o: 1, ...w, ao: 1};
        const fol = mixV(WALKV, followV(w.at), smoother((t - a1 + 0.6) / 1.6));
        st.view = sec === 'walk3' ? mixV(fol, TOP, smoother((t - cue(p, 'never', 1, 'walk3')) / 2.0)) : fol;
        if (sec === 'walk2') { const l = cue(p, 'left', 1, 'walk2'); const k = smoother((t - l) / 0.6); if (u < 1.02) st.walker.head = walkAt(0.9999).head.lerp(east(0), k).normalize(); }
        if (sec === 'walk3') { const l = cue(p, 'left', 1, 'walk3'); const k = smoother((t - l) / 0.6); if (u < 2.02) st.walker.head = east(90).lerp(north(0, 90), k).normalize(); }
        st.trail = pathPts(u); st.trailO = 0.9;
        st.labels = [{x: 0, y: 0, text: '', o: 0, color: P.INK}];
        st.notes = ['NOT TO SCALE']; st.noteO = 1;
      }
    }
  } else if (sec === 'area') {
    const tN = c('northern'), tQ = c('quarter'), tS = c('smaller');
    st.view = mixV(TOP, V(-45, 40, 5.4, 32, new THREE.Vector3(0, 0.6, 0)), smoother((t - S.area) / 2));
    st.disc = discs([0, 0, 0]); st.walker = {o: 1 - smooth((t - S.area) / 0.6), ...walkAt(3), ao: 1};
    st.trail = pathPts(3); st.trailO = 0.9 * (1 - smooth((t - tS) / 0.5));
    st.lat = [{lat: 0, upto: TAU * smoother((t - tN) / 1.4), o: 1}];
    st.caps = [{lat0: 0, lat1: 90, lon0: -180, lon1: 180, o: 0.12 * smooth((t - tN) / 0.8), color: P.LIME},
      {lat0: 0, lat1: 90, lon0: 0, lon1: 90, o: 0.5 * smooth((t - tQ) / 0.5) * (1 - 0.6 * smooth((t - tS) / 0.5)), color: P.LIME},
      {lat0: 0, lat1: 90, lon0: 0, lon1: 45, o: 0.6 * smooth((t - tS - 0.3) / 0.5), color: P.LIME}];
    st.ghostArrow = 1 - smooth((t - tS) / 0.4); st.arc = 1; st.arcSpan = Math.PI / 2;
    const ks = smooth((t - tS - 0.6) / 0.6); if (ks > 0) { st.arcSpan = Math.PI / 4; st.arc = ks; st.ghostArrow = ks; }
    st.labels = [{at: geo(45, 45, R + 0.05), text: '1/4', o: smooth((t - tQ - 0.2) / 0.4) * (1 - smooth((t - tS) / 0.4)), color: P.INK, size: 56},
      {at: geo(55, 22, R + 0.05), text: 'SMALLER LOOP', o: smooth((t - tS - 0.4) / 0.4), color: P.INK, size: 30},
      {at: geo(90, 0, R + 0.42), text: ks > 0 ? '45°' : '90°', o: st.arc, color: P.ICE, size: 40}];
    st.notes = ['NOT TO SCALE'];
  } else if (sec === 'connect' || sec === 'paris2') {
    const C0 = S.connect, tA = cue(p, 'arrow', 1, 'connect'), tC = cue(p, 'carries', 1, 'connect');
    st.disc = discs([0, smoother((t - C0) / 0.8), 0]); st.disc[1].arrow = smooth((t - tA) / 0.4);
    const carry = (t0: number) => TAU * smoother((t - t0) / 4.2);
    st.spin = carry(tC); st.view = mixV(V(20, 30, 6.0), V(20, 72, 6.6), smoother((t - tC + 1.2) / 1.6));  // high enough to see the whole latitude circle (horizon acos(R/d) ~ 76°)
    st.trail = latCircle(LAT[1], st.spin); st.trailO = 0.85;
    st.notes = ['DISCS NOT TO SCALE'];
    if (sec === 'paris2') {
      const tP = cue(p, 'patch', 1, 'paris2'), tQ = cue(p, 'quarter', 1, 'paris2'), tR = cue(p, 'ride', 1, 'paris2');
      st.caps = [{lat0: LAT[1], lat1: 90, lon0: -180, lon1: 180, o: 0.42 * smooth((t - tP) / 0.6), color: P.LIME},
        {lat0: 0, lat1: 90, lon0: -180, lon1: 180, o: 0.08 * smooth((t - tQ) / 0.6), color: P.LIME}];
      st.lat = [{lat: 0, upto: TAU, o: smooth((t - tQ) / 0.6) * 0.7}];
      st.spin = TAU + carry(tR);
      st.disc[1].ghost = smooth((t - tR) / 0.4);
      st.labels = [{at: geo(72, 2, R + 0.2), text: '≈ 1/4', o: smooth((t - tQ) / 0.4), color: P.INK, size: 50}];
    }
    setSwing(st.disc, st.spin);
    if (sec === 'paris2') { st.disc[1].fanFrom = SIN[1] * TAU; st.disc[1].psi = st.disc[1].fanFrom + SIN[1] * (st.spin - TAU); }
  } else if (sec === 'finale') {  // scale_journey back in: globe -> Paris -> the floor photo (foucault_real takes over)
    const F0 = S.finale, tPa = cue(p, 'Paris', 1, 'finale'), tTh = cue(p, 'three', 1, 'finale');
    st.ground = 1; st.disc = discs([0, 1, 0]);
    st.spin = Math.max(0, t - tPa) * TAU / DAY * 3600 * 1.5;
    setSwing(st.disc, st.spin, 0, true, {...P, AMBER: P.ICE});
    st.disc[1].ghost = smooth((t - tPa) / 0.6);
    if (t > tTh) st.disc[1].fanColor = P.AMBER;
    st.view = mixV(WIDE, CLOSE(1.95), smoother((t - F0 - 0.2) / Math.max(1, tPa - F0 + 0.4)));
    st.labels = [{at: geo(LAT[1], LON[1], R + LIFT), disc: 1, text: '3/4 TURN A DAY', o: smooth((t - tTh) / 0.35) * (1 - smooth((t - p.dur + 0.9) / 0.4)), color: P.AMBER, size: 40}];
    st.notes = [t > tPa ? 'TIME-LAPSE ×5400 · 1 s = 1.5 h' : 'DISCS NOT TO SCALE']; st.noteO = 1 - smooth((t - p.dur + 0.9) / 0.4);
    st.floor = smooth((t - p.dur + 0.7) / 0.6);
  } else if (sec === 'check') {
    const tE = cue(p, 'equator', 1, 'check'), tR = cue(p, 'right', 1, 'check');
    st.disc = discs([1, 0, smooth((t - tE) / 0.6)]); st.view = mixV(V(20, 42, 5.8), V(20, 24, 6.2), smoother((t - tE) / 1.6));
    st.spin = (t - S.check) * TAU / 10; setSwing(st.disc, st.spin);
    const shrink = smoother((t - S.check - 0.2) / 1.6);
    st.lat = [{lat: lerp(80, 89.6, shrink), upto: TAU, o: 1 - smooth((t - tE) / 0.5)}, {lat: 0, upto: TAU * smoother((t - tE) / 1.2), o: 1}];
    st.caps = [{lat0: 0, lat1: 90, lon0: -180, lon1: 180, o: 0.35 * smooth((t - tE - 0.6) / 0.8), color: P.LIME}];
    st.labels = [{at: geo(90, 0, R + 0.5), text: 'FLOOR: A FULL TURN AHEAD', o: smooth((t - cue(p, 'full', 1, 'check')) / 0.4) * (1 - smooth((t - tE) / 0.4)), color: P.LIME, size: 32},
      {x: p.width * 0.8, y: p.height * 0.42, text: 'GAP: 0', o: smooth((t - tR) / 0.4), color: P.INK, size: 44}];
    st.notes = ['1 DAY IN 10 s', 'DISCS NOT TO SCALE'];
  }
  return st;
};

const camOf = (v: View, extraAz = 0): Cam => {
  const az = (v.az + extraAz) * D2R, el = v.el * D2R;
  const look = v.look.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), -extraAz * D2R);  // riding the globe: the target turns too
  const pos = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(v.dist).add(look);
  return {pos, look, fov: v.fov};
};

const Cap: React.FC<{c: State['caps'][number]}> = ({c}) => {
  const g = useGeo(() => new THREE.SphereGeometry(R * 1.003, 96, 48, Math.PI + c.lon0 * D2R, (c.lon1 - c.lon0) * D2R, (90 - c.lat1) * D2R, (c.lat1 - c.lat0) * D2R),
    [c.lat0, c.lat1, c.lon0, c.lon1]);
  return c.o <= 0.003 ? null : <mesh geometry={g} renderOrder={1}><meshBasicMaterial {...flat(c.color, c.o, {side: THREE.FrontSide})} /></mesh>;
};
const Ribbon: React.FC<{pts: THREE.Vector3[]; w: number; color: string; o: number; order?: number}> = ({pts, w, color, o, order = 8}) => {
  const g = useGeo(() => ribbonGeo(pts, w), [pts]);
  return o <= 0.003 || pts.length < 2 ? null : <mesh geometry={g} renderOrder={order}><meshBasicMaterial {...flat(color, o)} /></mesh>;
};

export const FoucaultGlobe: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = p.palette, W = p.width, H = p.height, u = W / 1920;
  const earth = useEarthTex(), sky = useSky(1600, 23);
  const rim = React.useMemo(() => fresnelMat('#ffb070', 4.0, 0.42), []);
  const s = timeline(p, t, P);
  const cam = camOf(s.view, -s.ground * s.spin / D2R);
  const spinM = new THREE.Matrix4().makeRotationY(s.spin);
  const world = (v: THREE.Vector3) => v.clone().applyMatrix4(spinM);
  const key = cam.pos.clone().normalize().multiplyScalar(8).add(new THREE.Vector3(0, 5, 0)).add(cam.pos.clone().cross(new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(-2.5));
  const hidden = (v: THREE.Vector3) => { const d = v.clone().sub(cam.pos), L = d.length(); d.normalize(); const b = cam.pos.dot(d), cc = cam.pos.lengthSq() - R * R, q = b * b - cc;
    return q > 0 && -b - Math.sqrt(q) > 1e-3 && -b - Math.sqrt(q) < L - 1e-3; };
  // the walked arrow's start (ghost) and the turn arc at the pole
  const arcPts = s.arc > 0 ? Array.from({length: 41}, (_, i) => geo(79, (s.arcSpan * s.arc * i / 40) / D2R, R * 1.006)) : [];
  if (!earth) return null;
  const sp = pt(world(geo(LAT[1], LON[1], R)), cam, W, H);
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <SceneBg color={P.BG} />
        <RigS cam={cam} />
        <Sky geo={sky} o={0.5} />
        <hemisphereLight args={['#ffe6cc', '#4a3426', 0.85]} />
        <directionalLight position={key} intensity={2.9} color={WARM_KEY} />
        <directionalLight position={cam.pos.clone().multiplyScalar(-1).add(new THREE.Vector3(0, 2, 0))} intensity={0.6} color={P.ICE} />
        <group rotation={[0, s.spin, 0]}>
          <mesh renderOrder={0}><sphereGeometry args={[R, 160, 120]} /><meshStandardMaterial map={earth} color={'#f2e2d2'} roughness={0.92} metalness={0} emissiveMap={earth} emissive={'#ffffff'} emissiveIntensity={0.45} /></mesh>
          <mesh scale={1.0008}><sphereGeometry args={[R, 128, 96]} /><meshBasicMaterial color={'#24404c'} blending={THREE.AdditiveBlending} transparent depthWrite={false} toneMapped={false} /></mesh>
          {s.caps.map((c, i) => <Cap key={i} c={c} />)}
          {s.lat.map((l, i) => <Ribbon key={i} pts={latCircle(l.lat, l.upto)} w={0.02} color={P.LIME} o={l.o} order={9} />)}
          {s.trailO > 0 && s.trail.length > 1 && <Ribbon pts={s.trail} w={0.016} color={P.INK} o={s.trailO} />}
          {s.disc.map((d, i) => <Disc key={i} i={i} s={d} P={P} t={t} />)}
          <Walker w={s.walker} P={P} />
          {s.ghostArrow > 0.01 && <group position={[0.13, R + 0.105, 0]} rotation={[0, 0, -Math.PI / 2]}>
            <mesh><cylinderGeometry args={[0.015, 0.015, 0.24, 10]} /><meshBasicMaterial {...flat(P.ICE, 0.45 * s.ghostArrow)} /></mesh>
            <mesh position={[0, 0.165, 0]}><coneGeometry args={[0.045, 0.09, 16]} /><meshBasicMaterial {...flat(P.ICE, 0.45 * s.ghostArrow)} /></mesh>
          </group>}
          {arcPts.length > 1 && <Ribbon pts={arcPts} w={0.04} color={P.ICE} o={s.arc} order={10} />}
        </group>
        {s.axis > 0.01 && <group>
          <mesh position={[0, 0, 0]}><cylinderGeometry args={[0.012, 0.012, R * 2.7 * s.axis, 12]} /><meshBasicMaterial {...flat(P.INK, 0.85 * s.axis)} /></mesh>
          <mesh position={[0, R * 1.35 * s.axis + 0.05, 0]}><coneGeometry args={[0.05, 0.12, 20]} /><meshBasicMaterial {...flat(P.INK, s.axis)} /></mesh>
        </group>}
        <mesh scale={1.035}><sphereGeometry args={[R, 96, 64]} /><primitive object={rim} attach="material" /></mesh>
      </ThreeCanvas>
      {s.labels.map((l, i) => { if (l.o <= 0.01) return null; const v = l.at ? world(l.at) : null; if (v && hidden(v)) return null;
        const q = v ? pt(v, cam, W, H) : {x: l.x ?? 0, y: l.y ?? 0};
        if (v && l.disc !== undefined) {  // lift the label clear of the disc's on-screen radius
          const c0 = world(geo(LAT[l.disc], LON[l.disc], R + LIFT)), rr = Math.max(...[east(LON[l.disc]), north(LAT[l.disc], LON[l.disc])].map((d) => {
            const e = pt(c0.clone().add(world(d).sub(world(new THREE.Vector3())).multiplyScalar(RD)), cam, W, H); return Math.hypot(e.x - q.x, e.y - q.y); }));
          q.y -= rr + (l.size ?? 46) * u * 0.9;
        }
        return <Lbl key={i} x={q.x} y={q.y} text={l.text} o={l.o} color={l.color} u={u} size={l.size} />; })}
      {s.push > 0.01 && <div style={{position: 'absolute', left: sp.x + 60 * u, top: sp.y - 40 * u, opacity: s.push, fontFamily: SERIF, fontSize: 70 * u, color: P.INK,
        transform: 'translate(-50%,-50%)'}}>←
        {s.strike > 0.01 && <div style={{position: 'absolute', left: '-20%', top: '52%', width: `${140 * s.strike}%`, height: 6 * u, background: P.ROSE, transform: 'rotate(-18deg)'}} />}</div>}
      {s.hits.map((h, i) => <Ring key={i} t={t} t0={h} x={sp.x} y={sp.y} color={P.AMBER} u={u} />)}
      {s.notes.filter(Boolean).map((n, i) => <Note key={i} text={n} o={s.noteO} P={P} u={u} right={i === 1} />)}
      <FloorPhoto k={s.floorK} o={s.floor} W={W} H={H} />
      <Wipe k={s.wipe} W={W} color={P.AMBER}><Img src={staticFile('fc_hook0.png')} style={{width: W, height: H, filter: GRADE}} /><Vignette /></Wipe>
    </AbsoluteFill>
  );
};
