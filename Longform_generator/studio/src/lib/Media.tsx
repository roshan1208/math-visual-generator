import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, random, staticFile, useVideoConfig} from 'remotion';
import {evolvePath} from '@remotion/paths';
import {C, F, inOut, lerp, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

export const GRADES: Record<string, string> = {
  natural: 'contrast(1.06) saturate(1.05)',
  cool: 'contrast(1.1) saturate(0.88) brightness(0.96) hue-rotate(-6deg)',
  warm: 'sepia(0.14) saturate(1.12) contrast(1.06)',
  archival: 'sepia(0.5) contrast(1.18) saturate(0.65) brightness(0.94)',
  duotone: 'grayscale(1) contrast(1.25) brightness(1.05)',
  space: 'contrast(1.14) saturate(1.18)',
  noir: 'grayscale(1) contrast(1.3) brightness(0.92)',
};

/** One clip/photo filling its box, with a slow camera move. */
export const MediaLayer: React.FC<{m: MediaRef; move?: string; grade?: string; dur?: number; style?: React.CSSProperties; seed?: string}> = ({
  m, move = 'push', grade = 'natural', dur, style, seed = 'm',
}) => {
  const {f, dur: sdur} = useLocal();
  const {fps} = useVideoConfig();
  const D = dur ?? sdur;
  const u = inOut(Math.max(0, Math.min(1, (f + 10) / (D + 20))));
  const [fx, fy] = m.focus ?? [0.5, 0.5];
  let tr = '';
  switch (move) {
    case 'pull': tr = `scale(${lerp(1.17, 1.04, u)})`; break;
    case 'panL': tr = `scale(1.13) translateX(${lerp(3.2, -3.2, u)}%)`; break;
    case 'panR': tr = `scale(1.13) translateX(${lerp(-3.2, 3.2, u)}%)`; break;
    case 'rise': tr = `scale(1.12) translateY(${lerp(2.6, -2.6, u)}%)`; break;
    case 'still': tr = 'scale(1.02)'; break;
    default: tr = `scale(${lerp(1.04, 1.15, u)})`;
  }
  const flicker = grade === 'archival' ? ` brightness(${1 + (random(`${seed}${Math.floor(f / 2)}`) - 0.5) * 0.06})` : '';
  const inner: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', transform: tr, transformOrigin: `${fx * 100}% ${fy * 100}%`,
    filter: (GRADES[grade] ?? GRADES.natural) + flicker};
  return (
    <AbsoluteFill style={{overflow: 'hidden', ...style}}>
      {m.kind === 'video' ? (
        <OffthreadVideo src={staticFile(m.src)} muted trimBefore={Math.round((m.start ?? 0) * fps)} playbackRate={m.rate ?? 1} style={inner} />
      ) : (
        <Img src={staticFile(m.src)} style={inner} />
      )}
      {grade === 'duotone' && (
        <AbsoluteFill style={{background: `linear-gradient(135deg, #1B2A6B 0%, ${C.blue} 45%, ${C.amber} 100%)`, mixBlendMode: 'color', opacity: 0.72}} />
      )}
      {grade === 'archival' && <AbsoluteFill style={{background: 'radial-gradient(ellipse, transparent 50%, rgba(30,15,0,0.55) 100%)'}} />}
    </AbsoluteFill>
  );
};

/** Lower-third key phrase: accent bar + wipe-revealed text. */
export const Tag: React.FC<{text: string; sub?: string; d?: number; light?: boolean}> = ({text, sub, d = 8, light}) => {
  const {f} = useLocal();
  const p = prog(f, d, 20);
  const p2 = prog(f, d + 8, 20);
  return (
    <div style={{position: 'absolute', left: 110, bottom: 120, display: 'flex', alignItems: 'stretch', gap: 22}}>
      <div style={{width: 9, borderRadius: 5, background: C.amber, transform: `scaleY(${p})`, transformOrigin: 'bottom'}} />
      <div style={{clipPath: `inset(0 ${(1 - p2) * 100}% 0 0)`}}>
        <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 64, letterSpacing: 1, textTransform: 'uppercase', lineHeight: 1.02,
          color: light ? C.paperInk : C.white, textShadow: light ? 'none' : '0 4px 24px rgba(0,0,0,0.55)'}}>{text}</div>
        {sub && <div style={{fontFamily: F.body, fontWeight: 500, fontSize: 30, marginTop: 8, color: light ? '#444' : 'rgba(255,255,255,0.82)',
          textShadow: '0 2px 12px rgba(0,0,0,0.5)'}}>{sub}</div>}
      </div>
    </div>
  );
};

export const Stamp: React.FC<{text: string; d?: number}> = ({text, d = 4}) => {
  const {f} = useLocal();
  const p = prog(f, d, 16);
  return (
    <div style={{position: 'absolute', left: 110, top: 86, opacity: p, fontFamily: F.mono, fontSize: 24, letterSpacing: 4, color: 'rgba(255,255,255,0.88)',
      textTransform: 'uppercase', display: 'flex', alignItems: 'center', gap: 14, textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>
      <span style={{width: 12, height: 12, borderRadius: 6, background: C.red, boxShadow: `0 0 12px ${C.red}`}} />{text}
    </div>
  );
};

export const Credit: React.FC<{text?: string}> = ({text}) =>
  text ? (
    <div style={{position: 'absolute', right: 40, bottom: 28, fontFamily: F.mono, fontSize: 17, letterSpacing: 1, color: 'rgba(255,255,255,0.5)'}}>{text}</div>
  ) : null;

/** Hand-drawn style callout on top of footage: circle or arrow + label, drawn on. */
export const Annotation: React.FC<{type?: string; at: [number, number]; label?: string; d?: number}> = ({type = 'circle', at, label, d = 20}) => {
  const {f, width, height} = useLocal();
  const p = prog(f, d, 22);
  const x = at[0] * width, y = at[1] * height;
  const rx = 150, ry = 105;
  const circle = `M ${x + rx} ${y} A ${rx} ${ry} 0 1 1 ${x + rx - 1} ${y - 8}`;
  const ax = x + (x > width / 2 ? -330 : 330), ay = y + (y > height / 2 ? -210 : 210);
  const arrow = `M ${ax} ${ay} Q ${(ax + x) / 2 + 40} ${(ay + y) / 2 - 60} ${x + (ax > x ? 40 : -40)} ${y + (ay > y ? 30 : -30)}`;
  const path = type === 'arrow' ? arrow : circle;
  const ev = evolvePath(p, path);
  const lx = type === 'arrow' ? ax : x + (x > width / 2 ? -rx - 40 : rx + 40);
  const ly = type === 'arrow' ? ay : y - ry - 20;
  return (
    <AbsoluteFill>
      <svg width={width} height={height} style={{position: 'absolute'}}>
        <path d={path} fill="none" stroke={C.amber} strokeWidth={8} strokeLinecap="round" strokeDasharray={ev.strokeDasharray}
          strokeDashoffset={ev.strokeDashoffset} style={{filter: 'drop-shadow(0 3px 10px rgba(0,0,0,0.6))'}} />
      </svg>
      {label && (
        <div style={{position: 'absolute', left: lx, top: ly, transform: `translate(${lx > x ? '0' : '-100%'}, -50%)`, opacity: prog(f, d + 14, 14),
          background: C.amber, color: C.ink, fontFamily: F.display, fontWeight: 800, fontSize: 36, padding: '10px 22px', borderRadius: 10,
          boxShadow: '0 8px 30px rgba(0,0,0,0.45)', whiteSpace: 'nowrap'}}>{label}</div>
      )}
    </AbsoluteFill>
  );
};

export const BottomShade: React.FC<{o?: number}> = ({o = 1}) => (
  <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.0) 42%), linear-gradient(to bottom, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 22%)', opacity: o}} />
);
