// 3D scenes for "That Famous Solar System Animation Is Wrong". Built on lib.ts (HelioSim's visual standard).
// Geometry notes (ecliptic frame: XZ = ecliptic, +Y = ecliptic north):
// - Our direction of travel around the galaxy (towards Cygnus, galactic l=90 b=0) sits ~59.5 deg above the ecliptic plane,
//   because the ecliptic pole is at galactic (l 96.4, b 29.8). VDIR below encodes that.
// - The ecliptic is inclined 60.2 deg to the galactic plane. In the galactic frame (XZ = galactic plane, +X = travel,
//   +Y = galactic north) the ecliptic normal is ~(0.862, 0.497, 0.097).
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {useLocal} from '../theme';
import {
  Arrow, BLUE, Body, CREAM, DEG, GOLD, Glow, Hud, Label, Labels, MONO, PlaneGrid, Poly, Rig, SANS, Stars, Sun, V, WARN,
  circlePts, fovFor, lerp, projector, ramp, rng, uiScale, useStars, win,
} from './lib';
import {CP_SCENES} from './ClosestPlanet';
import {MP_SCENES} from './MoonPath';

type P = {t: number; tg: number; T: number; w: number; h: number; u: number; mode?: string; tag?: string};

const R = (au: number) => 10 * Math.pow(au, 0.6);           // compressed orbit radii (stated on screen)
const PL = [
  {n: 'MERCURY', au: 0.39, c: '#b9b2a8', ph: 0.4}, {n: 'VENUS', au: 0.72, c: '#e8c98f', ph: 2.1}, {n: 'EARTH', au: 1, c: '#7fb4ff', ph: 4.0},
  {n: 'MARS', au: 1.52, c: '#e0805a', ph: 5.3}, {n: 'JUPITER', au: 5.2, c: '#e3b98a', ph: 1.2}, {n: 'SATURN', au: 9.58, c: '#e9d6a2', ph: 3.3},
];
const PE = 4;                                                // on-screen seconds per Earth orbit
const om = (au: number) => (2 * Math.PI) / (PE * Math.pow(au, 1.5));
const VDIR = V(Math.cos(59.5 * DEG), Math.sin(59.5 * DEG), 0);           // travel direction, ecliptic frame
const VPERP = V(-Math.sin(59.5 * DEG), Math.cos(59.5 * DEG), 0);         // in-plane-of-travel perpendicular
const AHEAD = '#ffd27a', BEHIND = '#8fb8ff';
const fmtT = (t: number) => `T+${Math.max(0, t).toFixed(1)} s`;

// ----------------------------------------------------------------- planetary systems (Sun-relative coordinates)
type Model = 'true' | 'viral';
const orbitTrue = (i: number, tt: number) => {
  const p = PL[i]; const a = p.ph + om(p.au) * tt;            // counter-clockwise seen from ecliptic north
  return V(R(p.au) * Math.cos(a), 0, -R(p.au) * Math.sin(a));
};
const LAG = 0.9;
const orbitViral = (i: number, tt: number) => {              // plane square to the motion (+X), planets lagging in a cone
  const p = PL[i]; const a = p.ph + om(p.au) * tt;
  return V(-LAG * R(p.au), R(p.au) * Math.cos(a), R(p.au) * Math.sin(a));
};
const posOf = (m: Model, i: number, tt: number) => (m === 'true' ? orbitTrue(i, tt) : orbitViral(i, tt));
const dirOf = (m: Model) => (m === 'true' ? VDIR : V(1, 0, 0));
/** Galaxy-frame path of planet i over the last `len` seconds, drawn relative to the Sun's current position. */
const trailPts = (m: Model, i: number, tt: number, S: number, len: number, n = 220) => {
  const d = dirOf(m);
  return Array.from({length: n + 1}, (_, k) => { const tau = (k / n) * len; return posOf(m, i, tt - tau).addScaledVector(d, -S * tau); });
};

const CometTail: React.FC<{tt: number; dir: THREE.Vector3; len: number; o: number}> = ({tt, dir, len, o}) => {
  const parts = useMemo(() => { const r = rng(21); return Array.from({length: 420}, () => ({p0: r(), sp: 0.12 + r() * 0.1, a: r() * 6.283, s: r()})); }, []);
  const d = dir.clone().normalize(); const a1 = Math.abs(d.y) > 0.9 ? V(1, 0, 0) : V(0, 1, 0);
  const e1 = a1.clone().cross(d).normalize(); const e2 = d.clone().cross(e1).normalize();
  return (
    <>
      {[0.12, 0.25, 0.4, 0.6, 0.8].map((k, i) => (
        <Glow key={i} pos={d.clone().multiplyScalar(-len * k)} scale={len * (0.18 + k * 0.25)} color="#ffb04a" opacity={o * (0.55 - k * 0.5)} />
      ))}
      {parts.map((q, i) => {
        const f = (q.p0 + tt * q.sp) % 1; const spread = 1.5 + f * len * 0.22;
        const v = d.clone().multiplyScalar(-f * len).addScaledVector(e1, Math.cos(q.a) * spread * q.s).addScaledVector(e2, Math.sin(q.a) * spread * q.s);
        return <Glow key={`p${i}`} pos={v} scale={1.4 + q.s} color="#ffd9a0" opacity={o * 0.55 * (1 - f)} />;
      })}
    </>
  );
};

type SysOpts = {m: Model; tt: number; S: number; trail: number; o?: number; side?: boolean; comet?: number; planets?: number[]; orbits?: boolean};
/** One planetary system drawn around the Sun at the origin, with galaxy-frame trails (helices) behind it. */
const System: React.FC<SysOpts> = ({m, tt, S, trail, o = 1, side = false, comet = 0, planets = [0, 1, 2, 3, 4, 5], orbits = false}) => {
  const d = dirOf(m);
  return (
    <>
      {comet > 0 && <CometTail tt={tt} dir={d} len={70} o={comet * o} />}
      {orbits && planets.map((i) => (
        <Poly key={`o${i}`} loop pts={m === 'true' ? circlePts(R(PL[i].au), 200, V(1, 0, 0), V(0, 0, 1)) : circlePts(R(PL[i].au), 200, V(0, 1, 0), V(0, 0, 1), V(-LAG * R(PL[i].au), 0, 0))}
              color="#f3d7a0" opacity={0.26 * o} additive={false} />
      ))}
      {trail > 0.05 && planets.map((i) => {
        const p = posOf(m, i, tt); const ahead = p.dot(d) >= 0;
        const c = side ? (ahead ? AHEAD : BEHIND) : PL[i].c;
        return <Poly key={`t${i}`} pts={trailPts(m, i, tt, S, trail)} color={c} opacity={0.55 * o} />;
      })}
      {trail > 0.05 && <Poly pts={[V(), d.clone().multiplyScalar(-S * trail)]} color={GOLD} opacity={0.5 * o} />}
      {planets.map((i) => {
        const p = posOf(m, i, tt); const ahead = p.dot(d) >= 0;
        return <Body key={i} pos={p} r={i >= 4 ? 1.1 : 0.62} color={side ? (ahead ? AHEAD : BEHIND) : PL[i].c} glow={i >= 4 ? 5.5 : 5.5} opacity={o} />;
      })}
      <Sun pos={V()} opacity={o} />
    </>
  );
};

/** Camera looking at `look` from direction d (unit), with travel `dir` pointing screen-right. */
const sideCam = (look: THREE.Vector3, d: THREE.Vector3, dist: number, dir: THREE.Vector3) => ({
  pos: look.clone().addScaledVector(d, dist), look, up: d.clone().cross(dir).normalize(),
});
const perpDir = (dir: THREE.Vector3, alpha: number, tilt: number) => {    // unit vector at angle alpha around dir, tilted towards it
  const a1 = Math.abs(dir.y) > 0.9 ? V(1, 0, 0) : V(0, 1, 0);
  const e1 = a1.clone().cross(dir).normalize(); const e2 = dir.clone().cross(e1).normalize();
  return e1.multiplyScalar(Math.cos(alpha)).addScaledVector(e2, Math.sin(alpha)).multiplyScalar(Math.cos(tilt)).addScaledVector(dir, Math.sin(tilt)).normalize();
};

const Canvas: React.FC<{w: number; h: number; children: React.ReactNode}> = ({w, h, children}) => (
  <ThreeCanvas width={w} height={h} gl={{antialias: true}}>{children}</ThreeCanvas>
);

// ----------------------------------------------------------------- scenes
const VortexViral: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const strike = mode === 'strike';
  const tt = strike ? Math.min(tg, tg - t + 1.0) : tg;                     // strike: motion freezes after 1 s
  const pull = mode === 'pullback' ? ramp(t, 0, 7) : strike ? 1 : 0;
  const S = 9;
  const pr = h > w ? 0.35 : 1;
  const look = V((-22 - pull * 14) * pr, 0, 0);
  const d = perpDir(V(1, 0, 0), -1.15 + tg * 0.03, 0.42);
  const cam = sideCam(look, d, (150 + pull * 70) * (h > w ? 1.25 : 1), V(1, 0, 0));
  const fov = fovFor(w, h, 48);
  const stars = useStars(5, 4000, 6000, null);
  const proj = projector(cam.pos, cam.look, fov, w, h, cam.up);
  const xO = strike ? ramp(t, 1.0, 1.6) : 0;
  const cone = proj(V(-36, 0, 0));
  const labels: Label[] = [
    {v: V(), text: 'SUN', sub: strike ? 'NOT TOWING ANYTHING' : 'flying “like a comet”', o: win(t, 0.5, 99), c: GOLD, side: 'l'},
    {v: orbitViral(2, tt), text: 'EARTH', sub: strike ? undefined : 'trailing behind', o: win(t, 1.0, 99), c: '#9fc4ff'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={cam.pos} look={cam.look} fov={fov} up={cam.up} />
        <Stars geo={stars} />
        <group position={[0, 0, 0]}>
          <System m="viral" tt={tt} S={S} trail={14} comet={1} planets={[0, 1, 2, 3, 4, 5]} />
        </group>
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {xO > 0 && cone.vis && (
        <div style={{position: 'absolute', left: cone.x, top: cone.y, transform: `translate(-50%,-50%) scale(${0.8 + 0.2 * xO})`, opacity: xO,
                     fontFamily: SANS, fontWeight: 300, fontSize: 520 * u, lineHeight: 1, color: WARN, textShadow: `0 0 40px ${WARN}`}}>✕</div>
      )}
      <Hud width={w} height={h} u={u} badge={{text: 'THE VIRAL VERSION', c: WARN}} head={tag} headO={win(t, 0.3, 99)}
           bl={['RECONSTRUCTION · NOT TO SCALE', 'NOT OUR FOOTAGE OF ANY ORIGINAL']} br={[strike ? 'MOTION PAUSED' : fmtT(tg), 'CLAIM: PLANETS TRAIL IN A CONE']} />
    </AbsoluteFill>
  );
};

const FrameSun: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const fov = fovFor(w, h, 50);
  const look = V(0, 0, 0);
  const pos = V(0, 0, 0).add(new THREE.Vector3(Math.cos(28 * DEG) * Math.cos(-1.2 + tg * 0.05), Math.sin(28 * DEG), Math.cos(28 * DEG) * Math.sin(-1.2 + tg * 0.05)).multiplyScalar(120));
  const stars = useStars(7);
  const proj = projector(pos, look, fov, w, h);
  const e = orbitTrue(2, tg); const ev = orbitTrue(2, tg + 0.05).sub(e).normalize();
  const labels: Label[] = [
    {v: e, text: 'EARTH', sub: '29.8 KM/S AROUND THE SUN', o: win(t, 0.6, 99), c: '#9fc4ff'},
    {v: V(0, 0, 0), text: 'SUN', sub: 'held still in this view', o: win(t, 0.3, 99), c: GOLD, side: 'l'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} />
        <Stars geo={stars} />
        <System m="true" tt={tg} S={0} trail={0} orbits />
        <Arrow from={e} dir={ev} len={9} color="#9fc4ff" opacity={ramp(t, 0.8, 1.6)} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={{text: 'SUN-CENTRED FRAME', c: GOLD}}
           bl={['VIEWPOINT: THE SUN', 'DISTANCES COMPRESSED · r ∝ AU^0.6']} br={[fmtT(tg), 'ORBITS SPED UP']} />
    </AbsoluteFill>
  );
};

const FrameSwitch: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const k = ramp(t, 0.8, 2.4);
  const S = 6.5;
  const trail = Math.min(Math.max(0, t - 0.8), 14);
  const look = VDIR.clone().multiplyScalar(-S * trail * 0.42 * k);
  const d = perpDir(VDIR, 0.9 + t * 0.03, 0.12);
  const cam = sideCam(look, d, lerp(120, 175, k), VDIR);
  const fov = fovFor(w, h, 50);
  const stars = useStars(7);
  const proj = projector(cam.pos, cam.look, fov, w, h, cam.up);
  const labels: Label[] = [
    {v: orbitTrue(2, tg), text: 'EARTH', sub: k > 0.5 ? 'path through the galaxy' : undefined, o: win(t, 0.4, 99), c: '#9fc4ff'},
    {v: VDIR.clone().multiplyScalar(-S * trail * 0.7).add(V(0, -2, 0)), text: 'THE SUN’S PATH', o: ramp(t, 4, 5), c: GOLD, side: 'l'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={cam.pos} look={cam.look} fov={fov} up={cam.up} />
        <Stars geo={stars} />
        <System m="true" tt={tg} S={S} trail={trail} planets={[0, 1, 2, 3, 4]} orbits={k < 0.05} />
        <Arrow from={V()} dir={VDIR} len={22} color={GOLD} opacity={k} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={{text: k < 0.5 ? 'SUN-CENTRED FRAME' : 'GALAXY FRAME', c: k < 0.5 ? GOLD : BLUE}}
           bl={['FORWARD MOTION SLOWED · NOT TO SCALE', 'DISTANCES COMPRESSED']} br={[fmtT(tg), 'TIME SPED UP']} />
    </AbsoluteFill>
  );
};

// galactic frame for the tilt scene
const GN = V(0.862, 0.497, 0.097).normalize();                 // ecliptic normal in galactic coords
const tiltBasis = () => {
  const L = GN.clone().cross(V(0, 1, 0)).normalize();          // line where the two planes meet
  const wg = V(0, 1, 0).cross(L).normalize();                  // in galactic plane, square to L
  let we = GN.clone().cross(L).normalize();                    // in ecliptic plane, square to L
  if (we.dot(wg) < 0) we = we.multiplyScalar(-1);
  if (wg.clone().cross(we).dot(L) < 0) L.multiplyScalar(-1);
  return {L, wg, we};
};

const Tilt: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const {L, wg, we} = useMemo(tiltBasis, []);
  const k = ramp(t, 0.4, 5.5);
  // swing from an oblique view to looking straight down the line where the planes meet (true dihedral angle)
  const dA = V(0.55, 0.62, 0.56).normalize();
  const d = dA.clone().lerp(L.clone().multiplyScalar(-1).add(V(0, 0.08, 0)), k).normalize();
  const fov = fovFor(w, h, 52);
  const pos = d.clone().multiplyScalar(lerp(190, 150, k)); const look = V(0, 0, 0);
  const stars = useStars(9);
  const proj = projector(pos, look, fov, w, h);
  const eu = we.clone(); const ev = GN.clone().cross(eu).normalize();
  const planets = [0, 1, 2, 3, 4, 5].map((i) => {
    const p = PL[i]; const a = p.ph + om(p.au) * tg;
    return eu.clone().multiplyScalar(R(p.au) * Math.cos(a)).addScaledVector(ev, R(p.au) * Math.sin(a));
  });
  const arcO = ramp(t, 2.5, 3.5);
  const arc = Array.from({length: 41}, (_, i) => wg.clone().lerp(we, i / 40).normalize().multiplyScalar(30));
  const labels: Label[] = [
    {v: V(-30, 0, 85), text: 'GALAXY’S DISK', o: win(t, 0.8, 99), c: BLUE},
    {v: we.clone().multiplyScalar(-36), text: 'PLANETS’ ORBITS', o: win(t, 1.2, 99), c: GOLD},
    {v: arc[20].clone().multiplyScalar(1.12), text: '≈60°', o: arcO, c: CREAM},
    {v: V(60, 0, 0), text: 'DIRECTION OF TRAVEL', sub: '≈230 KM/S, IN THE DISK', o: win(t, 1.6, 99), c: '#ffd27a'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} />
        <Stars geo={stars} />
        <PlaneGrid r={110} u={V(1, 0, 0)} v={V(0, 0, 1)} color={BLUE} rings={8} spokes={16} />
        <PlaneGrid r={42} u={eu} v={ev} color={GOLD} rings={4} spokes={12} />
        <Poly pts={[L.clone().multiplyScalar(-120), L.clone().multiplyScalar(120)]} color={CREAM} opacity={0.25 * ramp(t, 2, 3)} />
        <Poly pts={arc} color={CREAM} opacity={arcO} />
        <Arrow from={V()} dir={V(1, 0, 0)} len={58} color="#ffd27a" opacity={ramp(t, 1.2, 2)} />
        {planets.map((p, i) => <Body key={i} pos={p} r={i >= 4 ? 1.1 : 0.62} color={PL[i].c} />)}
        <Sun pos={V()} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={{text: 'AS MEASURED', c: BLUE}}
           bl={['GALAXY FRAME · ECLIPTIC TILT 60.2°', 'DISTANCES COMPRESSED']} br={[fmtT(tg), 'ORBITS SPED UP']} />
    </AbsoluteFill>
  );
};

const LeadLag: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const S = 4.5;
  const d = perpDir(VDIR, 0.75 + t * 0.02, 0).clone();
  const look = VDIR.clone().multiplyScalar(-6);
  const pos = look.clone().addScaledVector(d, 150);
  const fov = fovFor(w, h, 50);
  const stars = useStars(13);
  const proj = projector(pos, look, fov, w, h, VDIR);           // travel points straight up the screen
  const e = orbitTrue(2, tg); const ahead = e.dot(VDIR) >= 0;
  const W = VDIR.clone().cross(d).normalize();
  const labels: Label[] = [
    {v: e, text: ahead ? 'EARTH · AHEAD' : 'EARTH · BEHIND', sub: ahead ? 'leading the Sun' : 'trailing the Sun', o: win(t, 0.6, 99), c: ahead ? AHEAD : BEHIND},
    {v: VDIR.clone().multiplyScalar(30), text: 'DIRECTION OF TRAVEL', o: win(t, 0.4, 99), c: GOLD, side: 'r'},
    {v: W.clone().multiplyScalar(-58), text: 'LEVEL WITH THE SUN', o: win(t, 1.2, 99), c: CREAM},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} up={VDIR} />
        <Stars geo={stars} />
        <PlaneGrid r={60} u={W} v={d.clone().multiplyScalar(-1)} color={CREAM} opacity={0.6} rings={4} spokes={8} />
        <System m="true" tt={tg} S={S} trail={Math.min(10, Math.max(0, tg))} side planets={[0, 1, 2, 3, 4, 5]} orbits />
        <Arrow from={V()} dir={VDIR} len={28} color={GOLD} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={{text: 'AS MEASURED', c: BLUE}}
           bl={['GOLD = AHEAD OF THE SUN · BLUE = BEHIND', 'DISTANCES COMPRESSED']} br={[fmtT(tg), 'TIME SPED UP']} />
    </AbsoluteFill>
  );
};

const CometVsSun: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const portrait = h > w;
  const off = portrait ? V(0, 62, 0) : V(66, 0, 0);
  const cL = off.clone().multiplyScalar(-1), cR = off.clone();
  const fov = fovFor(w, h, 62);
  const pos = V(0, 0, 210); const look = V(0, 0, 0);
  const stars = useStars(17, 3000);
  const proj = projector(pos, look, fov, w, h);
  const tailDir = V(0.75, -0.66, 0).normalize();                 // away from sunlight (coming from upper left)
  const planets = [0, 1, 2, 3].map((i) => { const p = PL[i]; const a = p.ph + om(p.au) * tg * 0.6; return cR.clone().add(V(R(p.au) * 2 * Math.cos(a), R(p.au) * 2 * Math.sin(a) * 0.9, 0)); });
  const labels: Label[] = [
    {v: cL.clone().add(V(3, 4, 0)), text: 'A COMET', sub: 'tail = gas + dust blown off', o: win(t, 0.4, 99), c: '#cfe3ff', side: 'r'},
    {v: cL.clone().addScaledVector(tailDir, -22), text: 'SUNLIGHT + SOLAR WIND ↘', o: win(t, 1.0, 99), c: 'rgba(255,210,140,0.85)', side: 'r'},
    {v: cR.clone().add(V(0, -40, 0)), text: 'THE SUN', sub: 'planets on every side, in orbit', o: win(t, 1.6, 99), c: GOLD, side: 'r'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} />
        <Stars geo={stars} />
        <group position={cL}>
          <Body pos={V()} r={0.9} color="#e8f2ff" glow={8} />
          <CometTail tt={tg} dir={tailDir.clone().multiplyScalar(-1)} len={58} o={0.8} />
          {Array.from({length: 22}, (_, i) => (
            <Glow key={i} pos={tailDir.clone().multiplyScalar(4 + i * 3.1)} scale={3 + i * 0.6} color="#7fb6ff" opacity={0.35 * (1 - i / 22)} />
          ))}
        </group>
        {[0, 1, 2, 3].map((i) => <Poly key={i} loop pts={circlePts(R(PL[i].au) * 2, 160, V(1, 0, 0), V(0, 0.9, 0), cR)} color="#f3d7a0" opacity={0.25} additive={false} />)}
        {planets.map((p, i) => <Body key={i} pos={p} r={0.9} color={PL[i].c} />)}
        <Sun pos={cR} r={2.6} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <div style={{position: 'absolute', background: 'rgba(240,230,210,0.18)', ...(portrait ? {left: '8%', right: '8%', top: '50%', height: 1} : {top: '18%', bottom: '18%', left: '50%', width: 1})}} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} bl={['SCHEMATIC · NOT TO SCALE']} br={['COMET TAILS POINT AWAY FROM THE SUN']} />
    </AbsoluteFill>
  );
};

// ---------------- galaxy (1 unit = 100 ly; disk ~50,000 ly radius; Sun at 27,000 ly)
const SUN_R = 270;
const useGalaxy = () => useMemo(() => {
  const r = rng(3); const n = 70000; const pos = new Float32Array(n * 3); const col = new Float32Array(n * 3);
  const pitch = 12.5 * DEG; const k = 1 / Math.tan(pitch);
  for (let i = 0; i < n; i++) {
    const bulge = r() < 0.16;
    let x: number, y: number, z: number, c: [number, number, number];
    if (bulge) {
      const rr = Math.abs((r() + r() + r() - 1.5)) * 70; const a = r() * Math.PI * 2; const bar = 1.9;
      x = rr * Math.cos(a) * bar; z = rr * Math.sin(a); y = (r() - 0.5) * rr * 0.5;
      const rot = 28 * DEG; const x2 = x * Math.cos(rot) - z * Math.sin(rot); z = x * Math.sin(rot) + z * Math.cos(rot); x = x2;
      c = [1, 0.82 + r() * 0.1, 0.55 + r() * 0.15];
    } else {
      const rr = 40 + Math.pow(r(), 0.85) * 480; const arm = Math.floor(r() * 4); const major = arm % 2 === 0;
      const onArm = r() < (major ? 0.72 : 0.5);
      const th0 = arm * Math.PI / 2 - k * Math.log(rr / 40);    // trailing arms for the clockwise (seen from north) spin
      const sc = onArm ? (0.16 + rr / 3000) : Math.PI;
      const a = th0 + (r() - 0.5) * sc * 2;
      x = rr * Math.cos(a); z = rr * Math.sin(a); y = (r() + r() - 1) * 7 * (1 + rr / 400);
      const hot = onArm && r() < 0.06; const w = 0.45 + r() * 0.55;
      c = hot ? [1, 0.55, 0.7] : rr < 120 ? [w, w * 0.85, w * 0.62] : [w * 0.78, w * 0.86, w];
    }
    pos.set([x, y, z], i * 3); col.set(c, i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}, []);

const MYR_PER_S = 9;                                            // galactic time per on-screen second
const GalaxyOrbit: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const teaser = mode === 'teaser';
  const laps = mode === 'laps';
  const galaxy = useGalaxy();
  const myr = tg * MYR_PER_S; const phi = (myr / 230) * Math.PI * 2;
  const sunA = 0.35 * Math.PI + phi;                            // the Sun rides with the disk (clockwise seen from +Y)
  const sun = V(SUN_R * Math.cos(sunA), 0, SUN_R * Math.sin(sunA));
  const fly = teaser ? ramp(t, 0, Math.max(2.5, 4)) : 1;
  const fov = fovFor(w, h, 52);
  const look = sun.clone().multiplyScalar(lerp(1, 0.18, fly));
  const wide = V(0, 620, 760).applyAxisAngle(V(0, 1, 0), -0.25 - tg * 0.01);
  const pos = teaser ? sun.clone().add(V(0, 18, 40)).lerp(wide, fly) : wide.clone().multiplyScalar(laps ? 1.05 : 1);
  const stars = useStars(23, 3000, 9000, null);
  const proj = projector(pos, look, fov, w, h);
  const ring = circlePts(SUN_R, 256, V(1, 0, 0), V(0, 0, 1));
  const lapK = laps ? ramp(t, 0.5, 5) : 0;
  const ghost = Array.from({length: 241}, (_, i) => { const a = sunA - (i / 240) * Math.PI * 2 * lapK; return V(SUN_R * Math.cos(a), 0, SUN_R * Math.sin(a)); });
  const labels: Label[] = [
    {v: sun, text: 'THE SUN', sub: teaser ? undefined : '≈230 KM/S', o: win(t, 0.4, 99) * (laps ? 1 - ramp(t, 4.0, 4.5) : 1), c: GOLD},
    {v: V(0, 0, -95), text: 'GALACTIC CENTRE', o: teaser ? ramp(t, 2.5, 3.5) : win(t, 0.8, 99), c: CREAM, side: 'l'},
    {v: sun.clone().multiplyScalar(0.5), text: '≈27,000 LY', o: teaser ? 0 : win(t, 1.4, 99), c: 'rgba(240,230,210,0.85)'},
    ...(laps ? [{v: ghost[240], text: 'ONE GALACTIC YEAR AGO', sub: 'same place in the orbit, ~230 Myr', o: ramp(t, 4.5, 5.2), c: '#ffb36b'}] : []),
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} />
        <Stars geo={stars} size={1.6} opacity={0.6} />
        <group rotation={[0, -phi, 0]}>
          <points geometry={galaxy}><pointsMaterial size={1.7} sizeAttenuation={false} vertexColors transparent opacity={0.85} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
        </group>
        <Glow pos={V()} scale={260} color="#ffcf8a" opacity={0.55} stretch={1.3} />
        <Glow pos={V()} scale={90} color="#fff0d0" opacity={0.7} />
        <Poly loop pts={ring} color={GOLD} opacity={0.35 * (teaser ? ramp(t, 2.5, 3.5) : 1)} />
        {!teaser && <Poly pts={[V(), sun]} color={CREAM} opacity={0.35 * win(t, 1.2, 99)} />}
        {laps && <Poly pts={ghost} color="#ffb36b" opacity={0.9} />}
        <Glow pos={sun} scale={teaser ? lerp(6, 40, fly) : 40} color={GOLD} />
        <Glow pos={sun} scale={teaser ? lerp(2, 12, fly) : 12} color="#fff4d6" />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={teaser ? null : {text: 'GALAXY FRAME', c: BLUE}}
           bl={['SCHEMATIC MILKY WAY · TOP VIEW', 'SUN ≈27,000 LY FROM CENTRE']} br={[`T+${myr.toFixed(0)} MYR`, '1 LAP ≈ 230 MYR · TIME SPED UP']} />
    </AbsoluteFill>
  );
};

const HelixTrue: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const outro = mode === 'outro';
  const P1 = 3;                                                 // on-screen seconds per Earth year
  const k = outro ? 1 : ramp(t, 1.2, 4.6);
  const pitch = lerp(6, 48.5, k);                               // AU travelled forward per Earth orbit (true: 48.5)
  const S = pitch / P1;
  // VDIR-frame helix in real AU (no compression): Earth at 1 AU in the ecliptic, Sun moving along VDIR
  const earth = (tt: number) => { const a = 4 + (2 * Math.PI * tt) / P1; return V(Math.cos(a), 0, -Math.sin(a)); };
  const years = 5;
  const path = Array.from({length: 601}, (_, i) => { const tau = (i / 600) * years * P1; return earth(tg - tau).addScaledVector(VDIR, -S * tau); });
  const span = pitch * years;
  const look = VDIR.clone().multiplyScalar(-span * 0.3);
  const pull = outro ? ramp(t, 0, 9) : 0;
  const d = perpDir(VDIR, 0.6 + tg * 0.01, 0.05);
  const cam = sideCam(look, d, span * (h > w ? 0.95 : 0.8) * (1 + pull * 0.9) + 6, VDIR);
  const fov = fovFor(w, h, 50);
  const stars = useStars(29);
  const proj = projector(cam.pos, cam.look, fov, w, h, cam.up);
  const labels: Label[] = [
    {v: earth(tg), text: 'EARTH', sub: '1 AU FROM THE SUN', o: win(t, 0.6, 99) * (1 - pull), c: '#9fc4ff'},
    {v: VDIR.clone().multiplyScalar(-span * 0.85), text: 'ONE EARTH YEAR AGO →', o: ramp(t, 4.6, 5.4) * (1 - pull), c: CREAM},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={cam.pos} look={cam.look} fov={fov} up={cam.up} />
        <Stars geo={stars} />
        <Poly pts={[V(), VDIR.clone().multiplyScalar(-S * years * P1)]} color={GOLD} opacity={0.45} />
        <Poly pts={path} color="#9fc4ff" opacity={0.9} />
        {Array.from({length: years}, (_, y) => (
          <Glow key={y} pos={earth(tg - (y + 1) * P1).addScaledVector(VDIR, -S * (y + 1) * P1)} scale={span * 0.012} color="#9fc4ff" opacity={0.6} />
        ))}
        <Body pos={earth(tg)} r={span * 0.0035 + 0.12} color="#7fb4ff" glow={6} />
        <Sun pos={V()} r={span * 0.004 + 0.15} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={outro ? undefined : tag} headO={win(t, 0.3, 99)} badge={{text: k > 0.98 ? 'TRUE PROPORTIONS' : 'AS USUALLY DRAWN', c: k > 0.98 ? BLUE : WARN}}
           bl={['GALAXY FRAME · REAL AU, NOTHING COMPRESSED', 'SUN’S PATH = GOLD · EARTH = BLUE']} br={[`${pitch.toFixed(1)} AU FORWARD PER EARTH YEAR`, 'TIME SPED UP']} o={1 - pull * 0.6} />
    </AbsoluteFill>
  );
};

// ---------------- vertical bob (1 unit = 100 ly, vertical exaggerated x20)
const EX = 20, LAMBDA = 537, AMP = 2.6 * EX, PH_NOW = Math.asin(0.68 / 2.6);
const useDiskSlab = () => useMemo(() => {
  const r = rng(31); const n = 48000; const pos = new Float32Array(n * 3); const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const y = (r() < 0.5 ? -1 : 1) * -Math.log(1 - r() * 0.98) * 9.8 * EX * 0.32;  // ~1,000 ly scale height x20, drawn tighter so the band reads
    pos.set([(r() - 0.5) * 7000, y, (r() - 0.5) * 900 - 200], i * 3);
    const w = 0.35 + r() * 0.65; col.set([w * 0.85, w * 0.9, w], i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}, []);
const Bob: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const here = mode === 'here';
  const slab = useDiskSlab();
  const vx = 42;                                                // units per on-screen second
  const xNow = here ? 0 : -LAMBDA * 1.1 + tg * vx;
  const yAt = (x: number) => AMP * Math.sin((2 * Math.PI * x) / LAMBDA + PH_NOW);
  const sun = V(xNow, yAt(xNow), 0);
  const fov = fovFor(w, h, 46);
  const push = here ? ramp(t, 0, 5) : 0;
  const look = V(xNow + 40 * (1 - push), lerp(0, sun.y, push), 0);
  const pos = look.clone().add(V(0, 40, lerp(820, 380, push)));
  const proj = projector(pos, look, fov, w, h);
  const hw = (pos.z - look.z) * Math.tan((fov * DEG) / 2) * (w / h);
  const past = Array.from({length: 241}, (_, i) => { const x = xNow - (i / 240) * LAMBDA * 1.6; return V(x, yAt(x), 0); });
  const future = Array.from({length: 121}, (_, i) => { const x = xNow + (i / 120) * LAMBDA * 0.9; return V(x, yAt(x), 0); });
  const labels: Label[] = [
    {v: sun, text: here ? 'WE ARE HERE' : 'THE SUN', sub: here ? '≈70 LY ABOVE THE MIDPLANE · HEADING NORTH' : undefined, o: win(t, 0.4, 99), c: GOLD},
    {v: V(look.x - hw * 0.82, 0, 0), text: 'MIDPLANE OF THE DISK', o: win(t, 0.8, 99), c: CREAM, side: 'r'},
    {v: V(look.x - hw * 0.82, AMP * 1.5, 0), text: 'NORTH ↑', o: win(t, 1.0, 99) * 0.8, c: 'rgba(240,230,210,0.8)'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} />
        <points geometry={slab}><pointsMaterial size={2} sizeAttenuation={false} vertexColors transparent opacity={0.85} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
        <Poly pts={[V(xNow - 2000, 0, 0), V(xNow + 2000, 0, 0)]} color={CREAM} opacity={0.35} />
        <Poly pts={past} color={GOLD} opacity={0.95} />
        <Poly pts={future} color={GOLD} opacity={0.22} />
        <Arrow from={sun} dir={V(0.25, 1, 0)} len={30} color={GOLD} opacity={here ? ramp(t, 1, 2) : 0} />
        <Glow pos={sun} scale={44} color={GOLD} />
        <Glow pos={sun} scale={12} color="#fff4d6" />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={{text: 'SIDE VIEW OF THE DISK', c: BLUE}}
           bl={['VERTICAL SCALE ×20', 'AMPLITUDE ≈ 250 LY (ESTIMATES VARY)']} br={['ONE CYCLE ≈ 60–90 MYR', 'TIME SPED UP']} />
    </AbsoluteFill>
  );
};

// ---------------- solar apex (equatorial coords used directly as world coords; camera inside the sky sphere)
const eq = (raH: number, dec: number, d = 1000) => { const a = raH * 15 * DEG, b = dec * DEG; return V(Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)).multiplyScalar(d); };
const HER: Record<string, [number, number, number]> = {        // RA h, Dec deg, magnitude (approx.)
  zeta: [16.688, 31.6, 2.8], eta: [16.715, 38.92, 3.5], pi: [17.251, 36.81, 3.2], eps: [17.005, 30.93, 3.9], beta: [16.504, 21.49, 2.8],
  delta: [17.25, 24.84, 3.1], theta: [17.937, 37.25, 3.9], iota: [17.657, 46.01, 3.8], alpha: [17.244, 14.39, 3.1], mu: [17.774, 27.72, 3.4],
};
const LYR: Record<string, [number, number, number]> = {vega: [18.616, 38.78, 0.0], zeta: [18.746, 37.6, 4.3], delta: [18.908, 36.9, 4.3], gamma: [18.982, 32.69, 3.2], beta: [18.835, 33.36, 3.5]};
const HER_LINES = [['eta', 'zeta'], ['zeta', 'eps'], ['eps', 'pi'], ['pi', 'eta'], ['zeta', 'beta'], ['eps', 'delta'], ['pi', 'theta'], ['theta', 'iota'], ['delta', 'alpha'], ['delta', 'mu']];
const LYR_LINES = [['vega', 'zeta'], ['zeta', 'delta'], ['delta', 'gamma'], ['gamma', 'beta'], ['beta', 'zeta']];
const APEX = eq(18.0, 30.0);
const Apex: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const up = V(0, 0, 1);
  const fov = fovFor(w, h, 58);
  const look = APEX.clone().add(eq(17.4, 33, 1000).sub(APEX).multiplyScalar(0.35 - 0.05 * ramp(t, 0, 12)));
  const pos = V();
  const proj = projector(pos, look, fov, w, h, up);
  const bg = useMemo(() => {
    const r = rng(41); const n = 2600; const p = new Float32Array(n * 3); const c = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const v = V(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1).normalize().multiplyScalar(1200); p.set([v.x, v.y, v.z], i * 3); const w2 = 0.25 + r() * 0.5; c.set([w2, w2, w2 * 1.05], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
  }, []);
  const near = useMemo(() => { const r = rng(43); return Array.from({length: 70}, () => ({a: r() * 6.283, rr: 0.04 + r() * 0.5, d: 220 + r() * 500})); }, []);
  const fwd = APEX.clone().normalize(); const e1 = up.clone().cross(fwd).normalize(); const e2 = fwd.clone().cross(e1).normalize();
  const flow = (q: {a: number; rr: number; d: number}, tt: number) => {
    const dir = fwd.clone().addScaledVector(e1, Math.cos(q.a) * q.rr).addScaledVector(e2, Math.sin(q.a) * q.rr).normalize();
    const p = dir.multiplyScalar(q.d); return p.addScaledVector(fwd, -((tt * 9) % 260));   // neighbours stream past, away from the apex
  };
  const star = (s: [number, number, number], c = '#ffffff', k = 1) => <Glow pos={eq(s[0], s[1])} scale={(26 - s[2] * 4) * k} color={c} />;
  const sO = ramp(t, 1.2, 2.4);
  const ap = proj(APEX);
  const labels: Label[] = [
    {v: eq(LYR.vega[0], LYR.vega[1]), text: 'VEGA', o: win(t, 1.6, 99), c: '#cfe3ff'},
    {v: eq(17.1, 41.5), text: 'HERCULES', sub: 'simplified', o: win(t, 0.8, 99), c: CREAM, side: 'l'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} up={up} />
        <Stars geo={bg} size={1.6} opacity={0.8} />
        {HER_LINES.map(([a, b], i) => <Poly key={i} pts={[eq(HER[a][0], HER[a][1]), eq(HER[b][0], HER[b][1])]} color={CREAM} opacity={0.4 * ramp(t, 0.4, 1.4)} />)}
        {LYR_LINES.map(([a, b], i) => <Poly key={`l${i}`} pts={[eq(LYR[a][0], LYR[a][1]), eq(LYR[b][0], LYR[b][1])]} color="#cfe3ff" opacity={0.3 * ramp(t, 1.0, 2.0)} />)}
        {Object.values(HER).map((s, i) => <React.Fragment key={i}>{star(s, '#ffe9c8')}</React.Fragment>)}
        {Object.values(LYR).map((s, i) => <React.Fragment key={`v${i}`}>{star(s, '#d6e6ff', i === 0 ? 1.4 : 1)}</React.Fragment>)}
        {near.map((q, i) => {
          const a = flow(q, tg), b = flow(q, tg - 0.35);
          return <React.Fragment key={`n${i}`}><Poly pts={[b, a]} color="#9fc4ff" opacity={0.5 * sO} /><Glow pos={a} scale={a.length() * 0.012} color="#cfe3ff" opacity={0.8 * sO} /></React.Fragment>;
        })}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {ap.vis && (
        <div style={{position: 'absolute', left: ap.x, top: ap.y, transform: 'translate(-50%,-50%)', opacity: ramp(t, 2.2, 3.0)}}>
          <div style={{width: 120 * u, height: 120 * u, borderRadius: '50%', border: `${2 * u}px solid ${GOLD}`, boxShadow: `0 0 24px ${GOLD}`}} />
          <div style={{position: 'absolute', top: '50%', left: 136 * u, transform: 'translateY(-50%)', whiteSpace: 'nowrap', fontFamily: MONO, fontSize: 26 * u, fontWeight: 600, letterSpacing: 2 * u, color: GOLD}}>
            SOLAR APEX<div style={{fontSize: 19 * u, fontWeight: 400, color: 'rgba(235,225,205,0.75)', marginTop: 4 * u}}>where we’re drifting, vs nearby stars</div>
          </div>
        </div>
      )}
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 99)} badge={{text: 'RELATIVE TO NEARBY STARS', c: BLUE}}
           bl={['SCHEMATIC SKY · NORTH UP', 'NEIGHBOUR MOTION EXAGGERATED']} br={['DRIFT < 20 KM/S', 'TOWARD HERCULES, NEAR VEGA']} />
    </AbsoluteFill>
  );
};

/** Side by side: the viral reconstruction and the measured motion, same time base. */
const Panel: React.FC<{m: Model; tg: number; t: number; w: number; h: number; u: number}> = ({m, tg, t, w, h, u}) => {
  const dir = dirOf(m);
  const S = m === 'true' ? 6 : 9;
  const look = dir.clone().multiplyScalar((m === 'true' ? -26 : -30) * (h > w * 1.2 ? 0.5 : 1));
  const d = perpDir(dir, m === 'true' ? 0.8 : -1.15, m === 'true' ? 0.1 : 0.4);
  const cam = sideCam(look, d, 165, dir);
  const fov = fovFor(w, h, 56);
  const stars = useStars(m === 'true' ? 7 : 5, 3000, 6000, null);
  const proj = projector(cam.pos, cam.look, fov, w, h, cam.up);
  const lab: Label[] = [{v: V(), text: 'SUN', o: win(t, 0.5, 99), c: GOLD, side: 'l'}];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={cam.pos} look={cam.look} fov={fov} up={cam.up} />
        <Stars geo={stars} />
        <System m={m} tt={tg} S={S} trail={12} comet={m === 'viral' ? 1 : 0} side={m === 'true'} planets={[0, 1, 2, 3, 4]} />
      </Canvas>
      <Labels labels={lab} proj={proj} width={w} u={u} />
    </AbsoluteFill>
  );
};
const SideBySide: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const portrait = h > w;
  const pw = portrait ? w : Math.floor(w / 2), ph = portrait ? Math.floor(h / 2) : h;
  const box = (i: number): React.CSSProperties => ({position: 'absolute', overflow: 'hidden', width: pw, height: ph, left: portrait ? 0 : i * pw, top: portrait ? i * ph : 0});
  const tagStyle = (c: string): React.CSSProperties => ({position: 'absolute', top: (portrait ? 120 : 150) * u, left: 0, right: 0, textAlign: 'center', fontFamily: MONO, fontSize: 24 * u,
                                                         fontWeight: 600, letterSpacing: 5 * u, color: c});
  return (
    <AbsoluteFill>
      <div style={box(0)}><Panel m="viral" tg={tg} t={t} w={pw} h={ph} u={u} /><div style={tagStyle(WARN)}>THE VIRAL VERSION</div></div>
      <div style={box(1)}><Panel m="true" tg={tg} t={t} w={pw} h={ph} u={u} /><div style={tagStyle(BLUE)}>AS MEASURED</div></div>
      <div style={{position: 'absolute', background: 'rgba(240,230,210,0.25)', ...(portrait ? {left: 0, right: 0, top: ph, height: 1} : {top: 0, bottom: 0, left: pw, width: 1})}} />
      {tag && <div style={{position: 'absolute', top: (portrait ? 40 : 56) * u, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 300, fontSize: 46 * u, color: '#f1ead9', opacity: win(t, 0.3, 99)}}>{tag}</div>}
      <Hud width={w} height={h} u={u} bl={['BOTH NOT TO SCALE']} br={['RIGHT: TILTED PLANE, PLANETS LEAD + LAG']} />
    </AbsoluteFill>
  );
};

const SCENES: Record<string, React.FC<P>> = {
  vortex_viral: VortexViral, frame_sun: FrameSun, frame_switch: FrameSwitch, tilt: Tilt, lead_lag: LeadLag, comet_vs_sun: CometVsSun,
  galaxy_orbit: GalaxyOrbit, galaxy_teaser: (p) => <GalaxyOrbit {...p} mode="teaser" />, helix_true: HelixTrue, bob: Bob, apex: Apex, side_by_side: SideBySide,
  ...CP_SCENES,
  ...MP_SCENES,
};
export const THREE_SCENES = Object.keys(SCENES);

/** Studio scene type "three": {scene, tag?, mode?, t0?} — t0 carries time across consecutive shots of the same scene. */
export const Three: React.FC<{scene: string; tag?: string; mode?: string; t0?: number; clean?: boolean}> = ({scene, tag, mode, t0 = 0, clean}) => {
  const {f, dur, fps, width, height} = useLocal();
  const t = f / fps;
  const Cmp = SCENES[scene] ?? FrameSun;
  return (
    <AbsoluteFill style={{background: '#020308'}} className={clean ? 'clean3d' : undefined}>
      {clean && <style>{'.clean3d > div > *:not(:has(canvas)) {display: none !important}'}</style>}
      <Cmp t={t} tg={t0 + t} T={dur / fps} w={width} h={height} u={uiScale(width, height)} mode={mode} tag={tag} />
    </AbsoluteFill>
  );
};

/** Preview composition: one scene at a time (props: scene, mode, tag) for stills. */
export const ThreePreview: React.FC<{scene: string; mode?: string; tag?: string; clean?: boolean}> = (p) => <Three {...p} />;
