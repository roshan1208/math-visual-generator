/** lagrange_points "landscape" (landscape → webb): the Sun–Earth map spins with Earth and rises into the landscape of
 * gravity plus spin; five flat spots light up; five craft park; the L1 pass throws its craft off, then L2 and L3.
 * First frame = the Manim map: top-down, Sun at the centre, Earth's orbit radius 36% of the frame height, Earth at the
 * right (angle 0), five small cyan dots at the (exaggerated, mu = 0.02) Lagrange points, fading out by 3 s.
 * All motion of craft and marble is the real rotating-frame (CR3BP) physics at mu = 0.02, sped up. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Glow, Rig, ShotProps, cue, ramp, useT, win} from '../lib';
import {
  Beacon, Card, Cone, Craft, DeepStars, Earth, Key, Labels, Landscape, Marble, Note, Nudge, RimLight, S, SUNC, SceneBg, Sun, V,
  camKeys, drift, sunVis, makeLand, pal, pathPts, setFat, simulate, smooth, surfArrow, useBg, useDeepStars, useFat,
} from './lagrange_points_common';

export const MU = 0.02;
const TOPDIST = 11.45;   // orbit radius 3 units = 36% of the frame height at fov 40

export const LagrangePointsLandscape: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const land = React.useMemo(() => makeLand(MU), []);
  const L = land.L;
  const bg = useBg();
  const stars = useDeepStars(2600, 30, 160, 21);
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  // ---- times ----
  const tSpin = c('Spin'), tStops = c('stops'), tPull = c('pull'), tBecomes = c('becomes');
  const tCrater = c('Sun', 1, 'landscape'), tRim = c('rim', 1), tDent = c('dent');
  const tMarble = c('marble'), tFive = c('five', 1, 'flat'), tFlat = c('flat', 1, 'flat'), tThere = c('There');
  const tSolved = c('solved'), tNudge = c('nudge', 1, 'test'), tWhich = c('Which');
  const tLook = c('Look'), tRises = c('rises'), tFalls = c('falls'), tOne = c('One'), tL2 = c('L2', 1, 'saddle'), tL3 = c('L3', 1, 'saddle');
  const tError = c('error'), tDays = c('days');

  // ---- the frame spinning with Earth: world angle alpha (Earth's angle), star angle -psi ----
  const W_ = React.useMemo(() => {
    // alpha' = w·e(t)·(1 - s(t)); pick w so Earth ends exactly one turn later, back at the right
    const e = (x: number) => smooth(x / 1.2), s = (x: number) => smooth((x - tSpin) / (tStops + 0.4 - tSpin));
    let I = 0; for (let x = 0; x < tStops + 2; x += 0.002) I += 0.002 * e(x) * (1 - s(x));
    return 2 * Math.PI / I;
  }, [tSpin, tStops]);
  let alpha = 0, psi = 0;
  {
    const e = (x: number) => smooth(x / 1.2), s = (x: number) => smooth((x - tSpin) / (tStops + 0.4 - tSpin));
    for (let x = 0; x < t; x += 0.004) {
      alpha += 0.004 * W_ * e(x) * (1 - s(x));
      psi += 0.004 * (W_ * e(x) * s(x) * (1 - smooth((x - tStops - 0.5) / 2.5)) + 0.02);
    }
  }

  // ---- landscape rising ----
  const rise = ramp(t, tPull - 0.2, tBecomes + 1.0);
  const surfO = smooth((t - (tPull - 0.6)) / 1.6);
  const lane = win(t, tRim - 0.2, tDent + 1.0, 0.6);
  const crit = 0.32 * ramp(t, tThere, tThere + 1.5);

  // ---- five spots ----
  const bOn = [0, 1, 2, 3, 4].map((k) => ramp(t, tFive + 0.05 + k * 0.42, tFive + 0.6 + k * 0.42));
  const flash = Math.exp(-Math.max(0, t - tFlat) / 0.5) * (t > tFlat ? 1 : 0);
  const spotPos = L.map((q) => V(land, q.x, q.y, rise, 0.012));

  // ---- craft: park (test), then L1, L2, L3 slide off (real physics, sped up) ----
  const sims = React.useMemo(() => [
    simulate(MU, [L[0].x - 0.004, 0, 0, 0], 6),
    simulate(MU, [L[1].x + 0.004, 0, 0, 0], 6),
    simulate(MU, [L[2].x, 0.05, 0, 0], 40),
  ], [L]);
  const t0s = [tOne + 0.55, tL2 + 0.15, tL3 + 0.1];
  const speeds = [1.05, 1.05, 7.5];
  const craftIn = [0, 1, 2, 3, 4].map((k) => ramp(t, tSolved + 0.1 + k * 0.16, tSolved + 0.7 + k * 0.16));
  const marble = React.useMemo(() => simulate(MU, [0.42, -0.62, 0, 0], 8), []);
  const mS = Math.max(0, (t - (tMarble + 0.9)) * 1.1);

  const trails = [useFat(4.5 * u, p.width, p.height), useFat(4.5 * u, p.width, p.height), useFat(4.5 * u, p.width, p.height)];
  const mTrail = useFat(4 * u, p.width, p.height);
  const arrows = [useFat(5 * u, p.width, p.height), useFat(5 * u, p.width, p.height), useFat(5 * u, p.width, p.height), useFat(5 * u, p.width, p.height)];
  const ring = useFat(2.2 * u, p.width, p.height);

  // ---- camera ----
  const sunX = -MU * S, eX = (1 - MU) * S;
  const keys: Key[] = [
    {t: 0, look: [0, 0, 0], dist: TOPDIST, az: 90, el: 89.9},
    {t: tPull - 0.4, look: [0, 0, 0], dist: TOPDIST, az: 90, el: 89.9},
    {t: tBecomes + 1.0, look: [0.1, -0.9, 0.35], dist: 10.6, az: 98, el: 38},
    {t: tCrater - 0.3, look: [0.1, -0.9, 0.35], dist: 10.4, az: 99, el: 38},
    {t: tCrater + 2.2, look: [sunX + 0.2, -2.0, 0.2], dist: 6.6, az: 112, el: 33},
    {t: tRim - 0.4, look: [sunX + 0.2, -2.0, 0.2], dist: 6.5, az: 113, el: 33},
    {t: tRim + 2.0, look: [0.2, -0.7, 0.4], dist: 11.6, az: 96, el: 44},
    {t: tDent - 0.9, look: [0.2, -0.7, 0.4], dist: 11.5, az: 95, el: 44},
    {t: tDent + 1.3, look: [eX - 0.1, -0.8, 0.0], dist: 4.4, az: 112, el: 30},
    {t: tMarble - 0.6, look: [eX - 0.1, -0.8, 0.0], dist: 4.3, az: 113, el: 30},
    {t: tMarble + 1.2, look: [1.1, -1.1, 1.4], dist: 5.6, az: 104, el: 42},
    {t: tFive - 0.3, look: [0.9, -1.2, 1.2], dist: 5.9, az: 102, el: 43},
    {t: tThere + 0.6, look: [-0.1, -0.75, 0.9], dist: 12.6, az: 94, el: 47},
    {t: tSolved, look: [-0.1, -0.75, 0.9], dist: 12.4, az: 93, el: 47},
    {t: tWhich + 1.2, look: [0.0, -0.75, 0.9], dist: 11.4, az: 78, el: 42},
    {t: tLook + 0.4, look: [0.0, -0.75, 0.9], dist: 11.3, az: 77, el: 42},
    {t: tLook + 2.6, look: [L[0].x * S - 0.15, -0.95, 0.05], dist: 3.5, az: 128, el: 40},
    {t: tOne + 0.4, look: [L[0].x * S - 0.2, -0.95, 0.05], dist: 3.7, az: 124, el: 41},
    {t: tL2 - 0.1, look: [L[0].x * S - 0.9, -1.0, 0.3], dist: 8.5, az: 104, el: 68},
    {t: tL2 + 1.6, look: [0.0, -0.8, 0.5], dist: 11.6, az: 92, el: 44},
    {t: p.dur - 2.2, look: [0.0, -0.8, 0.5], dist: 11.2, az: 90, el: 44},
  ];
  const cam0 = camKeys(keys, t);
  const da = drift(t, p.dur, 0.25) * Math.PI / 180 * (t > tBecomes ? 1 : 0);
  const cam = {...cam0, pos: cam0.pos.clone().sub(cam0.look).applyAxisAngle(new THREE.Vector3(0, 1, 0), da).add(cam0.look)};

  // ---- per-frame geometry ----
  const craftPos: THREE.Vector3[] = [];
  const craftO: number[] = [];
  for (let k = 0; k < 5; k++) {
    let pos = V(land, L[k].x, L[k].y, rise, 0.06), o = craftIn[k];
    if (k < 3) {
      const s = Math.max(0, (t - t0s[k]) * speeds[k]);
      const sim = sims[k];
      if (s > 0) {
        const [x, y] = sim.at(s); pos = V(land, x, y, rise, 0.06);
        setFat(trails[k], pathPts(land, sim, 0, Math.min(s, sim.T), 0.03, 500), P.ROSE, 0.6, 0.9);
        if (s > sim.T) o *= 1 - smooth((s - sim.T) / (0.6 * speeds[k]));
        o *= 1 - smooth((t - (p.dur - 1.6)) / 1.0) * 0.0;
      } else setFat(trails[k], [], P.ROSE, 0);
    }
    craftPos.push(pos); craftO.push(o);
  }
  const jig = (k: number) => Math.exp(-Math.max(0, t - (tNudge + k * 0.12)) / 0.35) * Math.sin(Math.max(0, t - tNudge - k * 0.12) * 40) * 0.012 * (t > tNudge + k * 0.12 ? 1 : 0);

  if (t > tMarble + 0.9) setFat(mTrail, pathPts(land, marble, 0, Math.min(mS, marble.T), 0.03, 400), P.ICE, 0.6 * win(t, tMarble + 0.9, tFive + 0.6, 0.6), 1.2);
  else setFat(mTrail, [], P.ICE, 0);
  const [mx, my] = marble.at(Math.min(mS, marble.T));
  const marbleO = win(t, tMarble - 0.1, tFive + 0.6, 0.4);

  // saddle arrows at L1: uphill sideways (ICE), downhill to the Sun and to Earth (ROSE)
  const l1 = L[0];
  const aUp = ramp(t, tRises, tRises + 0.9), aDn = ramp(t, tFalls + 0.3, tFalls + 1.4);
  const aO = win(t, tRises - 0.1, tOne + 0.9, 0.4);
  const arrowDefs: [number, number, number, number, number, string][] = [
    [l1.x, 0.03, l1.x, 0.2, aUp, P.ICE], [l1.x, -0.03, l1.x, -0.2, aUp, P.ICE],
    [l1.x - 0.03, 0, l1.x - 0.22, 0, aDn, P.ROSE], [l1.x + 0.03, 0, l1.x + 0.15, 0, aDn, P.ROSE],
  ];
  const arrowPts = arrowDefs.map(([x0, y0, x1, y1, k]) => surfArrow(land, x0, y0, x1, y1, k, 0.05));
  arrowDefs.forEach((d, i) => setFat(arrows[i], arrowPts[i], d[5], aO * (d[4] > 0.02 ? 1 : 0), 0));

  // the orbit ring of the flat map (before the rise)
  const ringO = 1 - smooth((t - tPull) / 2.0);
  const rp: THREE.Vector3[] = [];
  for (let i = 0; i <= 240; i++) { const a = i / 240 * Math.PI * 2; rp.push(new THREE.Vector3((1 - MU) * Math.cos(a) * S, 0.005, -(1 - MU) * Math.sin(a) * S)); }
  setFat(ring, rp, P.ICE, 0.55 * ringO, 0);

  const ePos = V(land, 1 - MU, 0, rise, 0).setY(land.h(1 - MU, 0) * rise * 0.62 + 0.17);
  const sPos = V(land, -MU, 0, rise, 0).setY(land.h(-MU, 0) * rise * 0.8 + 0.25);
  const dotsO = 1 - smooth((t - 1.4) / 1.6);
  const spots = L.map((q, k) => ({x: q.x, y: q.y, i: 0.55 * bOn[k] + 0.6 * flash, r: 0.07, color: P.CYAN}));

  const tagO = win(t, tThere - 0.3, tLook + 0.2, 0.5);
  const tagO1 = Math.max(tagO, win(t, tLook + 0.8, p.dur + 5, 0.5));
  const lift = new THREE.Vector3(0, 0.42, 0);

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <group rotation={[0, -psi, 0]}><DeepStars pts={stars} o={0.8} u={u * 1.4} /></group>
        <ambientLight intensity={0.12} />
        <directionalLight position={[2, 6, 6]} intensity={0.35} color={'#BFD4FF'} />
        <RimLight x={sunX} y={ePos.y + 0.2} />
        <group rotation={[0, alpha, 0]}>
          <Landscape land={land} rise={rise} o={surfO} cam={cam} P={P} lane={lane} crit={crit} spots={spots} />
          <primitive object={ring} />
          <Sun pos={sPos} r={0.36} amber={SUNC} t={t} bloom={sunVis(land, rotCam(cam, alpha), sPos)} />
          <Earth pos={ePos} r={0.19} spin={t * 0.6} rim={P.ICE} />
          {L.map((q, k) => <Glow key={k} pos={V(land, q.x, q.y, 0, 0.01)} scale={0.28} color={P.CYAN} opacity={0.9 * dotsO} />)}
          {spotPos.map((q, k) => <Beacon key={k} pos={q} color={P.CYAN} o={bOn[k] * (k === 0 ? 1 - 0.65 * win(t, tLook + 0.5, tL2 + 0.5, 0.8) : 1)} size={0.22 - 0.07 * win(t, tLook + 0.5, tL2 + 0.5, 0.8)} t={t + k * 0.21} beam={1 - 0.6 * ramp(t, tSolved, tSolved + 1)} />)}
          {spotPos.map((q, k) => <Glow key={'f' + k} pos={q} scale={0.001 + 1.6 * flash} color={'#FFFFFF'} opacity={0.6 * flash * bOn[k]} />)}
          <primitive object={mTrail} />
          <Marble pos={V(land, mx, my, rise, 0.06)} color={P.ICE} o={marbleO} />
          {trails.map((tr, k) => <primitive key={k} object={tr} />)}
          {craftPos.map((q, k) => <Craft key={k} pos={q.clone().add(new THREE.Vector3(jig(k), 0, 0))} o={craftO[k]} light={k < 3 && t > t0s[k] ? P.ROSE : P.CYAN} yaw={0.4 + k} />)}
          {craftPos.map((q, k) => <Nudge key={'n' + k} pos={V(land, L[k].x, L[k].y, rise, 0.02)} t={t} t0={tNudge + k * 0.12} />)}
          {arrows.map((a, i) => <primitive key={i} object={a} />)}
          {arrowDefs.map((d, i) => arrowPts[i].length > 2 && aO > 0.02 && d[4] > 0.05 ?
            <Cone key={i} from={arrowPts[i][arrowPts[i].length - 2]} to={arrowPts[i][arrowPts[i].length - 1]} color={d[5]} o={aO} size={0.085} /> : null)}
        </group>
      </ThreeCanvas>}
      <Labels cam={rotCam(cam, alpha)} width={p.width} height={p.height} ink={P.INK} size={34 * u} tags={[
        {at: spotPos[0].clone().add(lift), text: 'L1', color: P.CYAN, o: tagO1, side: 'u'},
        {at: spotPos[1].clone().add(lift), text: 'L2', color: P.CYAN, o: tagO1, side: 'u'},
        {at: spotPos[2].clone().add(lift), text: 'L3', color: P.CYAN, o: tagO1, side: 'u'},
        {at: spotPos[3].clone().add(lift), text: 'L4', color: P.CYAN, o: tagO1, side: 'u'},
        {at: spotPos[4].clone().add(lift), text: 'L5', color: P.CYAN, o: tagO1, side: 'u'},
        {at: ePos.clone().add(new THREE.Vector3(0, 0.3, 0)), text: 'EARTH', color: P.INK, o: win(t, tDent - 0.4, tMarble + 0.6, 0.4), side: 'u'},
        {at: sPos.clone().add(new THREE.Vector3(0, 0.5, 0)), text: 'SUN', color: '#FFD9A0', o: win(t, tCrater + 0.4, tRim + 0.6, 0.4), side: 'u'},
        {at: V(land, L[0].x, 0.2, 1, 0.12), text: 'UPHILL', color: P.ICE, o: aO * aUp * win(t, tRises, tOne, 0.3), side: 'l'},
        {at: V(land, L[0].x - 0.2, 0, 1, 0.12), text: 'DOWNHILL', color: P.ROSE, o: aO * aDn * win(t, tFalls, tOne, 0.3), side: 'u'},
      ]} />
      <Card big={'×2 every ~16 days'} sub={'A TINY ERROR NEAR L2  ·  REAL SUN–EARTH VALUE'} color={P.ROSE} o={win(t, tError - 0.3, p.dur + 5, 0.5)} P={P} u={u} />
      <Note P={P} u={u} o={win(t, tBecomes - 0.5, p.dur + 5, 0.6)}
        lines={t > tOne ? ['EARTH’S DENT EXAGGERATED', 'NOT TO SCALE', 'SIMULATED · SPED UP'] : ['EARTH’S DENT EXAGGERATED', 'NOT TO SCALE']} />
    </AbsoluteFill>
  );
};

/** Labels are computed in world space while the world group turns by alpha: turn the camera the other way instead. */
const rotCam = (cam: {pos: THREE.Vector3; look: THREE.Vector3; fov: number}, alpha: number) => {
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -alpha);
  return {pos: cam.pos.clone().applyQuaternion(q), look: cam.look.clone().applyQuaternion(q), fov: cam.fov};
};
