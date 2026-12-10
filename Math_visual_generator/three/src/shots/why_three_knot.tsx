/** why_three "knot": a loop of string.
 * "flat sheet": a flat loop lies on a sheet; one strand is pushed across it and is blocked (it can't pass over).
 * "In three": the sheet goes, the trefoil (the simplest knot) hangs in space. "Pull it tight": the rope simulation
 *   (sim/knot_sim.py: fixed length, no part ever passes through another) shortens the loop; it clumps and holds.
 * "fourth direction ... colour": a legend appears; the rope's colour shows its position in the 4th direction w.
 * "Lift" / "Slide" / "Set": one strand rises in w (lime), slides across the other strand (nothing is in its way up
 *   there), and comes back down. "Untied": the same relaxation now opens the loop into a plain ring.
 * Frames of the simulation are mapped onto the narration's words; the physics between them is the simulation's. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Tags, cue, orbitCam, ramp, useT, win} from '../lib';
import {MONOF, Note, backdrop, backdropBlend, pal, smooth} from './why_three_common';
import DATA from './data/why_three_knot.json';

type KD = {marks: Record<string, number>; frames: number[][][]};
const K = DATA as unknown as KD;
const NN = K.frames[0].length;
const TUBE_R = 0.15;
const to3 = (q: number[]) => new THREE.Vector3(q[0], q[2], -q[1]);

const frameAt = (fr: number) => {
  const a = Math.max(0, Math.min(K.frames.length - 1, fr)), i = Math.floor(a), j = Math.min(i + 1, K.frames.length - 1), s = a - i;
  return K.frames[i].map((q, n) => q.map((v, d) => v + (K.frames[j][n][d] - v) * s));
};

/** Piecewise-linear map from shot time to simulation frame. */
const simFrame = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) {
    const [t0, f0] = keys[i - 1], [t1, f1] = keys[i];
    return f0 + (f1 - f0) * smooth((t - t0) / Math.max(1e-3, t1 - t0));
  }
  return keys[keys.length - 1][1];
};

const tubeOf = (pts: THREE.Vector3[], ws: number[], ink: THREE.Color, lime: THREE.Color) => {
  const curve = new THREE.CatmullRomCurve3(pts, true, 'centripetal');
  const TS = 520, RS = 14;
  const g = new THREE.TubeGeometry(curve, TS, TUBE_R, RS, true);
  const col = new Float32Array(g.getAttribute('position').count * 3), c = new THREE.Color();
  for (let i = 0; i <= TS; i++) {
    const s = (i / TS) * ws.length, a = Math.floor(s) % ws.length, b = (a + 1) % ws.length, f = s - Math.floor(s);
    const w = ws[a] + (ws[b] - ws[a]) * f;
    c.copy(ink).lerp(lime, Math.min(1, w / 1.1));
    for (let j = 0; j <= RS; j++) col.set([c.r, c.g, c.b], (i * (RS + 1) + j) * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
};

export const WhyThreeKnot: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'knot');
  const M = K.marks;
  const tFlat = c('sheet') - 0.4, tBlock = c('knotted') - 0.2, tThree = c('three') - 0.2;
  const tPull = c('Pull'), tHolds = c('holds');
  const tFourth = c('fourth'), tColour = c('colour');
  const tLift = c('Lift'), tSlide = c('Slide'), tWay = c('way'), tSet = c('Set'), tDown = c('down');
  const tUntied = c('Untied');
  const keys: [number, number][] = [
    [tPull - 0.1, 0], [tHolds + 0.3, M.tight], [tFourth - 0.2, M.tight], [tColour + 0.6, M.loose],
    [tLift - 0.1, M.loose], [tSlide - 0.1, M.lifted], [tWay + 0.2, M.slid], [tSet - 0.1, M.slid], [tDown + 0.5, M.down],
    [tUntied - 0.35, M.down], [p.dur, M.open],
  ];
  const fr = simFrame(t, keys);
  const X = frameAt(fr);
  const ink = new THREE.Color(P.INK).multiplyScalar(0.92), lime = new THREE.Color(P.LIME);

  // flat loop on the sheet: a ring whose right strand is pushed left until it meets the left strand (blocked)
  const flatK = smooth((t - (tFlat + 0.6)) / Math.max(0.8, tBlock - tFlat - 0.6));
  const flatPts = React.useMemo(() => Array.from({length: NN}, (_, i) => i), []).map((i) => {
    const th = (i / NN) * Math.PI * 2, R = 2.2;
    let x = R * Math.cos(th), y = R * Math.sin(th);
    const ang = Math.atan2(Math.sin(th), Math.cos(th)) / 0.42; const wnd = Math.exp(-(ang * ang));
    x -= (2 * R - 2 * TUBE_R - 0.02) * flatK * wnd;
    return new THREE.Vector3(x, TUBE_R, -y);
  });
  const blockFx = Math.exp(-Math.max(0, t - tBlock - 0.2) / 0.35) * (t > tBlock - 0.2 ? 1 : 0);

  const showFlat = 1 - smooth((t - tThree) / 0.6);
  const show3 = smooth((t - tThree - 0.2) / 0.8);
  const pts = X.map(to3), ws = X.map((q) => q[3]);
  const geo = tubeOf(show3 > 0.001 ? pts : flatPts, show3 > 0.001 ? ws : flatPts.map(() => 0), ink, lime);

  // camera: down on the sheet, then oblique around the knot; pull back as the ring opens
  let rad = 0; for (const v of pts) rad = Math.max(rad, Math.hypot(v.x, v.z));
  const open = ramp(t, tUntied - 0.3, p.dur);
  const dist = 10.5 + Math.max(0, rad - 3.2) * 2.3 * open;
  const az = (-90 + 25 * ramp(t, tThree, p.dur)) * DEG;
  const el = (78 - 46 * smooth((t - tThree) / 1.6)) * DEG;
  const cam = orbitCam(new THREE.Vector3(0, 0, 0), dist, az, el, 38);

  // the strand that lifts: its highest node, for the tag
  let wi = 0; for (let i = 1; i < ws.length; i++) if (ws[i] > ws[wi]) wi = i;
  const lifted = ws[wi];

  return (
    <AbsoluteFill style={{background: backdrop(P, p.width), backgroundBlendMode: backdropBlend}}>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <Rig cam={cam} />
        <ambientLight intensity={0.45} />
        <directionalLight position={[4, 8, 5]} intensity={2.0} />
        <directionalLight position={[-6, 2, -4]} intensity={0.7} color={P.ICE} />
        <mesh geometry={geo}>
          <meshStandardMaterial vertexColors roughness={0.5} metalness={0.05} emissive={P.LIME} emissiveIntensity={0.0} transparent
            opacity={Math.max(showFlat * (t < tThree + 0.6 ? 1 : 0), show3)} />
        </mesh>
        {showFlat > 0.01 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]}>
          <planeGeometry args={[9, 9]} /><meshStandardMaterial color={'#1B4A38'} transparent opacity={0.85 * showFlat} roughness={0.9} />
        </mesh>}
        {lifted > 0.05 && <Glow pos={pts[wi]} scale={1.6 * Math.min(1, lifted)} color={P.LIME} opacity={0.45 * Math.min(1, lifted)} />}
        <Glow pos={new THREE.Vector3(-2.2 + 2 * TUBE_R, 0.2, 0)} scale={0.001 + 1.8 * blockFx} color={P.ROSE} opacity={0.8 * blockFx * showFlat} />
      </ThreeCanvas>
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={[
        {at: new THREE.Vector3(-2.2, 0.5, -1.2), text: "CAN'T PASS OVER", color: P.ROSE, o: showFlat * win(t, tBlock - 0.1, tThree + 0.2, 0.3)},
        {at: pts[Math.floor(NN * 0.15)].clone().add(new THREE.Vector3(0, 0.4, 0)), text: 'HOLDS', color: P.AMBER, o: win(t, tHolds, tFourth, 0.3)},
        {at: pts[wi].clone().add(new THREE.Vector3(0, 0.45, 0)), text: 'UP IN THE 4TH DIRECTION', color: P.LIME, o: win(t, tLift + 0.6, tSet + 0.3, 0.4)},
        {at: pts[Math.floor(NN * 0.6)].clone().add(new THREE.Vector3(0, 0.4, 0)), text: 'NOTHING CUT', color: P.AMBER, o: win(t, tUntied + 1.2, p.dur + 5, 0.5)},
      ]} />
      {/* the 4th-direction legend */}
      <div style={{position: 'absolute', left: 70 * u, top: 300 * u, opacity: win(t, tColour - 0.3, p.dur + 5, 0.5), fontFamily: MONOF, color: P.INK}}>
        <div style={{width: 26 * u, height: 260 * u, borderRadius: 13 * u, background: `linear-gradient(0deg, ${P.INK}, ${P.LIME})`,
                     boxShadow: `0 0 ${24 * u}px ${P.LIME}55`}} />
        <div style={{position: 'absolute', left: 44 * u, top: -6 * u, fontSize: 20 * u, letterSpacing: 2 * u, color: P.LIME, whiteSpace: 'nowrap'}}>UP</div>
        <div style={{position: 'absolute', left: 44 * u, top: 240 * u, fontSize: 20 * u, letterSpacing: 2 * u, color: P.INK, whiteSpace: 'nowrap'}}>0</div>
        <div style={{marginTop: 14 * u, fontSize: 19 * u, letterSpacing: 2.5 * u, color: P.DIM, whiteSpace: 'nowrap'}}>4TH DIRECTION</div>
      </div>
      <Note P={P} u={u} o={win(t, tThree + 0.5, p.dur + 5, 0.5)} lines={['SIMULATED ROPE:', 'IT NEVER PASSES THROUGH ITSELF', 'COLOUR = 4TH DIRECTION']} />
    </AbsoluteFill>
  );
};
