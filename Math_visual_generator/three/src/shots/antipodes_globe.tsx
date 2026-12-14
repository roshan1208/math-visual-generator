/** antipodes shot 1 (0 → "lifts"): cold open on the payoff frame, snap back; the hook's matching pair and its decimals;
 * the weather time-lapse; the stranger pair (temperature + pressure) promised; the skewer through Madrid → New Zealand and
 * Kansas → Indian Ocean (glass globe); noon/midnight and summer/winter with a real Sun; "why should they ever agree?". */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT} from '../lib';
import {CITY, CROSS, Card, Cards, Chip, D_U, DP, EQ_A, EQ_B, Earth, Flash, Glow, LON0, Lights, Note, PAYOFF_EARTH, PAYOFF_POSE, Pin, R,
  SceneBg, Skewer, TIP, camLight, overView, tip, SurfRing, Tube, blendPose, breathe, bumpAt, circleRoots, ez, fT, fade, fmtP, fmtT, geo, kf, poseAt, poseCam, sideView,
  useBg, useLand} from './antipodes_common';

const EQ_PTS = Array.from({length: 241}, (_, i) => geo(0, (360 * i) / 240, R * 1.008));

export const AntipodesGlobe: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const land = useLand(), bg = useBg();
  const pal = p.palette, ink = pal.INK ?? '#F2E8F5', A = pal.AMBER ?? '#FF5FA8', ROSE = pal.ROSE ?? '#FF8E6B', ICE = pal.ICE ?? '#B49BFF',
    LIME = pal.LIME ?? '#8CE7C4', DIM = pal.DIM ?? '#9A87A6';
  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  // ---- cues ----
  const SNAP = 2.2, SNAP_E = 2.6;
  const tTwo = W('two', 1, 'hook'), tSame = W('same', 1, 'hook'), tNot = W('Not', 1, 'hook'), tRough = W('roughly', 1, 'hook'),
    tExact = W('Exactly', 1, 'hook'), tQuick = W('Quick'), tEvery = W('every', 1, 'hook'), tWithout = W('without'), tThermo = W('thermometer');
  const tStr = W('stranger'), tTemp2 = W('temperature', 1, 'promise'), tPres = W('pressure', 1, 'promise'), tSwap = W('swapping'), tPlaces = W('places', 1, 'promise');
  const tPush = W('Push'), tEarth = W('Earth', 1, 'skewer'), tPokes = W('pokes'), tAnti = W('antipode', 1, 'skewer'), tMad = W('Madrid', 1, 'skewer'),
    tNZ = W('New', 1, 'skewer'), tUS = W('United'), tChina = W('China'), tInd = W('Indian'), tOcean = W('Ocean');
  const tOpp = W('Opposite', 1, 'problem'), tNoon = W('noon'), tMid = W('midnight'), tJune = W('June'), tSum = W('summer'), tWin = W('winter'),
    tSo = W('So', 1, 'problem'), tAgree = W('agree'), tLast = W('last'), tWhole = W('whole'), tWeather = W('weather', 1, 'problem'), tEnd = p.dur;

  // ---- places ----
  const uE = geo(0, LON0 + CROSS), uMad = geo(CITY.madrid[0], CITY.madrid[1]), uKan = geo(CITY.kansas[0], CITY.kansas[1]);
  const uChina = geo(CITY.beijing[0], CITY.beijing[1]);
  const SUN = geo(23.44, CITY.madrid[1]); // June, noon over Madrid

  // ---- camera ----
  const hookPose = sideView(uE, 13, 8.3, 32, 6);
  const lapsePose = sideView(uE, 38, 9.4, 32, 10);
  const promPose = sideView(D_U, 15, 8.6, 32, 8);
  // side-on to each skewer, turned a little toward the near end: near end on its real land on the front, far end at the opposite limb
  const madPose = sideView(uMad, 14, 8.3, 32, 16), madFar = sideView(uMad, 12, 8.0, 32, 12);
  const kanPose = sideView(uKan, 14, 8.3, 32, 16), kanFar = sideView(uKan, 12, 8.0, 32, 12);
  const chinaPose = overView(uChina, 8.6, 32, -10, 0);
  const dayPose = sideView(uMad, 7, 8.2, 32, 3), widePose = sideView(uMad, 20, 10.2, 32, -10);
  let pose;
  if (t < SNAP) pose = PAYOFF_POSE;
  else if (t < SNAP_E) pose = blendPose(PAYOFF_POSE, hookPose, ez(t, SNAP, SNAP_E));
  else {
    pose = poseAt(t, [
      [0, 0, hookPose], [tQuick + 0.2, tEvery, lapsePose], [tWithout - 0.3, tThermo + 0.6, hookPose],
      [tStr - 0.4, tStr + 2.0, promPose], [tPush - 1.2, tPush + 0.8, madPose], [tMad + 0.9, tNZ + 0.9, madFar],
      [tUS - 0.6, tUS + 1.0, kanPose], [tChina - 0.7, tChina + 0.25, chinaPose], [tChina + 0.75, tInd - 0.05, kanFar], [tOpp - 0.2, tNoon - 0.4, dayPose],
      [tWhole - 0.4, tEnd - 1.6, widePose]]);
    pose = breathe(pose, t, kf(t, [[SNAP_E, 0], [SNAP_E + 1.5, 1], [tEnd - 3.0, 1], [tEnd - 1.4, 0]]));
  }
  const cam = poseCam(pose);

  // ---- globe state ----
  const cold = t < SNAP + 0.2;
  const skin = cold ? 1 : kf(t, [[0, 1], [tWithout, 1], [tThermo + 0.3, 0.1], [tTemp2 - 0.3, 0.1], [tTemp2 + 0.6, 0.85], [tPush - 0.4, 0.85],
    [tPush + 0.6, 0.18], [tOpp, 0.18], [tSo - 0.3, 0.18], [tAgree - 0.1, 1]]);
  const iso = cold ? PAYOFF_EARTH.iso! : (t > tPres - 0.2 && t < tSwap + 0.6 ? 0.55 * (0.72 + 0.28 * Math.sin(t * 7.0)) * fade(t, tPres - 0.2, tSwap + 0.6, 0.5) : 0);
  const glass = kf(t, [[0, 0], [tPush - 0.2, 0], [tPush + 0.8, 1], [tOpp - 0.6, 1], [tOpp + 0.4, 0]]);
  const night = kf(t, [[0, 0], [tNoon - 0.8, 0], [tNoon + 0.3, 1], [tSo - 0.4, 1], [tAgree, 0]]);
  const drift = cold ? 0 : kf(t, [[0, 0], [tQuick + 0.1, 0], [tEvery, 26], [tWithout, 125], [tStr - 1.0, 125], [tStr + 0.6, 0], [tWhole - 0.2, 0], [tEnd - 0.6, 40]]);
  const pulse = bumpAt(t, tAgree, 1.4) * 0.8;
  const key = camLight(cam);
  const sun = night > 0.01 ? SUN.clone().lerp(key, 1 - night).normalize() : key;

  // ---- hook pair + decimals ----
  const dec = t < tNot ? 1 : t < tRough ? 2 : t < tExact ? 3 : 5;
  const hookO = cold ? 0 : kf(t, [[SNAP_E, 0], [tTwo, 0], [tTwo + 0.5, 1], [tQuick + 0.1, 1], [tQuick + 0.6, 0]]);
  const farO = kf(t, [[0, 0], [tTwo + 0.9, 0], [tTwo + 1.5, 1]]);
  const sameGlow = clampGlow(t, tSame);
  const TE = fT(uE), TEf = fT(uE.clone().negate());
  // the "?" pair after the time-lapse
  const qO = fade(t, tWithout + 0.3, tStr - 0.2, 0.5);

  // ---- time-lapse: every matching pair on the equator ----
  const lapseO = fade(t, tQuick + 0.2, tWithout + 0.4, 0.6);
  const roots = lapseO > 0.01 ? circleRoots(EQ_A, EQ_B, drift, 360) : [];

  // ---- promise: the stranger pair ----
  const promO = fade(t, tStr, tPush - 0.3, 0.6);
  const swapK = ez(t, tSwap - 0.9, tPlaces + 0.4);
  const swapO = fade(t, tSwap - 1.0, tPush - 0.2, 0.4);
  const swapAxis = D_U.clone().cross(new THREE.Vector3(0, 1, 0)).normalize();
  const mk = (s: number) => D_U.clone().applyAxisAngle(swapAxis, Math.PI * s);

  // ---- skewers through the Earth ----
  const madDraw = kf(t, [[0, 0], [tPush + 0.15, 0], [tEarth + 0.4, 1]]);
  const madO = kf(t, [[0, 0], [tPush, 0], [tPush + 0.2, 1], [tUS - 0.8, 1], [tUS - 0.1, 0], [tOpp + 0.2, 0], [tOpp + 0.9, 1], [tWhole, 1], [tWhole + 1.2, 0]]);
  const kanDraw = kf(t, [[0, 0], [tUS - 0.2, 0], [tChina - 0.1, 1]]);
  const kanO = fade(t, tUS - 0.3, tOpp + 0.4, 0.5);
  const kanFarPt = uKan.clone().negate();

  // ---- cards ----
  const cards: Card[] = [];
  const tipN = tip;
  if (cold) {
    for (const [u, side] of [[D_U, 'left'], [D_U.clone().negate(), 'right']] as const)
      cards.push({at: tipN(u), side, color: A, o: 1, glow: 1, lines: [{text: fmtT(DP.T)}, {text: fmtP(DP.P), color: LIME, size: 34}]});
  }
  if (hookO > 0.01) {
    cards.push({at: tipN(uE), side: 'left', color: sameGlow > 0.05 ? A : ROSE, o: hookO, glow: sameGlow, lines: [{text: fmtT(TE, dec)}]});
    cards.push({at: tipN(uE.clone().negate()), side: 'right', color: sameGlow > 0.05 ? A : ICE, o: hookO * farO, glow: sameGlow, lines: [{text: fmtT(TEf, dec)}]});
  }
  if (qO > 0.01) {
    cards.push({at: tipN(uE), side: 'left', color: ROSE, o: qO, lines: [{text: '?'}]});
    cards.push({at: tipN(uE.clone().negate()), side: 'right', color: ICE, o: qO, lines: [{text: '?'}]});
  }
  if (promO > 0.01) {
    const pres = clamp(t, tPres - 0.2);
    for (const [u, side] of [[D_U, 'left'], [D_U.clone().negate(), 'right']] as const)
      cards.push({at: tipN(u), side, color: A, o: promO, glow: 0.5 * bumpAt(t, tStr, 1.5),
        lines: pres > 0 ? [{text: '?°'}, {text: '? hPa', color: LIME, size: 34}] : [{text: '?°'}]});
  }
  // noon / seasons / temperatures at Madrid and New Zealand
  const dayO = fade(t, tNoon - 0.2, tWhole + 0.2, 0.5);
  if (dayO > 0.01) {
    const nearTxt = t < tJune ? 'NOON' : t < tSum ? '' : t < tSo ? 'SUMMER' : fmtT(fT(uMad), t < tLast ? 1 : 3);
    const farTxt = t < tMid ? '' : t < tJune ? 'MIDNIGHT' : t < tWin ? '' : t < tSo ? 'WINTER' : fmtT(fT(uMad.clone().negate()), t < tLast ? 1 : 3);
    const g = 0.7 * bumpAt(t, tAgree, 1.4);
    if (nearTxt) cards.push({at: tipN(uMad), side: 'left', color: ROSE, o: dayO * (t > tSo && t < tSo + 0.4 ? 0 : 1), glow: g, label: 'Madrid', lines: [{text: nearTxt, size: 44}]});
    if (farTxt) cards.push({at: tipN(uMad.clone().negate()), side: 'right', color: ICE, o: dayO * (t > tSo && t < tSo + 0.4 ? 0 : 1), glow: g, label: 'New Zealand', lines: [{text: farTxt, size: 44}]});
  }

  const flash = 0.32 * Math.exp(-Math.abs(t - (SNAP + 0.18)) / 0.12) * (t > SNAP - 0.3 && t < SNAP_E + 0.3 ? 1 : 0);
  const skinNote = Math.max(skin, cold ? 1 : 0);
  const pinO = (a: number, b: number) => fade(t, a, b, 0.4);

  return (
    <AbsoluteFill>
      {land && bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <Lights sun={sun} />
        <Earth land={land} pal={pal} skin={skin} iso={iso} glass={glass} night={night} sun={sun} pulse={pulse} drift={drift} />
        {night > 0.01 && <Glow pos={SUN.clone().multiplyScalar(26)} scale={9} color={'#FFE7C2'} opacity={0.75 * night} depth={false} />}
        {/* cold open / promise: the double point */}
        {cold && <Skewer u={D_U} pal={pal} nearC={A} farC={A} endGlow={1.4} />}
        {promO > 0.01 && <Skewer u={D_U} pal={pal} nearC={A} farC={A} o={promO} />}
        {/* hook pair */}
        {(hookO > 0.01 || qO > 0.01) && <Skewer u={uE} pal={pal} o={Math.max(hookO, qO)} nearC={sameGlow > 0.05 && hookO > 0.01 ? A : ROSE} farC={sameGlow > 0.05 && hookO > 0.01 ? A : ICE} endGlow={1 + sameGlow} />}
        {/* time-lapse */}
        {lapseO > 0.01 && <Tube pts={EQ_PTS} color={A} o={0.35 * lapseO} r={0.004} closed />}
        {roots.map((u, i) => (
          <React.Fragment key={i}>
            <Pin n={u} color={A} o={lapseO} size={1.3} /><Pin n={u.clone().negate()} color={A} o={lapseO} size={1.3} />
            <Skewer u={u} pal={pal} o={0.7 * lapseO} nearC={A} farC={A} endGlow={0.6} />
          </React.Fragment>
        ))}
        {/* swapping markers */}
        {swapO > 0.01 && <>
          <Pin n={mk(swapK)} color={ROSE} o={swapO} size={1.6} /><Pin n={mk(1 + swapK)} color={ICE} o={swapO} size={1.6} />
        </>}
        {/* Madrid -> New Zealand */}
        {madO > 0.01 && <Skewer u={uMad} pal={pal} draw={madDraw} o={madO} />}
        <Pin n={uMad} color={ROSE} o={pinO(tPush - 0.1, tUS)} />
        <SurfRing n={uMad.clone().negate()} k={(t - tPokes) / 1.4} color={ICE} size={0.8} />
        {/* Kansas -> Indian Ocean; Beijing missed */}
        {kanO > 0.01 && <Skewer u={uKan} pal={pal} draw={kanDraw} o={kanO} />}
        <Pin n={uKan} color={ROSE} o={pinO(tUS - 0.3, tOpp)} />
        <Pin n={uChina} color={DIM} o={pinO(tChina - 0.3, tChina + 0.9)} size={1.2} ghost />
        <SurfRing n={kanFarPt} k={(t - tInd) / 1.6} color={LIME} size={0.9} />
        <SurfRing n={kanFarPt} k={(t - tInd - 0.45) / 1.6} color={LIME} size={0.9} o={0.7} />
      </ThreeCanvas>}
      <Cards cards={cards} cam={cam} width={p.width} height={p.height} ink={ink} occlude={glass < 0.5} />
      <Chip at={uMad.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="Madrid" italic color={ink} o={fade(t, tMad - 0.1, tUS - 0.6, 0.4)} size={36} />
      <Chip at={uMad.clone().negate().multiplyScalar(R * TIP)} cam={cam} width={p.width} height={p.height} text="the antipode" italic color={ICE} o={fade(t, tAnti - 0.2, tNZ - 0.1, 0.4)} size={34} dy={-40} />
      <Chip at={uMad.clone().negate().multiplyScalar(R * TIP)} cam={cam} width={p.width} height={p.height} text="New Zealand" italic color={ICE} o={fade(t, tNZ - 0.05, tUS - 0.6, 0.4)} size={36} dy={-40} />
      <Chip at={uKan.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="middle of the US" italic color={ink} o={fade(t, tUS - 0.1, tOpp - 0.4, 0.4)} size={34} />
      <Chip at={uChina.clone().multiplyScalar(R)} cam={cam} width={p.width} height={p.height} text="China: not here" italic color={DIM} o={fade(t, tChina - 0.2, tChina + 0.85, 0.25)} size={32} />
      <Chip at={kanFarPt.clone().multiplyScalar(R * TIP)} cam={cam} width={p.width} height={p.height} text="Indian Ocean" italic color={LIME} o={fade(t, tInd - 0.05, tOpp - 0.3, 0.4)} size={36} dy={-40} />
      <Note width={p.width} ink={DIM} o={sstepO(skinNote)} />
      <Flash o={flash} color={ink} />
    </AbsoluteFill>
  );
};

const clamp = (t: number, a: number) => (t >= a ? 1 : 0);
const clampGlow = (t: number, a: number) => (t < a ? 0 : Math.min(1, (t - a) / 0.35) * (0.55 + 0.45 * Math.exp(-(t - a) / 0.6)));
const sstepO = (x: number) => Math.min(1, Math.max(0, (x - 0.3) / 0.3));

