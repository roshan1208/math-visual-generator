/** The signature frame (REEL_CARD "Signature frame", 2026-12-20): the one overlay every reel shares, driven by <reel>/frame.json.
 *  1. question header at the top of the safe band; at `answer.at` it turns into the answer in the same place
 *  2. live counter under it: a short label + a number in the brand gold, tabular digits, a small pop on each change
 *  3. optional choice chips (2-3) under the counter; the winner lights up gold at `chips.win_at`
 *  4. the bolt-N mark beside the header, low contrast
 * Fixed brand: one font family (Segoe UI: Black for the header and number, Semibold for labels), white + soft shadow, gold
 * #FFB13B. Layout never changes per reel. Header type test (REEL_CARD, 2026-12-23): frame.json "type" may set the header's font,
 * weight, colour, accent, letter spacing, a contrast plate and the answer's entrance; omitted = the brand look above.
 * Times are reel seconds. Drawn in design px (1080 wide) and scaled by k. Used by SpecShot (spec.frame) and by the
 * transparent `signature-frame` comp, so Manim / python reels can composite the same overlay. */
import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';

type Chips = {items: string[]; in: number; out?: number; hide?: [number, number][]; win?: number; win_at?: number};
type Key = [number, number | string | null] | [number, number | string | null, string, string?, number?];   // [t, value, label?, unit?, decimals?]; a string value is shown as is (e.g. "0.999…")
export type FrameSpec = {
  question?: string;                      // "\n" splits lines; 3-6 words
  answer?: {text: string; at: number};    // *word* = gold
  header?: [number, string][];            // or: several steps [t, text] (a bet, its answer, a second bet, ...), each swapping in place
  y?: number;                             // header top (design px), default 236
  in?: number; out?: number;              // header window (default -1 .. dur + 1)
  counter?: {label: string; unit?: string; decimals?: number; placeholder?: string; in?: number; out?: number;
    keys: Key[]};                          // step keys: [time, value]; null shows the placeholder; a key may switch label/unit/decimals
  chips?: Chips | Chips[];                // one set, or several sets one after another
  mark?: boolean;
  type?: HeaderType;                      // header type treatment from the reel's world (2026-12-23 test); position and size stay fixed
  kicker?: {text: string; out?: number};  // Subscriber test (REEL_CARD 2026-12-21): a series line above the header, e.g. "FAMOUS CLAIMS, TESTED";
                                          // off by default; when set, the header moves down by KICK_H so the kicker sits at y
};
export type HeaderType = {
  font?: string;                          // CSS font-family, e.g. "'Rockwell Extra Bold', Rockwell, serif"
  weight?: number;                        // default 900
  color?: string;                         // header ink, default white
  accent?: string;                        // *word* colour and the swap glow, default the brand gold
  spacing?: number;                       // letter spacing, design px
  plate?: string;                         // optional rgba plate behind the header for contrast on busy/bright scenes
  entrance?: 'rise' | 'stamp' | 'wipe' | 'drift';   // how each new step (the answer) arrives; default rise; drift = floats up slowly while its letter spacing closes (weightless)

  form?: 'overlay' | 'scene';             // Reel v4 §7 (2026-12-27): 'scene' = the hero draws the header/counter/chips inside its world
                                          // (marquee, plaque, sign, HUD...); this overlay then draws only the N mark. Default 'overlay'.
};

export const GOLD = '#FFB13B';
const INK = '#FFFFFF';
const HEAD = "'Segoe UI Black', 'Segoe UI', Arial, sans-serif";
const LAB = "'Segoe UI Semibold', 'Segoe UI', Arial, sans-serif";
const SHADOW = (k: number, a = 0.85) => `0 ${3 * k}px ${14 * k}px rgba(0,0,0,${a}), 0 0 ${34 * k}px rgba(0,0,0,${a * 0.55})`;
const HEAD_PX = 82, HEAD_LH = 1.04, COUNT_PX = 72, CHIP_H = 74, KICK_PX = 44, KICK_H = 66;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const ease = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const backOut = (x: number) => { const t = clamp01(x), c = 1.7, y = t - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const win = (t: number, a: number, b: number, f = 0.25) => ease((t - a) / f) * (1 - ease((t - b) / f));

/** "*90%*" -> gold span */
const rich = (s: string, accent = GOLD) => s.split('\n').flatMap((line, li) => {
  const parts = line.split('*').map((p, i) => (i % 2 ? <span key={`${li}-${i}`} style={{color: accent}}>{p}</span> : p));
  return li ? [<br key={`br${li}`} />, ...parts] : parts;
});

const stepAt = (keys: {0: number}[], t: number) => {
  let i = -1;
  for (let j = 0; j < keys.length; j++) if (keys[j][0] <= t) i = j;
  return i;
};

export const SignatureFrame: React.FC<{f: FrameSpec; t: number; k: number; dur: number}> = ({f, t, k, dur}) => {
  const yk = f.y ?? 236, y0 = yk + (f.kicker ? KICK_H : 0);
  const steps: [number, string][] = f.header ?? [[-1, f.question ?? ''], ...(f.answer ? [[f.answer.at, f.answer.text] as [number, string]] : [])];
  const lines = Math.max(...steps.map(([, s]) => s.split('\n').length));
  const headH = lines * HEAD_PX * HEAD_LH;
  const hO = win(t, f.in ?? -1, f.out ?? dur + 1, 0.3);
  const L = 50, W = 870;                                  // the safe band: x 50..920 (right 140 px stay clear)

  // header: each step swaps into the same place; the old line is gone before the new one rises (no double text)
  const si = Math.max(0, stepAt(steps, t));
  const at = steps[si][0];
  const sw = si > 0 ? clamp01((t - at) / ((f.type?.entrance ?? 'rise') === 'drift' ? 1.1 : 0.45)) : 1;
  const prevO = si > 0 ? 1 - ease(sw / 0.3) : 0, curO = si > 0 ? ease((sw - 0.3) / 0.7) : 1;
  const flash = si > 0 && t > at ? Math.exp(-(t - at - 0.2) * 3.2) * (t > at + 0.2 ? 1 : (t - at) / 0.2) : 0;
  const ty = f.type ?? {};
  const accent = ty.accent ?? GOLD, ent = ty.entrance ?? 'rise';
  const glow = (fl: number) => fl > 0 ? `, 0 0 ${40 * fl * k}px ${accent}${Math.round(0xCC * Math.min(1, fl)).toString(16).padStart(2, '0')}` : '';
  const line = (txt: string, o: number, dy: number, fl: number, p = 1) => (
    <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center',
      fontFamily: ty.font ?? HEAD, fontWeight: ty.weight ?? 900, letterSpacing: (ty.spacing ?? 0) * k, fontSize: HEAD_PX * k * (1 + 0.06 * fl),
      lineHeight: HEAD_LH, color: ty.color ?? INK, opacity: o, textShadow: `${SHADOW(k)}${glow(fl)}`,
      transform: ent === 'stamp' ? `scale(${1 + 0.35 * (1 - backOut(p))})` : ent === 'drift' && p < 1 ? `translateY(${46 * (1 - ease(p)) * k}px)` : `translateY(${dy * k}px)`,
      ...(ent === 'drift' && p < 1 ? {letterSpacing: ((ty.spacing ?? 0) + 18 * (1 - ease(p))) * k, filter: `blur(${(4 * (1 - ease(p)) * k).toFixed(2)}px)`} : {}),
      clipPath: ent === 'wipe' && p < 1 ? `inset(0 ${100 * (1 - ease(p))}% 0 0)` : undefined}}><span>{rich(txt, accent)}</span></div>
  );
  const inP = si > 0 ? clamp01((sw - 0.3) / 0.7) : 1;
  const head = (
    <div style={{position: 'absolute', left: L * k, top: y0 * k, width: W * k, height: headH * k, opacity: hO}}>
      {ty.plate && <div style={{position: 'absolute', inset: `${-18 * k}px ${-24 * k}px`, borderRadius: 18 * k, background: ty.plate}} />}
      {prevO > 0.002 && line(steps[si - 1][1], prevO, -26 * ease(sw / 0.3), 0)}
      {curO > 0.002 && line(steps[si][1], ent === 'rise' ? curO : (si > 0 ? Math.min(1, inP * 3) : 1), si > 0 ? 30 * (1 - backOut(inP)) : 0, flash, inP)}
    </div>
  );

  // brand mark: left of the header's first line, low contrast
  const mark = f.mark !== false && (
    <img src={staticFile('brand_mark.png')} style={{position: 'absolute', left: (L - 6) * k, top: (yk - 64) * k, width: 52 * k, height: 52 * k,
      opacity: 0.42 * hO, filter: 'grayscale(0.25)'}} />
  );
  // series kicker (Subscriber test): small caps line in the header's ink, thin rules either side, gone at kicker.out
  const kO = f.kicker ? win(t, -1, f.kicker.out ?? dur + 1, 0.3) * hO : 0;
  const kicker = f.kicker && kO > 0.002 && (
    <div style={{position: 'absolute', left: L * k, top: yk * k, width: W * k, height: KICK_PX * 1.2 * k, display: 'flex', alignItems: 'center',
      justifyContent: 'center', gap: 18 * k, opacity: kO}}>
      <div style={{width: 54 * k, height: 3 * k, background: ty.color ?? INK, opacity: 0.7, boxShadow: SHADOW(k, 0.6)}} />
      <span style={{fontFamily: ty.font ?? LAB, fontWeight: 700, fontSize: KICK_PX * k, letterSpacing: 7 * k, color: ty.color ?? INK, whiteSpace: 'nowrap',
        textShadow: SHADOW(k)}}>{f.kicker.text}</span>
      <div style={{width: 54 * k, height: 3 * k, background: ty.color ?? INK, opacity: 0.7, boxShadow: SHADOW(k, 0.6)}} />
    </div>
  );

  // counter
  let counter: React.ReactNode = null;
  const c = f.counter;
  const cy = y0 + headH + 16;
  if (c) {
    const o = win(t, c.in ?? -1, c.out ?? dur + 1, 0.25) * hO;
    const i = stepAt(c.keys, t);
    const key = i >= 0 ? c.keys[i] : null;
    const v = key ? key[1] : null;
    const label = (key && key[2]) ?? c.label, unit = (key && key[3]) ?? c.unit ?? '', dec = (key && key[4]) ?? c.decimals ?? 0;
    const since = key ? t - key[0] : 9;
    const pop = i > 0 ? Math.exp(-since * 14) : 0;
    const txt = v === null ? (c.placeholder ?? '?') : typeof v === 'string' ? `${v}${unit}` : `${v.toFixed(dec)}${unit}`;
    if (o > 0.002) counter = (
      <div style={{position: 'absolute', left: L * k, top: cy * k, width: W * k, display: 'flex', justifyContent: 'center', alignItems: 'baseline',
        gap: 22 * k, opacity: o, whiteSpace: 'nowrap'}}>
        <span style={{fontFamily: LAB, fontWeight: 600, fontSize: 44 * k, letterSpacing: 5 * k, color: 'rgba(255,255,255,0.88)', textShadow: SHADOW(k)}}>{label}</span>
        <span style={{fontFamily: HEAD, fontWeight: 900, fontSize: COUNT_PX * k, color: GOLD, fontVariantNumeric: 'tabular-nums',
          display: 'inline-block', minWidth: (txt.length * 0.6 * COUNT_PX) * k, textAlign: 'left',
          transform: `scale(${1 + 0.07 * pop})`, transformOrigin: '0% 70%', textShadow: SHADOW(k)}}>{txt}</span>
      </div>
    );
  }

  // chips
  const chips: React.ReactNode[] = [];
  for (const ch of f.chips ? (Array.isArray(f.chips) ? f.chips : [f.chips]) : []) {
    let o = win(t, ch.in, ch.out ?? dur + 1, 0.3) * hO;
    for (const [h0, h1] of ch.hide ?? []) o *= 1 - win(t, h0, h1, 0.3);
    const won = ch.win !== undefined && ch.win_at !== undefined ? clamp01((t - ch.win_at) / 0.35) : 0;
    const top = cy + (c ? COUNT_PX * 1.12 + 14 : 0);
    if (o > 0.002) chips.push(
      <div key={ch.in} style={{position: 'absolute', left: L * k, top: top * k, width: W * k, display: 'flex', justifyContent: 'center', gap: 22 * k, opacity: o}}>
        {ch.items.map((s, i) => {
          const isWin = i === ch.win, w = isWin ? won : 0, lose = ch.win !== undefined && !isWin ? won : 0;
          const enter = backOut((t - ch.in - i * 0.08) / 0.35);
          return (
            <div key={i} style={{height: CHIP_H * k, minWidth: 170 * k, padding: `0 ${30 * k}px`, borderRadius: CHIP_H / 2 * k, boxSizing: 'border-box',
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: 46 * k,
              color: w > 0.5 ? '#1A1206' : INK, fontVariantNumeric: 'tabular-nums',
              background: w > 0 ? `rgba(255,177,59,${0.25 + 0.75 * w})` : 'rgba(8,12,20,0.58)',
              border: `${3 * k}px solid ${w > 0 ? GOLD : 'rgba(255,255,255,0.55)'}`,
              boxShadow: w > 0 ? `0 0 ${36 * w * k}px rgba(255,177,59,${0.7 * w})` : `0 ${4 * k}px ${16 * k}px rgba(0,0,0,0.45)`,
              opacity: 1 - 0.55 * lose, transform: `scale(${(0.6 + 0.4 * enter) * (1 + 0.1 * w * Math.exp(-(t - (ch.win_at ?? 0)) * 3))})`,
              textShadow: w > 0.5 ? 'none' : SHADOW(k, 0.6)}}>{s}</div>
          );
        })}
      </div>
    );
  }
  if (f.type?.form === 'scene') return <>{mark}</>;   // text lives in the hero's world (Reel v4 §7); frame.json keeps the steps for checks
  return <>{mark}{kicker}{head}{counter}{chips}</>;
};

/** The overlay alone on a transparent background (for Manim / python reels): props {frame, dur}. */
export const SignatureFrameComp: React.FC<{frame: FrameSpec; dur: number; fps: number; width: number}> = (p) => {
  const t = useCurrentFrame() / p.fps;
  return <AbsoluteFill><SignatureFrame f={p.frame} t={t} k={p.width / 1080} dur={p.dur} /></AbsoluteFill>;
};
