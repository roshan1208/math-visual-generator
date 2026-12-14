/** square_drill hook (0 -> "promise: shape").
 * Frame 0: the bit close up, hovering over its guide plate, a soft "?" beside it. The question types itself on the
 * spoken words. "Every drill spins": it spins up. "cuts a circle": a faint ghost circle (what you'd expect). "So watch
 * this one": a glide to a 3/4 view, the plunge, chips. "leaves a square": the bit lifts out, the camera looks into the
 * clean square hole (exact swept outline), the walls glint on "Four straight sides". Then it hovers, turning, and the
 * camera goes straight top-down onto its end face, which glows AMBER: the last frame matches the Manim frame
 * (Reuleaux outline centred, 432 px wide, a vertex up). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Rig, ShotProps, cue, orbitCam, ramp, useT, win} from '../lib';
import {Bit, Chuck, DEPTH, Env, FONT, Glow, L, Lights, Note, PLATE_T, Question, SHANK_L, SceneBg, Sparks, TAU, Workshop,
  bump, centre, integrate, mixCam, pal, setChips, smooth, topCam, useBg, useChips, useMats} from './square_drill_common';

export const SquareDrillHook: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const T = p.dur;
  const bg = useBg();
  const M = useMats(P);

  // ---- cues ----
  const qT = [cue(p, 'Can', 1, 'hook'), cue(p, 'a', 1, 'hook'), cue(p, 'drill', 1, 'hook'), cue(p, 'make', 1, 'hook'),
              cue(p, 'a', 2, 'hook'), cue(p, 'square', 1, 'hook'), cue(p, 'hole', 1, 'hook')];
  const tEvery = cue(p, 'Every', 1, 'hook'), tCuts = cue(p, 'cuts', 1, 'hook'), tSo = cue(p, 'So', 1, 'hook');
  const tSquare = cue(p, 'square', 1, 'reveal'), tFour = cue(p, 'Four', 1, 'reveal'), tSides = cue(p, 'sides', 1, 'reveal');
  const tFrom = cue(p, 'from', 1, 'reveal');
  const tPromise = p.sections.promise ?? T - 1;

  // ---- the bit's height (bottom face) and the cut ----
  const tDown = tSo + 0.6, tTouch = tDown + 1.0, tCutEnd = tSquare - 1.25, tLift0 = tCutEnd + 0.1, tLift1 = tSquare - 0.15;
  const HOVER = 0.55, HIGH = 1.45, SETTLE = 0.95;
  let yb = HOVER + 0.03 * Math.sin(t * 1.3);
  if (t > tDown) yb = HOVER - (HOVER - 0) * smooth((t - tDown) / (tTouch - tDown));
  if (t > tTouch) yb = -DEPTH * Math.pow(clamp((t - tTouch) / (tCutEnd - tTouch)), 0.9);
  if (t > tLift0) yb = -DEPTH + (HIGH + DEPTH) * smooth((t - tLift0) / (tLift1 - tLift0));
  if (t > tLift1) yb = HIGH + (SETTLE - HIGH) * smooth((t - tFrom + 1.2) / 1.6);
  const depth = t < tLift0 ? Math.max(0, -yb) : DEPTH;
  const hot = t < tTouch ? 0 : t < tLift0 ? 0.9 : 0.9 * Math.exp(-(t - tLift0) / 1.6);

  // ---- spin: clockwise seen from above; it stops with a vertex straight up at the last frame ----
  const W1 = -TAU * 1.05;
  const omega = (s: number) => W1 * (smooth((s - tEvery) / 1.1) - (s > tPromise - 1.6 ? smooth((s - (tPromise - 1.6)) / (T - 0.1 - (tPromise - 1.6))) : 0));
  // scale the speed a hair so the whole shot turns a whole number of 120° steps: θ(0) = 0 and θ(T) ≡ 0 (vertex up)
  const P3 = TAU / 3, rawT = integrate(omega, T), kS = (Math.round(rawT / P3) * P3) / rawT;
  const theta = kS * integrate(omega, t);

  // in the guide, the centre follows the exact constant-width position; out of it, the spindle axis
  const inGuide = smooth((PLATE_T + 0.06 - yb) / 0.12);
  const [gx, gy] = centre(theta);
  const bitPos = new THREE.Vector3(gx * inGuide, yb, -gy * inGuide);

  // ---- chips + sparks ----
  const chips = useChips(150, tTouch + 0.1, tCutEnd, 21);

  // ---- camera ----
  const look0 = new THREE.Vector3(0, 0.6, 0);
  const c0 = orbitCam(look0, 3.1 - 0.35 * ramp(t, 0, tSo), (-58 + 7 * ramp(t, 0, tSo)) * DEG, 13 * DEG, 34);
  const c1 = orbitCam(new THREE.Vector3(0, 0.02, 0), 3.35 - 0.3 * ramp(t, tSo, tCutEnd), (-42 + 12 * ramp(t, tSo, tCutEnd)) * DEG, 29 * DEG, 34);
  const c2 = orbitCam(new THREE.Vector3(0, -0.16, 0.02), 2.25, (-26 + 8 * ramp(t, tSquare, tFrom)) * DEG, 63 * DEG, 36);
  const c3 = orbitCam(new THREE.Vector3(0, 0.55, 0), 3.7, (-20 + 6 * ramp(t, tFrom, tPromise)) * DEG, 36 * DEG, 34);
  const c4 = topCam(0, 0, SETTLE + L + 0.004, 432, 10, 1080);
  const tTop = Math.max(tFrom + 1.0, tPromise - 1.7);
  let cam = c0;
  cam = mixCam(cam, c1, smooth((t - tSo) / 1.6));
  cam = mixCam(cam, c2, smooth((t - (tLift0 + 0.15)) / 1.3));
  cam = mixCam(cam, c3, smooth((t - (tFrom - 0.2)) / 1.4));
  cam = mixCam(cam, c4, Math.pow(smooth((t - tTop) / Math.max(0.6, T - 0.9 - tTop)), 1.1));  // settled before the dissolve

  // ---- end: everything but the outline dims to the backdrop ----
  const endK = smooth((t - (T - 1.3)) / 1.15);
  const fadeAll = 1 - endK;
  setChips(chips, t, fadeAll);
  const outline = smooth((t - (tPromise - 0.4)) / 0.7);

  // ---- overlays ----
  const qO = win(t, qT[0] - 0.1, tSquare + 0.8, 0.5);
  const qmark = 1 - smooth((t - (qT[0] - 0.2)) / 0.6);
  const qp = {x: p.width * 0.75, y: p.height * 0.4, vis: true};
  const ghost = win(t, tCuts - 0.15, tTouch + 0.3, 0.45) * 0.55;
  const ring = t > tSquare - 0.05 ? Math.exp(-(t - tSquare) / 0.5) : 0;
  const ringR = 0.75 + 1.1 * (1 - Math.exp(-Math.max(0, t - tSquare) / 0.35));
  const wallT = [tFour, (tFour + tSides) / 2, tSides, tSides + 0.32];
  const walls: [number, number, number][] = [[0, 0.5, 0], [0.5, 0, Math.PI / 2], [0, -0.5, Math.PI], [-0.5, 0, -Math.PI / 2]];
  const slowed = win(t, tEvery + 0.6, tTop + 0.4, 0.4) * 0.85;

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} shadows
                          gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.98}}>
        <SceneBg tex={bg} />
        <Env intensity={0.5} />
        <Rig cam={cam} />
        <Lights P={P} key_={fadeAll} rim={fadeAll} />
        <Workshop M={M} P={P} depth={depth} hot={hot} o={fadeAll} />
        <Bit M={M} P={P} pos={bitPos} theta={theta} o={lerpN(1, 0.08, endK)} shankO={1 - smooth((t - tTop) / 0.8)} edges={0.5 * bump(t, tFrom + 0.5, 0.6)} outline={outline} />
        <Chuck M={M} y={yb + L + SHANK_L - 0.25} off={new THREE.Vector3(bitPos.x, 0, bitPos.z)} o={1 - smooth((t - tTop + 0.3) / 0.7)} />
        <primitive object={chips.mesh} />
        <Sparks t={t} t0={tTouch + 0.1} t1={tCutEnd} color={P.AMBER} />
        {/* the circle a normal drill would cut */}
        {ghost > 0.01 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, PLATE_T + 0.004, 0]} renderOrder={25}>
          <ringGeometry args={[0.487, 0.5, 128]} />
          <meshBasicMaterial color={P.DIM} transparent opacity={ghost} depthWrite={false} />
        </mesh>}
        {/* the hit: a soft ring on "square" */}
        {ring > 0.01 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, PLATE_T + 0.006, 0]} renderOrder={26}>
          <ringGeometry args={[ringR, ringR + 0.03, 128]} />
          <meshBasicMaterial color={P.AMBER} transparent opacity={0.8 * ring} depthWrite={false} blending={THREE.AdditiveBlending} />
        </mesh>}
        <Glow pos={new THREE.Vector3(0, -0.1, 0)} scale={2.2} color={P.AMBER} opacity={0.45 * ring} />
        {/* "Four straight sides": the walls glint one by one */}
        {walls.map(([x, y, rot], i) => { const g = 0.55 * bump(t, wallT[i], 0.22) + 0.1 * smooth((t - wallT[i]) / 0.3) * (1 - smooth((t - tFrom) / 1.0));
          return g > 0.01 && (
            <mesh key={i} position={[x * 0.992, (PLATE_T - DEPTH) / 2, -y * 0.992]} rotation={[0, rot, 0]} renderOrder={27}>
              <planeGeometry args={[0.78, DEPTH + PLATE_T - 0.02]} />
              <meshBasicMaterial color={P.AMBER} transparent opacity={g} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
            </mesh>); })}
        <Glow pos={bitPos.clone().add(new THREE.Vector3(0, L + 0.02, 0))} scale={1.6} color={P.AMBER} opacity={0.22 * outline * (1 - endK * 0.5)} />
      </ThreeCanvas>}
      {qmark > 0.01 && qp.vis && <div style={{position: 'absolute', left: qp.x, top: qp.y, transform: 'translate(-50%,-50%)', opacity: qmark,
        fontFamily: FONT, fontSize: 230 * u, color: P.AMBER, textShadow: `0 0 40px ${P.AMBER}, 0 0 90px rgba(255,138,61,0.55)`}}>?</div>}
      <Question words={['Can', 'a', 'drill', 'make', 'a', 'square', 'hole?']} times={qT} t={t} o={qO} P={P} u={u} />
      <Note text="SLOWED DOWN" o={slowed} P={P} u={u} />
    </AbsoluteFill>
  );
};

const clamp = (x: number) => Math.min(1, Math.max(0, x));
const lerpN = (a: number, b: number, k: number) => a + (b - a) * k;
