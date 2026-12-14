/** lagrange_points "hilltop" (turn → why): L4 and L5 are hilltops. A ghost marble WITHOUT the spin's sideways push
 * rolls straight off; then a craft nudged off L4 WITH it is steered round and round the peak (real CR3BP, mu = 0.02).
 * First frame = the landscape shot's last frame (same camera, beacons on, craft parked at L4 and L5). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, ramp, useT, win} from '../lib';
import {
  Beacon, Craft, DeepStars, Earth, Key, Labels, Landscape, Marble, Note, RimLight, S, SUNC, SceneBg, Sun, V,
  camKeys, drift, sunVis, makeLand, pal, pathPts, setFat, simulate, smooth, useBg, useDeepStars, useFat,
} from './lagrange_points_common';

const MU = 0.02;

export const LagrangePointsHilltop: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const land = React.useMemo(() => makeLand(MU), []);
  const L = land.L;
  const bg = useBg();
  const stars = useDeepStars(2600, 30, 160, 21);
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  const tAsk = c('L4', 1, 'turn'), tHills = c('hilltops'), tHighest = c('highest'), tMarble = c('marble'), tOff = c('off', 1, 'turn');
  const tRight = c('Right'), tWatch = c('Watch'), tNudge = c('Nudge'), tSlide = c('slide'), tTurns = c('turns');
  const tSwings = c('swings'), tBack = c('back'), tAgain = c('Again'), tLoop = c('loop');

  const a4 = 60 * Math.PI / 180;
  const er = [Math.cos(a4), Math.sin(a4)];
  // the ghost: no Coriolis term, nudged a hair outward: it rolls straight down the outer slope
  const ghost = React.useMemo(() => simulate(MU, [L[3].x + 0.02 * er[0], L[3].y + 0.02 * er[1], 0, 0], 8, false), [L]);
  // the craft: same physics WITH the spin, kicked toward the Sun at 0.06 (speed units of the orbit): it loops
  const loop = React.useMemo(() => simulate(MU, [L[3].x, L[3].y, -0.06 * er[0], -0.06 * er[1]], 30, true), [L]);

  const gS = Math.max(0, (t - (tMarble + 0.55)) * 1.25);
  // sim time for the loop, keyed to the words (slow start, then faster each lap)
  const lS = t < tNudge + 0.3 ? 0 : interp(t, [tNudge + 0.3, tSlide + 0.2, tTurns, tSwings, tBack, tAgain, tLoop + 0.6],
                                                [0, 0.9, 2.4, 5.4, 8.2, 9.6, 17.5]);

  const gTrail = useFat(4.5 * u, p.width, p.height), lTrail = useFat(5 * u, p.width, p.height);
  const gO = win(t, tMarble - 0.1, tRight + 0.9, 0.5);
  if (t > tMarble + 0.55) setFat(gTrail, pathPts(land, ghost, 0, Math.min(gS, ghost.T), 0.03, 400), P.ROSE, 0.65 * gO, 0.8);
  else setFat(gTrail, [], P.ROSE, 0);
  if (lS > 0) setFat(lTrail, pathPts(land, loop, 0, Math.min(lS, loop.T), 0.035, 900), P.LIME, 0.62, 0.55);
  else setFat(lTrail, [], P.LIME, 0);
  const [gx, gy] = ghost.at(Math.min(gS, ghost.T));
  const [lx, ly] = loop.at(lS);

  const hill = ramp(t, tHills - 0.2, tHills + 0.6);
  const safe = ramp(t, tLoop - 0.3, tLoop + 0.6);
  const spots = L.map((q, k) => k < 3 ? {x: q.x, y: q.y, i: 0.18, r: 0.06, color: P.CYAN} :
    {x: q.x, y: q.y, i: 0.18 + 0.4 * hill * (1 - safe) + 0.2 * safe * (k === 3 ? 1 : 0.5), r: 0.08 + 0.12 * hill * (1 - 0.4 * safe), color: safe > 0.5 ? P.LIME : '#CFE0FF'});

  const sunX = -MU * S, eX = (1 - MU) * S;
  const l4 = V(land, L[3].x, L[3].y, 1, 0), l5 = V(land, L[4].x, L[4].y, 1, 0);
  const keys: Key[] = [
    {t: 0, look: [0.0, -0.8, 0.5], dist: 11.2, az: 90, el: 44},
    {t: tAsk - 0.2, look: [0.0, -0.8, 0.5], dist: 11.2, az: 90, el: 44},
    {t: tHills - 0.4, look: [-0.5, -0.9, 0.0], dist: 11.6, az: 8, el: 36},
    {t: tHighest - 0.2, look: [-0.5, -0.9, 0.0], dist: 11.4, az: 6, el: 36},
    {t: tMarble - 0.3, look: [l4.x + 0.25, l4.y - 0.45, l4.z - 0.4], dist: 4.6, az: -118, el: 26},
    {t: tRight, look: [l4.x + 0.3, l4.y - 0.5, l4.z - 0.45], dist: 4.4, az: -122, el: 27},
    {t: tWatch - 0.2, look: [l4.x + 0.3, l4.y - 0.5, l4.z - 0.45], dist: 4.3, az: -123, el: 27},
    {t: tSlide, look: [l4.x - 0.2, l4.y - 0.3, l4.z + 0.25], dist: 5.4, az: -70, el: 70},
    {t: tLoop - 1.6, look: [l4.x - 0.22, l4.y - 0.3, l4.z + 0.25], dist: 5.6, az: -60, el: 72},
  ];
  const cam0 = camKeys(keys, t);
  const da = drift(t, p.dur, 0.3) * Math.PI / 180;
  const cam = {...cam0, pos: cam0.pos.clone().sub(cam0.look).applyAxisAngle(new THREE.Vector3(0, 1, 0), da).add(cam0.look)};

  const ePos = V(land, 1 - MU, 0, 1, 0).setY(land.h(1 - MU, 0) * 0.62 + 0.17);
  const sPos = V(land, -MU, 0, 1, 0).setY(land.h(-MU, 0) * 0.8 + 0.25);
  const craft4 = lS > 0 ? V(land, lx, ly, 1, 0.06) : V(land, L[3].x, L[3].y, 1, 0.06);
  const nudgeFx = Math.exp(-Math.max(0, t - tNudge - 0.3) / 0.3) * (t > tNudge + 0.3 ? 1 : 0);

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <DeepStars pts={stars} o={0.8} u={u * 1.4} />
        <ambientLight intensity={0.12} />
        <directionalLight position={[2, 6, 6]} intensity={0.35} color={'#BFD4FF'} />
        <RimLight x={sunX} y={ePos.y + 0.2} />
        <Landscape land={land} rise={1} cam={cam} P={P} crit={0.32} spots={spots} />
        <Sun pos={sPos} r={0.36} amber={SUNC} t={t + 70} bloom={sunVis(land, cam, sPos)} />
        <Earth pos={ePos} r={0.19} spin={t * 0.6} rim={P.ICE} />
        {L.map((q, k) => <Beacon key={k} pos={V(land, q.x, q.y, 1, 0.012)} color={k > 2 && safe > 0.5 ? P.LIME : P.CYAN} o={k < 3 ? 0.35 : 1 - 0.45 * ramp(t, tWatch - 1, tWatch)} size={k === 3 ? 0.22 - 0.08 * ramp(t, tHighest, tMarble) : 0.22} t={t + k * 0.21} beam={0.4} />)}
        <primitive object={gTrail} />
        <Marble pos={V(land, gx, gy, 1, 0.06)} color={'#DCE6FF'} o={gO * 0.85} />
        <primitive object={lTrail} />
        <Craft pos={craft4} light={lS > 0 ? P.LIME : P.CYAN} yaw={1.2 + lS * 0.3} glow={1 + 2 * nudgeFx} />
        <Craft pos={V(land, L[4].x, L[4].y, 1, 0.06)} light={P.CYAN} yaw={2.1} />
      </ThreeCanvas>}
      <Labels cam={cam} width={p.width} height={p.height} ink={P.INK} size={34 * u} tags={[
        {at: l4.clone().add(new THREE.Vector3(0, 0.5, 0)), text: 'L4', color: safe > 0.5 ? P.LIME : P.CYAN, o: win(t, 0.0, tHighest - 0.1, 0.4) + win(t, tLoop - 0.4, p.dur + 5, 0.4), side: 'u'},
        {at: l5.clone().add(new THREE.Vector3(0, 0.5, 0)), text: 'L5', color: P.CYAN, o: win(t, 0.0, tHighest - 0.1, 0.4), side: 'u'},
        {at: l4.clone().add(new THREE.Vector3(0, 0.62, 0)), text: 'HILLTOP', sub: 'L4', color: '#DCE6FF', o: win(t, tHighest, tMarble + 0.2, 0.4), side: 'u'},
        {at: V(land, gx, gy, 1, 0.2), text: 'WITHOUT THE SPIN', color: P.ROSE, o: win(t, tMarble + 0.6, tRight + 0.6, 0.4), side: 'r'},
        {at: craft4.clone().add(new THREE.Vector3(0, 0.22, 0)), text: 'WITH THE SPIN', color: P.LIME, o: win(t, tTurns, p.dur + 5, 0.5), side: 'r'},
      ]} />
      <Note P={P} u={u} o={win(t, 0, p.dur + 5, 0.4)} lines={['EARTH’S DENT EXAGGERATED', 'SIMULATED · SPED UP']} />
    </AbsoluteFill>
  );
};

/** Piecewise-linear map, clamped (monotone keys). */
const interp = (t: number, xs: number[], ys: number[]) => {
  if (t <= xs[0]) return ys[0];
  for (let i = 0; i < xs.length - 1; i++) if (t <= xs[i + 1]) return ys[i] + (ys[i + 1] - ys[i]) * (t - xs[i]) / (xs[i + 1] - xs[i]);
  return ys[ys.length - 1];
};
