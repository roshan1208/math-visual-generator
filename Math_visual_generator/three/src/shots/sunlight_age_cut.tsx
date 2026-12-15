/** sunlight_age: the cutaway Sun (core 0.25 R, radiative to 0.7 R, boiling convective shell), one comp for every
 * section that looks inside; props.mode picks the beat list:
 *   bet    the straight ICE road centre -> surface, 700,000 km, a light dot crosses it in 2.3 s, timer, "really?"
 *   loop   the core behind frosted glass, AS IT WAS; one LIME streak straight out on "through"
 *   clock  (sun + clock sections) hop = 1 cm, 70 billion cm, hop count; the clock runs, the thread fills the
 *          wedge, the ICE line inches out; on "Five" it touches the surface: flash, push-in, hold
 *   escape the boiling outer shell (time-lapse), the light breaks the surface
 *   door   neutrinos: LIME streaks straight out through the tangle at the real crossing time (2.3 s)
 *   off    the core switched off: no new streaks, the middle dims, the surface keeps shining; "stop": the last are gone
 * Camera locked per beat (identity: locked; moves only at act changes and the payoff push-in).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {FONT, Flash, Glow, Halo, Label, Note, Pal, Pin, RigS, SceneBg, Seg, Sky, Stamp, Streaks, StraightLine, Sun, Thread, WALK_HOPS,
  camAround, clamp01, fmt, lerp, mixCam, pal, pt, shakeCam, smooth, smoother, useSky, useSunTex, walkPt} from './sunlight_age_common';

export const FACING = 70;                         // the wedge's centre azimuth (deg from +x toward +z)
const O = new THREE.Vector3();
export const CUT_CAM: Cam = camAround(O, 4.9, FACING + 12, 20, 30, 0.78);
const az = FACING * Math.PI / 180;
const out = (r: number, y = 0) => new THREE.Vector3(Math.cos(az) * r, y, Math.sin(az) * r);   // along the wedge's bisector
const up = (r: number) => new THREE.Vector3(0, r, 0);   // the road: up the edge where the two cut faces meet
/** wedge-frame point -> world (same turn as <Sun facing>) */
const toWorld = (v: THREE.Vector3) => v.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), -az);

const Panel: React.FC<{x: number; y: number; head: string; value: string; o: number; color: string; P: Pal; u: number; size?: number; sub?: string}> =
  ({x, y, head, value, o, color, P, u, size = 76, sub}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, opacity: o, fontFamily: FONT, transform: `translateY(${(1 - o) * 12 * u}px)`}}>
    <div style={{fontSize: 24 * u, letterSpacing: 4 * u, color: P.DIM}}>{head}</div>
    <div style={{fontSize: size * u, fontWeight: 700, color, lineHeight: 1.05, textShadow: `0 ${3 * u}px ${18 * u}px rgba(0,0,0,0.8)`,
      fontVariantNumeric: 'tabular-nums'}}>{value}</div>
    {sub && <div style={{fontSize: 30 * u, color: P.INK, opacity: 0.85, marginTop: 6 * u}}>{sub}</div>}
  </div>
);

/** years on the clock: log-interpolated between the spoken beats (1 h at "Run" ... 5,000 at "Five") */
const clockYears = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return 0;
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, y0] = keys[i], [t1, y1] = keys[i + 1];
    if (t <= t1) { const k = smooth((t - t0) / (t1 - t0)); return Math.pow(10, lerp(Math.log10(y0), Math.log10(y1), k)); }
  }
  return keys[keys.length - 1][1];
};

export const SunlightAgeCut: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920;
  const mode = String(p.mode ?? 'bet');
  const tex = useSunTex(), sky = useSky();
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  let cam = CUT_CAM;
  let open = 1, core = 1, layers = 0.6, glass = 0.2, boil = 1, frost = 0, exposure = 1, faceE = 1;
  let threadN = 0, threadO = 0, lineO = 0, lineTo = new THREE.Vector3();
  const layer: React.ReactNode[] = [];   // 3D extras
  const over: React.ReactNode[] = [];    // 2D overlays
  let flashAt = -99, flashPt = {x: W / 2, y: H / 2};
  const RX = 1260 * u;                   // right panel column

  if (mode === 'bet') {
    const tCentre = c('centre', 1, 'bet'), tSurf = c('surface', 1, 'bet'), tSeven = c('seven', 1, 'bet'), tClear = c('clear', 1, 'bet');
    const tReally = c('really', 1, 'bet'), tFast = c('fastest', 1, 'bet');
    const road = smooth((t - tCentre) / Math.max(0.5, tSurf - tCentre + 0.4));
    const run = clamp01((t - tClear) / 2.32);       // light at c over 695,700 km
    const dot = up(run);
    cam = mixCam(cam, camAround(O, 4.55, FACING + 12, 20, 30, 0.72), smooth((t - tReally) / 5));
    layer.push(<Seg key="road" a={O} b={up(1)} k={road} o={0.95} color={P.ICE} W={W} H={H} width={8 * u} />);
    layer.push(<Glow key="dot" pos={dot} scale={0.28} color="#fff3d0" o={(t > tClear - 0.2 ? 1 : 0) * (0.6 + 0.4 * Math.sin(t * 9))} />);
    layer.push(<Glow key="c" pos={O} scale={0.35} color="#fff6dc" o={0.5 * smooth((t - tCentre + 0.3) / 0.4)} />);
    const km = pt(up(0.55), cam, W, H);
    over.push(<Label key="km" x={km.x + 34 * u} y={km.y} text="700,000 km" o={smooth((t - tSeven + 0.1) / 0.35)} color={P.ICE} u={u} size={46} />);
    const secs = 2.32 * run;
    const frozen = t > tReally;
    // spelled out for a first-time viewer: no obstacles, light's speed, ≈ 2 s (the spoken number, not 2.3)
    const panelO = smooth((t - tClear + 0.4) / 0.4);
    over.push(<Label key="hd" x={RX} y={250 * u} text="IF NOTHING GOT IN THE WAY" o={panelO} color={P.DIM} u={u} size={30} weight={600} />);
    over.push(<Label key="timer" x={RX} y={340 * u} text={run >= 1 ? '≈ 2 seconds ✓' : `${secs.toFixed(1)} s`} o={panelO} color={P.INK} u={u} size={88} />);
    over.push(<Label key="spd" x={RX} y={430 * u} text="light: 300,000 km every second" o={panelO * (1 - smooth((t - tReally) / 0.4))} color={P.ICE} u={u} size={36} weight={600} />);
    over.push(<Label key="rl" x={RX} y={430 * u} text="so how long, really?" o={smooth((t - tReally) / 0.4)} color={P.INK} u={u} size={44} weight={600} />);
    const q = smooth((t - tReally) / 0.4) * (1 - smooth((t - tFast) / 0.6));
    over.push(<Label key="q" x={RX + 560 * u} y={340 * u} text="?" o={q} color={P.AMBER} u={u} size={120} />);
    over.push(<Note key="n" text="Cutaway · not to scale" o={1} P={P} u={u} />);
  }

  if (mode === 'loop') {
    const tAs = c('was', 1, 'loop'), tThrough = c('through', 1, 'loop');
    frost = smooth((t - c('heart', 1, 'loop') + 0.2) / 0.8);
    const tOne = c('one', 1, 'loop');
    cam = mixCam(cam, camAround(O, 3.9, FACING + 6, 16, 30, 0.6), smoother(t / 13.5));   // slow push toward the core
    over.push(<Pin key="as" at={new THREE.Vector3(0, 0.02, 0)} cam={cam} W={W} H={H} text="AS IT WAS" sub="light from thousands of years ago"
      o={0.95 * smooth((t - tAs + 0.2) / 0.5)} color={P.INK} u={u} dy={-150} size={40} />);
    over.push(<Label key="live" x={RX - 40 * u} y={420 * u} text="ONE WAY TO SEE IT LIVE" o={smooth((t - tOne + 0.1) / 0.4)} color={P.LIME} u={u} size={44} />);
    layer.push(<Streaks key="s" t={t} t0={tThrough - 0.1} emitUntil={tThrough} o={1} color={P.LIME} W={W} H={H} u={u} n={1} speed={1.6} reach={8} />);
    over.push(<Note key="n" text="Cutaway · not to scale" o={1} P={P} u={u} />);
  }

  if (mode === 'clock') {
    const s = (w: string, k = 1) => c(w, k, 'sun'), k = (w: string, n = 1) => c(w, n, 'clock');
    const tCentre = s('centre'), tCm = s('centimetre'), tSeventy = s('seventy'), tTimes = s('times'), tAbout = s('About');
    // 'five'/'thousand' are first spoken in "five thousand billion billion": the beats are the 2nd occurrences
    const tThirty = k('thirty'), tRun = k('Run'), tDay = k('day'), tYear = k('year'), tThou = k('thousand', 2), tFive = k('Five', 2);
    const tEven = k('Even');
    const years = clockYears(t, [[tRun + 0.3, 1 / 8766], [tDay, 1 / 365.25], [tYear, 1], [tThou, 1000], [tFive, 5000]]);
    threadN = WALK_HOPS * years / 5000;
    threadO = smooth((t - tRun) / 0.6);
    faceE = 1 - 0.38 * threadO;          // the faces step back so the thread and the line read
    lineO = smooth((t - tRun) / 0.6);
    lineTo = toWorld(walkPt(threadN));
    const exit = toWorld(walkPt(WALK_HOPS));
    const push = camAround(exit.clone().multiplyScalar(0.55), 3.3, FACING + 12, 18, 30, 0.35);
    cam = mixCam(cam, push, smoother((t - tFive - 0.2) / 5.5));
    cam = shakeCam(cam, t, tFive, 0.02);
    glass = 0.2 + 0.5 * smooth((t - tFive + 0.3) / 0.3) * (1 - 0.6 * smooth((t - tFive - 0.8) / 1.5));
    flashAt = tFive; flashPt = pt(exit, cam, W, H);
    // the light at the centre, then the hop note and the 70 billion cm pin
    layer.push(<Glow key="c" pos={lineTo} scale={0.32} color="#fff3d0" o={smooth((t - tCentre + 0.3) / 0.4) * (0.75 + 0.25 * Math.sin(t * 7))} />);
    const roadO = smooth((t - tSeventy + 0.1) / 0.4) * (1 - smooth((t - tRun) / 0.6));
    layer.push(<Seg key="road" a={O} b={up(1)} k={smooth((t - tSeventy + 0.1) / 0.8)} o={0.9 * roadO} color={P.ICE} W={W} H={H} width={4 * u} />);
    const cmP = pt(up(0.55), cam, W, H);
    over.push(<Label key="cm" x={cmP.x + 34 * u} y={cmP.y} text="70,000,000,000 cm" o={roadO} color={P.ICE} u={u} size={42} />);
    over.push(<Pin key="hop" at={new THREE.Vector3(0, 0, 0)} cam={cam} W={W} H={H} text="1 hop = 1 cm" sub="(generous)" o={smooth((t - tCm + 0.2) / 0.4) * (1 - smooth((t - tSeventy) / 0.5))}
      color={P.INK} u={u} dy={-110} size={38} />);
    // the multiplication, then the hop count; then the hops per second
    const mulO = smooth((t - tTimes + 0.2) / 0.4) * (1 - smooth((t - tRun + 0.5) / 0.5));
    over.push(<Panel key="m1" x={RX} y={250 * u} head="HOPS NEEDED" value="70,000,000,000" o={mulO} color={P.INK} P={P} u={u} size={56}
      sub={t > tTimes ? '× 70,000,000,000' : undefined} />);
    const hopsO = smooth((t - tAbout + 0.1) / 0.4) * (1 - smooth((t - tRun + 0.5) / 0.5));
    over.push(<Label key="h" x={W - 70 * u} y={520 * u} text="≈ 5,000,000,000,000,000,000,000" o={hopsO} color={P.INK} u={u} size={40} sub="hops" align="right" />);
    const rateO = smooth((t - tThirty + 0.1) / 0.4) * (1 - smooth((t - tRun + 0.5) / 0.5));
    over.push(<Label key="r" x={RX} y={680 * u} text="30,000,000,000 hops / s" o={rateO} color={P.DIM} u={u} size={36} />);
    // the clock (AMBER = the answer) and the line's length (ICE)
    const clockO = smooth((t - tRun) / 0.4);
    const yTxt = years < 1 ? `${fmt(years * 365.25)} DAY${Math.round(years * 365.25) === 1 ? '' : 'S'}` : `${fmt(years)} YEAR${Math.round(years) === 1 ? '' : 'S'}`;
    over.push(<Panel key="clk" x={RX} y={250 * u} head="TIME INSIDE THE SUN" value={yTxt} o={clockO} color={P.AMBER} P={P} u={u} size={92} />);
    const beat = t >= tFive ? 'reached the surface' : t >= tThou ? '44% of the way out' : t >= tYear ? 'line: 9,700 km' : t >= tDay ? 'line: 509 km' : '';
    const beatT = t >= tFive ? tFive : t >= tThou ? tThou : t >= tYear ? tYear : tDay;
    over.push(<Label key="b" x={RX} y={450 * u} text={beat} o={clockO * smooth((t - beatT + 0.1) / 0.3)} color={P.ICE} u={u} size={44} />);
    over.push(<Label key="g" x={RX} y={540 * u} text="even with generous hops" o={smooth((t - tEven) / 0.6)} color={P.DIM} u={u} size={34} weight={400} />);
    layer.push(<Glow key="exit" pos={exit} scale={1.1} color="#ffe6b0" o={smooth((t - tFive + 0.05) / 0.2) * (1 - 0.6 * smooth((t - tFive - 0.6) / 2))} />);
    over.push(<Note key="n" text="Not to scale: real hops are far too small to see" o={1} P={P} u={u} />);
  }

  if (mode === 'escape') {
    boil = 4; layers = 0.3;
    const tTop = c('top', 1, 'escape'), tSurf = c('surface', 1, 'escape');
    const exitW = toWorld(walkPt(WALK_HOPS));
    cam = mixCam(cam, camAround(exitW.clone().multiplyScalar(0.72), 2.3, FACING + 10, 16, 30, 0.1), smoother((t - tTop + 1) / 2.5));
    threadN = WALK_HOPS; threadO = 0.55; lineO = 0.9; lineTo = toWorld(walkPt(WALK_HOPS * smooth((t - tSurf + 2) / 2.5)));
    // free: on "nothing" the light leaves the surface in a straight beam (cut to the 2D beam at "Straight")
    const tFree = c('nothing', 1, 'escape'), dir = exitW.clone().normalize();
    layer.push(<Seg key="free" a={exitW} b={exitW.clone().addScaledVector(dir, 3)} k={smooth((t - tFree) / 1.2)} o={1} color="#ffe2a8" W={W} H={H} width={6 * u} additive />);
    layer.push(<Glow key="fx" pos={exitW} scale={0.9} color="#fff2c8" o={smooth((t - c('thins', 1, 'escape') + 0.2) / 0.5)} />);
    over.push(<Note key="n" text="Time-lapse · not to scale" o={1} P={P} u={u} corner="tr" />);
  }

  if (mode === 'door' || mode === 'off') {
    const isOff = mode === 'off';
    const t0 = isOff ? -8 : c('neutrinos', 1, 'door');
    const tSw = isOff ? c('switched', 1, 'detector') : 1e9, tStop = isOff ? c('stop', 1, 'detector') : 1e9;
    const tFlick = isOff ? c('flicker', 1, 'detector') : 1e9;
    core = isOff ? 1 - smooth((t - tSw) / 0.9) : 1;
    threadN = WALK_HOPS; threadO = isOff ? 0.35 : 0.4 * smooth((t - c('crowd', 1, 'door') + 0.3) / 0.6);
    const far = camAround(O, 7.2, FACING + 12, 20, 30, 1.2);
    cam = isOff ? far : mixCam(cam, far, smoother((t - t0 - 1.5) / 4));
    layer.push(<Streaks key="s" t={t} t0={t0} emitUntil={tSw} o={isOff ? 1 : smooth((t - t0 + 0.2) / 0.4)} color={P.LIME} W={W} H={H} u={u}
      n={64} speed={1 / 2.32} reach={6} />);
    layer.push(<Glow key="core" pos={O} scale={0.9} color="#fff3d0" o={0.7 * core} />);
    if (!isOff) {
      const nuP = pt(new THREE.Vector3(0, 1.0, 0), cam, W, H);
      over.push(<Label key="nu" x={nuP.x} y={Math.max(nuP.y - 70 * u, 110 * u)} text="NEUTRINOS" o={smooth((t - t0) / 0.4)} color={P.LIME} u={u} size={52} align="center" />);
      over.push(<Panel key="out" x={RX + 60 * u} y={300 * u} head="NOTHING IN THE WAY" value="2 s out" o={smooth((t - c('clear', 1, 'door') + 0.2) / 0.4)} color={P.LIME} P={P} u={u} size={72}
        sub={t > c('eight', 1, 'door') ? '8 minutes to us' : undefined} />);
      over.push(<Note key="n" text="Cutaway · not to scale" o={1} P={P} u={u} />);
    } else {
      over.push(<Panel key="sh" x={RX + 60 * u} y={240 * u} head="SUNLIGHT" value="still shining" o={smooth((t - tFlick + 0.2) / 0.4)} color={P.AMBER} P={P} u={u} size={64}
        sub={t > tFlick ? 'for thousands of years' : undefined} />);
      over.push(<Stamp key="st" x={RX + 260 * u} y={560 * u} text="NEUTRINOS: STOPPED" k={smooth((t - tStop + 0.05) / 0.25)} color={P.LIME} u={u} size={40} rot={-4} />);
      flashAt = tStop; flashPt = pt(O, cam, W, H);
      over.push(<Note key="n" text="Illustration · not to scale" o={1} P={P} u={u} />);
    }
  }

  if (!tex) return null;
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.AgXToneMapping}}>
        <SceneBg color={P.BG} />
        <RigS cam={cam} />
        <Sky geo={sky} o={0.55} />
        <Halo o={0.8} from={cam.pos} />
        <Sun tex={tex} open={open} facing={FACING} t={t} spin={0} core={core} layers={layers} glass={glass} exposure={exposure} faceE={faceE} boil={boil} frost={frost} />
        <Thread n={threadN} o={threadO} W={W} H={H} facing={FACING} ink={P.INK} u={u} />
        <StraightLine to={lineTo} o={lineO} color={P.ICE} W={W} H={H} u={u} />
        {lineO > 0 && <Glow pos={lineTo} scale={0.3} color="#fff3d0" o={lineO * (0.75 + 0.25 * Math.sin(t * 7))} />}
        {layer}
      </ThreeCanvas>
      {over}
      <Flash t={t} t0={flashAt} x={flashPt.x} y={flashPt.y} W={W} H={H} />
    </AbsoluteFill>
  );
};
