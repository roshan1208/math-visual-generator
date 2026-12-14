/** antipodes shot 3 ("anywhere" → "pressure"): the skewer's path tilts (over the poles, through Madrid), every great circle
 * shows its own matching pair; dozens of pairs all over the planet; the catch: "?" (no map), then the weather moves and
 * every pair drifts with it. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, rng, useT} from '../lib';
import {CITY, Chip, Earth, Lights, Note, Pin, R, SceneBg, Skewer, Tube, breathe, camLight, circleRoots, ez, fade, geo, greatCircle, kf,
  poseCam, useBg, useLand} from './antipodes_common';

const Yv = new THREE.Vector3(0, 1, 0);
const N_SWEEP = 12, N_ALL = 34;

export const AntipodesCircles: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const land = useLand(), bg = useBg();
  const pal = p.palette, ink = pal.INK ?? '#F2E8F5', A = pal.AMBER ?? '#FF5FA8', DIM = pal.DIM ?? '#9A87A6';
  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tTilt = W('Tilt'), tPoles = W('poles'), tMad = W('Madrid'), tEvery = W('every', 1, 'anywhere'), tPair = W('pair', 1, 'anywhere'),
    tMatches = W('matches', 1, 'anywhere'), tNever = W('never'), tWeather = W('weather', 1, 'catch'), tTreasure = W('treasure'), tEnd = p.dur;

  // the main path: equator -> tilted -> polar -> through Madrid
  const uMad = geo(CITY.madrid[0], CITY.madrid[1]);
  const nTilt = new THREE.Vector3(0, Math.cos(50 * Math.PI / 180), Math.sin(50 * Math.PI / 180));
  const nPole = new THREE.Vector3(0.6, 0, 0.8).normalize();
  const nMad = uMad.clone().cross(new THREE.Vector3(0.3, 0.45, -0.84).normalize()).normalize();
  const slerpN = (a: THREE.Vector3, b: THREE.Vector3, k: number) => {
    const q = new THREE.Quaternion().setFromUnitVectors(a, b); return a.clone().applyQuaternion(new THREE.Quaternion().slerp(q, k)).normalize();
  };
  let nMain = Yv.clone();
  nMain = slerpN(nMain, nTilt, ez(t, tTilt, tTilt + 2.0));
  nMain = slerpN(nMain, nPole, ez(t, tPoles - 0.4, tPoles + 0.9));
  nMain = slerpN(nMain, nMad, ez(t, tMad - 0.3, tMad + 1.0));

  const normals = useMemo(() => {
    const r = rng(33); const out: THREE.Vector3[] = [];
    for (let i = 0; i < N_ALL; i++) { const u = r() * 2 - 1, ph = r() * Math.PI * 2, s = Math.sqrt(1 - u * u); out.push(new THREE.Vector3(s * Math.cos(ph), u, s * Math.sin(ph))); }
    return out;
  }, []);
  const circles = useMemo(() => normals.map((n) => greatCircle(n, R * 1.006, 200)), [normals]);

  const drift = kf(t, [[0, 0], [tWeather - 0.2, 0], [tEnd - 1.0, 70]]);
  const qO = fade(t, tNever - 0.1, tWeather + 0.6, 0.5);
  const pinDim = 1 - 0.55 * fade(t, tNever - 0.1, tEnd + 2, 0.6);

  const main = greatCircle(nMain, R * 1.006, 240);
  const mainRoots = circleRoots(main.a, main.b, drift, 360);
  const mainO = fade(t, -1, tEnd + 2, 0.4);

  const shown = (i: number) => (i < N_SWEEP ? fade(t, tEvery - 0.2 + i * 0.24, tEnd + 2, 0.5) : fade(t, tMatches - 0.4 + (i - N_SWEEP) * 0.05, tEnd + 2, 0.5));
  const lineO = (i: number) => shown(i) * (i < N_SWEEP ? kf(t, [[0, 0.55], [tMatches, 0.55], [tMatches + 1.2, 0.16]]) : 0.16);
  const roots = circles.map((c, i) => (shown(i) > 0.01 ? circleRoots(c.a, c.b, drift, 180) : []));

  const az0 = 20, az = az0 + 55 * ez(t, 0, tEnd - 1.2);
  const el = kf(t, [[0, 24], [tPoles, 30], [tMatches, 22], [tEnd - 1.2, 18]]);
  const pose = breathe({look: new THREE.Vector3(0, -0.2, 0), dist: kf(t, [[0, 8.8], [tMatches, 9.8]]), az, el, fov: 32}, t, kf(t, [[0, 0.5], [tEnd - 2.2, 0.5], [tEnd - 1.1, 0]]));
  const cam = poseCam(pose);
  const key = camLight(cam);

  // "?" chips on the visible pins nearest the camera
  const camDir = cam.pos.clone().normalize();
  const allPins = roots.flatMap((rs) => rs.flatMap((u) => [u, u.clone().negate()]));
  const qPins = allPins.filter((u) => u.dot(camDir) > 0.45).slice(0, 7);

  return (
    <AbsoluteFill>
      {land && bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <Lights sun={key} />
        <Earth land={land} pal={pal} skin={0.95} sun={key} drift={drift} />
        <Tube pts={main.pts} color={ink} o={0.75 * mainO * kf(t, [[0, 1], [tMatches, 1], [tMatches + 1, 0.45]])} r={0.0045} closed />
        {mainRoots.map((u, i) => (
          <React.Fragment key={`m${i}`}>
            <Pin n={u} color={A} size={1.8} o={pinDim} /><Pin n={u.clone().negate()} color={A} size={1.8} o={pinDim} />
            <Skewer u={u} pal={pal} nearC={A} farC={A} o={0.85 * kf(t, [[0, 1], [tMatches, 1], [tMatches + 1, 0.3]])} endGlow={0.8} />
          </React.Fragment>
        ))}
        {circles.map((c, i) => shown(i) > 0.01 && <Tube key={`c${i}`} pts={c.pts} color={ink} o={lineO(i)} r={0.0028} closed core={false} />)}
        {roots.map((rs, i) => rs.map((u, j) => (
          <React.Fragment key={`r${i}_${j}`}>
            <Pin n={u} color={A} size={1.25} o={shown(i) * pinDim} /><Pin n={u.clone().negate()} color={A} size={1.25} o={shown(i) * pinDim} />
          </React.Fragment>
        )))}
      </ThreeCanvas>}
      <Chip at={uMad.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="Madrid" italic color={ink} o={fade(t, tMad - 0.2, tEvery, 0.4)} size={34} />
      {qPins.map((u, i) => <Chip key={i} at={u.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="?" color={ink} o={qO} size={58} dx={8} dy={-40} />)}
      <Note width={p.width} ink={DIM} />
    </AbsoluteFill>
  );
};
