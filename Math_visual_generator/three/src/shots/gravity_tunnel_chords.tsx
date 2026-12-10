/** gravity_tunnel 4:27–5:21: any straight tunnel takes 42 minutes, and the satellite was the clock all along.
 * A glass Earth: London–Paris, then New York–Tokyo, Cairo–Cape Town and four more chords; every traveller is dropped
 * at once and all arrive together. Then the through-centre tunnel, a satellite skimming the surface (84 min a lap,
 * 42 for half), a light from the side, its shadow on the tunnel in step with you, and the edge-on view where the
 * circle becomes the bounce. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, Stars, cue, project, ramp, useStars, useT, win} from '../lib';
import {
  Backdrop, Bore, CITY, Cover, Curve, E, Earth, Glow, Label, Note, OrbitClock, Pin, Pose, R, RR, Satellite, Shock, TRIP, Timer, Traveller, Y,
  breathe, cityPt, clamp01, monotone, poseAt, poseCam, ringPt, useTex,
} from './gravity_tunnel_common';

const CHORDS: [string, string, string?, string?][] = [
  ['NewYork', 'Tokyo', 'NEW YORK', 'TOKYO'], ['Cairo', 'CapeTown', 'CAIRO', 'CAPE TOWN'],
  ['Sydney', 'Santiago'], ['Mumbai', 'Rio'], ['Reykjavik', 'Singapore'], ['LosAngeles', 'Nairobi'],
];

export const GravityTunnelChords: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const u = p.width / 1920, W = p.width, H = p.height;
  const pal = p.palette, LIME = pal.LIME ?? '#C6F432', ICE = pal.ICE ?? '#6FD3FF', INK = pal.INK ?? '#E6EAED';
  const c = (w: string, sec: string, k = 1) => cue(p, w, k, sec);
  const stars = useStars(1800, 300, 11);
  const land = useTex('gt_land.png');

  const tTop = c('Top', 'everywhere'), tSeven = c('seven', 'everywhere'), tSo = c('So', 'everywhere'), tNew = c('New', 'everywhere'),
    tCairo = c('Cairo', 'everywhere'), tTown = c('Town', 'everywhere'), tDrop = c('Drop', 'everywhere'), tTog = c('together', 'everywhere');
  const tNow = c('Now', 'satellite'), tSat = c('satellite', 'satellite'), tCirc = c('circles', 'satellite'), tEF = c('eighty-four', 'satellite'),
    tHalf = c('Half', 'satellite'), tFT = c('Forty-two', 'satellite'), tShine = c('Shine', 'satellite'), tShadow = c('shadow', 'satellite'),
    tStep = c('step', 'satellite');
  const tSeen = c('Seen', 'circle'), tFast = c('Fast', 'circle'), tEnds = c('ends', 'circle'), tOne = c('one', 'circle'), tWays = c('ways', 'circle');

  // ---- camera ----
  const lonP = cityPt(...CITY.London), parP = cityPt(...CITY.Paris);
  const midLP = lonP.clone().add(parP).normalize().multiplyScalar(R);
  const EUR: Pose = {look: midLP.clone(), dist: 0.78, az: 223.8, el: 24, fov: 40};
  const GLOBE: Pose = {look: new THREE.Vector3(0, -0.42, 0), dist: 6.7, az: 212, el: 22};
  const SIDE: Pose = {look: new THREE.Vector3(0.25, -0.5, -0.25), dist: 7.0, az: 377, el: 24};
  const EDGE: Pose = {look: new THREE.Vector3(0, -0.66, 0), dist: 49, az: 315, el: 0, fov: 7};
  const BACK: Pose = {look: new THREE.Vector3(0.25, -0.5, -0.25), dist: 7.0, az: 377, el: 22};
  const pose = poseAt(t, [[0, 0, EUR], [tSo - 0.4, tNew + 0.6, GLOBE], [tNow - 0.2, tSat - 0.2, SIDE], [tSeen - 0.2, tSeen + 2.6, EDGE],
    [tOne - 0.6, tWays + 0.3, BACK]]);
  const cam = poseCam(breathe(pose, t + 270, 0.8));

  // ---- shared clock for the city chords: everyone at the start at tDrop, everyone home at tTog ----
  const gm = (TRIP * (t - tDrop)) / (tTog - tDrop);
  const mCity = t < tDrop ? 0 : Math.min(gm, TRIP);
  const mLP = t < tDrop ? gm : mCity;
  const cityO = 1 - ramp(t, tNow, tNow + 1.0);
  const chordPt = (a: THREE.Vector3, b: THREE.Vector3, m: number) => {
    const mid = a.clone().add(b).multiplyScalar(0.5);
    return mid.clone().add(a.clone().sub(mid).multiplyScalar(Math.cos((Math.PI * m) / TRIP)));
  };
  const sag = (s: number) => lonP.clone().lerp(parP, s).normalize().multiplyScalar(R - 0.022 * Math.sin(Math.PI * s));
  const lpAt = (m: number) => sag((1 - Math.cos((Math.PI * m) / TRIP)) / 2);
  const lpPts = Array.from({length: 24}, (_, i) => sag(i / 23));
  const lpO = cityO * (1 - 0.55 * ramp(t, tNew - 0.5, tNew + 0.5));
  const chordT = [tNew - 0.1, tCairo - 0.1, tTown + 0.15, tTown + 0.35, tTown + 0.55, tTown + 0.75];
  const arriveAge = (t - tTog) / 0.9;

  // ---- satellite, polar tunnel, light ----
  const phi = monotone([[tSat - 0.4, 0], [tCirc, 0], [tCirc + 2.3, Math.PI * 2], [tHalf, Math.PI * 2], [tFT + 0.35, Math.PI * 3],
    [tShadow, Math.PI * 3], [tShadow + 0.6, Math.PI * 3 + 0.35], [p.dur, Math.PI * 3 + 0.35 + 1.45 * (p.dur - tShadow - 0.6)]])(t);
  const satO = win(t, tSat - 0.5, p.dur + 1, 0.5);
  const sp = ringPt(phi), stan = ringPt(phi + 0.01).sub(sp);
  const polarO = ramp(t, tNow + 0.2, tNow + 1.4);
  const ringO = ramp(t, tNow + 0.8, tSat);
  const halfArc = t < tHalf ? 0 : Math.min(Math.PI, phi - Math.PI * 2);
  const arcO = win(t, tHalf, tShadow + 1.5, 0.4);
  const lightO = ramp(t, tShine - 0.1, tShine + 1.2) * (1 - ramp(t, tSeen, tSeen + 1.2));
  const lapArc = t < tHalf ? Math.min(phi, Math.PI * 2) : 0, lapO = win(t, tCirc, tHalf + 0.2, 0.3);
  const shadowO = ramp(t, tShadow - 0.1, tShadow + 0.5);
  const travO = Math.max(ramp(t, tShine, tShine + 0.8), 0);
  const tp = new THREE.Vector3(0, RR * Math.cos(phi), 0);
  const trail = Array.from({length: 14}, (_, i) => {
    const ph2 = phi - (i + 1) * 0.03 * Math.min(1, Math.max(0, (t - tShadow) * 2));
    return new THREE.Vector3(0, RR * Math.cos(ph2), 0);
  });
  const stepPulse = t > tStep ? Math.exp(-(t - tStep) * 3) : 0;
  const rays = [-1.2, -0.6, 0, 0.6, 1.2];

  const scr = (v: THREE.Vector3) => project(v, cam, W, H);
  const tpS = scr(tp);
  const timerPos = {x: 1560 * u, y: 330 * u};

  return (
    <AbsoluteFill style={{background: pal.BG ?? '#101418'}}>
      <Backdrop />
      {land && <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true}} flat linear={false}>
        <Rig cam={cam} />
        <Stars geo={stars} opacity={0.35} />
        <Earth land={land} pal={pal} cut={0} glass={1} />
        {/* London – Paris (depth exaggerated) */}
        {lpO > 0.01 && <>
          <Curve pts={lpPts} color={LIME} o={lpO} r={0.0017} xray />
          <Traveller pos={lpAt(mLP)} color={LIME} o={lpO} s={0.32} trail={[1, 2, 3, 4, 5, 6].map((k) => lpAt(mLP - k * 0.9))} />
        </>}
        {/* the city chords */}
        {CHORDS.map(([a, b], i) => {
          const A = cityPt(...CITY[a]), B = cityPt(...CITY[b]);
          const d = ramp(t, chordT[i], chordT[i] + 0.8), o = cityO * (i < 2 ? 1 : 0.8);
          if (d <= 0 || o <= 0.01) return null;
          const pos = chordPt(A, B, mCity);
          return (
            <group key={i}>
              <Bore a={A} b={B} draw={d} color={LIME} core={INK} glow={0.8} o={o} r={0.0055} />
              <Glow pos={A} scale={0.12} color={INK} opacity={0.8 * o} />
              <Glow pos={B} scale={0.12} color={INK} opacity={0.8 * o * (d > 0.98 ? 1 : 0)} />
              <Traveller pos={pos} color={LIME} o={o * ramp(t, chordT[i] + 0.5, chordT[i] + 0.9)} s={0.9}
                trail={t > tDrop ? [1, 2, 3, 4, 5, 6, 7, 8].map((k) => chordPt(A, B, Math.max(0, mCity - k * 0.7))) : []} />
              {arriveAge > 0 && arriveAge < 1 && <Glow pos={B} scale={0.7 * (1 - arriveAge)} color={LIME} opacity={(1 - arriveAge) * o} />}
            </group>
          );
        })}
        {/* the through-centre tunnel, the orbit, the light, the shadow */}
        <Bore a={new THREE.Vector3(0, RR, 0)} b={new THREE.Vector3(0, -RR, 0)} draw={polarO} glow={1} color={LIME} o={polarO} r={0.0065} />
        <OrbitClock pal={pal} th={halfArc} o={ringO} arcO={arcO} marker={0} ticks={0.6} ringO={0.7} />
        <OrbitClock pal={pal} th={lapArc} o={ringO} arcO={lapO} marker={0} ticks={0} arcColor={ICE} ringO={0} />
        <Satellite pos={sp} tangent={stan} color={ICE} o={satO} s={2.1} />
        {lightO > 0 && rays.map((y, i) => (
          <Bore key={i} a={E.clone().multiplyScalar(-3.4).add(new THREE.Vector3(0, y, 0))} b={new THREE.Vector3(0, y, 0)} draw={lightO}
            color={ICE} core={ICE} o={0.16 * lightO} r={0.003} />))}
        {lightO > 0 && <Glow pos={E.clone().multiplyScalar(-3.6)} scale={2.4} color={ICE} opacity={0.35 * lightO} />}
        {shadowO > 0 && <>
          <Bore a={sp} b={new THREE.Vector3(0, sp.y, 0)} color={ICE} core={ICE} glow={0.6} o={0.75 * shadowO} r={0.0035} xray />
          <Glow pos={new THREE.Vector3(0, sp.y, 0)} scale={0.3} color={ICE} opacity={0.75 * shadowO} />
        </>}
        <Traveller pos={tp} trail={trail} color={LIME} o={travO} s={1 + 0.5 * stepPulse} />
      </ThreeCanvas>}

      {/* ---------- HUD ---------- */}
      <Label x={timerPos.x} y={330 * u} text="≈ 770 KM/H" sub="TOP SPEED UNDER THE CHANNEL" color={LIME} size={72 * u} align="center"
        o={win(t, tSeven - 0.2, tSo + 0.3, 0.4)} />
      <Note text="DEPTH EXAGGERATED · NOT TO SCALE" pal={pal} o={win(t, -1, tSo, 0.4)} width={W} />
      <Note text="NOT TO SCALE · TIME SPED UP · NO AIR" pal={pal} o={ramp(t, tSo, tSo + 0.5) * (1 - ramp(t, p.dur - 0.5, p.dur))} width={W} />
      {CHORDS.slice(0, 2).map(([a, b, la, lb], i) => {
        const A = cityPt(...CITY[a]), B = cityPt(...CITY[b]);
        const o = cityO * ramp(t, chordT[i], chordT[i] + 0.4) * (1 - ramp(t, tDrop + 0.5, tDrop + 1.2));
        const sa = scr(A).x < scr(B).x;
        return (
          <React.Fragment key={i}>
            <Pin at={A} cam={cam} w={W} h={H} text={la!} color={INK} o={o} side={sa ? 'left' : 'right'} size={28 * u} />
            <Pin at={B} cam={cam} w={W} h={H} text={lb!} color={INK} o={o} side={sa ? 'right' : 'left'} size={28 * u} />
          </React.Fragment>
        );
      })}
      <Timer x={timerPos.x} y={timerPos.y} m={mCity} pal={pal} size={110 * u} o={win(t, tDrop - 0.3, tNow + 0.4, 0.4)} caption="EVERY TRIP"
        flash={t >= tTog ? Math.exp(-(t - tTog) * 3) : 0} />
      <Label x={timerPos.x} y={470 * u} text="ALL ARRIVE TOGETHER" color={INK} size={30 * u} align="center" o={win(t, tTog - 0.05, tNow + 0.3, 0.3)} />
      {CHORDS.map(([a, b], i) => { const q = scr(cityPt(...CITY[b])); return <Shock key={i} x={q.x} y={q.y} age={arriveAge} color={LIME} reach={110 * u} />; })}

      <Pin at={ringPt(Math.PI / 2)} cam={cam} w={W} h={H} text="84 MIN" sub="ONE LAP" color={ICE} o={win(t, tEF - 0.2, tHalf + 0.2, 0.3)} side="right" size={34 * u} />
      <Pin at={ringPt(Math.PI * 0.72)} cam={cam} w={W} h={H} text="HALF A LAP: 42 MIN" color={LIME} o={win(t, tFT - 0.1, tShadow - 0.3, 0.3)} side="right" size={34 * u} />
      <Pin at={new THREE.Vector3(0, sp.y, 0)} cam={cam} w={W} h={H} text="ITS SHADOW = YOU" color={LIME} o={win(t, tShadow + 0.4, tSeen - 0.1, 0.4)} side="right" size={30 * u} />
      <Shock x={tpS.x} y={tpS.y} age={(t - tStep) / 0.8} color={LIME} reach={120 * u} />
      <Label x={W / 2 + 120 * u} y={scr(new THREE.Vector3(0, -0.08, 0)).y} text="FAST" color={LIME} size={40 * u} o={win(t, tFast - 0.1, tOne - 0.4, 0.3)} />
      <Label x={W / 2 + 120 * u} y={scr(new THREE.Vector3(0, RR * 0.93, 0)).y} text="SLOW" color={INK} size={34 * u} o={win(t, tFast + 1.3, tOne - 0.4, 0.3)} />
      <Label x={W / 2 + 120 * u} y={scr(new THREE.Vector3(0, -RR * 0.93, 0)).y} text="SLOW" color={INK} size={34 * u} o={win(t, tFast + 1.3, tOne - 0.4, 0.3)} />
      <Label x={timerPos.x + 40 * u} y={220 * u} text="ONE MOTION" sub="SEEN TWO WAYS" color={LIME} size={56 * u} align="center" o={win(t, tOne - 0.2, p.dur - 0.6, 0.4)} />
      <Cover o={Math.max(1 - ramp(t, 0, 0.4), ramp(t, p.dur - 0.5, p.dur - 0.02))} />
    </AbsoluteFill>
  );
};
