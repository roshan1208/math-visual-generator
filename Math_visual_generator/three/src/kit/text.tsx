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
  swing?: number;                                     // swing: deg the line swings down on a top hinge, like a door (overshoots)
  focus?: number;                                     // focus: px of blur the line pulls into focus from (a lens finding it), with a slight settle
  fill?: string;                                      // fill: the glyphs fill with this colour's light from the bottom up, like a level rising
                                                      //   (drains on the way out); the outline shows first, faint
  roll?: number;                                      // roll: deg each letter turns through as it rolls in from the left and settles upright,
                                                      //   one after another (like a coin rolling to a stop)
  ripple?: number;                                    // ripple: px a damped wave lifts the letters by as it travels left to right and settles
                                                      //   (like a water surface going still); each letter clears from a faint blur
  bob?: number;                                       // bob: px each word drops in from above by, dips below its line and bobs back up
                                                      //   to rest, one word after another (like a float landing on water)
  pierce?: string;                                    // pierce: a glowing needle of this colour streaks through the line left to right and
                                                      //   the words appear in its wake (withdraws right to left on the way out)
  decode?: boolean;                                   // decode: each letter flickers through random glyphs and locks in, left to right,
};                                                    //   like a telemetry readout resolving (scrambles back out right to left)
const backOut = (x: number) => { const c = 1.9, y = x - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const swingCss = (o: number, deg: number) => ({transform: `perspective(900px) rotateX(${(-deg * (1 - backOut(o))).toFixed(2)}deg)`, transformOrigin: '50% 0%'});

const focusCss = (o: number, px: number, k: number) => {
  const u = 1 - Math.min(1, Math.max(0, o)), e = u * u;
  return {filter: e > 0.002 ? `blur(${(px * e * k).toFixed(2)}px)` : undefined, transform: `scale(${(1 + 0.08 * e).toFixed(4)})`};
};

/** fill: a bright meniscus line climbs the glyphs; below it the style colour, above it a faint ghost. */
const fillCss = (o: number, c: string, top: string, s: Shadow | undefined, k: number) => {
  const e = Math.min(1, Math.max(0, o)), f = e * e * (3 - 2 * e), lv = (100 * f).toFixed(1);
  // backgroundImage, not the `background` shorthand: React re-sets a changed shorthand per frame, which resets background-clip
  return {backgroundImage: `linear-gradient(to top, ${c} 0%, ${c} ${lv}%, ${top} ${lv}%, rgba(255,255,255,0.16) calc(${lv}% + 2px))`,
    WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', WebkitTextFillColor: 'transparent', textShadow: 'none',
    filter: s ? `drop-shadow(0 ${s.dy * k}px ${s.blur * 0.6 * k}px rgba(0,0,0,${s.a}))` : undefined,
    opacity: Math.min(1, 3 * e)} as React.CSSProperties;
};

const FONTS: Record<string, string> = {sans: SANS, mono: MONO};
/** Look presets name fonts as "sans" / "mono" (the kit's loaded Google fonts) or any CSS family installed locally. */
export const fontOf = (f?: string) => (f ? FONTS[f] ?? f : SANS);

const shadowCss = (s: Shadow, k: number) =>
  `0 ${s.dy * k}px ${s.blur * k}px rgba(0,0,0,${s.a}), 0 0 ${s.glow * k}px rgba(0,0,0,${s.ga})`;

/** Lines split on "\n" (the hand-written <br />). */
const lines = (text: string) => text.split('\n').flatMap((l, i) => (i ? [<br key={i} />, l] : [l]));

/** roll: letters roll in from the left in a wave, each turning through `deg` and settling upright with a small overshoot. */
const rollLines = (text: string, o: number, deg: number) => {
  const chars = [...text.replace(/\n/g, '')].length, st = 0.5 / Math.max(1, chars);
  let n = 0;
  return text.split('\n').flatMap((l, li) => {
    const row = [...l].map((ch, ci) => {
      const i = n++, p = Math.min(1, Math.max(0, (o - i * st) / 0.5)), e = backOut(p);
      return <span key={`${li}-${ci}`} style={{display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, 2.2 * p),
        transform: `translateX(${(-(1 - e) * 0.9).toFixed(3)}em) rotate(${(-(1 - e) * deg).toFixed(2)}deg)`, transformOrigin: '50% 62%'}}>{ch}</span>;
    });
    return li ? [<br key={`br${li}`} />, ...row] : row;
  });
};

/** ripple: a wave crest runs through the letters left to right; each bobs up, overshoots down and settles flat. */
const rippleLines = (text: string, o: number, amp: number, k: number) => {
  const chars = [...text.replace(/\n/g, '')].length, st = 0.45 / Math.max(1, chars);
  let n = 0;
  return text.split('\n').flatMap((l, li) => {
    const row = [...l].map((ch, ci) => {
      const i = n++, p = Math.min(1, Math.max(0, (o - i * st) / 0.55));
      const y = amp * k * Math.exp(-4.2 * p) * Math.cos(p * Math.PI * 2.6) * (p > 0 ? 1 : 0) + (p <= 0 ? amp * k : 0);
      const b = (1 - p) * (1 - p) * 6 * k;
      return <span key={`${li}-${ci}`} style={{display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, 2.5 * p),
        transform: `translateY(${y.toFixed(2)}px)`, filter: b > 0.05 ? `blur(${b.toFixed(2)}px)` : undefined}}>{ch}</span>;
    });
    return li ? [<br key={`br${li}`} />, ...row] : row;
  });
};

/** bob: words drop in one after another from `amp` px above, sink past their line and bob back to rest (damped). */
const bobLines = (text: string, o: number, amp: number, k: number) => {
  const words = text.replace(/\n/g, ' ').split(' ').filter(Boolean).length, st = 0.35 / Math.max(1, words);
  let n = 0;
  return text.split('\n').flatMap((l, li) => {
    const row = l.split(' ').flatMap((wd, wi) => {
      const i = n++, p = Math.min(1, Math.max(0, (o - i * st) / 0.65));
      // fall (first 22%), then a damped heave about the line
      const y = p < 0.22 ? -amp * (1 - (p / 0.22) ** 2) : amp * 0.42 * Math.exp(-5.5 * (p - 0.22)) * Math.sin((p - 0.22) * Math.PI * 3.4);
      const sp = <span key={`${li}-${wi}`} style={{display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, 4 * p),
        transform: `translateY(${(y * k).toFixed(2)}px)`}}>{wd}</span>;
      return wi ? [' ', sp] : [sp];
    });
    return li ? [<br key={`br${li}`} />, ...row] : row;
  });
};

/** pierce: the line is revealed behind a bright needle travelling left to right (clip wipe + a glowing bar at the edge). */
const pierceWrap = (body: React.ReactNode, o: number, c: string, k: number) => {
  const e = Math.min(1, Math.max(0, o)), f = 1 - (1 - e) ** 3, lv = 100 * f, bar = Math.sin(Math.PI * Math.min(1, e * 1.08));
  return (
    <span style={{position: 'relative', display: 'inline-block'}}>
      <span style={{display: 'inline-block', clipPath: `inset(-30% ${(100 - lv).toFixed(2)}% -30% -8%)`}}>{body}</span>
      {bar > 0.01 && <span style={{position: 'absolute', left: `${lv.toFixed(2)}%`, top: '8%', bottom: '8%', width: 5 * k, marginLeft: -2.5 * k,
        borderRadius: 3 * k, background: '#fff', opacity: bar, boxShadow: `0 0 ${10 * k}px ${c}, 0 0 ${28 * k}px ${c}, 0 0 ${54 * k}px ${c}`}} />}
    </span>
  );
};

/** decode: letters lock in left to right; the ones not locked yet show a glyph that changes ~20 times a second (seeded). */
const GLYPHS = 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789';
const decodeLines = (text: string, o: number) => {
  const chars = [...text.replace(/\n/g, '')].length, e = Math.min(1, Math.max(0, o));
  let n = 0;
  return text.split('\n').flatMap((l, li) => {
    const row = [...l].map((ch, ci) => {
      const i = n++, lock = (i + 1) / chars;
      if (ch === ' ' || e >= lock * 0.85 + 0.15) return <span key={ci}>{ch}</span>;
      if (e < lock * 0.85 - 0.12) return <span key={ci} style={{opacity: 0}}>{ch}</span>;
      const g = GLYPHS[Math.floor(Math.abs(Math.sin((i + 1) * 91.7 + Math.floor(e * 60) * 13.1)) * 43758.5) % GLYPHS.length];
      return <span key={ci} style={{display: 'inline-block', width: 0, overflow: 'visible', whiteSpace: 'pre', opacity: 0.75}}><span style={{display: 'inline-block'}}>{g}</span><span style={{visibility: 'hidden'}}>{ch}</span></span>;
    });
    return li ? [<br key={`b${li}`} />, ...row] : row;
  });
};

/** A text block: headline, sub-line, CTA... (template "text"). */
export const TextBlock: React.FC<{o: number; k: number; x: number; y: number; w: number; align?: 'left' | 'center' | 'right'; style: TextStyle; text: string}> =
  ({o, k, x, y, w, align = 'center', style: s, text}) => (
  <div style={{position: 'absolute', left: x * k, width: w * k, top: y * k, textAlign: align, opacity: o,
    ...(s.rise ? {transform: `translateY(${(1 - o) * s.rise * k}px)`} : {}), ...(s.swing ? swingCss(o, s.swing) : {}),
    ...(s.focus ? focusCss(o, s.focus, k) : {}),
    fontFamily: fontOf(s.font), fontWeight: s.weight ?? 500, ...(s.italic ? {fontStyle: 'italic'} : {}), fontSize: s.size * k,
    ...(s.lineHeight !== undefined ? {lineHeight: s.lineHeight} : {}),
    ...(s.letterSpacing !== undefined ? {letterSpacing: s.letterSpacing * k} : {}),
    color: s.color, ...(s.shadow ? {textShadow: shadowCss(s.shadow, k)} : {}), ...(s.fill ? fillCss(o, s.color, s.fill, s.shadow, k) : {}),
    ...(s.roll || s.ripple || s.bob ? {opacity: 1} : {}), ...(s.pierce ? {opacity: Math.min(1, 4 * o)} : {}), ...(s.decode ? {opacity: Math.min(1, 3 * o)} : {})}}>
    {s.roll ? rollLines(text, o, s.roll) : s.ripple ? rippleLines(text, o, s.ripple, k) : s.bob ? bobLines(text, o, s.bob, k)
      : s.pierce ? pierceWrap(lines(text), o, s.pierce, k) : s.decode ? decodeLines(text, o) : lines(text)}</div>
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
