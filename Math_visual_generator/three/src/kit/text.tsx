/** On-screen text templates, pulled out of the reels/3D shots (black_hole_reel Big/Small/CTA, the 7 copies of the
 * corner "NOT TO SCALE" Note, the Pin labels). All sizes are in design pixels (1080 wide for reels, 1920 for 16:9);
 * k = render width / design width scales them, so 540-px drafts match HD layouts.
 * Styles come from the look preset (core/looks/<look>.json "text"); a shot only gives position, words and timing. */
import React from 'react';
import * as THREE from 'three';
import {Cam, MONO, project, SANS} from '../lib';
export type {Cam};

export type Shadow = {dy: number; blur: number; a: number; glow: number; ga: number};
export type TextStyle = {
  font?: string; weight?: number; italic?: boolean; size: number; lineHeight?: number; letterSpacing?: number;
  color: string; shadow?: Shadow; rise?: number;     // rise: px the line slides up while fading in (0 = none)
};

const FONTS: Record<string, string> = {sans: SANS, mono: MONO};
/** Look presets name fonts as "sans" / "mono" (the kit's loaded Google fonts) or any CSS family installed locally. */
export const fontOf = (f?: string) => (f ? FONTS[f] ?? f : SANS);

const shadowCss = (s: Shadow, k: number) =>
  `0 ${s.dy * k}px ${s.blur * k}px rgba(0,0,0,${s.a}), 0 0 ${s.glow * k}px rgba(0,0,0,${s.ga})`;

/** Lines split on "\n" (the hand-written <br />). */
const lines = (text: string) => text.split('\n').flatMap((l, i) => (i ? [<br key={i} />, l] : [l]));

/** A text block: headline, sub-line, CTA... (template "text"). */
export const TextBlock: React.FC<{o: number; k: number; x: number; y: number; w: number; align?: 'left' | 'center' | 'right'; style: TextStyle; text: string}> =
  ({o, k, x, y, w, align = 'center', style: s, text}) => (
  <div style={{position: 'absolute', left: x * k, width: w * k, top: y * k, textAlign: align, opacity: o,
    ...(s.rise ? {transform: `translateY(${(1 - o) * s.rise * k}px)`} : {}),
    fontFamily: fontOf(s.font), fontWeight: s.weight ?? 500, ...(s.italic ? {fontStyle: 'italic'} : {}), fontSize: s.size * k,
    ...(s.lineHeight !== undefined ? {lineHeight: s.lineHeight} : {}),
    ...(s.letterSpacing !== undefined ? {letterSpacing: s.letterSpacing * k} : {}),
    color: s.color, ...(s.shadow ? {textShadow: shadowCss(s.shadow, k)} : {})}}>{lines(text)}</div>
);

/** A callout arrow from one design-space point to another (template "arrow"). */
export const Arrow: React.FC<{o: number; k: number; from: [number, number]; to: [number, number]; color?: string; width?: number; head?: number;
  W?: number; H?: number}> = ({o, k, from, to, color = '#f3e6cc', width = 4, head = 22, W = 1080, H = 1920}) => {
  const [x0, y0] = from, [x1, y1] = to, a = Math.atan2(y1 - y0, x1 - x0), L = head;
  const hd = `${x1},${y1} ${x1 - L * Math.cos(a - 0.45)},${y1 - L * Math.sin(a - 0.45)} ${x1 - L * Math.cos(a + 0.45)},${y1 - L * Math.sin(a + 0.45)}`;
  return (
    <svg width={W * k} height={H * k} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0, opacity: o,
      filter: `drop-shadow(0 0 ${6 * k}px rgba(0,0,0,0.9))`}}>
      <line x1={x0} y1={y0} x2={x1 - 0.6 * L * Math.cos(a)} y2={y1 - 0.6 * L * Math.sin(a)} stroke={color} strokeWidth={width} strokeLinecap="round" />
      <polygon points={hd} fill={color} />
    </svg>
  );
};

/** The small corner note ("NOT TO SCALE", "ILLUSTRATIVE WEATHER") every 3D video re-wrote (template "note").
 * Top-right by default; reels must keep it below y = 220 and left of x = 940 (safe zones). */
export const CornerNote: React.FC<{o: number; k: number; lines: string[]; color: string; font?: string; size?: number; right?: number; top?: number;
  letterSpacing?: number}> = ({o, k, lines: ls, color, font = 'mono', size = 19, right = 44, top = 36, letterSpacing = 2.5}) =>
  o <= 0.01 ? null : (
    <div style={{position: 'absolute', right: right * k, top: top * k, opacity: o, textAlign: 'right', fontFamily: fontOf(font), color,
      fontSize: size * k, letterSpacing: letterSpacing * k, lineHeight: 1.5, textShadow: '0 0 10px rgba(0,0,0,0.9)'}}>
      {ls.map((l, i) => <div key={i}>{l}</div>)}
    </div>
  );

/** Screen position (render px) of a 3D point for PinLabel; null when behind the camera. */
export const pinAt = (at: THREE.Vector3, cam: Cam, width: number, height: number) => {
  const p = project(at, cam, width, height);
  return p.vis ? {x: p.x, y: p.y} : null;
};

/** A label with a short leader tick at a point (template "pin"): a 3D point via pinAt, or a fixed screen point.
 * side "l" puts the text left of the point. */
export const PinLabel: React.FC<{p: {x: number; y: number} | null; k: number; text: string; sub?: string; color: string;
  o: number; side?: 'l' | 'r'; size?: number; font?: string}> = ({p, k, text, sub, color, o, side = 'r', size = 38, font = 'sans'}) => {
  if (o <= 0.01 || !p) return null;
  const left = side === 'l';
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y, opacity: o, textAlign: left ? 'right' : 'left',
      transform: left ? `translate(calc(-100% - ${26 * k}px),-50%)` : `translate(${26 * k}px,-50%)`}}>
      <div style={{position: 'absolute', [left ? 'right' : 'left']: -26 * k, top: '50%', width: 18 * k, height: 3 * k, background: color}} />
      <div style={{fontFamily: fontOf(font), fontWeight: 700, fontSize: size * k, letterSpacing: 3 * k, color, whiteSpace: 'nowrap',
        textShadow: '0 0 18px rgba(0,0,0,0.95)'}}>{text}</div>
      {sub && <div style={{fontFamily: fontOf(font), fontSize: size * 0.6 * k, color, opacity: 0.75, whiteSpace: 'nowrap', marginTop: 2 * k}}>{sub}</div>}
    </div>
  );
};
