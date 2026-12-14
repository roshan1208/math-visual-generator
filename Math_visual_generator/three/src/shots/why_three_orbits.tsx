/** why_three "four": the same orbit under 3D and 4D gravity, then the July and January switches.
 * A (from "Now turn the dial to four"): two suns side by side, each with an Earth on a circular orbit. Left: pull ∝ 1/r²
 *   (three directions); right: pull ∝ 1/r³ (four). On "Nothing" (pushes back) both get the same push outward in
 *   speed: the left orbit wobbles and stays; the right one spirals away. Exact 4D formula; 3D by Verlet.
 * B (from "I turned the dial in July"): one system, the Earth's real orbit (scale as the hook). July = farthest point:
 *   the 4D fall spirals in (ROSE). On "January": the closest point, the fling wins, it spirals out into the dark (ICE).
 * Look: each system sits on its gravity energy well (height = potential energy, -1/r or -1/r²; see wellH), the Earths
 * ride on the surface, so the 4D fall visibly runs down the steeper funnel.
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Tags, cue, orbitCam, ramp, useT, win} from '../lib';
import {
  useBg, SceneBg,
  AU, DeepStars, PlaneLight, Dial, E_EARTH, Earth, GM, MONOF, Note, Sun, WH, Well, julyFall, kepler, nudged3, orbit4, pal, setTrail,
  smooth, useDeepStars, useTrail, wellH,
} from './why_three_common';

const R0 = 1.0, SCALE_A = 1.3, SEP = -3.6, KICK = 1.06;  // SEP < 0: the camera looks from -z, so this puts 3D on the left
const PR_A = 0.17, PR_B = 0.16;                          // planet radii (scene units)

/** The starfield backdrop as the scene's own background: additive pieces (wells, glows) then blend over an opaque
 *  frame instead of writing their own alpha over an <Img> behind a transparent canvas. Loaded in the DOM tree; the
 *  canvas mounts only once it exists (the gravity_tunnel useTex pattern). */

export const WhyThreeOrbits: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'four');
  const bg = useBg();
  const stars = useDeepStars(2600, 30, 160, 9);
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
  const onA = (x: number, y: number, law: number, cx: number, lift = 0) => WH(x, y, law, lift, SCALE_A, cx);
  const trailA = (f: (s: number) => [number, number], law: number, cx: number, span: number) => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 500; i++) { const s = tauA - span + (span * i) / 500; const [x, y] = f(s); pts.push(onA(x, y, law, cx, 0.012)); }
    return pts;
  };
  setTrail(trL, trailA(pos3, 3, -SEP, 0.9));
  setTrail(trR, trailA(pos4, 4, SEP, tauA > 0 ? Math.min(tauA + 0.9, 6) : 0.9));
  const [x3, y3] = pos3(tauA), [x4, y4] = pos4(tauA);
  const kickFx = Math.exp(-Math.max(0, t - tKick) / 0.4) * (t > tKick ? 1 : 0);
  const oA = 1 - smooth((t - tB) / 0.8);

  // ---------- B: July and January ----------
  const oB = smooth((t - tB - 0.3) / 0.8);
  const lawB = 3 + smooth((t - (tJuly - 0.5)) / 0.7);    // the dial's switch: the well steepens as July arrives
  const yrB = fall.tSun / Math.max(2.5, (tJan - 0.6) - tJuly);
  const tauJ = (t - tJuly) * yrB;
  const julyPts: THREE.Vector3[] = [];
  const back = 0.8;
  for (let i = 0; i <= 200; i++) { const s = Math.min(tauJ, 0) - back + back * i / 200; const [x, y] = kepler(s); julyPts.push(WH(x, y, lawB, 0.012)); }
  if (tauJ > 0) for (let i = 1; i <= 1600; i++) {
    const a = 1 - Math.pow(1 - i / 1600, 3); const o = orbit4(Math.min(tauJ, fall.tSun) * a, fall.ra, fall.q, fall.k, Math.PI);
    julyPts.push(WH(o.x, o.y, 4, 0.012));
  }
  setTrail(trJ, julyPts, false);
  let jx: number, jy: number;
  if (tauJ < 0) [jx, jy] = kepler(tauJ);
  else { const o = orbit4(Math.min(tauJ, fall.tSun), fall.ra, fall.q, fall.k, Math.PI); jx = o.x; jy = o.y; }
  const julyGone = tauJ > fall.tSun * 0.985;
  const julyHit = tauJ > fall.tSun * 0.985 ? Math.exp(-Math.max(0, (tauJ - fall.tSun) / yrB) / 0.35) : 0;
  // January: perihelion at angle 0 on the same ellipse; 4D with the pull matched there
  const rp = 1 - E_EARTH, kP = GM * rp, qP = 1 + E_EARTH;
  const yrN = 1 / 2.2;
  const tauN = (t - tJan) * yrN;
  const janPts: THREE.Vector3[] = [];
  if (t > tJan - 0.01) for (let i = 0; i <= 900; i++) {
    const o = orbit4(Math.max(tauN, 0) * i / 900, rp, qP, kP, 0); janPts.push(WH(o.x, o.y, 4, 0.012));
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
  const camA = orbitCam(new THREE.Vector3(0, -0.55, 0.3), 9.6 - 0.6 * ramp(t, 0, tB), (-90 + 7 * ramp(t, 0, tB)) * DEG, (30 + 3 * ramp(t, 0, tB)) * DEG, 40);
  // B: low and close as the Earth runs down the funnel, then up and out with the January run
  const fallK = ramp(t, tJuly, tJan - 0.6), out = ramp(t, tJan, tDark + 1.5);
  const lookB = new THREE.Vector3(0, -0.6 - 0.7 * smooth(fallK) + 0.9 * out, 0);
  const camB = orbitCam(lookB, 9.4 - 1.2 * smooth(fallK) + 8.5 * out, (-100 + 24 * ramp(t, tB, p.dur)) * DEG, (28 + 4 * smooth(fallK) + 10 * out) * DEG, 40);
  const m = smooth((t - tB) / 1.4);
  const cam = {pos: camA.pos.clone().lerp(camB.pos, m), look: camA.look.clone().lerp(camB.look, m), fov: 40};

  const bottom = (law: number) => wellH(0.03, law);
  const sunL = new THREE.Vector3(-SEP, bottom(3), 0), sunR = new THREE.Vector3(SEP, bottom(4), 0);
  const sunB = new THREE.Vector3(0, bottom(lawB), 0);
  const rimTag = (cx: number, s: number, law: number) => WH(0, -2.25, law, 0, s, cx);
  const aph = WH(-(1 + E_EARTH), 0, lawB, 0.2), per = WH(1 - E_EARTH, 0, 4, 0.2);
  const eA3 = onA(x3, y3, 3, -SEP, PR_A), eA4 = onA(x4, y4, 4, SEP, PR_A);
  const eJ = WH(jx, jy, tauJ < 0 ? lawB : 4, PR_B), eN = WH(jo.x, jo.y, 4, PR_B);
  const tagO = 'SURFACE = GRAVITY’S ENERGY WELL';
  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <DeepStars pts={stars} o={0.85} u={u * 1.4} />
        <ambientLight intensity={0.08} />
        {oA > 0.01 && <>
          <group position={[-SEP, 0, 0]} scale={[SCALE_A / AU, 1, SCALE_A / AU]}><Well law={3} color={P.ICE} o={0.9 * oA} /></group>
          <group position={[SEP, 0, 0]} scale={[SCALE_A / AU, 1, SCALE_A / AU]}><Well law={4} color={P.ROSE} o={0.9 * oA} /></group>
          <Sun pos={sunL} amber={P.AMBER} r={0.2} o={oA} t={t} light={0} />
          <Sun pos={sunR} amber={P.AMBER} r={0.2} o={oA} t={t + 7} light={0} />
          <PlaneLight cx={-SEP} i={oA} />
          <PlaneLight cx={SEP} i={oA} />
          <primitive object={trL.line} />
          <primitive object={trR.line} />
          <Earth pos={eA3} r={PR_A} o={oA} spin={t * 0.9} rim={P.ICE} />
          {Math.hypot(x4, y4) < 6 && <Earth pos={eA4} r={PR_A} o={oA} spin={t * 0.9 + 2} rim={P.ROSE} />}
          <Glow pos={eA3} scale={1.4 * kickFx} color={P.INK} opacity={0.8 * kickFx * oA} />
          <Glow pos={onA(R0, 0, 4, SEP, PR_A)} scale={0.001 + 1.4 * kickFx} color={P.INK} opacity={0.8 * kickFx * oA} />
        </>}
        {oB > 0.01 && <>
          <Well law={lawB} color={lawB > 3.5 ? P.ROSE : P.ICE} o={0.85 * oB} />
          <Sun pos={sunB} amber={P.AMBER} r={0.2} o={oB} t={t} light={0} flare={julyHit} />
          <PlaneLight i={oB} />
          <primitive object={trJ.line} />
          <primitive object={trN.line} />
          {!julyGone && <Earth pos={eJ} r={PR_B} o={oB * julyDim} spin={t * 0.9} rim={P.ROSE} />}
          {t > tJan - 0.3 && <Earth pos={eN} r={PR_B} o={oB * janOn} spin={t * 0.9 + 1} rim={P.ICE} />}
        </>}
      </ThreeCanvas>}
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={[
        {at: rimTag(-SEP, SCALE_A, 3), text: '3 DIRECTIONS', sub: 'PULL ∝ 1/r²   WELL ∝ −1/r', color: P.ICE, o: oA * win(t, 0.3, tB + 0.4, 0.5)},
        {at: rimTag(SEP, SCALE_A, 4), text: '4 DIRECTIONS', sub: 'PULL ∝ 1/r³   WELL ∝ −1/r²', color: P.ROSE, o: oA * win(t, 0.6, tB + 0.4, 0.5)},
        {at: eA3.clone().add(new THREE.Vector3(0, 0.25, 0)), text: 'WOBBLES, STAYS', color: P.ICE, o: oA * win(t, tKick + 2.2, tB + 0.4, 0.5)},
        {at: aph, text: 'JULY', sub: 'FARTHEST', color: P.ROSE, o: oB * win(t, tJuly - 0.8, tJan + 1.2, 0.5)},
        {at: per, text: 'JANUARY', sub: 'CLOSEST', color: P.ICE, o: oB * win(t, tJan - 0.5, p.dur + 5, 0.5)},
      ]} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 48 * u, textAlign: 'center', fontFamily: MONOF, fontSize: 24 * u,
                   letterSpacing: 5 * u, color: P.INK, opacity: 0.85 * win(t, tKick - 0.2, tKick + 2.6, 0.4)}}>
        SAME PUSH, BOTH ORBITS
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 92 * u, textAlign: 'center', fontFamily: MONOF, fontSize: 18 * u,
                   letterSpacing: 4 * u, color: P.DIM, opacity: 0.9 * Math.max(win(t, 0.8, tKick - 0.4, 0.5), oB * win(t, tB + 1.0, tJan - 0.6, 0.5))}}>
        {oB > 0.5 ? `${tagO}   ·   4 DIRECTIONS: WELL ∝ −1/r²` : tagO}
      </div>
      <Dial x={170 * u} y={175 * u} size={250 * u} value={4} P={P} lit={0.15} />
      <Note P={P} u={u} o={win(t, 0.4, p.dur + 5, 0.5)}
        lines={oB > 0.5 ? ['SIMULATED: 4D GRAVITY', 'SAME PULL AT THE SWITCH', 'TIME SPED UP', 'WELL DEPTH EASED NEAR THE SUN'] : ['SIMULATED', 'NEWTON’S GRAVITY, SPREAD', 'OVER 3 OR 4 DIRECTIONS', 'TIME SPED UP']} />
    </AbsoluteFill>
  );
};
