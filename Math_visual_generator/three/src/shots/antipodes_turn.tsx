/** antipodes shot 2 ("equator" → "cross"): the skewer laid on the equator reads 27 / 22, turns half a turn with the camera
 * following (both ends always at the limbs), "?" through the guess pause, each end lands on the other's START pin, the
 * readings have swapped (hit). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT} from '../lib';
import {Card, Cards, Chip, Earth, Flash, Glow, LON0, Lights, Note, Pin, R, RingBurst, SceneBg, Skewer, Tube, breathe, bumpAt, camLight,
  ez, fT, fade, fmtT, geo, kf, poseAt, poseCam, sideView, tip, useBg, useLand} from './antipodes_common';

const arc = (from: number, n = 181) => Array.from({length: n}, (_, i) => geo(0, from + (180 * i) / (n - 1), R * 1.012));
const NEAR_ARC = arc(LON0), FAR_ARC = arc(LON0 + 180);
const EQ = Array.from({length: 241}, (_, i) => geo(0, (360 * i) / 240, R * 1.006));

export const AntipodesTurn: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const land = useLand(), bg = useBg();
  const pal = p.palette, ink = pal.INK ?? '#F2E8F5', A = pal.AMBER ?? '#FF5FA8', ROSE = pal.ROSE ?? '#FF8E6B', ICE = pal.ICE ?? '#B49BFF', DIM = pal.DIM ?? '#9A87A6';
  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tLay = W('Lay'), tEq = W('equator', 1, 'equator'), t27 = W('27', 1, 'equator'), t22 = W('22', 1, 'equator'), tTurn = W('turn', 1, 'equator'),
    tSlide = W('slide'), tHalf = W('turn', 1, 'swap'), tPause = W('Pause'), tEach = W('Each'), tStarted = W('started'), tR22 = W('22', 1, 'swap'),
    tR27 = W('27', 1, 'swap'), tSwapped = W('swapped'), tLifts = W('lifts'), tEnd = p.dur;

  const th = 180 * ez(t, tTurn + 0.1, tHalf);            // the skewer's turn, degrees east
  const thCam = 180 * ez(t, tTurn + 0.9, tHalf + 0.7);   // the camera follows a beat behind
  const uN = geo(0, LON0 + th), uF = uN.clone().negate();
  const est = {look: new THREE.Vector3(0, -0.1, 0), dist: 11.0, az: sideView(geo(0, LON0)).az - 25, el: 34, fov: 32};
  const side = (deg: number) => sideView(geo(0, LON0 + deg), 19, 8.4, 32, 5);
  let pose = t < tTurn + 0.9 ? poseAt(t, [[0, 0, est], [0.3, tLay + 1.4, side(0)]]) : side(thCam);
  const punch = bumpAt(t, tSwapped, 0.9);
  pose = {...breathe(pose, t, kf(t, [[0, 0.6], [tEnd - 2.2, 0.6], [tEnd - 1.1, 0]])), };
  pose.dist *= 1 - 0.045 * punch;
  const cam = poseCam(pose);

  const draw = kf(t, [[0, 0], [tLay, 0], [tEq + 0.3, 1]]);
  const val = (u: THREE.Vector3) => fmtT(fT(u));
  const qN = t > tPause - 0.1 && t < tR22, qF = t > tPause - 0.1 && t < tR27;
  const hitG = bumpAt(t, tSwapped, 1.6);
  const pinPulse = bumpAt(t, tEach + 0.6, 1.4) + bumpAt(t, tStarted, 1.2);
  const cards: Card[] = [
    {at: tip(uN), side: 'left', color: hitG > 0.05 ? A : ROSE, label: 'this end', o: fade(t, t27 - 0.15, tEnd + 1, 0.35), glow: hitG,
      lines: [{text: qN ? '?' : val(uN)}]},
    {at: tip(uF), side: 'right', color: hitG > 0.05 ? A : ICE, label: 'other end', o: fade(t, t22 - 0.15, tEnd + 1, 0.35), glow: hitG,
      lines: [{text: qF ? '?' : val(uF)}]},
  ];
  const ghostO = fade(t, tTurn - 0.6, tEnd + 1, 0.6);
  const labO = fade(t, tTurn - 0.6, tR22 - 0.2, 0.5) * 0.9;   // labels leave once the end tags give the numbers
  const s0N = geo(0, LON0), s0F = geo(0, LON0 + 180);

  return (
    <AbsoluteFill>
      {land && bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <Lights sun={camLight(cam)} />
        <Earth land={land} pal={pal} skin={1} sun={camLight(cam)} pulse={0.5 * hitG} />
        <Tube pts={EQ} color={ink} o={0.22 * fade(t, tLay - 0.4, tEnd + 1, 0.6)} r={0.003} closed core={false} />
        <Tube pts={NEAR_ARC} color={ROSE} o={0.95} r={0.006} draw={th / 180} />
        <Tube pts={FAR_ARC} color={ICE} o={0.95} r={0.006} draw={th / 180} />
        <Pin n={s0N} color={ROSE} o={ghostO} ghost size={1.2 + 1.2 * pinPulse} />
        <Pin n={s0F} color={ICE} o={ghostO} ghost size={1.2 + 1.2 * pinPulse} />
        <Skewer u={uN} pal={pal} draw={draw} endGlow={1 + 1.5 * hitG} nearC={hitG > 0.05 ? A : ROSE} farC={hitG > 0.05 ? A : ICE} />
        <RingBurst pos={tip(uN)} k={(t - tSwapped) / 1.1} color={A} size={1.5} />
        <RingBurst pos={tip(uF)} k={(t - tSwapped) / 1.1} color={A} size={1.5} />
        <RingBurst pos={tip(uN)} k={(t - tSwapped - 0.18) / 1.3} color={ink} size={2.2} />
        <RingBurst pos={tip(uF)} k={(t - tSwapped - 0.18) / 1.3} color={ink} size={2.2} />
        <Glow pos={tip(uN)} scale={1.6 * hitG} color={A} opacity={0.8} depth={false} />
        <Glow pos={tip(uF)} scale={1.6 * hitG} color={A} opacity={0.8} depth={false} />
      </ThreeCanvas>}
      <Cards cards={cards} cam={cam} width={p.width} height={p.height} ink={ink} />
      <Chip at={s0N.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="start · 27.0°" color={ROSE} o={labO} size={24} dy={72} />
      <Chip at={s0F.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="start · 22.0°" color={ICE} o={labO} size={24} dy={72} />
      <Chip at={new THREE.Vector3(0, 0, 0)} cam={cam} width={p.width} height={p.height} text={`turned ${Math.round(th)}°`} color={DIM}
        o={fade(t, tTurn, tHalf + 2.5, 0.5)} size={26} dx={-60} dy={-0.42 * p.height * 1920 / p.width} />
      <Note width={p.width} ink={DIM} />
      <Flash o={0.22 * bumpAt(t, tSwapped, 0.5)} color={A} />
    </AbsoluteFill>
  );
};
