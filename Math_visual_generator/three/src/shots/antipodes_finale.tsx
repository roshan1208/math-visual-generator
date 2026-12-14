/** antipodes shot 5 ("ending" → end): the skewer through the double point, both ends equal in temperature AND pressure;
 * "nobody knows where" (tags go "?"), the weather moves and the double point slides away (Newton continuation), "still
 * there" (live equal readings), then back to exactly the payoff frame, held still: the video loops into its cold open. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT} from '../lib';
import {Card, Cards, DP, D_U, Earth, Lights, Note, PAYOFF_EARTH, PAYOFF_POSE, SceneBg, Skewer, blendPose, breathe, bumpAt, camLight, doubleAt,
  ez, fP, fT, fmtP, fmtT, kf, poseCam, sideView, tip, useBg, useLand} from './antipodes_common';

export const AntipodesFinale: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const land = useLand(), bg = useBg();
  const pal = p.palette, ink = pal.INK ?? '#F2E8F5', A = pal.AMBER ?? '#FF5FA8', LIME = pal.LIME ?? '#8CE7C4', DIM = pal.DIM ?? '#9A87A6';
  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tWatch = W('watch'), tTemp = W('temperature'), tPres = W('pressure'), tNobody = W('Nobody'), tSecond = W('second'),
    tElse = W('else'), tStill = W('Still'), tEnd = p.dur;
  const tHome = tEnd - 1.7;                       // back on the payoff frame from here (held still)

  const drift = kf(t, [[0, 0], [tNobody + 0.3, 0], [tElse + 0.2, 20], [tStill + 0.7, 20], [tHome, 0]]);
  const u = drift > 0 ? doubleAt(drift) : D_U.clone();
  const home = t >= tHome;

  const start = sideView(D_U, 24, 10.2, 32, 24);
  const live = sideView(u, 16, 8.9, 32, 8);
  let pose = t < tNobody ? blendPose(start, sideView(D_U, 16, 8.9, 32, 8), ez(t, 0, tTemp)) : live;
  if (t > tStill + 0.6) pose = blendPose(live, PAYOFF_POSE, ez(t, tStill + 0.6, tHome));
  if (!home) pose = breathe(pose, t, kf(t, [[0, 0.5], [tHome - 1.4, 0.5], [tHome, 0]]));
  const cam = poseCam(home ? PAYOFF_POSE : pose);
  const key = camLight(cam);

  const q = t > tNobody - 0.05 && t < tStill;
  const flick = q ? 0.75 + 0.25 * Math.sin(t * 23) : 1;
  const pulse = bumpAt(t, tWatch, 1.4);
  const back = bumpAt(t, tStill, 1.2);
  const showP = t > tPres - 0.15;
  const txtT = (v: THREE.Vector3) => (home ? fmtT(DP.T) : fmtT(fT(v, drift)));
  const txtP = (v: THREE.Vector3) => (home ? fmtP(DP.P) : fmtP(fP(v)));
  const glowT = home ? 1 : Math.min(1, 0.35 + bumpAt(t, tTemp, 1.4) + bumpAt(t, tPres, 1.4) + back + ez(t, tStill + 0.6, tHome));
  const mk = (v: THREE.Vector3, side: 'left' | 'right'): Card => ({at: tip(v), side, color: A, o: flick, glow: q ? 0.15 : glowT,
    lines: q ? [{text: '?°'}, {text: '? hPa', color: LIME, size: 34}] : showP ? [{text: txtT(v)}, {text: txtP(v), color: LIME, size: 34}] : [{text: txtT(v)}]});
  const cards = [mk(u, 'left'), mk(u.clone().negate(), 'right')];

  return (
    <AbsoluteFill>
      {land && bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <Lights sun={key} />
        <Earth land={land} pal={pal} {...PAYOFF_EARTH} sun={key} drift={drift} pulse={home ? 0 : 0.6 * pulse} />
        <Skewer u={u} pal={pal} nearC={A} farC={A} endGlow={1.4} />
      </ThreeCanvas>}
      <Cards cards={cards} cam={cam} width={p.width} height={p.height} ink={ink} />
      <Note width={p.width} ink={DIM} />
    </AbsoluteFill>
  );
};
