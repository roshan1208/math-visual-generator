/** black_hole reel (videos/black_hole/reel/PLAN.md): the textbook picture -> gravity bends light -> Doppler on.
 * The tracer is the proof shot's (BHCanvas); this file only steers camera + switches and lays text over it.
 * Timing comes from videos/black_hole/reel/timeline.py (data/black_hole_reel_tl.json). 1080x1920 @ 60 fps. */
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {BHCanvas, BH, Ov} from './black_hole_proof';
import {SANS, ShotProps} from '../lib';
import TLJ from './data/black_hole_reel_tl.json';

const TL = TLJ.tl as Record<string, number>;
const cl = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const sm = (a: number, b: number, x: number) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const win = (t: number, a: number, b: number, f = 0.25) => interpolate(t, [a, a + f, b - f, b], [0, 1, 1, 0], cl);

// hero = the hole, placed in the safe band (nothing in the top 220, bottom 420, right 140 px of 1080x1920)
const HX = 470, HY = 900, FOVY = 42;

export const camReel = (t: number) => {
  const jolt = t > 2 ? Math.exp(-(t - 2) / 0.12) * Math.sin((t - 2) * 55) : 0;   // the "not even close" nudge
  const az = -6 + 0.75 * Math.min(t, 8) + 1.0 * sm(11, 15, t) * 3 + 19 * sm(15, 28, t) + 0.8 * jolt;
  const th = 72 + 8.5 * sm(2.5, 7.5, t) - 3 * sm(15, 28, t) + 0.5 * jolt;   // textbook 3/4 view -> nearly edge-on
  const r = 84 - 12 * sm(8, 11, t) - 4 * sm(15, 28, t);
  return {r, az, th, fovY: FOVY};
};
/** shadow radius in px at 1080x1920 for the exact (bent) state at this camera */
const shadowPx = (r: number, H: number) => (H / 2) / Math.tan((FOVY / 2) * Math.PI / 180) * Math.tan(Math.asin(Math.sqrt(27) * Math.sqrt(1 - 2 / r) / r));

const Big: React.FC<{o: number; k: number; children: React.ReactNode}> = ({o, k, children}) => (
  <div style={{position: 'absolute', left: 40 * k, width: 860 * k, top: 250 * k, textAlign: 'center', opacity: o,
    transform: `translateY(${(1 - o) * 14 * k}px)`, fontFamily: SANS, fontWeight: 800, fontSize: 74 * k, lineHeight: 1.08,
    letterSpacing: 1 * k, color: '#fbf4e6', textShadow: `0 ${3 * k}px ${18 * k}px rgba(0,0,0,0.85), 0 0 ${40 * k}px rgba(0,0,0,0.6)`}}>{children}</div>
);
const Small: React.FC<{o: number; k: number; x: number; y: number; w?: number; align?: 'left' | 'center' | 'right'; children: React.ReactNode}> =
  ({o, k, x, y, w = 860, align = 'center', children}) => (
  <div style={{position: 'absolute', left: x * k, width: w * k, top: y * k, textAlign: align, opacity: o, fontFamily: SANS,
    fontWeight: 500, fontStyle: 'italic', fontSize: 46 * k, lineHeight: 1.15, color: '#eadfca',
    textShadow: `0 ${2 * k}px ${12 * k}px rgba(0,0,0,0.9), 0 0 ${26 * k}px rgba(0,0,0,0.7)`}}>{children}</div>
);
const Arrow: React.FC<{o: number; k: number; from: [number, number]; to: [number, number]}> = ({o, k, from, to}) => {
  const [x0, y0] = from, [x1, y1] = to, a = Math.atan2(y1 - y0, x1 - x0), L = 22;
  const head = `${x1},${y1} ${x1 - L * Math.cos(a - 0.45)},${y1 - L * Math.sin(a - 0.45)} ${x1 - L * Math.cos(a + 0.45)},${y1 - L * Math.sin(a + 0.45)}`;
  return (
    <svg width={1080 * k} height={1920 * k} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, opacity: o,
      filter: `drop-shadow(0 0 ${6 * k}px rgba(0,0,0,0.9))`}}>
      <line x1={x0} y1={y0} x2={x1 - 0.6 * L * Math.cos(a)} y2={y1 - 0.6 * L * Math.sin(a)} stroke="#f3e6cc" strokeWidth={4} strokeLinecap="round" />
      <polygon points={head} fill="#f3e6cc" />
    </svg>
  );
};

export const BlackHoleReel: React.FC<ShotProps> = (props) => {
  const p = props as BH; const t = useCurrentFrame() / p.fps; const k = p.width / 1080;
  const cam = camReel(t);
  const ov: Ov = {cam, s: sm(TLJ.bend[0], TLJ.bend[1], t), dop: sm(TLJ.dop[0], TLJ.dop[1], t),
    shift: [(HX / 1080) * 2 - 1, ((1920 - HY) / 1920) * 2 - 1]};
  const R = shadowPx(cam.r, 1920);
  const T = TL;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <BHCanvas p={p} ov={ov} />
      <Big o={win(t, -1, T.nope, 0.2)} k={k}>IS THIS A BLACK HOLE?</Big>
      <Small o={win(t, 0.8, T.nope, 0.25)} k={k} x={40} y={1390}>every textbook drawing</Small>
      <Big o={win(t, T.nope, T.bend, 0.12)} k={k}>NOT EVEN CLOSE.</Big>
      <Big o={win(t, T.bend, T.back - 0.1)} k={k}>GRAVITY BENDS LIGHT</Big>
      <Small o={win(t, T.back, T.right - 0.2)} k={k} x={40} y={280}>that's the BACK of the disk</Small>
      <Arrow o={win(t, T.back, T.right - 0.2)} k={k} from={[HX + 60, 360]} to={[HX + 0.35 * R, HY - 1.75 * R]} />
      <Small o={win(t, T.under, T.right + 0.8)} k={k} x={40} y={1390}>…and its UNDERSIDE</Small>
      <Arrow o={win(t, T.under, T.right + 0.8)} k={k} from={[HX - 60, 1375]} to={[HX - 0.55 * R, HY + 1.55 * R]} />
      <Big o={win(t, T.right, T.leftout - 0.2)} k={k}>INTERSTELLAR GOT THIS RIGHT</Big>
      <Big o={win(t, T.leftout, T.dop + 0.8)} k={k}>…BUT LEFT THIS OUT</Big>
      <Big o={win(t, T.real, T.why - 0.1, 0.18)} k={k}>THE REAL ONE.</Big>
      <Big o={win(t, T.why, T.quote - 0.1)} k={k}>40× BRIGHTER</Big>
      <Small o={win(t, T.why + 0.3, T.quote - 0.1)} k={k} x={40} y={HY + 1.25 * R} w={300} align="left">coming<br />at you</Small>
      <Small o={win(t, T.why + 0.3, T.quote - 0.1)} k={k} x={600} y={HY + 1.25 * R} w={300} align="right">going<br />away</Small>
      <Small o={win(t, T.why + 0.8, T.quote - 0.1)} k={k} x={40} y={1390}>gas at half the speed of light</Small>
      <Small o={win(t, T.quote, T.cta - 0.1)} k={k} x={40} y={1300}>Interstellar's team rendered this version too. Their verdict: "exceedingly lopsided."</Small>
      <Small o={win(t, T.cta, TLJ.dur + 1)} k={k} x={40} y={1330}>Want the full 10-minute build?</Small>
      <div style={{position: 'absolute', left: 40 * k, width: 860 * k, top: 1400 * k, textAlign: 'center', opacity: win(t, T.cta + 0.35, TLJ.dur + 1),
        fontFamily: SANS, fontWeight: 800, fontSize: 58 * k, letterSpacing: 2 * k, color: '#ffd9a0',
        textShadow: `0 ${2 * k}px ${14 * k}px rgba(0,0,0,0.9), 0 0 ${30 * k}px rgba(0,0,0,0.7)`}}>Comment BUILD</div>
    </AbsoluteFill>
  );
};
