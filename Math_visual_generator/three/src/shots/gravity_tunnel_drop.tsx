/** gravity_tunnel 0:00–1:46: the fall. Hook (timer races to 42:12), the Europe teaser (London–Paris, a satellite),
 * the tunnel set-up, the fall with a bullet-time freeze at the centre, the overshoot to the far side, the endless
 * swing, and the 7.9 km/s pass through the centre. One continuous camera in one world (see gravity_tunnel_common). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, Stars, cue, ramp, useStars, useT, win} from '../lib';
import {
  Arrow, Backdrop, Bore, Cover, Curve, Earth, Glow, Label, Note, OrbitClock, Pin, Pose, R, RR, Satellite, Shock, TRIP, Timer, Traveller, useTex,
  E, Y, breathe, cityPt, CITY, clamp01, lerp, monotone, poseAt, poseCam, theta, travY,
} from './gravity_tunnel_common';
import {project} from '../lib';

const WIDE: Pose = {look: new THREE.Vector3(0.3, -0.62, -0.3), dist: 8.1, az: 30, el: 24};
const CENTRE: Pose = {look: new THREE.Vector3(0.42, -0.1, -0.42), dist: 4.4, az: 31, el: 17};

export const GravityTunnelDrop: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const u = p.width / 1920, W = p.width, H = p.height;
  const pal = p.palette, LIME = pal.LIME ?? '#C6F432', ICE = pal.ICE ?? '#6FD3FF', INK = pal.INK ?? '#E6EAED', DIM = pal.DIM ?? '#7D8A94';
  const c = (w: string, sec: string, k = 1) => cue(p, w, k, sec);
  const stars = useStars(1800, 300, 11);
  const land = useTex('gt_land.png');

  // ---- word times ----
  const T42 = c('Forty-two', 'hook'), tTwelve = c('Twelve', 'hook'), tEng = c('engine', 'hook'), tBrk = c('brakes', 'hook'),
    tFuel = c('fuel', 'hook'), tGrav = c('gravity', 'hook');
  const tThat = c('That', 'promise'), tLon = c('London', 'promise'), tFT = c('forty-two', 'promise'), tSat = c('satellite', 'promise');
  const tHere = c("Here's", 'setup'), tStr = c('Straight', 'setup'), tFar = c('far', 'setup'), tAir = c('air', 'setup'),
    tSame = c('same', 'setup'), tReady = c('Ready', 'setup'), tOff = c('off', 'setup');
  const tCen = c('centre', 'fall'), tThink = c('think', 'fall');
  const tDont = c("don't", 'overshoot'), tTug = c('tugging', 'overshoot'), tSurf = c('surface', 'overshoot'), tWorld = c('world', 'overshoot');
  const tMiss = c('Miss', 'swing');
  const tHow = c('how', 'speed'), tSeven = c('seven', 'speed'), tLP = c('London', 'speed'), tPedal = c('pedal', 'speed');

  // ---- story clock m(t), minutes (traveller at RR·cos(π m / TRIP)) ----
  const fallM = monotone([[tOff, 0], [tCen - 1.4, TRIP / 2 - 1.6], [tCen, TRIP / 2], [tDont, TRIP / 2], [tDont + 1.6, TRIP / 2 + 1.8],
    [tSurf, TRIP], [tMiss, TRIP], [tMiss + 3.7, 120], [tSeven - 1.15, 145.5], [tSeven, 147.7], [tSeven + 2.4, 149.6], [p.dur, 153.5]]);
  const mAt = (s: number) => (s < 24 ? TRIP * clamp01(s / T42) : s < tOff ? 0 : fallM(s));
  const m = mAt(t);
  const pos = (s: number) => new THREE.Vector3(0, travY(mAt(s)), 0);
  const tp = pos(t);
  const vy = (pos(t + 1 / 60).y - pos(t - 1 / 60).y) * 30; // world units / s
  const trail = Array.from({length: 14}, (_, i) => pos(t - (i + 1) * 0.022));

  // ---- camera ----
  const hookK = clamp01((t - 0.25) / (T42 - 0.25));
  const hk = hookK < 0.5 ? 4 * hookK ** 3 : 1 - (-2 * hookK + 2) ** 3 / 2;
  const hookPose: Pose = {look: tp.clone().lerp(WIDE.look, hk), dist: Math.exp(lerp(Math.log(1.45), Math.log(WIDE.dist), hk)),
    az: lerp(56, WIDE.az, hk), el: lerp(30, WIDE.el, hk)};
  const lonP = cityPt(...CITY.London), parP = cityPt(...CITY.Paris);
  const midLP = lonP.clone().add(parP).normalize().multiplyScalar(R);
  const EUR: Pose = {look: midLP.clone().multiplyScalar(1.0), dist: 0.62, az: 223.8, el: 22, fov: 40};
  const freeze = clamp01((t - tCen) / (tDont - tCen));
  const fk = clamp01((t - tReady) / 5.0), fe = fk * fk * (3 - 2 * fk);
  const trackDist = lerp(1.55, 3.1, fe) + 0.25 * Math.sin(Math.PI * Math.min(freeze, 1));
  const trackPose: Pose = {look: tp.clone().multiplyScalar(lerp(1, 0.72, fe)).add(E.clone().multiplyScalar(0.42 * trackDist / 3.1)),
    dist: trackDist, az: lerp(46, 30, fe) + 30 * (freeze < 1 ? (1 - Math.cos(Math.PI * freeze)) / 2 : 1),
    el: lerp(16, 20, fe) + 8 * Math.sin(Math.PI * Math.min(freeze, 1))};
  let pose = t < T42 + 0.4 ? hookPose : poseAt(t, [
    [0, 0, WIDE], [tThat + 0.1, tThat + 3.1, EUR], [tHere - 1.6, tHere + 1.0, WIDE], [tReady - 0.8, tReady + 0.5, trackPose],
    [tTug + 2.0, tSurf - 1.0, WIDE], [tHow - 0.3, tSeven - 1.0, CENTRE],
  ]);
  if (t >= tReady + 0.5 && t < tTug + 2.0) pose = trackPose;
  const cam = poseCam(breathe(pose, t, t < T42 ? 0.3 : 1));

  // ---- visibility windows ----
  const boreO = t < tThat + 2 ? 1 - ramp(t, tThat + 0.5, tThat + 1.5) : 1;
  const boreDraw = t < tStr - 0.1 && t > tThat + 1.5 ? 0 : t < tFar + 0.5 && t >= tStr - 0.1 ? ramp(t, tStr - 0.1, tFar + 0.4) : 1;
  const travO = t < tThat + 2 ? 1 - ramp(t, tThat + 0.5, tThat + 1.4) : t < tHere ? 0 : ramp(t, tHere + 0.2, tHere + 1.0);
  const inUse = t < tThat + 1 || (t > tOff - 0.5) ? 1 : 0.35;
  const ringO = (t < tThat + 2 ? ramp(t, 2.6, 5.0) * (1 - ramp(t, tThat + 0.4, tThat + 1.4)) : ramp(t, tHere + 0.5, tHere + 1.5))
    * (1 - 0.65 * win(t, tReady + 0.5, tTug + 3.5, 1.2));
  const th = theta(m);
  const arcO = t < tSeven - 4 ? 1 : 1 - ramp(t, tSeven - 4, tSeven - 3);
  const timerO = t < tThat + 2 ? win(t, -1, tThat + 0.9, 0.5) : t < tMiss + 0.5 ? win(t, tReady - 0.4, tMiss + 0.4, 0.4) : 0;
  const flash42 = Math.max(Math.exp(-Math.max(0, t - T42) * 3) * (t >= T42 ? 1 : 0), t >= tSurf ? Math.exp(-(t - tSurf) * 3) : 0);
  const coverO = ramp(t, p.dur - 0.5, p.dur - 0.02);

  // ---- hook extras ----
  const dimO = win(t, tTwelve - 0.2, tThat + 0.6, 0.4);
  const dimA = E.clone().multiplyScalar(-2.0).add(new THREE.Vector3(0, R, 0)), dimB = E.clone().multiplyScalar(-2.0).add(new THREE.Vector3(0, -R, 0));
  const dimDraw = ramp(t, tTwelve - 0.2, tTwelve + 0.9);
  const dimMid = project(dimA.clone().lerp(dimB, 0.5), cam, W, H);
  const gravO = win(t, tGrav - 0.2, tThat + 1.2, 0.45);
  const arrows = Array.from({length: 20}, (_, i) => {
    const a = (i / 20) * Math.PI * 2 + 0.1, dir = E.clone().multiplyScalar(Math.sin(a)).add(Y.clone().multiplyScalar(Math.cos(a)));
    const r0 = 2.12 - 0.22 * ramp(t, tGrav - 0.2, tGrav + 1.6) - 0.05 * Math.sin(t * 3 + i);
    return {from: dir.clone().multiplyScalar(r0), dir: dir.clone().negate()};
  });

  // ---- promise extras ----
  const lpO = win(t, tThat + 1.6, tHere - 1.2, 0.6);
  const lpDraw = ramp(t, tLon - 0.3, c('Paris', 'promise') + 0.5);
  const sag = (s: number) => lonP.clone().lerp(parP, s).normalize().multiplyScalar(R - 0.022 * Math.sin(Math.PI * s));
  const lpPts = Array.from({length: 24}, (_, i) => sag(i / 23));
  const satK = (t - tSat + 0.2) / 3.4;
  const north = Y.clone().sub(midLP.clone().normalize().multiplyScalar(midLP.clone().normalize().dot(Y))).normalize();
  const satPos = (k: number) => midLP.clone().normalize().applyAxisAngle(north, -0.33 + 0.66 * k).add(north.clone().multiplyScalar(0.06)).normalize().multiplyScalar(1.73);
  const satO = satK > 0 && satK < 1.25 ? Math.min(1, satK * 6, (1.25 - satK) * 5) : 0;
  const lpProj = [project(lonP, cam, W, H), project(parP, cam, W, H)];
  const lonLeft = lpProj[0].x < lpProj[1].x;

  // ---- setup extras ----
  const hazeO = 0.2 * win(t, tStr, tAir + 1.2, 0.5) * (1 - ramp(t, tAir, tAir + 1.4));
  const sweep = 1.05 - 2.1 * ramp(t, tSame - 0.1, tSame + 1.9), sweepA = win(t, tSame - 0.3, tSame + 2.3, 0.4);

  // ---- fall / overshoot extras ----
  const vn = clamp01(Math.abs(vy) / 0.55);
  const streakO = (t > tOff && t < tMiss) ? vn * (1 - freeze * (freeze < 1 ? 1 : 0)) : 0;
  const streaks = Array.from({length: 16}, (_, i) => {
    const r1 = Math.sin(i * 91.7) * 0.5 + 0.5, r2 = Math.sin(i * 37.3 + 1) * 0.5 + 0.5, r3 = Math.sin(i * 13.1 + 2) * 0.5 + 0.5;
    const ang = 0.15 + r1 * 1.25, rad = 0.035 + 0.1 * r2;
    const span = 0.9, phase = ((r3 * span - t * Math.sign(vy || 1) * -1.6) % span + span) % span - span / 2;
    return new THREE.Vector3(Math.cos(ang) * rad, tp.y + phase, Math.sin(ang) * rad);
  });
  const qO = win(t, tCen + 0.25, tDont - 0.2, 0.6) * (0.85 + 0.15 * Math.sin(t * 2.2));
  const tugO = win(t, tTug - 0.3, tSurf - 1.2, 0.4) * clamp01(Math.abs(tp.y) / 0.15);
  const otherO = win(t, tSurf + 0.6, tMiss, 0.4);

  // ---- speed extras ----
  const vNow = 7.9 * Math.abs(Math.sin(th));
  const spO = win(t, tHow + 0.3, p.dur - 0.6, 0.5);
  const spShow = t >= tSeven ? '7.9' : vNow.toFixed(1);
  const spPop = t >= tSeven ? Math.exp(-(t - tSeven) * 4) : 0;
  const lpTagO = win(t, tLP - 0.1, p.dur - 0.6, 0.4);

  const travScr = project(tp, cam, W, H);
  const bottomScr = project(new THREE.Vector3(0, -RR, 0), cam, W, H);
  const timerPos = {x: 1580 * u, y: 330 * u};

  return (
    <AbsoluteFill style={{background: pal.BG ?? '#101418'}}>
      <Backdrop />
      {land && <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true}} flat linear={false}>
        <Rig cam={cam} />
        <Stars geo={stars} opacity={0.35} />
        <Earth land={land!} pal={pal} cut={1} glass={0} sweep={sweep} sweepA={sweepA} />
        <Bore a={new THREE.Vector3(0, RR, 0)} b={new THREE.Vector3(0, -RR, 0)} draw={boreDraw} glow={inUse} color={LIME} o={boreO} r={0.0065} />
        {hazeO > 0.002 && <mesh><cylinderGeometry args={[0.045, 0.045, 2 * R, 16, 1, true]} />
          <meshBasicMaterial color={INK} transparent opacity={hazeO} depthWrite={false} /></mesh>}
        <OrbitClock pal={pal} th={th} o={ringO} arcO={arcO} marker={1} />
        {streakO > 0.01 && streaks.map((s, i) => (
          <Bore key={i} a={s} b={s.clone().add(new THREE.Vector3(0, 0.05 + 0.18 * vn, 0))} color={INK} core={INK} o={0.32 * streakO} r={0.0016} />))}
        {gravO > 0 && arrows.map((a, i) => <Arrow key={i} from={a.from} dir={a.dir} len={0.3} color={ICE} o={0.9 * gravO} w={1.5} />)}
        {dimO > 0 && <>
          <Bore a={dimA} b={dimB} draw={dimDraw} color={INK} core={INK} o={0.75 * dimO} r={0.004} />
          <Bore a={dimA.clone().add(E.clone().multiplyScalar(-0.06))} b={dimA.clone().add(E.clone().multiplyScalar(0.06))} color={INK} core={INK} o={dimO} r={0.004} />
          <Bore a={dimB.clone().add(E.clone().multiplyScalar(-0.06))} b={dimB.clone().add(E.clone().multiplyScalar(0.06))} color={INK} core={INK} o={dimO * (dimDraw > 0.98 ? 1 : 0)} r={0.004} />
        </>}
        {lpO > 0 && <>
          <Curve pts={lpPts} draw={lpDraw} color={LIME} o={lpO} r={0.0017} xray />
          <Glow pos={lonP} scale={0.05} color={INK} opacity={lpO} />
          <Glow pos={parP} scale={0.05} color={INK} opacity={lpO * ramp(t, tLon + 0.3, tLon + 0.8)} />
          {satO > 0 && <>
            <Satellite pos={satPos(satK)} tangent={satPos(satK + 0.01).sub(satPos(satK))} color={ICE} o={satO} s={0.35} />
            {Array.from({length: 22}, (_, i) => <Glow key={i} pos={satPos(satK - (i + 1) * 0.012)} scale={0.04 * (1 - i / 22)} color={ICE} opacity={0.5 * satO * (1 - i / 22)} />)}
          </>}
        </>}
        {tugO > 0 && <Arrow from={tp} dir={new THREE.Vector3(0, -Math.sign(tp.y), 0)} len={0.1 + 0.32 * Math.abs(tp.y) / RR} color={ICE} o={tugO} w={0.8} />}
        <Traveller pos={tp} trail={trail} color={LIME} o={travO} s={t < T42 ? lerp(0.55, 1, hk) : t > tReady - 0.8 && t < tTug + 2.5 ? lerp(0.9, 1.8, fe) * (1 - 0.4 * ramp(t, tTug + 1.0, tTug + 2.5)) : lerp(1.1, 1.7, ramp(t, tHow, tSeven - 1))} />
      </ThreeCanvas>}

      {/* ---------- HUD ---------- */}
      <Timer x={timerPos.x} y={timerPos.y} m={m} pal={pal} size={118 * u} o={timerO} flash={flash42} />
      <Shock x={bottomScr.x} y={bottomScr.y} age={(t - T42) / 0.8} color={LIME} reach={150 * u} />
      {[['NO ENGINE', tEng], ['NO BRAKES', tBrk], ['NO FUEL', tFuel]].map(([s, tt], i) => (
        <Label key={i} x={timerPos.x} y={(500 + 52 * i) * u} text={s as string} color={INK} size={30 * u} align="center"
          o={win(t, (tt as number) - 0.15, tThat + 0.8, 0.3)} scale={1 + 0.15 * Math.exp(-Math.max(0, t - (tt as number) + 0.15) * 8)} />))}
      <Label x={timerPos.x} y={680 * u} text="JUST GRAVITY" color={ICE} size={30 * u} align="center" o={win(t, tGrav - 0.1, tThat + 0.8, 0.3)} />
      <Label x={dimMid.x - 26 * u} y={dimMid.y} text="12,742 KM" sub="STRAIGHT THROUGH" color={INK} size={36 * u} align="right" o={dimO * ramp(t, tTwelve, tTwelve + 0.5)} />

      <Pin at={lonP} cam={cam} w={W} h={H} text="LONDON" color={INK} o={lpO * ramp(t, tLon - 0.2, tLon + 0.3)} side={lonLeft ? 'left' : 'right'} size={30 * u} />
      <Pin at={parP} cam={cam} w={W} h={H} text="PARIS" color={INK} o={lpO * ramp(t, tLon + 0.3, tLon + 0.8)} side={lonLeft ? 'right' : 'left'} size={30 * u} />
      {(() => { const q = project(sag(0.5), cam, W, H); return (
        <Label x={q.x} y={q.y + 95 * u} text="42 MIN ?" color={LIME} size={58 * u} align="center" o={lpO * ramp(t, tFT - 0.1, tFT + 0.4)} />); })()}
      <Note text="DEPTH EXAGGERATED · NOT TO SCALE" pal={pal} o={lpO} width={W} />
      <Note text="NOT TO SCALE · TIME SPED UP · NO AIR" pal={pal} o={(1 - lpO) * (t > 1.0 ? 1 : 0) * (1 - coverO)} width={W} />

      <Pin at={new THREE.Vector3(0, 0.75, 0)} cam={cam} w={W} h={H} text="NO AIR" sub="NOTHING SLOWS YOU" color={INK} o={win(t, tAir - 0.1, tSame - 0.4, 0.35)} side="left" size={30 * u} />
      <Pin at={new THREE.Vector3(0.95, -0.55, 0.002)} cam={cam} w={W} h={H} text="SAME ROCK ALL THE WAY" sub="(FOR NOW)" color={INK} o={win(t, tSame, tReady - 0.3, 0.4)} side="right" size={30 * u} />

      <Label x={travScr.x + 120 * u} y={travScr.y - 30 * u} text="?" color={LIME} size={170 * u} weight={700} align="left" o={qO} font={undefined} />
      <Pin at={new THREE.Vector3(0, -RR, 0)} cam={cam} w={W} h={H} text="OTHER SIDE OF THE WORLD" color={INK} o={otherO} side="right" size={30 * u} />

      <Label x={timerPos.x} y={330 * u} text={spShow} sub="KM PER SECOND" color={LIME} size={136 * u} weight={700} align="center" o={spO} scale={1 + 0.12 * spPop} />
      <Shock x={travScr.x} y={travScr.y} age={(t - tSeven) / 0.85} color={LIME} reach={210 * u} />
      <Label x={timerPos.x} y={540 * u} text="LONDON → PARIS" sub="IN UNDER A MINUTE" color={INK} size={34 * u} align="center" o={lpTagO} />
      <Cover o={coverO} />
    </AbsoluteFill>
  );
};
