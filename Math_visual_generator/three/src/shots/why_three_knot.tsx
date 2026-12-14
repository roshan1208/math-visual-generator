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
import {Backdrop, DeepStars, Env, MONOF, Note, pal, smooth, useDeepStars} from './why_three_common';
import DATA from './data/why_three_knot.json';

type KD = {marks: Record<string, number>; frames: number[][][]};
const K = DATA as unknown as KD;
const NN = K.frames[0].length;
const TUBE_R = 0.16;
const STAGE_Y = -1.55;                       // the stage under the knot (the knot spans y in about -0.7..0.5)
const COPPER = '#D0702E';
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

/** The rope: a closed tube, coloured by w (copper at w = 0 -> glowing lime up in the 4th direction), with a faint
 *  helical lay so its twist and depth read as a real rope. */
const smoothK = (x: number) => { const a = Math.min(1, Math.max(0, x)); return a * a * (3 - 2 * a); };
const tubeOf = (pts: THREE.Vector3[], ws: number[], base: THREE.Color, lime: THREE.Color) => {
  const curve = new THREE.CatmullRomCurve3(pts, true, 'centripetal');
  const TS = 640, RS = 20;
  const g = new THREE.TubeGeometry(curve, TS, TUBE_R, RS, true);
  const col = new Float32Array(g.getAttribute('position').count * 3), c = new THREE.Color();
  const L = curve.getLength();
  for (let i = 0; i <= TS; i++) {
    const s = (i / TS) * ws.length, a = Math.floor(s) % ws.length, b = (a + 1) % ws.length, f = s - Math.floor(s);
    const w = ws[a] + (ws[b] - ws[a]) * f, k = smoothK(w / 0.6);
    c.copy(base).lerp(lime, k).multiplyScalar(1 + 0.35 * k);   // lifted strands glow a little
    for (let j = 0; j <= RS; j++) {
      const lay = 0.86 + 0.14 * Math.cos((j / RS) * Math.PI * 2 * 3 + (i / TS) * L * 9);
      col.set([c.r * lay, c.g * lay, c.b * lay], (i * (RS + 1) + j) * 3);
    }
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
};

/** A radial alpha ramp: the stage is solid in the middle and dissolves into space at its edge. */
let _fade: THREE.Texture | null = null;
const fadeTex = () => {
  if (_fade) return _fade;
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, '#fff'); gr.addColorStop(0.55, '#fff'); gr.addColorStop(0.85, '#555'); gr.addColorStop(1, '#000');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _fade = new THREE.CanvasTexture(c); return _fade;
};

/** Faint machined rings on the stage: they catch the light and give the floor scale and perspective. */
const useRings = (color: string) => React.useMemo(() => {
  const grp = new THREE.Group();
  for (let k = 1; k <= 9; k++) {
    const r = k / 9, pts = Array.from({length: 241}, (_, i) => new THREE.Vector3(Math.cos(i / 240 * Math.PI * 2) * r, 0, Math.sin(i / 240 * Math.PI * 2) * r));
    const m = new THREE.LineBasicMaterial({color, transparent: true, opacity: 0.16 * (1 - 0.75 * r), depthWrite: false, blending: THREE.AdditiveBlending});
    grp.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), m));
  }
  return grp;
}, [color]);

const Lights: React.FC<{R: number; ice: string}> = ({R, ice}) => {
  const key = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#FFF1DC', 2.3);
    l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02; l.shadow.radius = 6;
    return l;
  }, []);
  const S = R * 1.4;
  key.position.set(R * 0.35, R * 2.6, R * 0.55); key.target.position.set(0, 0, 0);
  Object.assign(key.shadow.camera, {left: -S, right: S, top: S, bottom: -S, near: 0.1, far: R * 8});
  key.shadow.camera.updateProjectionMatrix();
  return (
    <>
      <primitive object={key} /><primitive object={key.target} />
      <directionalLight position={[-R * 1.2, R * 0.5, -R * 1.4]} intensity={2.2} color={ice} />
      <directionalLight position={[R, R * 0.2, R * 1.2]} intensity={0.35} color={'#FFD9B0'} />
      <ambientLight intensity={0.12} />
    </>
  );
};

export const WhyThreeKnot: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const stars = useDeepStars(2600, 40, 180, 11);
  const rings = useRings(P.ICE);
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
  const base = new THREE.Color(COPPER), lime = new THREE.Color(P.LIME).lerp(new THREE.Color('#62FF1E'), 0.45);

  // flat loop on the stage: a ring whose right strand is pushed left until it meets the left strand (blocked)
  const flatK = smooth((t - (tFlat + 0.6)) / Math.max(0.8, tBlock - tFlat - 0.6));
  const flatPts = Array.from({length: NN}, (_, i) => {
    const th = (i / NN) * Math.PI * 2, R = 2.2;
    let x = R * Math.cos(th);
    const y = R * Math.sin(th);
    const ang = Math.atan2(Math.sin(th), Math.cos(th)) / 0.42; const wnd = Math.exp(-(ang * ang));
    x -= (2 * R - 2 * TUBE_R - 0.02) * flatK * wnd;
    return new THREE.Vector3(x, STAGE_Y + TUBE_R + 0.005, -y);
  });
  const blockFx = Math.exp(-Math.max(0, t - tBlock - 0.2) / 0.35) * (t > tBlock - 0.2 ? 1 : 0);

  const showFlat = 1 - smooth((t - tThree) / 0.6);
  const show3 = smooth((t - tThree - 0.2) / 0.8);
  // a light cyclic smoothing pass: removes the simulation's contact jitter from the drawn tube (not from the physics)
  let pts = X.map(to3);
  for (let it = 0; it < 7; it++) pts = pts.map((v, i) => v.clone().multiplyScalar(0.5)
    .add(pts[(i + 1) % NN].clone().multiplyScalar(0.25)).add(pts[(i + NN - 1) % NN].clone().multiplyScalar(0.25)));
  // "In three, it can": the knot rises off the stage as the flat loop dissolves
  const rise = (1 - show3) * -0.9;
  pts = pts.map((v) => v.clone().add(new THREE.Vector3(0, rise, 0)));
  const ws = X.map((q) => q[3]);
  const flat = show3 <= 0.001;
  const geo = React.useMemo(() => tubeOf(flat ? flatPts : pts, flat ? flatPts.map(() => 0) : ws, base, lime),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [flat ? `f${flatK.toFixed(4)}` : `k${fr.toFixed(4)}${rise.toFixed(4)}`, P.LIME]);
  const ropeMat = React.useMemo(() => new THREE.MeshPhysicalMaterial({vertexColors: true, roughness: 0.34, metalness: 0.05,
    clearcoat: 1, clearcoatRoughness: 0.12, sheen: 0.4, sheenColor: new THREE.Color('#FFD2A0'), transparent: true}), []);
  ropeMat.opacity = flat ? showFlat : Math.max(show3, showFlat);
  ropeMat.depthWrite = ropeMat.opacity > 0.98;

  // framing: the rope's centre and reach; the stage grows with the opening ring and stays under it
  const cen = (flat ? flatPts : pts).reduce((a, v) => a.add(v), new THREE.Vector3()).multiplyScalar(1 / NN);
  let rad = 0, rad3 = 0, minY = 1e9;
  for (const v of (flat ? flatPts : pts)) { rad = Math.max(rad, Math.hypot(v.x - cen.x, v.z - cen.z)); rad3 = Math.max(rad3, v.distanceTo(cen)); minY = Math.min(minY, v.y); }
  const open = ramp(t, tUntied - 0.3, p.dur);
  const stageY = Math.min(STAGE_Y, minY - 0.85);
  const stageR = Math.max(6.2, rad * 1.55);

  // camera: oblique over the flat loop, then low around the knot with a slow orbit; rises to read the open ring
  const dist = Math.max(11.5, 4.1 * Math.max(rad, 2.6), 5.0 * rad3);
  const az = (-90 + 18 * ramp(t, 0, tThree) + 55 * ramp(t, tThree, p.dur)) * DEG;
  const el = (50 - 22 * smooth((t - tThree) / 1.6) + 16 * smooth((t - tUntied) / 3)) * DEG;
  const look = new THREE.Vector3(cen.x, flat ? stageY + 0.3 : cen.y - 0.25 + (stageY - cen.y) * 0.15, cen.z);
  const cam = orbitCam(look, dist, az, el, 36);
  const lightR = Math.max(6, rad * 1.3);

  // the strand that lifts: its highest node, for the tag
  let wi = 0; for (let i = 1; i < ws.length; i++) if (ws[i] > ws[wi]) wi = i;
  const lifted = flat ? 0 : ws[wi];

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <Backdrop />
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}} shadows>
        <Rig cam={cam} />
        <Env intensity={0.45} />
        <DeepStars pts={stars} o={0.9} u={u * 1.4} />
        <Lights R={lightR} ice={P.ICE} />
        <mesh geometry={geo} material={ropeMat} castShadow receiveShadow />
        {/* the stage: dark, slightly glossy, dissolving into space at its edge */}
        <group position={[cen.x * show3, stageY, cen.z * show3]}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <circleGeometry args={[stageR, 128]} />
            <meshPhysicalMaterial color={'#080C18'} roughness={0.78} metalness={0.0} clearcoat={0.25} clearcoatRoughness={0.55} envMapIntensity={0.18}
              alphaMap={fadeTex()} transparent depthWrite={false} />
          </mesh>
          <primitive object={rings} scale={[stageR * 0.92, 1, stageR * 0.92]} position={[0, 0.004, 0]} />
        </group>
        {lifted > 0.05 && <Glow pos={pts[wi]} scale={1.1 * Math.min(1, lifted)} color={P.LIME} opacity={0.28 * Math.min(1, lifted)} />}
        <Glow pos={new THREE.Vector3(-2.2 + 2 * TUBE_R, STAGE_Y + 0.25, 0)} scale={0.001 + 2.2 * blockFx} color={P.ROSE} opacity={0.85 * blockFx * showFlat} />
      </ThreeCanvas>
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={[
        {at: new THREE.Vector3(-1.2, STAGE_Y + 0.1, -3.7), text: "CAN'T PASS OVER", color: P.ROSE, o: showFlat * win(t, tBlock - 0.1, tThree + 0.2, 0.3)},
        {at: pts[Math.floor(NN * 0.15)].clone().add(new THREE.Vector3(0, 0.9, 0)), text: 'HOLDS', color: '#FFC56B', o: win(t, tHolds, tFourth, 0.3)},
        {at: pts[wi].clone().add(new THREE.Vector3(0, 1.3, 0)), text: 'UP IN THE 4TH DIRECTION', color: P.LIME, o: win(t, tLift + 0.6, tSet + 0.3, 0.4)},
        {at: cen.clone().add(new THREE.Vector3(0, 0.4, 0)), text: 'NOTHING CUT', color: P.AMBER, o: win(t, tUntied + 1.2, p.dur + 5, 0.5)},
      ]} />
      {/* the 4th-direction legend */}
      <div style={{position: 'absolute', left: 70 * u, top: 300 * u, opacity: win(t, tColour - 0.3, p.dur + 5, 0.5), fontFamily: MONOF, color: P.INK}}>
        <div style={{width: 26 * u, height: 260 * u, borderRadius: 13 * u, background: `linear-gradient(0deg, ${COPPER}, ${P.LIME})`,
                     boxShadow: `0 0 ${24 * u}px ${P.LIME}55`}} />
        <div style={{position: 'absolute', left: 44 * u, top: -6 * u, fontSize: 20 * u, letterSpacing: 2 * u, color: P.LIME, whiteSpace: 'nowrap'}}>UP</div>
        <div style={{position: 'absolute', left: 44 * u, top: 240 * u, fontSize: 20 * u, letterSpacing: 2 * u, color: COPPER, whiteSpace: 'nowrap'}}>0</div>
        <div style={{marginTop: 14 * u, fontSize: 19 * u, letterSpacing: 2.5 * u, color: P.DIM, whiteSpace: 'nowrap'}}>4TH DIRECTION</div>
      </div>
      <Note P={P} u={u} o={win(t, tThree + 0.5, p.dur + 5, 0.5)} lines={['SIMULATED ROPE:', 'IT NEVER PASSES THROUGH ITSELF', 'COLOUR = 4TH DIRECTION']} />
    </AbsoluteFill>
  );
};
