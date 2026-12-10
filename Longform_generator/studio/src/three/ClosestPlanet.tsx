// 3D scenes for "The Closest Planet to Earth Isn't Venus". Built on lib.ts (HelioSim's visual standard).
// Frame: XZ = ecliptic, +Y = ecliptic north, ecliptic +y maps to -Z so orbits run counter-clockwise seen from above.
// Every distance printed on screen comes from real orbital elements (JPL mean elements, J2000) or, where marked, from
// the circular-orbit model / our own 10,000-year run (which matches Stockman, Monroe & Cordner, Physics Today 2019).
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {
  BLUE, Body, CREAM, DEG, GOLD, Glow, Hud, Label, Labels, MONO, Poly, Rig, Stars, Sun, V, WARN,
  circlePts, fovFor, lerp, projector, ramp, sph, useStars, win,
} from './lib';

type P = {t: number; tg: number; T: number; w: number; h: number; u: number; mode?: string; tag?: string};

// ----------------------------------------------------------------- ephemeris (JPL approximate mean elements, J2000)
type PN = 'MERCURY' | 'VENUS' | 'EARTH' | 'MARS' | 'JUPITER' | 'SATURN' | 'URANUS' | 'NEPTUNE';
const EL: Record<PN, number[]> = {          // a AU, e, I deg, L deg, varpi deg, Omega deg, sidereal period days
  MERCURY: [0.38709927, 0.20563593, 7.00497902, 252.2503235, 77.45779628, 48.33076593, 87.969],
  VENUS: [0.72333566, 0.00677672, 3.39467605, 181.9790995, 131.60246718, 76.67984255, 224.701],
  EARTH: [1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0, 365.256],
  MARS: [1.52371034, 0.0933941, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 686.98],
  JUPITER: [5.202887, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, 4332.59],
  SATURN: [9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, 10759.22],
  URANUS: [19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.9542763, 74.01692503, 30685.4],
  NEPTUNE: [30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574, 60189.0],
};
const ALL: PN[] = ['MERCURY', 'VENUS', 'EARTH', 'MARS', 'JUPITER', 'SATURN', 'URANUS', 'NEPTUNE'];
const COL: Record<PN, string> = {
  MERCURY: '#dcd6cc', VENUS: '#f2bf62', EARTH: '#7fb4ff', MARS: '#ff7a50', JUPITER: '#e3b98a', SATURN: '#e9d6a2', URANUS: '#9fd8e0', NEPTUNE: '#7a96ff',
};
const KM = 149.5979;                          // million km per AU
const J2000 = Date.UTC(2000, 0, 1, 12);

/** Heliocentric position in AU (three.js axes) on day d after J2000. */
export const helio = (n: PN, d: number) => {
  const [a, e, I, L, w, O, Tp] = EL[n];
  const M = (L - w) * DEG + (2 * Math.PI * d) / Tp; const om = (w - O) * DEG;
  let E = M;
  for (let k = 0; k < 8; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  const x = a * (Math.cos(E) - e), y = a * Math.sqrt(1 - e * e) * Math.sin(E);
  const co = Math.cos(om), so = Math.sin(om), cO = Math.cos(O * DEG), sO = Math.sin(O * DEG), ci = Math.cos(I * DEG), si = Math.sin(I * DEG);
  const X = (co * cO - so * sO * ci) * x + (-so * cO - co * sO * ci) * y;
  const Y = (co * sO + so * cO * ci) * x + (-so * sO + co * cO * ci) * y;
  const Z = so * si * x + co * si * y;
  return V(X, Z, -Y);
};
const dist = (a: PN, b: PN, d: number) => helio(a, d).distanceTo(helio(b, d));
const fromEarth = (n: PN, d: number) => dist(n, 'EARTH', d);

const MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
export const fmtDate = (d: number) => { const x = new Date(J2000 + d * 864e5); return `${x.getUTCDate()} ${MON[x.getUTCMonth()]} ${x.getUTCFullYear()}`; };
const mkm = (au: number) => `${(au * KM).toFixed(1)} M KM`;

// Key dates (days after J2000), found with the same elements:
const DV = 9793.5;          // Venus inferior conjunction 25 Oct 2026, 40.8 million km
const D_MARS03 = 1333.9;    // Mars opposition Aug 2003, 55.8 million km
const D_MARS12 = 4447.2;    // Mars opposition Mar 2012, 100.8 million km
const D_MERC15 = 5628.6;    // Mercury's closest pass of 1990-2060, 31 May 2015, 82.1 million km

const _orbit: Partial<Record<PN, THREE.Vector3[]>> = {};
const orbitAU = (n: PN) => _orbit[n] ?? (_orbit[n] = Array.from({length: 241}, (_, i) => helio(n, (i / 240) * EL[n][6])));

// running averages from DV, one sample per day (cached once per page)
const RACE: PN[] = ['MERCURY', 'VENUS', 'MARS'];
let _cum: Record<string, Float64Array> | null = null;
const cum = () => {
  if (_cum) return _cum;
  const N = 40 * 366; const out: Record<string, Float64Array> = {};
  for (const n of RACE) { const a = new Float64Array(N); let s = 0; for (let i = 0; i < N; i++) { s += fromEarth(n, DV + i); a[i] = s; } out[n] = a; }
  return (_cum = out);
};
const runAvg = (n: PN, days: number) => { const a = cum()[n]; const i = Math.max(0, Math.min(a.length - 1, Math.floor(days))); return a[i] / (i + 1); };

// race clock: 20 days/s, then ramps to 1200 days/s between 14 s and 22 s (running averages settle after ~20 years)
const raceRate = (tg: number) => (tg <= 14 ? 20 : tg <= 22 ? 20 + (1180 * (tg - 14)) / 8 : 1200);
const raceDays = (tg: number) => {
  if (tg <= 14) return 20 * tg;
  if (tg <= 22) { const s = tg - 14; return 280 + 20 * s + (1180 * s * s) / 16; }
  return 280 + 4880 + 1200 * (tg - 22);
};

/** Average distance from a point at radius R to a circle of radius r (point-circle method, numerically). */
const ringAvg = (R: number, r: number, n = 360) => { let s = 0; for (let i = 0; i < n; i++) { const a = ((i + 0.5) / n) * 2 * Math.PI; s += Math.sqrt(R * R + r * r - 2 * R * r * Math.cos(a)); } return s / n; };

// ----------------------------------------------------------------- shared bits
const Canvas: React.FC<{w: number; h: number; children: React.ReactNode}> = ({w, h, children}) => (
  <ThreeCanvas width={w} height={h} gl={{antialias: true}}>{children}</ThreeCanvas>
);

export type Row = {n: string; c: string; v: string; sub?: string; hi?: boolean; o?: number};
export const Panel: React.FC<{x: number; y: number; wid: number; u: number; title: string; rows: Row[]; foot?: string; o?: number}> = ({x, y, wid, u, title, rows, foot, o = 1}) => (
  <div style={{position: 'absolute', left: x, top: y, width: wid, opacity: o, background: 'rgba(2,4,10,0.6)', border: `${Math.max(1, u)}px solid rgba(240,230,210,0.16)`,
               padding: `${16 * u}px ${22 * u}px`, boxSizing: 'border-box'}}>
    <div style={{fontFamily: MONO, fontSize: 17 * u, letterSpacing: 3 * u, color: 'rgba(230,220,200,0.62)', marginBottom: 10 * u}}>{title}</div>
    {rows.map((r, i) => (
      <div key={i} style={{display: 'flex', alignItems: 'center', opacity: r.o ?? 1, padding: `${6 * u}px ${10 * u}px`, marginLeft: -10 * u, marginRight: -10 * u,
                           background: r.hi ? 'rgba(255,195,90,0.12)' : 'transparent', borderLeft: `${3 * u}px solid ${r.hi ? GOLD : 'transparent'}`}}>
        <div style={{width: 12 * u, height: 12 * u, borderRadius: '50%', background: r.c, boxShadow: `0 0 ${10 * u}px ${r.c}`, marginRight: 14 * u, flex: 'none'}} />
        <div style={{flex: 1, fontFamily: MONO, fontSize: 22 * u, fontWeight: 600, letterSpacing: 2 * u, color: r.c}}>
          {r.n}{r.sub ? <div style={{fontSize: 15 * u, fontWeight: 400, color: 'rgba(230,220,200,0.55)', letterSpacing: 1 * u}}>{r.sub}</div> : null}
        </div>
        <div style={{fontFamily: MONO, fontSize: 34 * u, fontWeight: 600, color: r.hi ? GOLD : '#f1ead9'}}>{r.v}</div>
      </div>
    ))}
    {foot ? <div style={{fontFamily: MONO, fontSize: 15 * u, color: 'rgba(230,220,200,0.5)', marginTop: 10 * u, letterSpacing: 1 * u}}>{foot}</div> : null}
  </div>
);
/** Panel slot: right column in 16:9, under the picture in 9:16. */
export const slot = (w: number, h: number, u: number, wid16 = 600) => (h > w ? {x: 60 * u, y: h * 0.225, wid: w - 120 * u} : {x: w - 72 * u - wid16 * u, y: h * 0.27, wid: wid16 * u});

/** Camera from the south, raised by `el`, at distance `dist`; `shift` moves the look point in world units. */
const cam = (w: number, h: number, el: number, dist: number, shift: THREE.Vector3, az = 90) => {
  const look = shift.clone();
  return {pos: sph(dist, az * DEG, el * DEG, look), look};
};

const Rings: React.FC<{names: PN[]; K: number; o?: number; hi?: PN | null}> = ({names, K, o = 1, hi}) => (
  <>
    {names.map((n) => <Poly key={n} pts={orbitAU(n).map((p) => p.clone().multiplyScalar(K))} color={hi === n ? COL[n] : '#f3d7a0'} opacity={(hi === n ? 0.6 : 0.24) * o} additive={false} />)}
  </>
);

/** Auto-fit camera: content of radius R around c0 lands at (0.31w, 0.56h) in 16:9 and (0.5w, py*h) in 9:16. */
export const frame = (w: number, h: number, R: number, el: number, c0 = V(), opt: {py?: number; lx?: number; fit?: number} = {}) => {
  const portrait = h > w; const s = Math.sin(el * DEG);
  const tv = Math.tan((fovFor(w, h, 50) * DEG) / 2); const th = (tv * w) / h;
  const D = portrait ? (R * 1.3 * (opt.fit ?? 1)) / th : (R * s * (opt.fit ?? 1)) / (0.72 * tv);
  const ox = portrait ? 0 : (opt.lx ?? 0.31) - 0.5; const oy = portrait ? (opt.py ?? 0.56) - 0.5 : 0.06;
  const look = c0.clone().add(V(-ox * 2 * th * D, 0, (-oy * 2 * tv * D) / s));
  return {pos: sph(D, 90 * DEG, el * DEG, look), look, D};
};
const BR = 0.85;   // body radius in the to-scale scenes

// ----------------------------------------------------------------- cp_inner: Earth, Venus, Mercury, Mars, to scale
const K = 20;   // world units per AU in the to-scale inner scenes
const InnerSystem: React.FC<P> = ({t, tg, T, w, h, u, mode, tag}) => {
  const portrait = h > w;
  let d: number; let rate = 0; let lines: PN[] = ['MERCURY', 'VENUS', 'MARS']; let hi: PN | null = null;
  let ghost = false, ringLab = false, bracket = false, race = false, frozen = false;
  switch (mode) {
    case 'venus_pass': d = DV - 50 + 10 * t; rate = 10; hi = 'VENUS'; break;
    case 'orbits': case 'gap': d = DV - 200 + 8 * tg; rate = 8; lines = []; ringLab = true; bracket = mode === 'gap'; break;
    case 'venus_close': d = DV - 8 * (1 - ramp(t, 0, 2.5)); lines = ['VENUS']; hi = 'VENUS'; frozen = t > 2.5; break;
    case 'mars_opp': d = D_MARS03; lines = ['MARS']; hi = 'MARS'; ghost = true; frozen = true; break;
    case 'mercury_close': d = D_MERC15; lines = ['MERCURY']; hi = 'MERCURY'; frozen = true; break;
    case 'drift': d = DV + 14 * tg; rate = 14; break;
    case 'race': d = DV + raceDays(tg); rate = raceRate(tg); race = true; break;
    case 'race_fast': d = DV + 2000 * tg; rate = 2000; race = true; break;
    default: d = DV - 50 - 10 * Math.max(0, T - t); rate = 10;
  }
  const fast = ramp(rate, 90, 220, null);
  const bodyO = 1 - 0.6 * fast;
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, 31, 60, V(0, 0, -t * 0.08));
  const stars = useStars(31);
  const proj = projector(c.pos, c.look, fov, w, h);
  const P = (n: PN, dd = d) => helio(n, dd).multiplyScalar(K);
  const E = P('EARTH');
  const show: PN[] = ['MERCURY', 'VENUS', 'EARTH', 'MARS'];
  const labels: Label[] = [{v: V(), text: 'SUN', o: win(t, 0.2, 999) * 0.85, c: GOLD, side: 'l'}];
  for (const n of show) {
    const lit = n === 'EARTH' || lines.includes(n);
    const dimmed = hi && n !== hi && n !== 'EARTH';
    labels.push({v: P(n), text: n, sub: n !== 'EARTH' && lit && frozen ? mkm(fromEarth(n, d)) : undefined, o: win(t, 0.3, 999) * (dimmed ? 0.35 : 1) * (race ? 0.6 + 0.4 * (1 - fast) : 1), c: COL[n]});
  }
  if (ghost) labels.push({v: P('MARS', D_MARS12), text: 'MAR 2012', sub: mkm(fromEarth('MARS', D_MARS12)), o: ramp(t, 1.5, 2.3) * 0.85, c: '#c9a090'});
  if (ringLab) {
    const eu = E.clone().normalize();
    labels.push({v: eu.clone().applyAxisAngle(V(0, 1, 0), 2.4).multiplyScalar(0.7233 * K), text: 'VENUS ORBIT', o: ramp(t, 0.6, 1.3), c: COL.VENUS});
    labels.push({v: eu.clone().applyAxisAngle(V(0, 1, 0), -2.2).multiplyScalar(1.0 * K), text: 'EARTH ORBIT', o: ramp(t, 1.2, 1.9), c: COL.EARTH});
  }
  // gap bracket along a fixed radius (screen lower right)
  const bdir = E.clone().setY(0).normalize().applyAxisAngle(V(0, 1, 0), Math.PI / 2);
  const bA = bdir.clone().multiplyScalar(0.7233 * K), bB = bdir.clone().multiplyScalar(1.0 * K);
  const bO = bracket ? ramp(t, 0.5, 1.3) : 0;
  if (bracket) labels.push({v: bA.clone().lerp(bB, 0.5), text: '≈ 41 MILLION KM', sub: 'GAP BETWEEN THE ORBITS', o: bO, c: CREAM});

  // readout panel
  const s = slot(w, h, u);
  let panel: React.ReactNode = null;
  const closeRows: Row[] = [
    {n: 'VENUS', c: COL.VENUS, v: '≈ 40', hi: mode === 'venus_close'},
    {n: 'MARS', c: COL.MARS, v: '56 – 101', hi: mode === 'mars_opp', o: mode === 'venus_close' ? 0 : 1},
    {n: 'MERCURY', c: COL.MERCURY, v: '≈ 80', hi: mode === 'mercury_close', o: mode === 'mercury_close' ? 1 : 0},
  ];
  if (mode === 'venus_close' || mode === 'mars_opp' || mode === 'mercury_close') {
    panel = <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="CLOSEST APPROACH TO EARTH · MILLION KM" rows={closeRows} foot="REAL CLOSE PASSES · NASA/JPL ORBITAL ELEMENTS" />;
  } else if (ringLab) {
    panel = <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="AVERAGE DISTANCE FROM THE SUN · MILLION KM"
                   rows={[{n: 'VENUS', c: COL.VENUS, v: '108.2'}, {n: 'EARTH', c: COL.EARTH, v: '149.6'}, {n: 'GAP', c: CREAM, v: '41.4', hi: true, o: bracket ? ramp(t, 0.5, 1.3) : 0}]}
                   foot="NASA PLANETARY FACT SHEET" />;
  } else if (!race) {
    const now = RACE.map((n) => fromEarth(n, d)); const b = now.indexOf(Math.min(...now));
    panel = <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="DISTANCE FROM EARTH NOW · MILLION KM"
                   rows={RACE.map((n, i) => ({n, c: COL[n], v: (now[i] * KM).toFixed(0), hi: i === b, o: hi && n !== hi ? 0.55 : 1}))} foot="NEAREST RIGHT NOW IS HIGHLIGHTED" />;
  }
  if (race) {
    const days = mode === 'race_fast' ? 2000 * tg : raceDays(tg);
    const avgs = RACE.map((n) => runAvg(n, days));
    const best = avgs.indexOf(Math.min(...avgs));
    panel = (
      <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="RUNNING AVERAGE · DISTANCE FROM EARTH"
             rows={RACE.map((n, i) => ({n, c: COL[n], v: `${avgs[i].toFixed(2)} AU`, sub: `NOW ${fromEarth(n, d).toFixed(2)} AU`, hi: i === best}))}
             foot={`AVERAGED OVER ${(days / 365.25).toFixed(1)} YEARS SINCE 25 OCT 2026`} />
    );
  }
  const rateTxt = frozen ? 'MOTION PAUSED' : rate ? `TIME SPED UP · ${Math.round(rate)} DAYS/S` : '';
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Rings names={show} K={K} o={1 + fast} hi={ringLab ? null : hi} />
        <Sun pos={V()} r={1.1} />
        {lines.map((n) => (
          <Poly key={`l${n}`} pts={[E, P(n)]} color={COL[n]} opacity={(hi && n !== hi ? 0.2 : hi ? 0.95 : 0.6) * (1 - 0.5 * fast) * ramp(t, 0.2, 0.9)} />
        ))}
        {show.map((n) => <Body key={n} pos={P(n)} r={BR} color={COL[n]} glow={5.5} opacity={bodyO * (hi && n !== hi && n !== 'EARTH' ? 0.45 : 1)} />)}
        {ghost && (
          <>
            <Body pos={P('EARTH', D_MARS12)} r={0.5} color={COL.EARTH} opacity={0.35 * ramp(t, 1.2, 2)} />
            <Body pos={P('MARS', D_MARS12)} r={0.5} color={COL.MARS} opacity={0.35 * ramp(t, 1.2, 2)} />
            <Poly pts={[P('EARTH', D_MARS12), P('MARS', D_MARS12)]} color="#c9a090" opacity={0.35 * ramp(t, 1.2, 2)} />
          </>
        )}
        {bO > 0 && (
          <>
            <Poly pts={[bA, bB]} color={CREAM} opacity={bO} />
            {[bA, bB].map((p, i) => { const q = bdir.clone().cross(V(0, 1, 0)).multiplyScalar(1.2); return <Poly key={i} pts={[p.clone().add(q), p.clone().sub(q)]} color={CREAM} opacity={bO} />; })}
          </>
        )}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {panel}
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: fmtDate(d), c: BLUE}}
           bl={['ORBIT DISTANCES TO SCALE', 'PLANETS ENLARGED']} br={[rateTxt, 'POSITIONS: NASA/JPL ORBITAL ELEMENTS']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- cp_venus_far: rotating view, Earth held at the top
const RV = 0.7233, SYN = 583.92, VF_RATE = 10;  // degrees of relative motion per second (≈16 days/s)
const VenusFar: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const phi = VF_RATE * tg * DEG;
  const ang = Math.PI / 2 + phi;
  const E = V(0, 0, -K);
  const Vn = V(RV * K * Math.cos(ang), 0, -RV * K * Math.sin(ang));
  const dAU = Math.sqrt(1 + RV * RV - 2 * RV * Math.cos(phi));
  const beyond = dAU > 1;
  const day = (((phi / (2 * Math.PI)) * SYN) % SYN + SYN) % SYN;
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, portrait ? 27 : 28, 74, V(0, 0, -12), {py: 0.56, fit: portrait ? 1.35 : 1});
  const stars = useStars(37);
  const proj = projector(c.pos, c.look, fov, w, h);
  const clock = mode === 'clock', lap = mode === 'lap';
  const cO = clock ? ramp(t, 0.4, 1.4) : lap ? 0.5 : 0;
  // arc of the relative orbit where Venus is farther than the Sun: cos(phi) < RV/2
  const a0 = Math.acos(RV / 2);
  const arc = Array.from({length: 121}, (_, i) => { const p = a0 + (i / 120) * (2 * Math.PI - 2 * a0); const q = Math.PI / 2 + p; return V(RV * K * Math.cos(q), 0, -RV * K * Math.sin(q)); });
  const trail = lap ? Array.from({length: 90}, (_, i) => { const p = Math.max(0, phi - (i / 89) * Math.min(phi, 4.5)); const q = Math.PI / 2 + p; return V(RV * K * Math.cos(q), 0, -RV * K * Math.sin(q)); }) : [];
  const labels: Label[] = [
    {v: E, text: 'EARTH', sub: 'HELD STILL IN THIS VIEW', o: win(t, 0.3, 999), c: COL.EARTH, side: 'l'},
    {v: V(), text: 'SUN', sub: '150 M KM FROM EARTH', o: win(t, 0.3, 999) * 0.85, c: GOLD},
    {v: Vn, text: 'VENUS', sub: `${(dAU * KM).toFixed(0)} M KM FROM EARTH`, o: win(t, 0.3, 999), c: beyond ? WARN : COL.VENUS},
  ];
  if (clock) labels.push({v: V(0, 0, RV * K + 1.5), text: 'FARTHER THAN THE SUN', sub: '≈ 62% OF THE TIME', o: cO, c: WARN});
  if (clock) labels.push({v: E.clone().add(V(-K * 0.97, 0, -K * 0.25)), text: 'AS FAR AS THE SUN', o: cO * 0.9, c: BLUE, side: 'l'});
  const s0 = slot(w, h, u, 520); const s = s0;
  const rows: Row[] = [
    {n: 'NOW', c: beyond ? WARN : COL.VENUS, v: `${(dAU * KM).toFixed(0)}`, hi: true},
    {n: 'CLOSEST', c: COL.VENUS, v: '≈ 40', o: 0.75},
    {n: 'FARTHEST', c: WARN, v: '≈ 260', o: 0.75},
  ];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Poly pts={circlePts(K, 200)} color="#f3d7a0" opacity={0.18} additive={false} />
        <Poly pts={circlePts(RV * K, 200)} color={COL.VENUS} opacity={0.3} additive={false} />
        {cO > 0 && <Poly pts={circlePts(K, 200, V(1, 0, 0), V(0, 0, 1), E)} color={BLUE} opacity={0.45 * cO} />}
        {cO > 0 && [0, 0.25, 0.5].map((dr) => <Poly key={dr} pts={arc.map((p) => p.clone().multiplyScalar(1 + dr * 0.02))} color={WARN} opacity={0.8 * cO} />)}
        {trail.length > 0 && <Poly pts={trail} color={COL.VENUS} opacity={0.6} />}
        <Poly pts={[E, V()]} color={GOLD} opacity={0.25} />
        <Poly pts={[E, Vn]} color={beyond ? WARN : COL.VENUS} opacity={0.85} />
        <Sun pos={V()} r={1.1} />
        <Body pos={E} r={BR} color={COL.EARTH} glow={5.5} />
        <Body pos={Vn} r={BR} color={COL.VENUS} glow={5.5} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.4, 1.1)} title="VENUS ↔ EARTH · MILLION KM" rows={rows} foot={lap ? `DAY ${Math.floor(day)} OF ${Math.round(SYN)} UNTIL THE NEXT CLOSE PASS` : 'NASA FACT SHEET: 38.2 – 261.0'} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'ROTATING VIEW · EARTH HELD STILL', c: BLUE}}
           bl={['CIRCULAR-ORBIT MODEL', 'DISTANCES TO SCALE']} br={[`DAY ${Math.floor(day)} SINCE CLOSEST PASS`, 'TIME SPED UP · 16 DAYS/S']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- cp_hug: Mercury hugging the Sun
const Hug: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const d = DV + 60 + 14 * tg;
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, 21, 60);
  const stars = useStars(41);
  const proj = projector(c.pos, c.look, fov, w, h);
  const P = (n: PN, dd = d) => helio(n, dd).multiplyScalar(K);
  const E = P('EARTH'), M = P('MERCURY'), Vn = P('VENUS');
  const band = mode === 'band', ranges = mode === 'ranges';
  const trail = Array.from({length: 60}, (_, i) => P('MERCURY', d - i * 0.7));
  const sunDir = E.clone().multiplyScalar(-1).normalize();
  const far = sunDir.clone().multiplyScalar(-0.387 * K);
  const bO = band ? ramp(t, 0.4, 1.2) : 0;
  const labels: Label[] = [
    {v: V(), text: 'SUN', o: 0.8 * win(t, 0.2, 999), c: GOLD, side: 'l'},
    {v: E, text: 'EARTH', o: win(t, 0.3, 999), c: COL.EARTH},
    {v: M, text: 'MERCURY', sub: band || ranges ? mkm(fromEarth('MERCURY', d)) : '88-DAY ORBIT · 57.9 M KM FROM SUN', o: win(t, 0.3, 999), c: COL.MERCURY},
    {v: Vn, text: 'VENUS', sub: ranges ? mkm(fromEarth('VENUS', d)) : undefined, o: win(t, 0.3, 999) * (ranges ? 0.9 : 0.45), c: COL.VENUS},
  ];
  if (band) {
    labels.push({v: far.clone().multiplyScalar(1.15), text: 'FAR SIDE', sub: 'STILL JUST BEYOND THE SUN', o: bO, c: CREAM});
  }
  // range bars (million km), live markers from the ephemeris
  const s = slot(w, h, u, 620);
  const MAXK = 280;
  const bar = (lo: number, hiV: number, now: number, col: string, name: string, txt: string, y: number) => (
    <div key={name} style={{position: 'relative', height: 74 * u, marginTop: y}}>
      <div style={{fontFamily: MONO, fontSize: 20 * u, fontWeight: 600, letterSpacing: 2 * u, color: col}}>{name}<span style={{color: 'rgba(230,220,200,0.6)', fontWeight: 400, marginLeft: 14 * u}}>{txt}</span></div>
      <div style={{position: 'absolute', top: 38 * u, left: 0, right: 0, height: 2 * u, background: 'rgba(240,230,210,0.15)'}} />
      <div style={{position: 'absolute', top: 32 * u, height: 14 * u, left: `${(lo / MAXK) * 100}%`, width: `${((hiV - lo) / MAXK) * 100}%`, background: col, opacity: 0.55, borderRadius: 7 * u}} />
      <div style={{position: 'absolute', top: 27 * u, width: 24 * u, height: 24 * u, marginLeft: -12 * u, left: `${(now / MAXK) * 100}%`, borderRadius: '50%', background: '#fff', boxShadow: `0 0 ${14 * u}px ${col}`}} />
    </div>
  );
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Rings names={['MERCURY', 'VENUS', 'EARTH']} K={K} hi="MERCURY" />
        {bO > 0 && [0.92, 0.96, 1.04, 1.08].map((k) => <Poly key={k} pts={orbitAU('MERCURY').map((p) => p.clone().multiplyScalar(K * k))} color={COL.MERCURY} opacity={0.25 * bO} />)}
        {bO > 0 && <Glow pos={V()} scale={0.387 * K * 3.2} color={COL.MERCURY} opacity={0.18 * bO} />}
        <Sun pos={V()} r={1.1} />
        <Poly pts={trail} color={COL.MERCURY} opacity={0.5} />
        {(band || ranges) && <Poly pts={[E, M]} color={COL.MERCURY} opacity={0.85} />}
        {ranges && <Poly pts={[E, Vn]} color={COL.VENUS} opacity={0.6} />}
        {bO > 0 && <Poly pts={[E, far]} color={CREAM} opacity={0.35 * bO} />}
        <Body pos={E} r={BR} color={COL.EARTH} glow={5.5} />
        <Body pos={Vn} r={BR} color={COL.VENUS} glow={5.5} opacity={ranges ? 1 : 0.5} />
        <Body pos={M} r={BR} color={COL.MERCURY} glow={6} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {!ranges && (
        <Panel {...s} u={u} o={ramp(t, 0.3, 1)} title="ORBIT · DISTANCE FROM THE SUN"
               rows={[{n: 'MERCURY', c: COL.MERCURY, v: '88 d', sub: '57.9 M KM', hi: true}, {n: 'VENUS', c: COL.VENUS, v: '225 d', sub: '108.2 M KM'}, {n: 'EARTH', c: COL.EARTH, v: '365 d', sub: '149.6 M KM'}]}
               foot="NASA PLANETARY FACT SHEET" />
      )}
      {ranges && (
        <div style={{position: 'absolute', left: s.x, top: s.y, width: s.wid, opacity: ramp(t, 0.3, 1), background: 'rgba(2,4,10,0.6)', border: `${Math.max(1, u)}px solid rgba(240,230,210,0.16)`,
                     padding: `${16 * u}px ${22 * u}px`, boxSizing: 'border-box'}}>
          <div style={{fontFamily: MONO, fontSize: 17 * u, letterSpacing: 3 * u, color: 'rgba(230,220,200,0.62)'}}>DISTANCE FROM EARTH · MILLION KM</div>
          {bar(40, 260, fromEarth('VENUS', d) * KM, COL.VENUS, 'VENUS', '≈ 40 – 260', 12 * u)}
          {bar(80, 220, fromEarth('MERCURY', d) * KM, COL.MERCURY, 'MERCURY', '≈ 80 – 220', 8 * u)}
          <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 15 * u, color: 'rgba(230,220,200,0.5)', marginTop: 6 * u}}>
            <span>0</span><span>100</span><span>200</span><span>280</span>
          </div>
        </div>
      )}
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: fmtDate(d), c: BLUE}}
           bl={['ORBIT DISTANCES TO SCALE', 'PLANETS ENLARGED']} br={['TIME SPED UP · 14 DAYS/S', 'RANGES: OUR 10,000-YEAR RUN']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- cp_pcm: the point-circle method
const PCM: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const merc = mode === 'mercury';
  const rIn = merc ? lerp(RV, 0.3871, ramp(t, 0.3, 1.8)) : RV;
  const inCol = merc && t > 1 ? COL.MERCURY : COL.VENUS;
  const N = 60;
  const n = mode ? N : Math.floor(N * ramp(t, 0.8, 5.5, null));
  const th = Math.PI / 2 + 6 * DEG * tg;
  const Pt = V(K * Math.cos(th), 0, -K * Math.sin(th));
  const ring = Array.from({length: N}, (_, i) => { const a = ((i + 0.5) / N) * 2 * Math.PI; return V(rIn * K * Math.cos(a), 0, -rIn * K * Math.sin(a)); });
  const shown = ring.slice(0, n);
  const mean = shown.length ? shown.reduce((s, p) => s + p.distanceTo(Pt), 0) / shown.length / K : 0;
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, 21.5, 70, V(), {fit: 1.12});
  const stars = useStars(43);
  const proj = projector(c.pos, c.look, fov, w, h);
  const labels: Label[] = [
    {v: Pt, text: 'ONE POINT', sub: 'ON EARTH’S ORBIT', o: win(t, 0.3, 999), c: COL.EARTH},
    {v: V(0, 0, rIn * K).applyAxisAngle(V(0, 1, 0), 0.6), text: merc && t > 1 ? 'MERCURY’S ORBIT' : 'VENUS’S ORBIT', o: win(t, 0.5, 999), c: inCol},
  ];
  const s = slot(w, h, u, 560);
  const rows: Row[] = merc
    ? [{n: 'MERCURY', c: COL.MERCURY, v: '1.04', hi: true, o: ramp(t, 1.2, 1.8)},
       {n: 'VENUS', c: COL.VENUS, v: '1.14', o: ramp(t, 1.6, 2.2)},
       {n: 'MARS', c: COL.MARS, v: '≈ 1.7', o: ramp(t, 2.6, 3.2)}]
    : [{n: 'LINES DRAWN', c: CREAM, v: `${n}`}, {n: 'AVERAGE', c: inCol, v: n ? `${mean.toFixed(3)} AU` : '—', hi: mode === 'venus'}];
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Poly pts={circlePts(K, 200)} color={COL.EARTH} opacity={0.4} additive={false} />
        <Poly pts={circlePts(rIn * K, 200)} color={inCol} opacity={0.5} additive={false} />
        {shown.map((p, i) => <Poly key={i} pts={[Pt, p]} color={inCol} opacity={0.28} />)}
        {shown.map((p, i) => <Glow key={`g${i}`} pos={p} scale={1.4} color={inCol} opacity={0.6} />)}
        <Sun pos={V()} r={1.1} opacity={0.8} />
        <Body pos={Pt} r={BR} color={COL.EARTH} glow={5.5} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.5, 1.2)} title={merc ? 'AVERAGE DISTANCE FROM EARTH (AU)' : 'POINT-CIRCLE METHOD'} rows={rows}
             foot={merc ? 'POINT-CIRCLE METHOD · MARS: OUR CALCULATION' : 'AVERAGE OVER EVERY POINT OF THE INNER ORBIT'} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'POINT-CIRCLE METHOD', c: GOLD}}
           bl={['ORBITS AS CIRCLES · SAME PLANE', 'DISTANCES TO SCALE']} br={['STOCKMAN, MONROE & CORDNER', 'PHYSICS TODAY · MARCH 2019']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- cp_strip: nearest planet, day by day
const STRIP_DAYS = 1096;
let _runs: {a: number; b: number; n: PN}[] | null = null;
const runs = () => {
  if (_runs) return _runs;
  const out: {a: number; b: number; n: PN}[] = [];
  for (let i = 0; i < STRIP_DAYS; i++) {
    let best: PN = 'MERCURY'; let bd = 99;
    for (const n of RACE) { const x = fromEarth(n, DV + i); if (x < bd) { bd = x; best = n; } }
    if (out.length && out[out.length - 1].n === best) out[out.length - 1].b = i + 1; else out.push({a: i, b: i + 1, n: best});
  }
  return (_runs = out);
};
const Strip: React.FC<P> = ({t, tg, w, h, u, tag}) => {
  const portrait = h > w;
  const rate = 80;
  const days = Math.min(STRIP_DAYS - 0.01, rate * tg);
  const d = DV + days;
  const fov = fovFor(w, h, 50);
  const c = frame(w, h, 31, 62, V(), {py: 0.6});
  const stars = useStars(47);
  const proj = projector(c.pos, c.look, fov, w, h);
  const P = (n: PN) => helio(n, d).multiplyScalar(K);
  const E = P('EARTH');
  const dd = RACE.map((n) => fromEarth(n, d)); const nearest = RACE[dd.indexOf(Math.min(...dd))];
  const R = runs();
  const tally: Record<string, number> = {MERCURY: 0, VENUS: 0, MARS: 0};
  for (const r of R) if (r.a < days) tally[r.n] += Math.min(r.b, days) - r.a;
  const tot = Math.max(1, days);
  const labels: Label[] = [
    {v: V(), text: 'SUN', o: 0.8, c: GOLD, side: 'l'},
    {v: E, text: 'EARTH', o: win(t, 0.3, 999), c: COL.EARTH},
    ...RACE.map((n) => ({v: P(n), text: n, sub: n === nearest ? 'NEAREST NOW' : undefined, o: win(t, 0.3, 999) * (n === nearest ? 1 : 0.5), c: COL[n]})),
  ];
  const sx = portrait ? 60 * u : w * 0.56, sw = portrait ? w - 120 * u : w - 72 * u - w * 0.56;
  const sy = portrait ? h * 0.225 : h * 0.34;
  const yearTicks = [2027, 2028, 2029].map((y) => ({y, f: ((Date.UTC(y, 0, 1) - J2000) / 864e5 - DV) / STRIP_DAYS}));
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Rings names={['MERCURY', 'VENUS', 'EARTH', 'MARS']} K={K} />
        <Sun pos={V()} r={1.1} />
        {RACE.map((n) => <Poly key={n} pts={[E, P(n)]} color={COL[n]} opacity={n === nearest ? 0.95 : 0.15} />)}
        {(['MERCURY', 'VENUS', 'EARTH', 'MARS'] as PN[]).map((n) => <Body key={n} pos={P(n)} r={BR} color={COL[n]} glow={5.5} />)}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <div style={{position: 'absolute', left: sx, top: sy, width: sw, opacity: ramp(t, 0.3, 1)}}>
        <div style={{fontFamily: MONO, fontSize: 17 * u, letterSpacing: 3 * u, color: 'rgba(230,220,200,0.62)', marginBottom: 10 * u}}>NEAREST PLANET TO EARTH · EACH DAY FROM 25 OCT 2026</div>
        <div style={{position: 'relative', height: 40 * u, background: 'rgba(240,230,210,0.06)', border: `${Math.max(1, u)}px solid rgba(240,230,210,0.16)`}}>
          {R.filter((r) => r.a < days).map((r, i) => (
            <div key={i} style={{position: 'absolute', top: 0, bottom: 0, left: `${(r.a / STRIP_DAYS) * 100}%`, width: `${((Math.min(r.b, days) - r.a) / STRIP_DAYS) * 100}%`, background: COL[r.n], opacity: 0.85}} />
          ))}
          <div style={{position: 'absolute', top: -8 * u, bottom: -8 * u, width: 2 * u, left: `${(days / STRIP_DAYS) * 100}%`, background: '#fff', boxShadow: '0 0 10px #fff'}} />
          {yearTicks.map((y) => (
            <div key={y.y} style={{position: 'absolute', top: 44 * u, left: `${y.f * 100}%`, transform: 'translateX(-50%)', fontFamily: MONO, fontSize: 15 * u, color: 'rgba(230,220,200,0.55)'}}>{y.y}</div>
          ))}
        </div>
        <div style={{display: 'flex', gap: 34 * u, marginTop: 34 * u, fontFamily: MONO, fontSize: 20 * u, letterSpacing: 2 * u, flexWrap: 'wrap'}}>
          {RACE.map((n) => <span key={n} style={{color: COL[n]}}>■ {n} {Math.round((100 * tally[n]) / tot)}%</span>)}
        </div>
        <div style={{fontFamily: MONO, fontSize: 15 * u, color: 'rgba(230,220,200,0.5)', marginTop: 8 * u, letterSpacing: 1 * u}}>SHARE OF DAYS IN THIS STRIP SO FAR</div>
        {portrait ? (
          <div style={{fontFamily: MONO, fontSize: 19 * u, color: CREAM, marginTop: 18 * u, letterSpacing: 1 * u}}>OVER 10,000 YEARS: <span style={{color: GOLD}}>MERCURY 47%</span> · VENUS 37% · MARS 16%</div>
        ) : <div style={{position: 'relative', height: 250 * u, marginTop: 26 * u}}><Panel x={0} y={0} wid={portrait ? sw : sw * 0.8} u={u} title="OVER 10,000 YEARS · SHARE OF DAYS NEAREST"
               rows={[{n: 'MERCURY', c: COL.MERCURY, v: '47%', hi: true}, {n: 'VENUS', c: COL.VENUS, v: '37%'}, {n: 'MARS', c: COL.MARS, v: '16%'}]} /></div>}
      </div>
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: fmtDate(d), c: BLUE}}
           bl={['ORBIT DISTANCES TO SCALE', 'PLANETS ENLARGED']} br={['TIME SPED UP · 80 DAYS/S', 'POSITIONS: NASA/JPL ORBITAL ELEMENTS']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- compressed whole system (grid / Neptune scenes)
const RG = (au: number) => 12 + 10.2 * Math.log10(au);
const posG = (n: PN, d: number) => { const p = helio(n, d); const r = p.length(); return p.multiplyScalar(RG(r) / r); };
const orbitG = (n: PN) => orbitAU(n).map((p) => p.clone().multiplyScalar(RG(p.length()) / p.length()));
const AVG: number[][] = [   // average distance (AU), our 10,000-year daily run; rows FROM, columns TO, order ALL
  [0, 0.779, 1.039, 1.559, 5.214, 9.548, 19.213, 30.071],
  [0.779, 0, 1.136, 1.618, 5.234, 9.564, 19.217, 30.074],
  [1.039, 1.136, 0, 1.701, 5.257, 9.575, 19.223, 30.078],
  [1.559, 1.618, 1.701, 0, 5.315, 9.617, 19.251, 30.089],
  [5.214, 5.234, 5.257, 5.315, 0, 10.272, 19.583, 30.296],
  [9.548, 9.564, 9.575, 9.617, 10.272, 0, 20.426, 30.835],
  [19.213, 19.217, 19.223, 19.251, 19.583, 20.426, 0, 33.158],
  [30.071, 30.074, 30.078, 30.089, 30.296, 30.835, 33.158, 0],
];
const nearestOf = (i: number) => { let b = -1, bv = 1e9; AVG[i].forEach((v, j) => { if (j !== i && v < bv) { bv = v; b = j; } }); return b; };

const Grid2D: React.FC<{x: number; y: number; wid: number; u: number; lit: number[]; o: number}> = ({x, y, wid, u, lit, o}) => {
  const cw = wid / 9;
  const ab = ['MER', 'VEN', 'EAR', 'MAR', 'JUP', 'SAT', 'URA', 'NEP'];
  return (
    <div style={{position: 'absolute', left: x, top: y, width: wid, opacity: o, fontFamily: MONO}}>
      <div style={{fontSize: 16 * u, letterSpacing: 3 * u, color: 'rgba(230,220,200,0.62)', marginBottom: 10 * u}}>AVERAGE DISTANCE (AU) · ROW = FROM · COLUMN = TO</div>
      <div style={{display: 'flex'}}>
        <div style={{width: cw}} />
        {ab.map((a, j) => <div key={a} style={{width: cw, textAlign: 'center', fontSize: 17 * u, fontWeight: 600, color: COL[ALL[j]], paddingBottom: 6 * u}}>{a}</div>)}
      </div>
      {AVG.map((row, i) => {
        const on = lit.includes(i); const nb = nearestOf(i);
        return (
          <div key={i} style={{display: 'flex', opacity: on ? 1 : 0.32, borderTop: `${Math.max(1, u)}px solid rgba(240,230,210,0.08)`}}>
            <div style={{width: cw, fontSize: 17 * u, fontWeight: 600, color: COL[ALL[i]], padding: `${7 * u}px 0`}}>{ab[i]}</div>
            {row.map((v, j) => {
              const best = on && j === nb;
              return (
                <div key={j} style={{width: cw, textAlign: 'center', fontSize: 16.5 * u, padding: `${7 * u}px 0`, color: best ? '#140c00' : 'rgba(241,234,217,0.85)',
                                     background: best ? (j === 0 ? GOLD : COL.VENUS) : 'transparent', fontWeight: best ? 600 : 400}}>
                  {i === j ? '—' : v.toFixed(3)}
                </div>
              );
            })}
          </div>
        );
      })}
      <div style={{fontSize: 14 * u, color: 'rgba(230,220,200,0.5)', marginTop: 10 * u, letterSpacing: 1 * u}}>OUR 10,000-YEAR RUN · NASA/JPL ORBITAL ELEMENTS · AGREES WITH THE PAPER</div>
    </div>
  );
};

const GridScene: React.FC<P> = ({t, tg, T, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const teaser = mode === 'teaser', mrow = mode === 'mercury_row', outro = mode === 'outro';
  const d = DV + 6 * tg;
  const pull = teaser ? ramp(t, 0, 4) : outro ? ramp(t, 0, T) : 0;
  const fov = fovFor(w, h, 50);
  const F = frame(w, h, 31, 58, V(), {py: 0.62, lx: 0.25, fit: portrait ? 1.25 : 1.12});
  const look = F.look, dist0 = F.D;
  const c = teaser ? cam(w, h, lerp(30, 58, pull), lerp(14, dist0 * 1.05, pull), V(0, 0, 0).lerp(look, pull), 90 - 40 * (1 - pull))
    : cam(w, h, 58, dist0 * (1 + 0.15 * pull), look);
  const stars = useStars(53);
  const proj = projector(c.pos, c.look, fov, w, h);
  // which rows are lit
  const order = [2, 3, 4, 5, 6, 7, 1];
  let lit: number[];
  if (mrow) lit = [0];
  else if (outro) lit = [0, 1, 2, 3, 4, 5, 6, 7];
  else if (teaser) lit = order.filter((_, k) => t > 1.5 + k * 0.35);
  else lit = order.filter((_, k) => t > 0.6 + k * 1.6);
  const fade = outro ? 1 - ramp(t, T - 1.6, T) : 1;
  const labels: Label[] = ALL.map((n, i) => ({v: posG(n, d), text: n, o: win(t, 0.3, 999) * (i === 0 ? 1 : i < 4 ? 0 : 0.8) * fade, c: COL[n]}));
  const gx = portrait ? 50 * u : w * 0.54, gw = portrait ? w - 100 * u : w * 0.46 - 72 * u, gy = portrait ? h * 0.225 : h * 0.26;
  const pulse = 0.5 + 0.5 * Math.sin(t * 4);
  return (
    <AbsoluteFill style={{opacity: fade}}>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        {ALL.map((n) => <Poly key={n} pts={orbitG(n)} color={n === 'MERCURY' ? GOLD : '#f3d7a0'} opacity={n === 'MERCURY' ? 0.35 + (outro ? 0.35 * pull : 0) : 0.2} additive={false} />)}
        <Sun pos={V()} r={0.9} />
        {lit.map((i) => { const j = nearestOf(i); return <Poly key={`n${i}`} pts={[posG(ALL[i], d), posG(ALL[j], d)]} color={j === 0 ? GOLD : COL.VENUS} opacity={0.75} />; })}
        {ALL.map((n, i) => <Body key={n} pos={posG(n, d)} r={i < 4 ? 0.45 : 0.75} color={COL[n]} glow={i === 0 ? 6 + 3 * pulse : 5.5} />)}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {!teaser && <Grid2D x={gx} y={gy} wid={gw} u={u} lit={lit} o={ramp(t, 0.2, 0.9)} />}
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'NEAREST NEIGHBOUR, ON AVERAGE', c: GOLD}}
           bl={['DISTANCES COMPRESSED · LOG SCALE', 'PLANETS ENLARGED']} br={['TIME SPED UP']} o={fade} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- cp_neptune: the view from Neptune
const NeptuneScene: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const zoom = mode === 'zoom';
  const d = DV + 6 * tg;
  const Np = posG('NEPTUNE', d);
  const out = Np.clone().normalize();
  const k = zoom ? 1 : ramp(t, 0.2, 4.5);
  const camFar = Np.clone().multiplyScalar(1.45).add(V(0, 4.5, 0));
  const camNear = sph(55, 90 * DEG, 50 * DEG, V());
  const pos = camNear.clone().lerp(camFar, k);
  const fovH = zoom ? lerp(50, 16, ramp(t, 0.3, 4)) : 50;
  const look0 = V().lerp(Np.clone().multiplyScalar(portrait ? 0.4 : 0.3), zoom ? 0 : k);
  const fwd = look0.clone().sub(pos); const right = fwd.clone().cross(V(0, 1, 0)).normalize();
  const look = portrait ? look0 : look0.clone().addScaledVector(right, fwd.length() * Math.tan((fovH * DEG) / 2) * 0.32);
  const fov = fovFor(w, h, fovH);
  const sz = (q: THREE.Vector3) => (Math.max(8, q.distanceTo(pos)) / 110) * (fovH / 50);
  const stars = useStars(59);
  const proj = projector(pos, look, fov, w, h);
  const inner: PN[] = ['MERCURY', 'VENUS', 'EARTH', 'MARS'];
  const labels: Label[] = [
    {v: Np, text: 'NEPTUNE', sub: '4.5 BILLION KM OUT', o: win(t, 0.4, 999) * (zoom ? 0 : 1), c: COL.NEPTUNE},
    ...inner.map((n) => ({v: posG(n, d), text: n, o: (zoom ? ramp(t, 1.5, 2.5) : 0) * (n === 'MERCURY' ? 1 : 0.75), c: COL[n]})),
  ];
  const s = slot(w, h, u, 560);
  const rows: Row[] = inner.map((n, i) => zoom
    ? {n, c: COL[n], v: AVG[7][i].toFixed(3), hi: i === 0}
    : {n, c: COL[n], v: dist(n, 'NEPTUNE', d).toFixed(3)});
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={pos} look={look} fov={fov} />
        <Stars geo={stars} />
        {ALL.map((n) => <Poly key={n} pts={orbitG(n)} color={n === 'MERCURY' ? GOLD : '#f3d7a0'} opacity={n === 'MERCURY' ? 0.4 : 0.2} additive={false} />)}
        <Sun pos={V()} r={0.9 * sz(V())} />
        {inner.map((n) => <Poly key={`l${n}`} pts={[Np, posG(n, d)]} color={COL[n]} opacity={0.5 * ramp(t, 1, 2)} />)}
        {ALL.map((n, i) => <Body key={n} pos={posG(n, d)} r={(i < 4 ? 0.4 : 0.7) * sz(posG(n, d))} color={COL[n]} glow={5.5} />)}
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      <Panel {...s} u={u} o={ramp(t, 0.6, 1.3)} title={zoom ? 'AVERAGE DISTANCE FROM NEPTUNE (AU)' : 'DISTANCE FROM NEPTUNE NOW (AU)'} rows={rows}
             foot={zoom ? 'OUR 10,000-YEAR RUN · AGREES WITH THE PAPER' : 'ALL ABOUT 30 AU · ONE AU = EARTH–SUN DISTANCE'} />
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'SEEN FROM NEPTUNE', c: COL.NEPTUNE}}
           bl={['DISTANCES COMPRESSED · LOG SCALE', 'PLANETS ENLARGED']} br={[zoom ? 'TELEPHOTO ZOOM' : 'TIME SPED UP', 'POSITIONS: NASA/JPL ELEMENTS']} />
    </AbsoluteFill>
  );
};

// ----------------------------------------------------------------- cp_rule: the Sun-hugger rule
const RuleScene: React.FC<P> = ({t, tg, w, h, u, mode, tag}) => {
  const portrait = h > w;
  const shrink = mode === 'shrink', caveat = mode === 'caveat';
  const r = 0.55 + 0.4 * Math.cos(tg * 0.35);               // inner orbit radius, in units of the outer orbit
  const KS = shrink ? 13 : 16;
  const outers = shrink ? [1, 1.55, 2.3] : [1];
  const fov = fovFor(w, h, 50);
  const el = caveat ? lerp(66, 24, ramp(t, 0.5, 3)) : 66;
  const F = frame(w, h, shrink ? 31 : caveat ? 27 : 17.5, 66, V(), {py: 0.6});
  const c = {look: F.look, pos: sph(F.D, 90 * DEG, el * DEG, F.look)};
  const stars = useStars(61);
  const proj = projector(c.pos, c.look, fov, w, h);
  const N = 36;
  const ringPts = (rad: number) => Array.from({length: N}, (_, i) => { const a = ((i + 0.5) / N) * 2 * Math.PI; return V(rad * KS * Math.cos(a), 0, -rad * KS * Math.sin(a)); });
  const bodyAt = (R: number, k: number) => { const a = Math.PI / 2 - 0.5 * k + 0.05 * tg; return V(R * KS * Math.cos(a), 0, -R * KS * Math.sin(a)); };
  // Pluto-like orbit: a 1.3, e 0.25, tilted 17 deg
  const pluto = Array.from({length: 201}, (_, i) => { const E = (i / 200) * 2 * Math.PI; const a = 1.3 * KS, e = 0.25;
    return V(a * (Math.cos(E) - e), 0, -a * Math.sqrt(1 - e * e) * Math.sin(E)).applyAxisAngle(V(1, 0, 0), 17 * DEG); });
  const pO = caveat ? ramp(t, 0.8, 1.8) : 0;
  const labels: Label[] = [
    {v: V(0, 0, r * KS).applyAxisAngle(V(0, 1, 0), 0.5), text: 'INNER ORBIT', sub: `RADIUS ${r.toFixed(2)}`, o: win(t, 0.3, 999), c: GOLD},
    ...outers.map((R, k) => ({v: bodyAt(R, k), text: shrink ? `OUTER ${k + 1}` : 'OUTER PLANET', sub: `AVG ${ringAvg(R, r).toFixed(3)}`, o: win(t, 0.4, 999) * (1 - pO), c: COL.EARTH})),
  ];
  if (caveat) labels.push({v: pluto[150], text: 'PLUTO-LIKE ORBIT', sub: 'STRETCHED (e 0.25) · TILTED 17°', o: pO, c: WARN});
  const s = slot(w, h, u, 560);
  // chart: average distance vs inner radius (outer orbit = 1)
  const cw = s.wid - 44 * u, chh = 190 * u;
  const curve = Array.from({length: 41}, (_, i) => { const x = i / 40; return `${(x * cw).toFixed(1)},${(chh - ((ringAvg(1, x, 120) - 1) / 0.3) * chh).toFixed(1)}`; }).join(' ');
  const dot = {x: r * cw, y: chh - ((ringAvg(1, r) - 1) / 0.3) * chh};
  return (
    <AbsoluteFill>
      <Canvas w={w} h={h}>
        <Rig pos={c.pos} look={c.look} fov={fov} />
        <Stars geo={stars} />
        <Poly pts={circlePts(r * KS, 160)} color={GOLD} opacity={0.6} additive={false} />
        {outers.map((R, k) => (
          <React.Fragment key={k}>
            <Poly pts={circlePts(R * KS, 200)} color={COL.EARTH} opacity={0.35 * (1 - pO)} additive={false} />
            {k === 0 && !caveat && ringPts(r).map((p, i) => <Poly key={i} pts={[bodyAt(R, k), p]} color={GOLD} opacity={0.22} />)}
            <Body pos={bodyAt(R, k)} r={0.7} color={COL.EARTH} glow={5.5} opacity={1 - pO} />
          </React.Fragment>
        ))}
        {pO > 0 && <Poly pts={pluto} color={WARN} opacity={0.8 * pO} />}
        {pO > 0 && <Body pos={pluto[150]} r={0.6} color={WARN} glow={5} opacity={pO} />}
        <Sun pos={V()} r={0.9} />
        <Body pos={V(r * KS * Math.cos(tg * 0.9), 0, -r * KS * Math.sin(tg * 0.9))} r={0.6} color={GOLD} glow={6} />
      </Canvas>
      <Labels labels={labels} proj={proj} width={w} u={u} />
      {caveat ? (
        <Panel {...s} u={u} o={ramp(t, 0.4, 1.1)} title="THE RULE ASSUMES ORBITS ARE"
               rows={[{n: 'ROUGHLY CIRCULAR', c: CREAM, v: pO > 0.5 ? '✕' : '✓'}, {n: 'SAME CENTRE', c: CREAM, v: '✓'}, {n: 'SAME PLANE', c: CREAM, v: pO > 0.5 ? '✕' : '✓'}]}
               foot="PAPER: WORKS LESS WELL FOR PLUTO, BUT ITS NEAREST PLANET IS STILL MERCURY" />
      ) : shrink ? (
        <Panel {...s} u={u} o={ramp(t, 0.4, 1.1)} title="AVERAGE DISTANCE TO THE INNER BODY"
               rows={outers.map((R, k) => ({n: `OUTER ${k + 1}`, c: COL.EARTH, v: ringAvg(R, r).toFixed(3), sub: `ORBIT ${R.toFixed(2)}`}))}
               foot="SMALLER INNER ORBIT → SMALLER AVERAGE, FOR EVERY OUTER BODY" />
      ) : (
        <div style={{position: 'absolute', left: s.x, top: s.y, width: s.wid, opacity: ramp(t, 0.4, 1.1), background: 'rgba(2,4,10,0.6)', border: `${Math.max(1, u)}px solid rgba(240,230,210,0.16)`,
                     padding: `${16 * u}px ${22 * u}px`, boxSizing: 'border-box', fontFamily: MONO}}>
          <div style={{fontSize: 17 * u, letterSpacing: 3 * u, color: 'rgba(230,220,200,0.62)', marginBottom: 12 * u}}>AVERAGE DISTANCE vs INNER ORBIT SIZE</div>
          <svg width={cw} height={chh} style={{overflow: 'visible'}}>
            <polyline points={curve} fill="none" stroke={GOLD} strokeWidth={2.5 * u} opacity={0.8} />
            <line x1={0} y1={chh} x2={cw} y2={chh} stroke="rgba(240,230,210,0.3)" strokeWidth={u} />
            <circle cx={dot.x} cy={dot.y} r={9 * u} fill="#fff" style={{filter: `drop-shadow(0 0 ${8 * u}px ${GOLD})`}} />
          </svg>
          <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 15 * u, color: 'rgba(230,220,200,0.55)', marginTop: 8 * u}}>
            <span>INNER ORBIT → 0</span><span>= OUTER ORBIT</span>
          </div>
          <div style={{fontSize: 30 * u, fontWeight: 600, color: GOLD, marginTop: 10 * u}}>AVG {ringAvg(1, r).toFixed(3)}</div>
        </div>
      )}
      <Hud width={w} height={h} u={u} head={tag} headO={win(t, 0.3, 999)} badge={{text: 'THE WHIRLY-DIRLY COROLLARY', c: GOLD}}
           bl={['UNITS: OUTER ORBIT RADIUS = 1', caveat ? 'PLUTO-LIKE SHAPE, NOT TO SCALE' : 'CIRCULAR · CONCENTRIC · COPLANAR']} br={['POINT-CIRCLE METHOD', 'STOCKMAN ET AL. 2019']} />
    </AbsoluteFill>
  );
};

export const CP_SCENES: Record<string, React.FC<P>> = {
  cp_inner: InnerSystem, cp_venus_far: VenusFar, cp_hug: Hug, cp_pcm: PCM, cp_strip: Strip, cp_grid: GridScene, cp_neptune: NeptuneScene, cp_rule: RuleScene,
};
