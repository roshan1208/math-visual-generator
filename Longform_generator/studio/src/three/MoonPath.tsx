// 3D scenes for "The Moon Doesn't Orbit Earth the Way You Picture It". Built on lib.ts (HelioSim's visual standard).
// Frame: XZ = ecliptic, +Y = ecliptic north (ClosestPlanet's axes). The Earth–Moon barycentre comes from ClosestPlanet's
// JPL elements; the Moon's geocentric position from the main terms of Meeus' lunar theory (good to ~0.3°, ~1,000 km).
// Every readout is computed from that model. A stretched picture says so on screen ("MOON DISTANCE ×N"); anything else
// not to scale is labelled as enlarged.
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {
  Arrow, Body, CREAM, DEG, GOLD, Glow, Hud, Label, Labels, MONO, PlaneGrid, Poly, Rig, SANS, Stars, Sun, V, WARN,
  fovFor, fresnelMat, lerp, projector, ramp, useStars, win,
} from './lib';
import {Panel, Row, fmtDate, frame, helio, slot} from './ClosestPlanet';

type P = {t: number; tg: number; T: number; w: number; h: number; u: number; mode?: string; tag?: string};

// ----------------------------------------------------------------- model
const AU_KM = 149597870.7;
const MU = 0.07346 / (5.9722 + 0.07346);                         // Moon's share of the Earth–Moon mass (NASA fact sheets)
const GM_SUN = 1.32712440018e20, GM_EARTH = 3.986004418e14;     // m^3/s^2
const R_EARTH = 6371, R_MOON = 1737.4, R_SUN = 695700, MOON_KM = 384400;
const EC = '#7fb4ff', MC = '#e6e1d6';
const sn = (x: number) => Math.sin(x * DEG), cs = (x: number) => Math.cos(x * DEG);
const ecl = (x: number, y: number, z: number) => V(x, z, -y);   // ecliptic xyz -> three.js axes

/** Geocentric Moon in AU, d days after J2000 (main periodic terms of Meeus, Astronomical Algorithms ch. 47). */
const rel = (d: number) => {
  const T = d / 36525;
  const D = 297.8501921 + 445267.1114034 * T, M = 357.5291092 + 35999.0502909 * T;
  const Mp = 134.9633964 + 477198.8675055 * T, F = 93.272095 + 483202.0175233 * T;
  const L = 218.3164477 + 481267.88123421 * T + 6.288774 * sn(Mp) + 1.274027 * sn(2 * D - Mp) + 0.658314 * sn(2 * D) + 0.213618 * sn(2 * Mp)
    - 0.185116 * sn(M) - 0.114332 * sn(2 * F);
  const B = 5.128122 * sn(F) + 0.280602 * sn(Mp + F) + 0.277693 * sn(Mp - F) + 0.173237 * sn(2 * D - F);
  const r = (385000.56 - 20905.355 * cs(Mp) - 3699.111 * cs(2 * D - Mp) - 2955.968 * cs(2 * D) - 569.925 * cs(2 * Mp)) / AU_KM;
  return ecl(r * cs(B) * cs(L), r * cs(B) * sn(L), r * sn(B));
};
const emb = (d: number) => helio('EARTH', d);                   // JPL's "Earth" elements are the Earth–Moon barycentre
const earth = (d: number) => emb(d).addScaledVector(rel(d), -MU);
/** The Moon with its distance from Earth stretched k times (k = 1: the real Moon). */
const moonK = (d: number, k = 1) => earth(d).addScaledVector(rel(d), k);
const moon = (d: number) => moonK(d, 1);
const deriv = (f: (d: number) => THREE.Vector3, d: number, h = 0.01) => f(d + h).sub(f(d - h)).multiplyScalar(1 / (2 * h));  // AU/day
const kms = (v: THREE.Vector3) => (v.length() * AU_KM) / 86400;
const lon = (v: THREE.Vector3) => Math.atan2(-v.z, v.x);
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const elong = (d: number) => wrap(lon(rel(d)) - lon(earth(d).negate()));
/** New moon (target 0) or full moon (target PI) nearest to day d. */
const phaseDay = (d: number, target: number) => { for (let i = 0; i < 8; i++) d -= wrap(elong(d) - target) / ((2 * Math.PI) / 29.530589); return d; };
/** One sidereal lap after d: the Moon back at the same direction against the stars. */
const lapDay = (d0: number) => { const a0 = lon(rel(d0)); let d = d0 + 27.32; for (let i = 0; i < 8; i++) d -= wrap(lon(rel(d)) - a0) / ((2 * Math.PI) / 27.321661); return d; };

const D_NEW = phaseDay(9603, 0);                 // new moon of 17 Apr 2026
const D_FULL = phaseDay(D_NEW + 14.77, Math.PI); // the full moon after it

const _c = new Map<string, unknown>();
const memo = <X,>(k: string, f: () => X): X => { if (!_c.has(k)) _c.set(k, f()); return _c.get(k) as X; };
const pts = (f: (d: number) => THREE.Vector3, d0: number, d1: number, n: number, K: number, origin?: THREE.Vector3) =>
  Array.from({length: n + 1}, (_, i) => { const p = f(lerp(d0, d1, i / n)); if (origin) p.sub(origin); return p.multiplyScalar(K); });

/** Bend of the k-stretched Moon path relative to the barycentre's path at the same moment (> 0 = toward the Sun). */
const bendOf = (d: number, k = 1, h = 0.25) => {
  const curv = (f: (x: number) => THREE.Vector3) => {
    const a = f(d - h), b = f(d), c = f(d + h);
    const vx = (c.x - a.x) / (2 * h), vz = (c.z - a.z) / (2 * h), ax = (c.x - 2 * b.x + a.x) / (h * h), az = (c.z - 2 * b.z + a.z) / (h * h);
    return (vx * az - vz * ax) / Math.pow(vx * vx + vz * vz, 1.5);
  };
  return curv((x) => moonK(x, k)) / curv(emb);
};
/** Shape of the k-stretched path over a year: convex, dented (bends away somewhere) or looped (moves backward somewhere). */
const pathState = (k: number) => memo(`ps${k.toFixed(2)}`, () => {
  let minB = 1e9, back = false;
  for (let i = 0; i < 480; i++) {
    const d = D_NEW + i * 0.76;
    minB = Math.min(minB, bendOf(d, k, 0.2));
    if (deriv((x) => moonK(x, k), d, 0.05).dot(deriv(emb, d, 0.05)) < 0) back = true;
  }
  return back ? 'loops' : minB < 0 ? 'dents' : 'convex';
});
/** Pulls on the Moon, mm/s^2 vectors. */
const pulls = (d: number) => {
  const M = moon(d), r = rel(d), E = earth(d);
  const g = (vec: THREE.Vector3, gm: number) => { const m = vec.length() * AU_KM * 1e3; return vec.clone().normalize().multiplyScalar((-gm / (m * m)) * 1e3); };
  const sM = g(M, GM_SUN), eM = g(r, GM_EARTH), sE = g(E, GM_SUN);
  return {sM, eM, sE, net: sM.clone().add(eM), tide: sM.clone().sub(sE)};
};

// ----------------------------------------------------------------- shared bits
const Canvas: React.FC<{w: number; h: number; children: React.ReactNode}> = ({w, h, children}) => (
  <ThreeCanvas width={w} height={h} gl={{antialias: true}}>{children}</ThreeCanvas>
);
const rateTxt = (r: number) => (r === 0 ? 'MOTION PAUSED' : `TIME SPED UP · ${r < 10 ? r.toFixed(1) : Math.round(r)} DAYS/S`);
const fmtK = (x: number) => Math.round(x).toLocaleString('en-US');
const StrikeX: React.FC<{u: number; o: number; x: number; y: number}> = ({u, o, x, y}) => (o <= 0 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${0.8 + 0.2 * o})`, opacity: o, fontFamily: SANS, fontWeight: 300,
               fontSize: 460 * u, lineHeight: 1, color: WARN, textShadow: `0 0 40px ${WARN}`}}>✕</div>
));

/** Camera behind Earth, looking forward along its orbit at true scale: perspective shortens the path ahead, so the
 *  Moon's monthly weave stays visible. DA = camera distance that shows the whole orbit (2.6 AU). Earth is the world origin. */
const along = (w: number, h: number, d: number, K: number) => {
  const fov = fovFor(w, h, 50); const tv = Math.tan((fov * DEG) / 2), th = (tv * w) / h;
  const fwd = deriv(earth, d).setY(0).normalize();
  const DA = (1.3 * K) / Math.min(tv, th);
  const back = 0.07 * K, up = 0.045 * K;
  return {fov, tv, DA, fwd, pos: fwd.clone().multiplyScalar(-back).add(V(0, up, 0)), look: fwd.clone().multiplyScalar(0.16 * K)};
};
/** Star shell that travels with the camera (cameras here range from a few to thousands of units from the action). */
const CamStars: React.FC<{geo: THREE.BufferGeometry; at: THREE.Vector3}> = ({geo, at}) => <group position={at}><Stars geo={geo} /></group>;
/** Sunward chevrons along the true Moon path, each on the side the path actually bends to. */
const chevrons = (d: number, E0: THREE.Vector3, K: number, cam: THREE.Vector3, o: number) => {
  const out: React.ReactNode[] = [];
  for (let x = d + 0.4; x < d + 30; x += 1.2) {
    const p = moon(x).sub(E0).multiplyScalar(K);
    const v = deriv(moon, x); const s = moon(x).negate().normalize();
    const n = s.clone().addScaledVector(v, -s.dot(v) / v.lengthSq()).setY(0).normalize();
    const b = bendOf(x);
    const len = 0.05 * p.distanceTo(cam);
    out.push(<Arrow key={x} from={p} dir={n.multiplyScalar(Math.sign(b))} len={len} color={b > 0 ? GOLD : WARN} opacity={0.85 * o} />);
  }
  return out;
};

const BendChart: React.FC<{x: number; y: number; wid: number; u: number; d0: number; d1: number; dNow: number; o?: number; marks?: number[]; foot?: string}> =
  ({x, y, wid, u, d0, d1, dNow, o = 1, marks = [], foot}) => {
  const n = 300;
  const ys = memo(`bc${d0.toFixed(3)}|${d1.toFixed(3)}`, () => Array.from({length: n + 1}, (_, i) => bendOf(lerp(d0, d1, i / n))));
  const W = wid - 44 * u, H = wid * 0.36;
  const lo = -0.5, hi = Math.max(2, Math.max(...ys) * 1.1);
  const X = (d: number) => ((d - d0) / (d1 - d0)) * W, Y = (v: number) => H - ((v - lo) / (hi - lo)) * H;
  const k = Math.max(0, Math.min(n, Math.round(((dNow - d0) / (d1 - d0)) * n)));
  const line = (a: number, b: number) => ys.slice(a, b + 1).map((v, i) => `${i ? 'L' : 'M'}${X(lerp(d0, d1, (a + i) / n)).toFixed(1)},${Y(v).toFixed(1)}`).join('');
  const minV = Math.min(...ys);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: wid, opacity: o, background: 'rgba(2,4,10,0.6)', border: `${Math.max(1, u)}px solid rgba(240,230,210,0.16)`,
                 padding: `${16 * u}px ${22 * u}px`, boxSizing: 'border-box', fontFamily: MONO}}>
      <div style={{fontSize: 17 * u, letterSpacing: 3 * u, color: 'rgba(230,220,200,0.62)', marginBottom: 10 * u}}>BEND TOWARD THE SUN · MOON'S PATH</div>
      <svg width={W} height={H} style={{overflow: 'visible', display: 'block'}}>
        <rect x={0} y={Y(0)} width={W} height={H - Y(0)} fill="rgba(255,107,90,0.12)" />
        <text x={6 * u} y={H - 8 * u} fontSize={14 * u} fill="rgba(255,140,120,0.8)" letterSpacing={1 * u}>BENDING AWAY FROM THE SUN</text>
        <line x1={0} x2={W} y1={Y(0)} y2={Y(0)} stroke="rgba(255,140,120,0.7)" strokeWidth={1.5 * u} />
        <line x1={0} x2={W} y1={Y(1)} y2={Y(1)} stroke="rgba(127,180,255,0.6)" strokeWidth={1.2 * u} strokeDasharray={`${6 * u} ${6 * u}`} />
        <text x={W} y={Y(1) - 6 * u} fontSize={14 * u} fill="rgba(160,200,255,0.85)" textAnchor="end">EARTH'S ORBIT = 1</text>
        {marks.map((m, i) => (m >= d0 && m <= d1 ? <circle key={i} cx={X(m)} cy={Y(0)} r={4 * u} fill={dNow >= m ? CREAM : 'rgba(239,226,200,0.3)'} /> : null))}
        <path d={line(0, n)} fill="none" stroke="rgba(255,195,90,0.25)" strokeWidth={2 * u} />
        {k > 0 && <path d={line(0, k)} fill="none" stroke={GOLD} strokeWidth={3 * u} />}
        <line x1={X(dNow)} x2={X(dNow)} y1={0} y2={H} stroke="rgba(240,230,210,0.5)" strokeWidth={1 * u} />
        <circle cx={X(dNow)} cy={Y(ys[k])} r={6 * u} fill={GOLD} />
      </svg>
      <div style={{fontSize: 15 * u, color: 'rgba(230,220,200,0.5)', marginTop: 10 * u, letterSpacing: 1 * u}}>
        {foot ?? `${fmtDate(d0)} → ${fmtDate(d1)} · LOWEST ${minV.toFixed(2)} · NEVER BELOW 0`}
      </div>
    </div>
  );
};

// ----------------------------------------------------------------- mp_spiral: the common picture (our reconstruction)
const KS = 20, KV = 45;   // world units per AU; the common picture stretches the Moon's distance 45x
const Spiral: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const strike = mode === 'strike';
  const rate = strike && t > 1 ? 0 : 6;
  const tt = strike ? Math.min(tg, tg - t + 1) : tg;
  const d = D_NEW + 20 + 6 * tt;
  const E = earth(d).multiplyScalar(KS), M = moonK(d, KV).multiplyScalar(KS);
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, h > w ? 8 : 10, 40, E, {lx: 0.5, py: 0.53});
  const stars = useStars(41);
  const proj = projector(c.pos, c.look, fov, w, h);
  const xO = strike ? ramp(t, 1.0, 1.6) : 0, realO = strike ? ramp(t, 1.6, 2.6) : 0;
  const year = memo('spYear', () => pts((x) => moonK(x, KV), D_NEW - 120, D_NEW + 300, 1700, KS));
  const real = memo('spReal', () => pts(moon, D_NEW - 120, D_NEW + 300, 1700, KS));
  const orbit = memo('spOrbit', () => pts(emb, D_NEW, D_NEW + 365.25, 360, KS));
  const trail = pts((x) => moonK(x, KV), d - 50, d, 300, KS);
  const labels: Label[] = [
    {v: V(), text: 'SUN', o: win(t, 0.3, 999) * 0.85, c: GOLD, side: 'l'},
    {v: E, text: 'EARTH', o: win(t, 0.5, 999), c: EC},
    {v: M, text: 'MOON', sub: 'DISTANCE ×45', o: win(t, 0.8, 999) * (1 - 0.5 * realO), c: '#ffb3a6'},
    {v: moon(d + 35).multiplyScalar(KS), text: 'THE REAL PATH', sub: 'TRUE SCALE · NO LOOPS', o: realO, c: GOLD},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Sun pos={V()} r={1.1} />
        <Poly pts={orbit} color={EC} opacity={0.18} additive={false} />
        <Poly pts={year} color={WARN} opacity={0.32 * (1 - 0.6 * realO)} />
        <Poly pts={trail} color="#ffd2c4" opacity={0.95 * (1 - 0.6 * realO)} />
        {realO > 0 && <Poly pts={real} color={GOLD} opacity={realO} />}
        <Body pos={E} r={0.42} color={EC} />
        <Body pos={M} r={0.2} color={MC} glow={4} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <StrikeX u={u} o={xO} x={w / 2} y={h * 0.5} />
      <Hud width={w} height={h} u={u} badge={{text: 'THE COMMON PICTURE', c: WARN}} head={tag} headO={win(t, 0.3, 999)}
           bl={['OUR RECONSTRUCTION · NOT TO SCALE', strike ? 'GOLD: THE REAL PATH, TRUE SCALE' : 'MOON DISTANCE ×45']} br={[rateTxt(rate), 'MOON DATA: REAL MONTHS']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_frames: Earth-centred circle -> Sun-centred path
const KF = 10 / (MOON_KM / AU_KM);   // the Moon's mean distance = 10 world units
const Frames: React.FC<P> = ({t, tg, T, w, h, u, mode, tag}) => {
  const outro = mode === 'outro';
  const rate = outro ? 6 : 4;
  const d = D_NEW + 2 + rate * tg;
  const m = mode === 'earth' ? 0 : mode === 'switch' ? ramp(t, 1, Math.max(3, T - 2)) : mode === 'teaser' ? ramp(t, 0.6, Math.max(2.4, T - 0.8)) : 1;
  const L = outro ? lerp(45, 365, ramp(t, 0.5, Math.max(3, T - 1))) : lerp(27.3, 45, m);
  const E0 = earth(d);
  const at = (x: number, withMoon: boolean) => (withMoon ? rel(x) : V()).addScaledVector(earth(x).sub(E0), m).multiplyScalar(KF);
  const mt = Array.from({length: 401}, (_, i) => at(d - L + (L * i) / 400, true));
  const et = m > 0.001 ? Array.from({length: 201}, (_, i) => at(d - L + (L * i) / 200, false)) : [];
  const box = new THREE.Box3().setFromPoints([...mt, V()]);
  const c0 = box.getCenter(V()); const R = Math.max(12, box.getSize(V()).length() / 2);
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, R, lerp(58, 72, m), c0, {lx: 0.5, py: 0.5, fit: 1.35});
  const stars = useStars(43);
  const proj = projector(c.pos, c.look, fov, w, h);
  const S = E0.clone().negate().multiplyScalar(KF);
  const rE = Math.max(0.55, c.D * 0.01), rM = rE * 0.45;
  const Mn = at(d, true);
  const earthView = m < 0.5;
  const labels: Label[] = [
    {v: V(), text: earthView ? 'EARTH' : 'EARTH + MOON', sub: earthView ? 'HELD STILL' : undefined, o: win(t, 0.3, 999), c: EC},
    {v: Mn, text: 'MOON', sub: '384,400 KM · 27.3-DAY LAP', o: win(t, 0.6, 999) * (1 - ramp(m, 0.2, 0.45)), c: MC},
    {v: S, text: 'SUN', sub: earthView ? undefined : 'HELD STILL', o: ramp(m, 0.6, 1) * win(t, 0.3, 999), c: GOLD, side: 'l'},
    {v: E0.clone().negate().normalize().multiplyScalar(16), text: 'SUN THIS WAY', o: (1 - ramp(m, 0, 0.3)) * win(t, 0.8, 999) * 0.8, c: GOLD},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <CamStars geo={stars} at={c.pos} />
        <Sun pos={S} r={Math.max(R_SUN / MOON_KM * 10, c.D * 0.012)} />
        {et.length > 0 && <Poly pts={et} color={EC} opacity={0.75 * ramp(m, 0, 0.3)} />}
        <Poly pts={mt} color={MC} opacity={0.9} />
        <Body pos={V()} r={rE} color={EC} />
        <Body pos={Mn} r={rM} color={MC} glow={4} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={earthView ? {text: 'EARTH-CENTRED FRAME', c: EC} : {text: 'SUN-CENTRED FRAME', c: GOLD}}
           bl={earthView ? ['MOON DISTANCE TO SCALE', 'BODIES ENLARGED'] : ['DISTANCES TO SCALE · BODIES ENLARGED', "MOON'S PATH: 0.0026 AU FROM EARTH'S"]}
           br={[rateTxt(rate), `TRAIL: LAST ${Math.round(L)} DAYS`]} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_velocity: 30 km/s vs 1 km/s, arrows to scale
const VS = 0.5, MO = 7;   // world units per km/s; Moon's orbit drawn at 7 units (enlarged)
const Velocity: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const frozen = mode === 'new' || mode === 'full';
  const d = frozen ? (mode === 'new' ? D_NEW : D_FULL) - 2.5 * (1 - ramp(t, 0, 1.6)) : D_NEW - 9 + 2 * tg;
  const rate = frozen ? (t < 1.6 ? 1.5 : 0) : 2;
  const vE = deriv(earth, d), vr = deriv(rel, d), vM = vE.clone().add(vr);
  const Mp = rel(d).normalize().multiplyScalar(MO);
  const ring = pts((x) => rel(x).normalize(), d - 27.3, d, 200, MO);
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, 13, 62, vE.clone().normalize().multiplyScalar(6), {py: 0.6, fit: h > w ? 1.45 : 1});
  const stars = useStars(47);
  const proj = projector(c.pos, c.look, fov, w, h);
  const aO = ramp(t, 0.4, 1.2);
  const labels: Label[] = [
    {v: V(), text: 'EARTH', o: win(t, 0.3, 999), c: EC, side: 'l'},
    {v: vE.clone().normalize().multiplyScalar(kms(vE) * VS), text: `${kms(vE).toFixed(1)} KM/S`, sub: 'EARTH AROUND THE SUN', o: aO, c: EC},
    {v: Mp, text: 'MOON', sub: `${kms(vr).toFixed(2)} KM/S AROUND EARTH`, o: aO, c: MC},
    {v: earth(d).negate().normalize().multiplyScalar(11), text: 'SUN THIS WAY', o: win(t, 0.8, 999) * 0.8, c: GOLD},
  ];
  const s = slot(w, h, u);
  const rows: Row[] = [
    {n: 'EARTH', sub: 'AROUND THE SUN', c: EC, v: kms(vE).toFixed(2)},
    {n: 'MOON', sub: 'AROUND EARTH', c: MC, v: kms(vr).toFixed(2)},
    {n: 'MOON', sub: 'AROUND THE SUN', c: GOLD, v: kms(vM).toFixed(1), hi: true},
  ];
  const foot = mode === 'new' ? 'NEW MOON: ITS ORBIT POINTS BACKWARD · 30 − 1' : mode === 'full' ? 'FULL MOON: ITS ORBIT POINTS FORWARD · 30 + 1'
    : 'NEVER BELOW 28 KM/S · NEVER BACKWARD';
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Poly pts={ring} color={MC} opacity={0.3} />
        <Body pos={V()} r={0.55} color={EC} />
        <Body pos={Mp} r={0.25} color={MC} glow={4} />
        <Arrow from={V()} dir={vE} len={kms(vE) * VS} color={EC} opacity={aO} head={1.2} />
        <Arrow from={Mp} dir={vM} len={kms(vM) * VS} color={GOLD} opacity={aO * 0.9} head={1.2} />
        <Arrow from={Mp} dir={vr} len={Math.max(0.36, kms(vr) * VS)} color={CREAM} opacity={aO} head={0.3} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="SPEED · KM/S" rows={rows} foot={foot} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)}
           badge={{text: frozen ? `${mode === 'new' ? 'NEW' : 'FULL'} MOON · ${fmtDate(mode === 'new' ? D_NEW : D_FULL)}` : fmtDate(d), c: frozen ? GOLD : EC}}
           bl={['ARROWS TO SCALE (KM/S)', 'MOON ORBIT ENLARGED']} br={[rateTxt(rate), 'NASA FACT SHEETS · MEEUS LUNAR THEORY']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_curve: always bending toward the Sun
const KT = 1000;   // world units per AU in the true-scale views
const Curve: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const close = mode === 'forces' || mode === 'newmoon';
  const stars = useStars(53);
  const s = slot(w, h, u);
  if (close) {
    const frozen = mode === 'newmoon';
    const d = frozen ? D_NEW - 2 * (1 - ramp(t, 0, 1.4)) : D_NEW + 4 + 1.5 * tg;
    const rate = frozen ? (t < 1.4 ? 1.4 : 0) : 1.5;
    const p = pulls(d);
    const Mp = rel(d).multiplyScalar(KF);
    const LA = 1.2;
    const fov = fovFor(w, h, 50);
    const c = frame(w, h, 12, 60, Mp.clone().multiplyScalar(0.6), {py: 0.6, fit: h > w ? 1.3 : 1});
    const proj = projector(c.pos, c.look, fov, w, h);
    const aO = ramp(t, 0.4, 1.2), nO = ramp(t, frozen ? 1.6 : 1.2, frozen ? 2.4 : 2);
    const ratio = p.sM.length() / p.eM.length();
    const labels: Label[] = [
      {v: V(), text: 'EARTH', o: win(t, 0.3, 999), c: EC},
      {v: Mp, text: 'MOON', o: win(t, 0.3, 999), c: MC, side: 'l'},
      {v: Mp.clone().addScaledVector(p.sM.clone().normalize(), p.sM.length() * LA), text: "SUN'S PULL", o: aO, c: GOLD},
      {v: Mp.clone().addScaledVector(p.eM.clone().normalize(), p.eM.length() * LA * 0.6), text: "EARTH'S PULL", o: aO, c: EC},
      {v: Mp.clone().addScaledVector(p.net.clone().normalize(), p.net.length() * LA), text: 'TOTAL', sub: 'SUNWARD', o: nO, c: '#ffffff'},
    ];
    const rows: Row[] = [
      {n: "SUN'S PULL", c: GOLD, v: p.sM.length().toFixed(2)},
      {n: "EARTH'S PULL", c: EC, v: p.eM.length().toFixed(2)},
      {n: 'SUN ÷ EARTH', c: CREAM, v: `${ratio.toFixed(2)}×`, hi: true},
    ];
    return (
      <AbsoluteFill>
        <Canvas w={w} h={h}>
          <Rig pos={c.pos} look={c.look} fov={fov} />
          <Stars geo={stars} />
          <Poly pts={pts(rel, d - 27.3, d, 200, KF)} color={MC} opacity={0.25} />
          <Body pos={V()} r={0.55} color={EC} />
          <Body pos={Mp} r={0.25} color={MC} glow={4} />
          <Arrow from={Mp} dir={p.sM} len={p.sM.length() * LA} color={GOLD} opacity={aO} head={1} />
          <Arrow from={Mp} dir={p.eM} len={p.eM.length() * LA} color={EC} opacity={aO} head={1} />
          <Arrow from={Mp} dir={p.net} len={p.net.length() * LA} color="#ffffff" opacity={nO} head={1} />
        </Canvas>
        <Labels labels={labels} proj={proj} width={w} u={u} />
        <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="PULL ON THE MOON · MM/S²" rows={rows}
               foot={frozen ? 'NEW MOON: THE PULLS OPPOSE · THE SUN STILL WINS' : 'RATIO 1.9–2.4 OVER THE ORBIT'} />
        <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: frozen ? `NEW MOON · ${fmtDate(D_NEW)}` : fmtDate(d), c: frozen ? GOLD : EC}}
             bl={['ARROWS TO SCALE (PULL)', 'BODIES ENLARGED']} br={[rateTxt(rate), 'SUN OFF-SCREEN']} />
      </AbsoluteFill>
    );
  }
  // default / readout: true-scale view along the orbit, chevrons on the side the path bends to
  const readout = mode === 'readout';
  const D0 = D_NEW - 6;
  const d = D0 + 1 * tg;
  const E0 = earth(d);
  const A = along(w, h, d, KT);
  const proj = projector(A.pos, A.look, A.fov, w, h);
  const ep = pts(earth, d - 2, d + 60, 620, KT, E0), mp = pts(moon, d - 2, d + 60, 620, KT, E0);
  const sun = E0.clone().negate().normalize();
  const labels: Label[] = [
    {v: V(), text: 'EARTH', o: win(t, 0.3, 999), c: EC},
    {v: moon(d).sub(E0).multiplyScalar(KT), text: 'MOON', o: win(t, 0.3, 999), c: MC},
    {v: sun.clone().multiplyScalar(18).add(A.fwd.clone().multiplyScalar(60)), text: 'SUN THIS WAY', o: win(t, 0.6, 999) * 0.85, c: GOLD},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={A.pos} look={A.look} fov={A.fov} />
        <CamStars geo={stars} at={A.pos} />
        <Poly pts={ep} color={EC} opacity={0.55} />
        <Poly pts={mp} color={MC} opacity={0.9} />
        {chevrons(d, E0, KT, A.pos, ramp(t, 0.5, 1.5))}
        <Body pos={V()} r={R_EARTH / AU_KM * KT} color={EC} glow={6} />
        <Body pos={moon(d).sub(E0).multiplyScalar(KT)} r={R_MOON / AU_KM * KT} color={MC} glow={6} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {readout && <BendChart {...s} u={u} o={ramp(t, 0.3, 1)} d0={D0} d1={D0 + 60} dNow={d} marks={[D_NEW, phaseDay(D_NEW + 29.5, 0)]} />}
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'TRUE SCALE · VIEW ALONG THE ORBIT', c: GOLD}}
           bl={['DISTANCES AND BODIES TO SCALE', 'GOLD ARROWS: WHICH WAY THE PATH BENDS']} br={[rateTxt(1), fmtDate(d)]} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_truepath: true-scale zoom from the whole orbit
const TruePath: React.FC<P> = ({t, tg, T, w, h, u, tag}) => {
  const rate = 1.5; const d = D_NEW - 9 + rate * tg;
  const E0 = earth(d);
  const TT = Math.max(T, 3);
  const z = ramp(t, 0.8, 0.6 * TT), z2 = ramp(t, 0.64 * TT, 0.92 * TT);     // A: top-down zoom to x400 · B: swing to the along-orbit view
  const A = along(w, h, d, KT);
  const sunP = E0.clone().negate().multiplyScalar(KT);
  const dirA = V(0, Math.sin(80 * DEG), Math.cos(80 * DEG));
  const D = Math.exp(lerp(Math.log(A.DA), Math.log(A.DA / 400), z));
  const lookZ = sunP.clone().lerp(V(), ramp(z, 0, 0.45));
  const dirB = V(0, Math.sin(58 * DEG), Math.cos(58 * DEG));
  const pos = lookZ.clone().addScaledVector(dirA.clone().lerp(dirB, z2).normalize(), D), look = lookZ;
  const dE = pos.length();
  const zoom = Math.max(1, A.DA / dE);
  const stars = useStars(59);
  const proj = projector(pos, look, A.fov, w, h);
  const ring = pts(emb, D_NEW, D_NEW + 365.25, 400, KT, E0);
  const ep = pts(earth, d - 1.5, d + 1.5, 300, KT, E0), mp = pts(moon, d - 1.5, d + 1.5, 300, KT, E0);
  const rE = Math.max(R_EARTH / AU_KM * KT, dE * 0.008), rM = Math.max(R_MOON / AU_KM * KT, dE * 0.0045);
  const toScale = rE <= R_EARTH / AU_KM * KT * 1.001;
  const end = ramp(z2, 0.3, 1);
  const rel0 = (x: number) => moon(x).sub(E0).multiplyScalar(KT);
  const labels: Label[] = [
    {v: sunP, text: 'SUN', o: win(t, 0.3, 999) * (1 - ramp(z, 0.2, 0.4)), c: GOLD, side: 'l'},
    {v: V(), text: 'EARTH', sub: z < 0.5 ? "AND THE MOON'S PATH" : undefined, o: win(t, 0.3, 999), c: EC},
    {v: rel0(d), text: 'MOON', sub: z2 < 0.05 ? 'NOW VISIBLE · TRUE SCALE' : moon(d).length() < earth(d).length() ? "INSIDE EARTH'S PATH · SUN SIDE" : "OUTSIDE EARTH'S PATH", o: ramp(z, 0.9, 1), c: MC},
    {v: earth(d - 0.11).sub(E0).multiplyScalar(KT), text: "EARTH'S PATH", o: end, c: EC, side: 'r'},
    {v: rel0(d + 0.15), text: "MOON'S PATH", o: end, c: MC, side: 'r'},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={A.fov} />
        <CamStars geo={stars} at={pos} />
        <Sun pos={sunP} r={Math.max(R_SUN / AU_KM * KT, D * 0.006)} />
        <Poly pts={ring} color={EC} opacity={0.35 * (1 - ramp(z, 0.3, 0.6))} />
        <Poly pts={ep} color={EC} opacity={0.6} />
        <Poly pts={mp} color={MC} opacity={0.9} />
        <Body pos={V()} r={rE} color={EC} glow={6} />
        <Body pos={rel0(d)} r={rM} color={MC} glow={6} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'TRUE SCALE', c: GOLD}}
           bl={['DISTANCES TO SCALE', toScale ? 'BODIES TO SCALE' : 'BODIES ENLARGED']} br={[`ZOOM ×${fmtK(zoom)}`, rateTxt(rate)]} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_hill: the Sun pulls both; Earth's Hill sphere
const KH = 10 / 1e6;   // world units per km (1 million km = 10)
const Hill: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const sphere = mode === 'sphere';
  const d = D_NEW + 4 + 1 * tg;
  const p = pulls(d);
  const Mp = rel(d).multiplyScalar(AU_KM * KH);
  const rH = emb(d).length() * AU_KM * Math.cbrt(GM_EARTH / (3 * GM_SUN));
  const sO = sphere ? ramp(t, 0.4, 1.6) : 0;
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, lerp(8, 17, sO), 34, V(), {py: 0.6, fit: h > w ? 1.2 : 1});
  const stars = useStars(61);
  const proj = projector(c.pos, c.look, fov, w, h);
  const LA = 1.3;
  const sunDir = earth(d).negate().normalize();
  const ringH = (axis: 'h' | 'v') => Array.from({length: 161}, (_, i) => { const a = (i / 160) * 2 * Math.PI;
    return axis === 'h' ? V(Math.cos(a), 0, Math.sin(a)).multiplyScalar(rH * KH) : V(Math.cos(a), Math.sin(a), 0).multiplyScalar(rH * KH); });
  const labels: Label[] = [
    {v: V(), text: 'EARTH', o: win(t, 0.3, 999), c: EC, side: 'r'},
    {v: Mp, text: 'MOON', sub: sphere ? `${(Mp.length() / KH / 1e6).toFixed(3)} MILLION KM` : undefined, o: win(t, 0.3, 999), c: MC},
    {v: sunDir.clone().multiplyScalar(p.sE.length() * LA * 0.5), text: 'TOWARD THE SUN', o: (1 - sO) * ramp(t, 0.5, 1.2), c: GOLD},
    {v: V(0, rH * KH, 0), text: 'HILL SPHERE', sub: `RADIUS ≈ ${(rH / 1e6).toFixed(1)} MILLION KM`, o: sO, c: '#9fe0c8'},
  ];
  const s = slot(w, h, u);
  const rows: Row[] = sphere ? [
    {n: 'HILL SPHERE', sub: 'RADIUS', c: '#9fe0c8', v: `${(rH / 1e6).toFixed(2)}`},
    {n: 'MOON', sub: 'DISTANCE FROM EARTH', c: MC, v: `${(Mp.length() / KH / 1e6).toFixed(2)}`, hi: true},
  ] : [
    {n: 'SUN ON EARTH', c: GOLD, v: p.sE.length().toFixed(2)},
    {n: 'SUN ON MOON', c: GOLD, v: p.sM.length().toFixed(2)},
    {n: 'DIFFERENCE', sub: 'WHAT CAN PULL THEM APART', c: CREAM, v: p.tide.length().toFixed(3), hi: true},
    {n: 'EARTH ON MOON', c: EC, v: p.eM.length().toFixed(2)},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Poly pts={pts(rel, d - 27.3, d, 200, AU_KM * KH)} color={MC} opacity={0.3} />
        <Body pos={V()} r={0.32} color={EC} />
        <Body pos={Mp} r={0.15} color={MC} glow={4} />
        {!sphere && <Arrow from={V()} dir={p.sE} len={p.sE.length() * LA} color={GOLD} opacity={ramp(t, 0.4, 1.1)} head={0.7} />}
        {!sphere && <Arrow from={Mp} dir={p.sM} len={p.sM.length() * LA} color={GOLD} opacity={ramp(t, 0.6, 1.3)} head={0.7} />}
        {sO > 0 && (
          <>
            <mesh><sphereGeometry args={[rH * KH, 48, 32]} /><meshBasicMaterial color="#5fd0b0" transparent opacity={0.05 * sO} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
            <Poly pts={ringH('h')} color="#9fe0c8" opacity={0.6 * sO} />
            <Poly pts={ringH('v')} color="#9fe0c8" opacity={0.25 * sO} />
          </>
        )}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title={sphere ? 'MILLION KM' : 'PULL PER KILOGRAM · MM/S²'} rows={rows}
             foot={sphere ? 'THE MOON SITS AT ~1/4 OF THE HILL RADIUS' : 'THE SUN MOVES BOTH ALMOST EQUALLY'} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'EARTH-CENTRED FRAME', c: EC}}
           bl={['DISTANCES TO SCALE · BODIES ENLARGED', sphere ? "HILL RADIUS = a·∛(m ⁄ 3M)" : 'ARROWS TO SCALE (PULL)']} br={[rateTxt(1), 'SUN OFF-SCREEN']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_bary: the barycentre and Earth's wobble
const KB = 3 / R_EARTH;   // world units per km (Earth radius = 3)
const Bary: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const wobble = mode === 'wobble';
  const rate = wobble ? 3 : 0.5;
  const d = D_NEW + rate * tg;
  const r = rel(d); const n = r.clone().normalize();
  const Ec = r.clone().multiplyScalar(-MU * AU_KM * KB);           // Earth's centre, barycentre at the origin
  const now = MU * r.length() * AU_KM;
  const mat = useMemo(() => fresnelMat(EC, 2.2, 1.4), []);
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, wobble ? 7.5 : 4.2, wobble ? 50 : 30, wobble ? V() : Ec.clone().multiplyScalar(0.55), {py: 0.6, fit: wobble ? (h > w ? 1.2 : 1) : (h > w ? 1.6 : 2.4)});
  const stars = useStars(67);
  const proj = projector(c.pos, c.look, fov, w, h);
  const trail = wobble ? pts((x) => rel(x).multiplyScalar(-MU), d - Math.min(27.3, rate * tg + 0.5), d, 160, AU_KM * KB) : [];
  const toMoon = n.clone().multiplyScalar(h > w ? 8 : 14);
  const labels: Label[] = [
    {v: V(), text: 'BARYCENTRE', sub: wobble ? undefined : '≈4,700 KM FROM THE CENTRE', o: win(t, 0.6, 999), c: GOLD},
    {v: Ec, text: "EARTH'S CENTRE", o: win(t, 0.3, 999) * (wobble ? 0.6 : 1), c: EC, side: 'l'},
    {v: toMoon, text: 'TO THE MOON', sub: '384,400 KM · 60 EARTH RADII', o: win(t, 1, 999) * 0.85, c: MC},
  ];
  const s = slot(w, h, u);
  const rows: Row[] = [
    {n: "EARTH'S RADIUS", c: EC, v: '6,371'},
    {n: 'BARYCENTRE', sub: 'MEAN, FROM THE CENTRE', c: GOLD, v: '4,671', hi: true},
    {n: 'RIGHT NOW', sub: fmtDate(d), c: CREAM, v: fmtK(now)},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <mesh position={Ec}><sphereGeometry args={[3, 64, 48]} /><primitive object={mat} attach="material" /></mesh>
        <mesh position={Ec}><sphereGeometry args={[2.98, 48, 32]} /><meshBasicMaterial color="#0b1a33" transparent opacity={0.35} depthWrite={false} /></mesh>
        <Poly pts={[Ec, V()]} color={CREAM} opacity={0.8} />
        <Poly pts={[V(), toMoon]} color={MC} opacity={0.35} />
        {trail.length > 1 && <Poly pts={trail} color={GOLD} opacity={0.8} />}
        <Body pos={Ec} r={0.08} color={EC} glow={6} />
        <Body pos={V()} r={0.1} color={GOLD} glow={8} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="KM" rows={rows} foot="INSIDE EARTH · ~73% OF THE WAY TO THE SURFACE" />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: wobble ? 'BARYCENTRE HELD STILL' : 'EARTH CUTAWAY', c: GOLD}}
           bl={['EARTH AND BARYCENTRE TO SCALE', 'MOON OFF-SCREEN']} br={[rateTxt(rate), wobble ? "GOLD: EARTH'S CENTRE, ONE LAP A MONTH" : '']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_tilt: 5.1° tilt, nodes, eclipse seasons
const MX = 60;   // the Moon's orbit drawn 60x larger (its tilt is true)
const node = (d: number) => 125.0445479 - 0.0529538083 * d;   // longitude of the ascending node, deg (Meeus)
const INC = 5.145;
const moonRing = (d: number, r: number, c: THREE.Vector3) => { const O = node(d);
  return Array.from({length: 161}, (_, i) => { const a = (i / 160) * 2 * Math.PI;
    return ecl(cs(O) * Math.cos(a) - sn(O) * cs(INC) * Math.sin(a), sn(O) * Math.cos(a) + cs(O) * cs(INC) * Math.sin(a), sn(INC) * Math.sin(a)).multiplyScalar(r).add(c); }); };
const nodeDir = (d: number) => ecl(cs(node(d)), sn(node(d)), 0);
/** Day near d when the Sun lines up with the Moon's nodes (an eclipse season). */
const season = (d: number) => { for (let i = 0; i < 8; i++) d -= wrap(2 * (lon(earth(d).negate()) - node(d) * DEG)) / 2 / ((1.0386 * DEG)); return d; };
const SEASONS = [season(9547), season(9727)];
const Tilt: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const nodes = mode === 'nodes';
  const K = 20;
  const d = SEASONS[0] - 40 + (nodes ? 0 : 2 * tg);
  const E = earth(d).multiplyScalar(K);
  const rM = (MOON_KM / AU_KM) * K * MX;
  const fov = fovFor(w, h, 50);
  const c = nodes ? frame(w, h, 25, 30, V(), {lx: 0.5, py: 0.52, fit: 1.15}) : frame(w, h, 4.2, 9, E, {lx: 0.5, py: 0.52, fit: h > w ? 1.1 : 4.5});
  const stars = useStars(71);
  const proj = projector(c.pos, c.look, fov, w, h);
  const orbit = memo('tiltOrbit', () => pts(emb, D_NEW, D_NEW + 365.25, 360, K));
  const labels: Label[] = [{v: V(), text: 'SUN', o: win(t, 0.3, 999) * 0.85, c: GOLD, side: 'l'}];
  const kids: React.ReactNode[] = [];
  if (!nodes) {
    const Mp = E.clone().addScaledVector(rel(d).normalize(), rM);
    const nd = nodeDir(d);
    kids.push(<PlaneGrid key="pg" r={rM * 1.35} u={V(1, 0, 0)} v={V(0, 0, 1)} c={E} color={EC} opacity={0.8} rings={4} spokes={0} />);
    kids.push(<Poly key="mr" pts={moonRing(d, rM, E)} color={MC} opacity={0.75} />);
    kids.push(<Body key="m" pos={Mp} r={0.12} color={MC} glow={4} />);
    kids.push(<Poly key="nl" pts={[E.clone().addScaledVector(nd, -rM * 1.3), E.clone().addScaledVector(nd, rM * 1.3)]} color={GOLD} opacity={0.45} />);
    labels.push({v: E, text: 'EARTH', o: win(t, 0.3, 999), c: EC, side: 'r'});
    labels.push({v: Mp, text: 'MOON', o: win(t, 0.3, 999), c: MC});
    labels.push({v: E.clone().addScaledVector(nd, rM), text: 'NODE', sub: 'WHERE THE ORBITS CROSS', o: ramp(t, 1, 1.8), c: GOLD});
    labels.push({v: E.clone().addScaledVector(nd, -rM * 1.3), text: "EARTH'S ORBITAL PLANE", o: ramp(t, 0.6, 1.4) * 0.8, c: EC});
    labels.push({v: E.clone().addScaledVector(earth(d).negate().normalize(), rM * 1.6), text: 'SUN THIS WAY', o: win(t, 0.8, 999) * 0.8, c: GOLD});
  } else {
    const dates = [SEASONS[0], SEASONS[0] + 91, SEASONS[1], SEASONS[1] + 91];
    dates.forEach((x, i) => {
      const Ex = earth(x).multiplyScalar(K); const ecl0 = i % 2 === 0;
      const nd = nodeDir(x); const o = ramp(t, 0.3 + i * 0.35, 0.9 + i * 0.35);
      kids.push(<Body key={`e${i}`} pos={Ex} r={0.5} color={EC} opacity={o} />);
      kids.push(<Poly key={`r${i}`} pts={moonRing(x, rM, Ex)} color={MC} opacity={0.7 * o} />);
      kids.push(<Poly key={`n${i}`} pts={[Ex.clone().addScaledVector(nd, -rM * 1.4), Ex.clone().addScaledVector(nd, rM * 1.4)]} color={ecl0 ? GOLD : CREAM} opacity={(ecl0 ? 0.9 : 0.35) * o} />);
      if (ecl0) kids.push(<Poly key={`s${i}`} pts={[Ex, V()]} color={GOLD} opacity={0.3 * o} />);
      labels.push({v: Ex, text: ecl0 ? 'ECLIPSE SEASON' : 'NO ECLIPSE', sub: ecl0 ? `NODES POINT AT THE SUN · ${fmtDate(x)}` : 'MOON PASSES ABOVE OR BELOW', o, c: ecl0 ? GOLD : CREAM});
    });
  }
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Sun pos={V()} r={nodes ? 1.3 : 1.1} />
        <Poly pts={orbit} color={EC} opacity={0.3} additive={false} />
        {!nodes && <Body pos={E} r={0.22} color={EC} />}
        {kids}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: `TILT ${INC.toFixed(1)}° · TRUE ANGLE`, c: GOLD}}
           bl={['MOON ORBIT ENLARGED ×60', 'BODIES ENLARGED']} br={[nodes ? 'POSITIONS FOR 2026' : rateTxt(2), nodes ? 'NODES DRIFT ~19° A YEAR' : fmtDate(d)]} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_months: sidereal vs synodic; ripples per year
const KM2 = 40, MXM = 6 / ((MOON_KM / AU_KM) * 40);   // Earth orbit radius 40 units; the Moon's orbit drawn 6 units
const D_LAP = lapDay(D_NEW), D_SYN = phaseDay(D_NEW + 29.53, 0);
const Months: React.FC<P> = ({t, tg, T, w, h, u, mode, tag}) => {
  const stars = useStars(73);
  const s = slot(w, h, u);
  const fov = fovFor(w, h, 50);
  if (mode === 'count') {
    const K = 20, d0 = D_NEW - 14.77;
    const rate = 365.25 / (Math.max(4, T) - 1.5);
    const d = d0 + Math.min(365.25, rate * Math.max(0, t - 0.5));
    const news = memo('news', () => { const a: number[] = []; for (let x = phaseDay(d0 + 14.7, 0); x < d0 + 365.25; x = phaseDay(x + 29.53, 0)) a.push(x); return a; });
    const passed = news.filter((x) => x <= d).length;
    const c = frame(w, h, 23, 72, V(), {py: 0.6, fit: h > w ? 1.2 : 1});
    const proj = projector(c.pos, c.look, fov, w, h);
    const path = pts(moon, d0, d, 800, K);
    return (
      <AbsoluteFill>
        <Canvas w={w} h={h}>
          <Rig pos={c.pos} look={c.look} fov={fov} />
          <Stars geo={stars} />
          <Sun pos={V()} r={1.3} />
          <Poly pts={memo('mcOrbit', () => pts(emb, D_NEW, D_NEW + 365.25, 360, K))} color={EC} opacity={0.2} additive={false} />
          <Poly pts={path} color={MC} opacity={0.9} />
          {news.map((x, i) => <Body key={i} pos={moon(x).multiplyScalar(K)} r={0.32} color={x <= d ? GOLD : '#555'} glow={x <= d ? 5 : 2} opacity={x <= d ? 1 : 0.4} />)}
          <Body pos={earth(d).multiplyScalar(K)} r={0.5} color={EC} />
        </Canvas>
        <Labels labels={[{v: V(), text: 'SUN', o: win(t, 0.3, 999) * 0.85, c: GOLD, side: 'l'}, {v: earth(d).multiplyScalar(K), text: `NEW MOONS: ${passed}`, o: win(t, 0.3, 999), c: GOLD}]}
                proj={proj} width={w} u={u} />
        <BendChart {...s} u={u} o={ramp(t, 0.3, 1)} d0={d0} d1={d0 + 365.25} dNow={d} marks={news} foot="DOTS: NEW MOONS · ONE RIPPLE EACH · ≈12.4 A YEAR" />
        <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'SUN-CENTRED · ONE YEAR', c: GOLD}}
             bl={['DISTANCES TO SCALE', 'BODIES ENLARGED']} br={[rateTxt(rate), fmtDate(d)]} />
      </AbsoluteFill>
    );
  }
  // default: one lap against the stars (27.3 d), then two more days to line up with the Sun (29.5 d)
  // phases scale with the shot (narration: "27.3 days" at ~0.28 T, "29.5 days" at ~0.85 T); fixed seconds in the 3 s preview
  const TM = T > 6 ? T : 17, a1 = 0.6, a2 = 0.25 * TM, b1 = 0.45 * TM, b2 = 0.65 * TM;
  const d = t < a1 ? D_NEW : t < a2 ? lerp(D_NEW, D_LAP, ramp(t, a1, a2)) : t < b1 ? D_LAP : lerp(D_LAP, D_SYN, ramp(t, b1, b2));
  const Ep = (x: number) => earth(x).multiplyScalar(KM2);
  const Mp = (x: number) => Ep(x).addScaledVector(rel(x), KM2 * MXM);
  const starDir = rel(D_NEW).normalize();
  const mid = Ep(D_NEW).lerp(Ep(D_SYN), 0.5);
  const c = frame(w, h, 15, 70, mid, {py: 0.6, fit: h > w ? 1.2 : 1});
  const proj = projector(c.pos, c.look, fov, w, h);
  const ghost = (x: number, o: number, key: string, sunLine = true) => (
    <React.Fragment key={key}>
      <Body pos={Ep(x)} r={0.55} color={EC} opacity={o} />
      <Body pos={Mp(x)} r={0.25} color={MC} glow={4} opacity={o} />
      <Poly pts={pts((y) => rel(y), x - 27.3, x, 160, KM2 * MXM, undefined).map((p) => p.add(Ep(x)))} color={MC} opacity={0.18 * o} />
      <Arrow from={Ep(x)} dir={starDir} len={9} color={CREAM} opacity={0.55 * o} head={0.8} />
      {sunLine && <Poly pts={[Ep(x), Ep(x).addScaledVector(Ep(x).normalize(), -10)]} color={GOLD} opacity={0.6 * o} />}
    </React.Fragment>
  );
  const lapO = ramp(t, a2, a2 + 0.6), synO = ramp(t, b2, b2 + 0.6);
  const labels: Label[] = [
    {v: Mp(d), text: 'MOON', o: win(t, 0.3, 999) * (1 - lapO), c: MC},
    {v: Ep(D_NEW).addScaledVector(starDir, 9), text: 'SUN AND A FIXED STAR', sub: 'LINED UP AT NEW MOON', o: win(t, 0.6, 999) * 0.85, c: GOLD},
    {v: Ep(d).addScaledVector(starDir, 9), text: 'SAME STAR', o: ramp(t, a2 * 0.5, a2 * 0.5 + 1) * 0.85, c: CREAM},
    {v: Ep(d).addScaledVector(Ep(d).normalize(), -10), text: 'TO THE SUN', o: ramp(t, a2 * 0.5, a2 * 0.5 + 1) * 0.85, c: GOLD},
    {v: Ep(D_LAP), text: 'ONE LAP VS THE STARS', sub: 'NOT YET LINED UP WITH THE SUN', o: lapO * (1 - synO), c: CREAM, side: 'l'},
    {v: Mp(D_SYN), text: 'NEW MOON AGAIN', o: synO, c: GOLD},
  ];
  const rows: Row[] = [
    {n: 'SIDEREAL', sub: `VS THE STARS · THIS LAP ${(D_LAP - D_NEW).toFixed(2)}`, c: CREAM, v: '27.3', o: lapO, hi: lapO > 0 && synO === 0},
    {n: 'SYNODIC', sub: `NEW MOON TO NEW MOON · THIS ONE ${(D_SYN - D_NEW).toFixed(2)}`, c: GOLD, v: '29.5', o: synO, hi: synO > 0},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Poly pts={memo('moOrbit', () => pts(emb, D_NEW - 20, D_NEW + 50, 200, KM2))} color={EC} opacity={0.35} additive={false} />
        {ghost(D_NEW, d > D_NEW + 0.5 ? 0.35 : 1, 'g0')}
        {d > D_NEW + 0.5 && ghost(d, 1, 'g1')}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="LENGTH OF A MONTH · DAYS (AVERAGE)" rows={rows} foot={`STARTING AT THE NEW MOON OF ${fmtDate(D_NEW)}`} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: `DAY ${(d - D_NEW).toFixed(1)}`, c: GOLD}}
           bl={['EARTH ORBIT TO SCALE', `MOON ORBIT ENLARGED ×${Math.round(MXM)}`]} br={[(t > a1 && t < a2) || (t > b1 && t < b2) ? 'TIME SPED UP' : 'MOTION PAUSED', 'MEEUS LUNAR THEORY']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- mp_compare: the common picture vs the real path
const PathView: React.FC<{k: number; d: number; w: number; h: number; u: number; t: number; seg?: boolean; py?: number; lx?: number; fit?: number}> =
  ({k, d, w, h, u, t, seg, py = 0.52, lx = 0.5, fit = 1.2}) => {
  const K = 20;
  const fov = fovFor(w, h, 50);
  const E = earth(d).multiplyScalar(K);
  const Rv = seg ? K * (0.3 + k * 0.0035) : 23;
  const c = frame(w, h, Rv, seg ? 78 : 72, seg ? E : V(), {lx, py, fit});
  const stars = useStars(k > 1 ? 79 : 83, 3000);
  const proj = projector(c.pos, c.look, fov, w, h);
  const path = seg ? pts((x) => moonK(x, k), d - 90, d + 90, 1400, K) : memo(`cv${k}`, () => pts((x) => moonK(x, k), D_NEW, D_NEW + 365.25, 1500, K));
  const ring = memo('cvOrbit', () => pts(emb, D_NEW, D_NEW + 365.25, 360, K));
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Sun pos={V()} r={Math.min(1.3, Rv * 0.05)} />
        <Poly pts={ring} color={EC} opacity={0.3} additive={false} />
        <Poly pts={path} color={k > 1 ? '#ffb3a6' : GOLD} opacity={0.95} />
        <Body pos={E} r={0.45} color={EC} />
        <Body pos={moonK(d, k).multiplyScalar(K)} r={0.2} color={MC} glow={4} />
      </Canvas>
      <Labels labels={[{v: V(), text: 'SUN', o: win(t, 0.3, 999) * 0.85, c: GOLD, side: 'l'}]} proj={proj} width={w} u={u} />
    </AbsoluteFill>
  );
};
/** Stretch keyframes: k = 2 at 0.55 T, 30 at 0.85 T (log-interpolated), timed to the narration. */
const stretchK = (t: number, T: number) => {
  const ts = [0.12, 0.5, 0.6, 0.78, 0.86, 0.96].map((x) => x * T), ks = [1, 1.7, 2.6, 20, 32, 45];
  if (t <= ts[0]) return 1;
  for (let i = 1; i < ts.length; i++) if (t <= ts[i]) return Math.exp(lerp(Math.log(ks[i - 1]), Math.log(ks[i]), (t - ts[i - 1]) / (ts[i] - ts[i - 1])));
  return 45;
};
const Compare: React.FC<P> = ({t, tg, T, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const d = D_NEW + 30 + 5 * tg;
  if (mode === 'stretch' || mode === 'true') {
    const k = mode === 'true' ? 1 : Math.max(1, stretchK(t, Math.max(T, 3)));
    const st = pathState(Math.round(k * 20) / 20);
    const s = slot(w, h, u);
    const rows: Row[] = mode === 'true'
      ? [{n: "MOON'S DISTANCE FROM EARTH", sub: 'AS A SHARE OF 1 AU', c: MC, v: '0.26%'}, {n: 'LOOPS', c: GOLD, v: 'NONE', hi: true}]
      : [{n: 'MOON DISTANCE', sub: 'STRETCHED ON SCREEN', c: '#ffb3a6', v: `×${k < 10 ? k.toFixed(1) : Math.round(k)}`, hi: true},
         {n: 'ALWAYS BENDS SUNWARD', c: st === 'convex' ? GOLD : WARN, v: st === 'convex' ? 'YES' : 'NO'},
         {n: 'EVER MOVES BACKWARD', c: st === 'loops' ? WARN : GOLD, v: st === 'loops' ? 'YES' : 'NO'}];
    return (
      <AbsoluteFill>
        <PathView k={k} d={d} w={w} h={h} u={u} t={t} seg={mode === 'stretch'} py={portrait ? 0.6 : 0.52} lx={0.34} fit={portrait ? 1.3 : 1.15} />
        <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title={mode === 'true' ? 'THE REAL PATH' : 'SAME MOTION, STRETCHED'} rows={rows}
               foot={mode === 'true' ? 'A NEAR-CIRCLE: THE RIPPLE IS TOO SMALL TO DRAW' : st === 'loops' ? 'LOOPS: AN ARTEFACT OF THE STRETCH' : st === 'dents' ? 'DENTS AT EVERY NEW MOON' : 'TRUE SHAPE: CONVEX'} />
        <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={mode === 'true' ? {text: 'TRUE SCALE', c: GOLD} : {text: 'NOT TO SCALE', c: WARN}}
             bl={[mode === 'true' ? 'DISTANCES TO SCALE' : `MOON DISTANCE ×${k < 10 ? k.toFixed(1) : Math.round(k)} · TIMING REAL`, 'BODIES ENLARGED']} br={[rateTxt(5), 'SUN-CENTRED FRAME']} />
      </AbsoluteFill>
    );
  }
  const pw = portrait ? w : Math.floor(w / 2), ph = portrait ? Math.floor(h / 2) : h;
  const box = (i: number): React.CSSProperties => ({position: 'absolute', overflow: 'hidden', width: pw, height: ph, left: portrait ? 0 : i * pw, top: portrait ? i * ph : 0});
  const tagStyle = (c: string): React.CSSProperties => ({position: 'absolute', top: (portrait ? 120 : 150) * u, left: 0, right: 0, textAlign: 'center', fontFamily: MONO, fontSize: 24 * u,
                                                         fontWeight: 600, letterSpacing: 5 * u, color: c});
  return (
    <AbsoluteFill>
      <div style={box(0)}><PathView k={KV} d={d} w={pw} h={ph} u={u} t={t} py={0.58} /><div style={tagStyle(WARN)}>THE COMMON PICTURE</div></div>
      <div style={box(1)}><PathView k={1} d={d} w={pw} h={ph} u={u} t={t} py={0.58} /><div style={tagStyle(GOLD)}>THE REAL PATH</div></div>
      <div style={{position: 'absolute', background: 'rgba(240,230,210,0.25)', ...(portrait ? {left: 0, right: 0, top: ph, height: 1} : {top: 0, bottom: 0, left: pw, width: 1})}} />
      {tag && <div style={{position: 'absolute', top: (portrait ? 40 : 56) * u, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 300, fontSize: 46 * u, color: '#f1ead9', opacity: win(t, 0.3, 999)}}>{tag}</div>}
      <Hud width={w} height={h} u={u} bl={[portrait ? 'TOP: MOON DISTANCE ×45 · NOT TO SCALE' : 'LEFT: MOON DISTANCE ×45 · NOT TO SCALE', portrait ? 'BOTTOM: TRUE SCALE' : 'RIGHT: TRUE SCALE']}
           br={[rateTxt(5), 'SAME MONTHS, SAME YEAR']} />
    </AbsoluteFill>
  );
};

export const MP_SCENES: Record<string, React.FC<P>> = {
  mp_spiral: Spiral, mp_frames: Frames, mp_velocity: Velocity, mp_curve: Curve, mp_truepath: TruePath, mp_hill: Hill, mp_bary: Bary,
  mp_tilt: Tilt, mp_months: Months, mp_compare: Compare,
};
