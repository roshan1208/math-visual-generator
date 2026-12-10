/** why_three "four": the same orbit under 3D and 4D gravity, then the July and January switches.
 * A (from "Now turn the dial to four"): two suns side by side, each with a planet on a circular orbit. Left: pull ∝ 1/r²
 *   (three directions); right: pull ∝ 1/r³ (four). On "Nothing" (pushes back) both get the same 2% push outward in
 *   speed: the left orbit wobbles and stays; the right one spirals away. Exact 4D formula; 3D by Verlet.
 * B (from "I turned the dial in July"): one system, the Earth's real orbit (scale as the hook). July = farthest point:
 *   the 4D fall spirals in (ROSE). On "January": the closest point, the fling wins, it spirals out into the dark (ICE).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Stars, Tags, cue, orbitCam, ramp, useStars, useT, win} from '../lib';
import {
  Dial, E_EARTH, GM, MONOF, Note, Planet, SERIF, Sun, W, backdrop, backdropBlend, julyFall, kepler, nudged3, orbit4, pal, setTrail, smooth, useTrail,
} from './why_three_common';

const R0 = 1.0, SCALE_A = 1.25, SEP = 3.3, KICK = 1.02;

export const WhyThreeOrbits: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'four');
  const stars = useStars(2200, 600, 9);
  const trL = useTrail(P.ICE, 0.95), trR = useTrail(P.ROSE, 0.95), trJ = useTrail(P.ROSE, 0.95), trN = useTrail(P.ICE, 0.95);
  const fall = React.useMemo(julyFall, []);
  const o3 = React.useMemo(() => nudged3(R0, KICK, 8), []);

  const tKick = c('Nothing') + 0.2;
  const tB = c('I') - 0.6;                     // "I turned the dial in July"
  const tJuly = c('July') + 0.2;
  const tJan = c('January') + 0.1;
  const tDark = c('dark');

  // ---------- A: side by side ----------
  const yrA = 1 / 2.6;                         // one year per 2.6 s on screen
  const tauA = (t - tKick) * yrA;
  const kA = GM / R0;                          // k/r³ = GM/r² at r0
  const pos3 = (s: number): [number, number] => {
    if (s < 0) { const a = 2 * Math.PI * s; return [R0 * Math.cos(a), R0 * Math.sin(a)]; }
    return o3(s);
  };
  const pos4 = (s: number): [number, number] => {
    if (s < 0) { const a = 2 * Math.PI * s; return [R0 * Math.cos(a), R0 * Math.sin(a)]; }
    const o = orbit4(s, R0, KICK * KICK, kA, 0); return [o.x, o.y];
  };
  const trailA = (f: (s: number) => [number, number], cx: number, span: number) => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 500; i++) { const s = tauA - span + (span * i) / 500; const [x, y] = f(s); pts.push(W(x, y, SCALE_A, cx)); }
    return pts;
  };
  setTrail(trL, trailA(pos3, -SEP, 0.9));
  setTrail(trR, trailA(pos4, SEP, tauA > 0 ? Math.min(tauA + 0.9, 6) : 0.9));
  const [x3, y3] = pos3(tauA), [x4, y4] = pos4(tauA);
  const kickFx = Math.exp(-Math.max(0, t - tKick) / 0.4) * (t > tKick ? 1 : 0);
  const oA = 1 - smooth((t - tB) / 0.8);

  // ---------- B: July and January ----------
  const oB = smooth((t - tB - 0.3) / 0.8);
  const yrB = fall.tSun / Math.max(2.5, (tJan - 0.6) - tJuly);
  const tauJ = (t - tJuly) * yrB;
  const julyPts: THREE.Vector3[] = [];
  const back = 0.8;
  for (let i = 0; i <= 200; i++) { const s = Math.min(tauJ, 0) - back + back * i / 200; const [x, y] = kepler(s); julyPts.push(W(x, y)); }
  if (tauJ > 0) for (let i = 1; i <= 1600; i++) {
    const a = 1 - Math.pow(1 - i / 1600, 3); const o = orbit4(Math.min(tauJ, fall.tSun) * a, fall.ra, fall.q, fall.k, Math.PI);
    julyPts.push(W(o.x, o.y));
  }
  setTrail(trJ, julyPts, false);
  let jx: number, jy: number;
  if (tauJ < 0) [jx, jy] = kepler(tauJ);
  else { const o = orbit4(Math.min(tauJ, fall.tSun), fall.ra, fall.q, fall.k, Math.PI); jx = o.x; jy = o.y; }
  const julyGone = tauJ > fall.tSun * 0.985;
  // January: perihelion at angle 0 on the same ellipse; 4D with the pull matched there
  const rp = 1 - E_EARTH, kP = GM * rp, qP = 1 + E_EARTH;
  const yrN = 1 / 2.2;
  const tauN = (t - tJan) * yrN;
  const janPts: THREE.Vector3[] = [];
  if (t > tJan - 0.01) for (let i = 0; i <= 900; i++) {
    const o = orbit4(Math.max(tauN, 0) * i / 900, rp, qP, kP, 0); janPts.push(W(o.x, o.y));
  }
  setTrail(trN, janPts, false);
  const jo = orbit4(Math.max(tauN, 0), rp, qP, kP, 0);
  const janOn = smooth((t - tJan + 0.3) / 0.4);
  const julyDim = 1 - 0.65 * smooth((t - tJan + 0.5) / 0.8);
  (trJ.line.material as THREE.LineBasicMaterial).opacity = 0.95 * oB * julyDim;
  (trN.line.material as THREE.LineBasicMaterial).opacity = 0.95 * oB * janOn;
  (trL.line.material as THREE.LineBasicMaterial).opacity = 0.95 * oA;
  (trR.line.material as THREE.LineBasicMaterial).opacity = 0.95 * oA;

  // ---------- camera ----------
  const camA = orbitCam(new THREE.Vector3(0, -0.2, 0.2), 9.6, (-90 + 4 * ramp(t, 0, tB)) * DEG, (38 + 4 * ramp(t, 0, tB)) * DEG, 38);
  const out = ramp(t, tJan, tDark + 1.5);
  const camB = orbitCam(new THREE.Vector3(0, 0, 0), 8.8 + 9 * out, (-78 + 10 * ramp(t, tB, p.dur)) * DEG, (44 + 10 * out) * DEG, 38);
  const m = smooth((t - tB) / 1.4);
  const cam = {pos: camA.pos.clone().lerp(camB.pos, m), look: camA.look.clone().lerp(camB.look, m), fov: 38};

  const sunL = new THREE.Vector3(-SEP, 0, 0), sunR = new THREE.Vector3(SEP, 0, 0);
  const tagAt = (v: THREE.Vector3) => v.clone().add(new THREE.Vector3(0, 0, -SCALE_A * 1.75));
  const aph = W(-(1 + E_EARTH), 0), per = W(1 - E_EARTH, 0);
  return (
    <AbsoluteFill style={{background: backdrop(P, p.width), backgroundBlendMode: backdropBlend}}>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <Rig cam={cam} />
        <Stars geo={stars} opacity={0.45} />
        <ambientLight intensity={0.25} />
        <directionalLight position={[0, 5, 3]} intensity={0.8} />
        {oA > 0.01 && <>
          <Sun pos={sunL} amber={P.AMBER} r={0.15} o={oA} />
          <Sun pos={sunR} amber={P.AMBER} r={0.15} o={oA} />
          <primitive object={trL.line} />
          <primitive object={trR.line} />
          <Planet pos={W(x3, y3, SCALE_A, -SEP)} color={P.ICE} r={0.08} o={oA} />
          {Math.hypot(x4, y4) < 6 && <Planet pos={W(x4, y4, SCALE_A, SEP)} color={P.ROSE} r={0.08} o={oA} />}
          <Glow pos={W(x3, y3, SCALE_A, -SEP)} scale={1.4 * kickFx} color={P.INK} opacity={0.8 * kickFx * oA} />
          <Glow pos={W(R0, 0, SCALE_A, SEP)} scale={0.001 + 1.4 * kickFx} color={P.INK} opacity={0.8 * kickFx * oA} />
        </>}
        {oB > 0.01 && <>
          <Sun amber={P.AMBER} r={0.17} o={oB} />
          <primitive object={trJ.line} />
          <primitive object={trN.line} />
          {!julyGone && <Planet pos={W(jx, jy)} color={P.ROSE} r={0.075} o={oB * julyDim} />}
          {t > tJan - 0.3 && <Planet pos={W(jo.x, jo.y)} color={P.ICE} r={0.075} o={oB * janOn} />}
        </>}
      </ThreeCanvas>
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={[
        {at: tagAt(sunL), text: '3 DIRECTIONS', sub: 'PULL ∝ 1/r²', color: P.ICE, o: oA * win(t, 0.3, tB + 0.4, 0.5)},
        {at: tagAt(sunR), text: '4 DIRECTIONS', sub: 'PULL ∝ 1/r³', color: P.ROSE, o: oA * win(t, 0.6, tB + 0.4, 0.5)},
        {at: W(x3, y3, SCALE_A, -SEP).add(new THREE.Vector3(0, 0.15, 0)), text: 'WOBBLES, STAYS', color: P.ICE, o: oA * win(t, tKick + 2.2, tB + 0.4, 0.5)},
        {at: aph, text: 'JULY', sub: 'FARTHEST', color: P.ROSE, o: oB * win(t, tJuly - 0.8, tJan + 1.2, 0.5)},
        {at: per, text: 'JANUARY', sub: 'CLOSEST', color: P.ICE, o: oB * win(t, tJan - 0.5, p.dur + 5, 0.5)},
      ]} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 48 * u, textAlign: 'center', fontFamily: MONOF, fontSize: 24 * u,
                   letterSpacing: 5 * u, color: P.INK, opacity: 0.85 * win(t, tKick - 0.2, tKick + 2.6, 0.4)}}>
        SAME PUSH, BOTH ORBITS
      </div>
      <Dial x={170 * u} y={175 * u} size={250 * u} value={4} P={P} lit={0.15} />
      <Note P={P} u={u} o={win(t, 0.4, p.dur + 5, 0.5)}
        lines={oB > 0.5 ? ['SIMULATED: 4D GRAVITY', 'SAME PULL AT THE SWITCH', 'TIME SPED UP'] : ['SIMULATED', 'NEWTON’S GRAVITY, SPREAD', 'OVER 3 OR 4 DIRECTIONS', 'TIME SPED UP']} />
    </AbsoluteFill>
  );
};
