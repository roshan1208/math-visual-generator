import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Background} from '../fx/Backgrounds';
import {MediaLayer} from '../lib/Media';
import {C, F, LOOK, PAL, alpha, prog, useLocal, wordIn} from '../theme';
import type {MediaRef} from '../types';

type W = {w: string; t: number};
type P = {style?: string; lines?: string[]; text?: string; accent?: number; accentWords?: string[]; words?: W[]; media?: MediaRef; kicker?: string; title?: string};

const sizeFor = (lines: string[], max = 210, min = 92) => {
  const L = Math.max(...lines.map((l) => l.length), 1);
  return Math.max(min, Math.min(max, Math.floor(1650 / (L * 0.6))));
};

const isAccent = (w: string, list?: string[]) => !!list?.some((a) => w.toLowerCase().replace(/[^a-z0-9%$]/g, '') === a.toLowerCase().replace(/[^a-z0-9%$]/g, ''));

/** Big stacked words; each word rises out of blur, one accent line. */
const Stack: React.FC<{p: P}> = ({p}) => {
  const {f, pal} = useLocal();
  const wrap = (t: string) => t.split(' ').reduce<string[]>((acc, w) => {   // no explicit lines: wrap so a long headline never leaves the frame
    const last = acc[acc.length - 1];
    if (last !== undefined && (last + ' ' + w).length <= 16) acc[acc.length - 1] = last + ' ' + w; else acc.push(w);
    return acc;
  }, []);
  const lines = (p.lines?.length ? p.lines : wrap(p.text ?? '')).map((l) => l.toUpperCase());
  const size = sizeFor(lines);
  const acc = p.accent ?? lines.length - 1;
  let k = 0;
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      {p.kicker && <div style={{fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: pal.sub, marginBottom: 28, opacity: prog(f, 0, 14)}}>{p.kicker.toUpperCase()}</div>}
      {lines.map((line, li) => (
        <div key={li} style={{display: 'flex', gap: size * 0.26, lineHeight: 1.0, marginTop: li ? size * 0.08 : 0}}>
          {line.split(' ').map((w, wi) => {
            const d = 2 + 3.2 * k++;
            const e = prog(f, d, 16);
            return (
              <span key={wi} style={{fontFamily: F.display, fontWeight: 900, fontSize: size,
                color: li === acc ? pal.accent : pal.fg, ...wordIn(e, size, -size * 0.02), display: 'inline-block'}}>{w}</span>
            );
          })}
        </div>
      ))}
      <div style={{height: 10, width: 300, marginTop: size * 0.32, borderRadius: 5, background: pal.accent2, transform: `scaleX(${prog(f, 8 + 3.2 * k, 22)})`}} />
    </AbsoluteFill>
  );
};

/** Full sentence on screen; each word lights up exactly as it is spoken. */
const Reveal: React.FC<{p: P}> = ({p}) => {
  const {f, fps, dur, pal} = useLocal();
  const words: W[] = p.words?.length ? p.words : (p.text ?? '').split(' ').map((w, i, a) => ({w, t: (i / a.length) * (dur / fps) * 0.85}));
  const n = words.reduce((s, x) => s + x.w.length + 1, 0);
  const size = n > 120 ? 66 : n > 80 ? 76 : 90;
  return (
    <AbsoluteFill style={{justifyContent: 'center', padding: '0 230px'}}>
      {p.kicker && <div style={{fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: pal.accent, marginBottom: 34, opacity: prog(f, 0, 14)}}>{p.kicker.toUpperCase()}</div>}
      <div style={{display: 'flex', flexWrap: 'wrap', columnGap: size * 0.3, rowGap: size * 0.16}}>
        {words.map((x, i) => {
          const on = prog(f, x.t * fps - 2, 8);
          const acc = isAccent(x.w, p.accentWords);
          return (
            <span key={i} style={{fontFamily: F.display, fontWeight: 800, fontSize: size, lineHeight: 1.12, letterSpacing: -1,
              color: acc && on > 0.5 ? pal.accent : pal.fg, opacity: 0.18 + 0.82 * on, transform: `translateY(${(1 - on) * 10}px)`}}>{x.w}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Footage visible only through giant letters (multiply knock-out). */
const Mask: React.FC<{p: P}> = ({p}) => {
  const {f, dur} = useLocal();
  const lines = (p.lines?.length ? p.lines : [p.text ?? '']).map((l) => l.toUpperCase());
  const size = sizeFor(lines, 330, 150);
  const e = prog(f, -4, 26);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {p.media && <MediaLayer m={p.media} move="pull" grade="space" />}
      <AbsoluteFill style={{background: '#000', mixBlendMode: 'multiply', justifyContent: 'center', alignItems: 'center',
        transform: `scale(${1.12 - 0.12 * e + 0.04 * (f / dur)})`}}>
        {lines.map((l, i) => (
          <div key={i} style={{fontFamily: F.display, fontWeight: 900, fontSize: size, lineHeight: 0.92, color: '#fff', letterSpacing: -size * 0.03}}>{l}</div>
        ))}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse, transparent 40%, rgba(0,0,0,0.6) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Ink on paper with a highlighter dragged across the key words. */
const Marker: React.FC<{p: P}> = ({p}) => {
  const {f, fps, dur} = useLocal();
  const text = p.text ?? (p.lines ?? []).join(' ');
  const words = text.split(' ');
  const accIdx = words.map((w, i) => (isAccent(w, p.accentWords) ? i : -1)).filter((i) => i >= 0);
  const first = accIdx.length ? accIdx[0] : 0;
  return (
    <AbsoluteFill style={{justifyContent: 'center', padding: '0 250px'}}>
      <Background kind="paper" />
      <div style={{position: 'relative', display: 'flex', flexWrap: 'wrap', columnGap: 26, rowGap: 14}}>
        {words.map((w, i) => {
          const acc = accIdx.includes(i);
          const hp = acc ? prog(f, 14 + (i - first) * 4, 14) : 0;
          return (
            <span key={i} style={{position: 'relative', fontFamily: F.serif, fontWeight: 600, fontSize: 84, lineHeight: 1.18, color: C.paperInk,
              opacity: prog(f, i * 1.5, 10)}}>
              {acc && <span style={{position: 'absolute', left: -8, right: -8, top: '16%', bottom: '6%', background: PAL.hl,
                transform: `scaleX(${hp})`, transformOrigin: 'left', borderRadius: 6, zIndex: 0}} />}
              <span style={{position: 'relative'}}>{w}</span>
            </span>
          );
        })}
      </div>
      {p.kicker && <div style={{position: 'absolute', left: 250, top: 160, fontFamily: F.mono, fontSize: 24, letterSpacing: 6, color: '#7A6A50'}}>{p.kicker.toUpperCase()}</div>}
      <div style={{position: 'absolute', right: 120, bottom: 90, width: 120, height: 2, background: '#9E8E70', opacity: 0.5 + 0 * (fps + dur)}} />
    </AbsoluteFill>
  );
};

/** Terminal / telemetry log typed out line by line. */
const Typewriter: React.FC<{p: P}> = ({p}) => {
  const {f, dur} = useLocal();
  const lines = p.lines?.length ? p.lines : [p.text ?? ''];
  const total = lines.reduce((s, l) => s + l.length, 0);
  const shown = Math.floor(Math.min(1, f / (dur * 0.65)) * total);
  let used = 0;
  const e = prog(f, -6, 18);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      <Background kind="grid" />
      <div style={{width: 1400, borderRadius: 22, overflow: 'hidden', background: 'rgba(6,9,18,0.92)', border: `1px solid ${alpha(C.blue, 0.35)}`,
        boxShadow: `0 40px 120px rgba(0,0,0,0.6), 0 0 80px ${alpha(C.blue, 0.12)}`, opacity: e, transform: `translateY(${(1 - e) * 40}px)`}}>
        <div style={{height: 64, display: 'flex', alignItems: 'center', gap: 14, padding: '0 26px', background: 'rgba(255,255,255,0.04)',
          borderBottom: '1px solid rgba(255,255,255,0.08)'}}>
          {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <span key={c} style={{width: 16, height: 16, borderRadius: 8, background: c}} />)}
          <span style={{marginLeft: 18, fontFamily: F.mono, fontSize: 22, color: C.dim, letterSpacing: 2}}>{(p.title ?? 'log').toUpperCase()}</span>
        </div>
        <div style={{padding: '40px 48px 54px', fontFamily: F.mono, fontSize: 40, lineHeight: 1.55, color: '#CFE3FF', minHeight: 300}}>
          {lines.map((l, i) => {
            const vis = Math.max(0, Math.min(l.length, shown - used));
            const cursorHere = shown >= used && shown < used + l.length + 1;
            used += l.length;
            return (
              <div key={i} style={{whiteSpace: 'pre-wrap'}}>
                <span style={{color: C.green}}>{'> '}</span>{l.slice(0, vis)}
                {cursorHere && <span style={{display: 'inline-block', width: 22, height: 44, marginLeft: 4, verticalAlign: -8, background: C.amber,
                  opacity: Math.floor(f / 8) % 2 ? 1 : 0.15}} />}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Question: React.FC<{p: P}> = ({p}) => {
  const {f, dur, pal} = useLocal();
  const text = p.text ?? (p.lines ?? []).join(' ');
  const size = text.length > 60 ? 84 : text.length > 36 ? 104 : 128;
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      <div style={{position: 'absolute', fontFamily: F.display, fontWeight: 900, fontSize: 900, color: pal.accent, opacity: 0.07,
        transform: `rotate(${-8 + 6 * (f / dur)}deg) scale(${1 + 0.05 * (f / dur)})`}}>?</div>
      {p.kicker && <div style={{fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: pal.accent, marginBottom: 40, opacity: prog(f, 0, 14)}}>{p.kicker.toUpperCase()}</div>}
      <div style={{maxWidth: 1500, textAlign: 'center', fontFamily: F.display, fontWeight: 800, fontSize: size, lineHeight: 1.08, color: pal.fg,
        letterSpacing: -1.5}}>
        {text.split(' ').map((w, i) => {
          const e = prog(f, 3 + i * 2.6, 14);
          const ws = LOOK.text === 'rise' ? {opacity: e, transform: `translateY(${(1 - e) * 30}px)`, filter: `blur(${(1 - e) * 10}px)`} : wordIn(e, size, -1.5);
          return <span key={i} style={{display: 'inline-block', marginRight: size * 0.26, ...ws,
            color: isAccent(w, p.accentWords) ? pal.accent : undefined}}>{w}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Kinetic: React.FC<P & {bgKind?: string; bgMedia?: MediaRef}> = (p) => {
  const style = p.style ?? 'stack';
  const ownBg = style === 'mask' || style === 'marker' || style === 'type';
  return (
    <AbsoluteFill>
      {!ownBg && <Background kind={p.bgKind} media={p.bgMedia} />}
      {style === 'reveal' ? <Reveal p={p} /> : style === 'mask' ? <Mask p={p} /> : style === 'marker' ? <Marker p={p} />
        : style === 'type' ? <Typewriter p={p} /> : style === 'question' ? <Question p={p} /> : <Stack p={p} />}
    </AbsoluteFill>
  );
};
