/** square_drill finale ("ending" -> the last frame).
 * Callback to the hook: the same hero framing and the same question typed again; the bit cuts a fresh hole and lifts.
 * "Almost": the camera pushes into one corner, where the uncut sliver glows ROSE; "Ninety-nine percent": 98.8%.
 * "as wide as a circle": a pale-gold coin of the same width hovers beside the turning bit. "corners ... reach where a
 * circle never can": back into the corner, the bit turning in its guide, a vertex sweeping into it. The last ~3 s
 * settle on the hook's opening frame (the bit hovering, vertex up, not turning) with no "?": a seamless loop. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Rig, ShotProps, cue, orbitCam, ramp, useT, win} from '../lib';
import {Bit, Chuck, DEPTH, Env, FONT, Glow, L, Lights, Note, PLATE_T, Question, SHANK_L, SceneBg, Slivers, Sparks, TAU, Workshop,
  centre, integrate, mixCam, pal, setChips, smooth, useBg, useChips, useMats} from './square_drill_common';

export const SquareDrillFinale: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const T = p.dur;
  const bg = useBg();
  const M = useMats(P);

  // ---- cues ----
  const qT = [cue(p, 'can', 1, 'ending'), cue(p, 'a', 1, 'ending'), cue(p, 'drill', 1, 'ending'), cue(p, 'make', 1, 'ending'),
              cue(p, 'a', 2, 'ending'), cue(p, 'square', 1, 'ending'), cue(p, 'hole', 1, 'ending')];
  const tAlmost = cue(p, 'Almost', 1, 'ending'), tNinety = cue(p, 'Ninety-nine', 1, 'ending'), tWith = cue(p, 'With', 1, 'ending');
  const tWide = cue(p, 'wide', 1, 'ending'), tCorners = cue(p, 'corners', 1, 'ending'), tCan = cue(p, 'can', 2, 'ending');
  const tHome = Math.min(T - 3.0, tCan + 0.6);                     // settle on the opening frame

  // ---- the bit: a quick fresh cut, lift; hover by the coin; back into the guide for the corners; home ----
  const HOVER = 0.55, HIGH = 1.0, UP = 2.6;
  const tD0 = 0.35, tTouch = 0.95, tCut1 = Math.min(2.25, tAlmost - 0.7), tUp1 = tCut1 + 0.55;
  const tIn0 = tCorners - 1.4, tIn1 = tCorners - 0.2, tOut0 = tHome - 1.4;
  let yb = HOVER;
  if (t > tD0) yb = HOVER - HOVER * smooth((t - tD0) / (tTouch - tD0));
  if (t > tTouch) yb = -DEPTH * Math.pow(Math.min(1, (t - tTouch) / (tCut1 - tTouch)), 0.9);
  if (t > tCut1) yb = -DEPTH + (UP + DEPTH) * smooth((t - tCut1) / (tUp1 - tCut1 + 0.4));        // out of frame for the corner
  if (t > tWith - 0.6) yb = UP + (HIGH - UP) * smooth((t - (tWith - 0.6)) / 1.4);                 // down beside the coin
  if (t > tIn0) yb = HIGH + (PLATE_T + 0.15 - L - HIGH) * smooth((t - tIn0) / (tIn1 - tIn0));
  if (t > tOut0) yb = PLATE_T + 0.15 - L + (HOVER - (PLATE_T + 0.15 - L)) * smooth((t - tOut0) / (tHome - tOut0));
  const depth = t < tCut1 ? Math.max(0, -yb) : DEPTH;
  const hot = t < tTouch ? 0 : t < tCut1 ? 0.9 : 0.9 * Math.exp(-(t - tCut1) / 1.4);

  // ---- spin: clockwise; stops at tHome on a whole number of 120° steps (vertex up, as in the hook's frame 0) ----
  const W1 = -TAU * 1.05;
  const omega = (s: number) => W1 * (smooth((s - 0.05) / 0.5) - smooth((s - (tHome - 2.2)) / 2.2));
  const P3 = TAU / 3, rawT = integrate(omega, tHome), kS = (Math.round(rawT / P3) * P3) / rawT;
  const theta = kS * integrate(omega, Math.min(t, tHome));
  const inGuide = smooth((PLATE_T + 0.06 - yb) / 0.12);
  const [gx, gy] = centre(theta);
  const bitPos = new THREE.Vector3(gx * inGuide, yb, -gy * inGuide);

  const chips = useChips(110, tTouch + 0.05, tCut1, 33);
  setChips(chips, t);

  // ---- camera ----
  const hero = orbitCam(new THREE.Vector3(0, 0.6, 0), 3.1, -58 * DEG, 13 * DEG, 34);          // = the hook's frame 0
  const c1 = orbitCam(new THREE.Vector3(0, 0.02, 0), 3.2, -38 * DEG, 30 * DEG, 34);
  const inside = (a: number) => orbitCam(new THREE.Vector3(0.43, -0.16, -0.43), 1.05, (135 + a) * DEG, 55 * DEG, 34);
  const corner = (a: number) => orbitCam(new THREE.Vector3(0.32, 0.08, -0.32), 2.4, (-45 + a) * DEG, 50 * DEG, 34);
  const wide = orbitCam(new THREE.Vector3(0.55, 0.75, -0.1), 4.0, (-30 + 8 * ramp(t, tWith, tCorners)) * DEG, 24 * DEG, 34);
  let cam = mixCam(hero, c1, smooth((t - 0.25) / 1.0));
  cam = mixCam(cam, inside(-8 + 10 * ramp(t, tAlmost, tWith)), smooth((t - (tAlmost - 0.45)) / 1.0));
  cam = mixCam(cam, wide, smooth((t - (tWith - 0.2)) / 1.4));
  cam = mixCam(cam, corner(6 + 8 * ramp(t, tCorners, tHome)), smooth((t - (tCorners - 0.9)) / 1.2));
  cam = mixCam(cam, hero, smooth((t - (tHome - 1.6)) / 1.6));

  // ---- the coin (pale gold) beside the bit, same width ----
  const coinO = win(t, tWide - 0.3, tCorners - 0.3, 0.5);
  const coinPos = new THREE.Vector3(1.55, HIGH + 0.25 + 0.03 * Math.sin(t * 1.4), -0.15);

  const slvO = Math.max(0.62 * win(t, tAlmost - 0.2, tWith + 0.3, 0.4), 0.45 * win(t, tCorners - 0.2, tHome - 0.6, 0.4));
  const pct = win(t, tNinety - 0.1, tWith + 1.6, 0.4);

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} shadows
                          gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.98}}>
        <SceneBg tex={bg} />
        <Env intensity={0.5} />
        <Rig cam={cam} />
        <Lights P={P} />
        <Workshop M={M} P={P} depth={depth} hot={hot} />
        <Slivers color={P.ROSE} o={slvO} depth={DEPTH} which={[[1, 1]]} />
        <Bit M={M} P={P} pos={bitPos} theta={theta} />
        <Chuck M={M} y={yb + L + SHANK_L - 0.25} off={new THREE.Vector3(bitPos.x, 0, bitPos.z)} />
        <primitive object={chips.mesh} />
        <Sparks t={t} t0={tTouch + 0.05} t1={tCut1} color={P.AMBER} seed={4} n={24} />
        {coinO > 0.01 && <group position={coinPos}>
          <mesh castShadow><cylinderGeometry args={[0.5, 0.5, 0.07, 128]} />
            <meshPhysicalMaterial color={'#D9B25E'} metalness={1} roughness={0.3} clearcoat={0.5} clearcoatRoughness={0.25} transparent opacity={coinO} /></mesh>
          <mesh position={[0, 0.036, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.43, 0.45, 96]} />
            <meshStandardMaterial color={'#B8893F'} metalness={1} roughness={0.35} transparent opacity={coinO} /></mesh>
        </group>}
        <Glow pos={coinPos} scale={1.5} color={P.ICE} opacity={0.18 * coinO} />
        <Glow pos={new THREE.Vector3(0.5, -0.1, -0.5)} scale={0.5} color={P.ROSE} opacity={0.5 * slvO} />
      </ThreeCanvas>}
      <Question words={['Can', 'a', 'drill', 'make', 'a', 'square', 'hole?']} times={qT} t={t} o={win(t, qT[0] - 0.1, tAlmost + 0.4, 0.4)} P={P} u={u} />
      {pct > 0.01 && <div style={{position: 'absolute', left: 80 * u, top: 70 * u, opacity: pct, fontFamily: FONT, textShadow: '0 4px 30px rgba(0,0,0,0.9)'}}>
        <div style={{fontSize: 130 * u, color: P.AMBER, lineHeight: 1}}>98.8%</div>
        <div style={{fontSize: 34 * u, color: P.INK, letterSpacing: 4 * u, marginTop: 8 * u}}>OF THE SQUARE IS CUT</div>
        <div style={{fontSize: 30 * u, color: P.ROSE, letterSpacing: 3 * u, marginTop: 6 * u}}>THE REST: FOUR TINY CORNERS</div>
      </div>}
      <Note text="SLOWED DOWN" o={0.85 * win(t, 0.3, tHome - 0.5, 0.4)} P={P} u={u} />
    </AbsoluteFill>
  );
};
