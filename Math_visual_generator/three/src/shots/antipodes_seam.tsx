/** antipodes shot 4 ("seam" → "level"): the line of places matching their antipode draws itself; three skewer paths cross
 * it; it can't fit in one half of the globe; the camera travels round it; then the skewer slides along it — temperatures
 * always equal, pressures differ, "?" through the pause, the pressures have swapped. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT} from '../lib';
import {Card, Cards, Chip, Earth, Glow, Lights, Note, Pin, R, SEAM, SceneBg, Skewer, SurfRing, Tube, WALK, breathe, bumpAt, camLight, circleRoots,
  ez, fP, fT, fade, fmtP, fmtT, geo, geoPts, greatCircle, kf, poseAt, poseCam, sideView, tip, useBg, useLand} from './antipodes_common';

const SEAM_PTS = geoPts(SEAM, R * 1.01);
const PATH = WALK.path.map(([la, lo]) => geo(la, lo));
const PATH_N = geoPts(WALK.path, R * 1.016), PATH_F = PATH.map((u) => u.clone().negate().multiplyScalar(R * 1.016));
const along = (f: number) => {
  const x = Math.max(0, Math.min(PATH.length - 1, f)), i = Math.min(PATH.length - 2, Math.floor(x));
  return PATH[i].clone().lerp(PATH[i + 1], x - i).normalize();
};
/** Smoothed direction for the camera to follow (the path wiggles). */
const smooth = (f: number, w = 45) => {
  const v = new THREE.Vector3();
  for (let k = -w; k <= w; k += 3) v.addScaledVector(along(f + k), 1 - Math.abs(k) / (w + 1));
  return v.normalize();
};

export const AntipodesSeam: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const land = useLand(), bg = useBg();
  const pal = p.palette, ink = pal.INK ?? '#F2E8F5', A = pal.AMBER ?? '#FF5FA8', ROSE = pal.ROSE ?? '#FF8E6B', ICE = pal.ICE ?? '#B49BFF',
    LIME = pal.LIME ?? '#8CE7C4', DIM = pal.DIM ?? '#9A87A6';
  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tLight = W('Light'), tAnti = W('antipode', 1, 'seam'), tEvery = W('every', 2, 'seam'), tThem = W('them'), tHalf = W('half'),
    tHere = W('Here'), tSnakes = W('snakes'), tWorld = W('world'), tLine2 = W('line', 2, 'seam'), tAnti2 = W('antipode', 2, 'seam'),
    tSlide = W('slide'), tWatch = W('watch'), tBegan = W('began'), tWhat = W('What'), tSwapped = W('swapped'), tHigher = W('Higher'),
    tNow2 = W('Now', 2, 'walk'), tEnd = p.dur;

  const N = PATH.length - 1;
  const f = N * ez(t, tSlide + 0.1, tBegan);
  const uN = along(f), uF = uN.clone().negate();
  const x0 = PATH[0];

  // three skewer paths that must cross the line
  const testN = useMemo(() => [new THREE.Vector3(0.2, 1, 0.3), new THREE.Vector3(1, 0.25, -0.4), new THREE.Vector3(-0.3, 0.5, 1)].map((v) => v.normalize()), []);
  const tests = useMemo(() => testN.map((n) => { const g = greatCircle(n, R * 1.007, 240); return {...g, roots: circleRoots(g.a, g.b, 0, 480)}; }), [testN]);
  const capN = useMemo(() => new THREE.Vector3(0.35, 0.8, 0.5).normalize(), []);

  // camera
  const wide = {look: new THREE.Vector3(0, -0.2, 0), dist: 9.6, az: 35, el: 26, fov: 32};
  // look square-on at the cap's rim (view direction ⟂ capN), tilted a little toward the lit half
  const capV = capN.clone().cross(new THREE.Vector3(0.2, 0.1, 1).normalize()).normalize().multiplyScalar(Math.cos(0.35)).addScaledVector(capN, Math.sin(0.35)).normalize();
  const capPose = {look: new THREE.Vector3(0, -0.2, 0), dist: 9.6, az: Math.atan2(capV.z, capV.x) * 180 / Math.PI, el: Math.asin(capV.y) * 180 / Math.PI, fov: 32};
  const orbitA = {look: new THREE.Vector3(0, -0.2, 0), dist: 9.4, az: 215, el: 18, fov: 32};
  const pairPose = sideView(x0, 18, 8.7, 32, 6);
  let pose = poseAt(t, [[0, 0, wide], [tHalf - 0.8, tHalf + 1.2, capPose], [tSnakes - 0.6, tWorld + 0.8, orbitA], [tLine2 - 0.4, tAnti2 + 0.3, pairPose]]);
  if (t > tSlide) {
    const follow = sideView(smooth(f), 18, 8.7, 32, 6);
    const k = ez(t, tSlide, tSlide + 1.6);
    pose = k < 1 ? {...pairPose, ...follow, az: pose.az + (((follow.az - pose.az) % 360 + 540) % 360 - 180) * k, el: pose.el + (follow.el - pose.el) * k} : follow;
  }
  pose = breathe(pose, t, kf(t, [[0, 0.5], [tEnd - 2.2, 0.5], [tEnd - 1.1, 0]]));
  const cam = poseCam(pose);
  const key = camLight(cam);

  const seamDraw = ez(t, tLight + 0.1, tAnti + 0.8);
  const seamO = kf(t, [[0, 1], [tSlide, 1], [tSlide + 1.2, 0.55]]);
  const capA = fade(t, tHalf - 0.5, tHere + 0.4, 0.5);
  // the half sweeps round: whichever half you pick, the line runs out of it
  const capS = capN.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), (-35 + 75 * ez(t, tHalf - 0.3, tHere + 0.2)) * Math.PI / 180);
  const glass = fade(t, tLine2 - 0.2, tSlide + 0.2, 0.5) * 0.9;
  const pairO = fade(t, tLine2 - 0.1, tEnd + 2, 0.4);
  const walkO = fade(t, tSlide - 0.3, tEnd + 2, 0.4);

  // readouts
  const TN = fT(uN), TF = fT(uF), PN = fP(uN), PF = fP(uF);
  const q = t > tWhat - 0.1 && t < tSwapped;
  const pBig = t > tWatch - 0.2 ? 42 : 34;
  const level = Math.abs(PN - PF) < 0.35 ? 1 - Math.abs(PN - PF) / 0.35 : 0;
  const swapG = bumpAt(t, tSwapped, 1.2);
  const cards: Card[] = walkO > 0.01 ? [
    {at: tip(uN), side: 'left', color: ROSE, label: 'this end', o: walkO, glow: 0.4 * swapG,
      lines: [{text: fmtT(TN)}, {text: q ? '? hPa' : fmtP(PN), color: level > 0.05 ? A : LIME, size: pBig}]},
    {at: tip(uF), side: 'right', color: ICE, label: 'other end', o: walkO, glow: 0.4 * swapG,
      lines: [{text: fmtT(TF)}, {text: q ? '? hPa' : fmtP(PF), color: level > 0.05 ? A : LIME, size: pBig}]},
  ] : pairO > 0.01 ? [
    {at: tip(x0), side: 'left', color: ROSE, o: pairO, lines: [{text: fmtT(fT(x0))}]},
    {at: tip(x0.clone().negate()), side: 'right', color: ICE, o: pairO, lines: [{text: fmtT(fT(x0.clone().negate()))}]},
  ] : [];
  // "higher pressure": was at this end, now at the other end
  const hiK = ez(t, tNow2 - 0.3, tNow2 + 0.5);
  const hiAt = tip(uN).lerp(tip(uF), hiK);

  return (
    <AbsoluteFill>
      {land && bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <Lights sun={key} />
        <Earth land={land} pal={pal} skin={0.9} sun={key} glass={glass} iso={0.5 * walkO} cap={new THREE.Vector4(capS.x, capS.y, capS.z, capA)} />
        <Tube pts={SEAM_PTS} color={A} o={seamO} draw={seamDraw} r={0.0085} closed />
        {tests.map((g, i) => {
          const a = tEvery + i * 0.75, o = fade(t, a - 0.1, tThem + 1.2, 0.35);
          return o > 0.01 && (
            <React.Fragment key={i}>
              <Tube pts={g.pts} color={ink} o={0.8 * o} r={0.004} closed draw={ez(t, a - 0.1, a + 0.6)} />
              {g.roots.flatMap((u) => [u, u.clone().negate()]).map((u, j) => (
                <React.Fragment key={j}><Pin n={u} color={ink} size={1.6} o={o * fade(t, a + 0.5, tThem + 1.2, 0.3)} />
                  <SurfRing n={u} k={(t - a - 0.5) / 1.2} color={A} size={0.5} /></React.Fragment>
              ))}
            </React.Fragment>
          );
        })}
        {/* a place and its antipode, both on the line */}
        {pairO > 0.01 && walkO < 0.99 && <Skewer u={x0} pal={pal} o={pairO * (1 - walkO)} />}
        {walkO > 0.01 && <>
          <Tube pts={PATH_N} color={ROSE} o={0.9 * walkO} draw={f / N} r={0.0075} />
          <Tube pts={PATH_F} color={ICE} o={0.9 * walkO} draw={f / N} r={0.0075} />
          <Pin n={x0} color={ROSE} ghost o={walkO * fade(t, tSlide + 1.0, tEnd + 2, 0.5)} size={1.4} />
          <Pin n={x0.clone().negate()} color={ICE} ghost o={walkO * fade(t, tSlide + 1.0, tEnd + 2, 0.5)} size={1.4} />
          <Skewer u={uN} pal={pal} o={walkO} endGlow={1 + swapG} />
          <Glow pos={tip(uN)} scale={1.1 * level} color={A} opacity={0.8} depth={false} />
          <Glow pos={tip(uF)} scale={1.1 * level} color={A} opacity={0.8} depth={false} />
        </>}
      </ThreeCanvas>}
      <Cards cards={cards} cam={cam} width={p.width} height={p.height} ink={ink} occlude={glass < 0.5} />
      <Chip at={hiAt} cam={cam} width={p.width} height={p.height} text={hiK < 0.5 ? "pressure was higher here" : "now higher here"} color={LIME} o={fade(t, tHigher - 0.2, tEnd + 2, 0.4)}
        size={34} dx={hiK < 0.5 ? -170 : 40} dy={-150} />
      <Note width={p.width} ink={DIM} />
    </AbsoluteFill>
  );
};
