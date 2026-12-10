import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Background} from '../fx/Backgrounds';
import {MediaLayer} from '../lib/Media';
import {C, F, lerp, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

type Base = {bgKind?: string; bgMedia?: MediaRef};

// ------------------------------------------------------------------ chapter card with a map of the whole journey
type ChapP = Base & {number: number; title: string; chapters?: string[]; kicker?: string};

export const Chapter: React.FC<ChapP> = (p) => {
  const {f, pal} = useLocal();
  const n = String(p.number).padStart(2, '0');
  const all = p.chapters ?? [];
  const cur = Math.max(0, p.number - 1);
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      <div style={{position: 'absolute', left: 170, top: 250, display: 'flex', alignItems: 'center', gap: 70}}>
        <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 330, lineHeight: 0.8, color: 'transparent', WebkitTextStroke: `4px ${pal.accent}`,
          opacity: prog(f, -4, 16), transform: `translateY(${(1 - prog(f, -4, 22)) * 60}px)`, position: 'relative'}}>
          {n}
          <div style={{position: 'absolute', inset: 0, color: pal.accent, clipPath: `inset(${(1 - prog(f, 10, 26)) * 100}% 0 0 0)`, WebkitTextStroke: '0px'}}>{n}</div>
        </div>
        <div style={{maxWidth: 1050}}>
          <div style={{fontFamily: F.mono, fontSize: 26, letterSpacing: 10, color: pal.sub, opacity: prog(f, 4, 14)}}>{(p.kicker ?? 'CHAPTER').toUpperCase()}</div>
          <div style={{fontFamily: F.display, fontWeight: 900, fontSize: p.title.length > 28 ? 86 : 108, lineHeight: 1.0, color: pal.fg, letterSpacing: -2,
            textTransform: 'uppercase', marginTop: 18, clipPath: `inset(0 ${(1 - prog(f, 6, 24)) * 100}% 0 0)`}}>{p.title}</div>
        </div>
      </div>
      {all.length > 1 && (
        <div style={{position: 'absolute', left: 170, right: 170, bottom: 150, opacity: prog(f, 14, 18)}}>
          <div style={{position: 'relative', height: 4, background: pal.line, borderRadius: 2}}>
            <div style={{position: 'absolute', left: 0, top: 0, height: 4, borderRadius: 2, background: pal.accent,
              width: `${lerp(Math.max(0, cur - 1), cur, prog(f, 16, 24)) / Math.max(1, all.length - 1) * 100}%`}} />
          </div>
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: -14}}>
            {all.map((t, i) => (
              <div key={i} style={{width: 1, display: 'flex', flexDirection: 'column', alignItems: i === 0 ? 'flex-start' : i === all.length - 1 ? 'flex-end' : 'center'}}>
                <div style={{width: 24, height: 24, borderRadius: 12, background: i <= cur ? pal.accent : pal.bg, border: `3px solid ${i <= cur ? pal.accent : pal.sub}`}} />
                <div style={{marginTop: 16, fontFamily: i === cur ? F.body : F.mono, fontWeight: i === cur ? 700 : 500, fontSize: i === cur ? 24 : 18,
                  color: i === cur ? pal.fg : pal.sub, whiteSpace: 'nowrap'}}>{i === cur ? t : String(i + 1).padStart(2, '0')}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ title sting after the cold open
type TitleP = Base & {series?: string; title: string; media?: MediaRef};

export const TitleCard: React.FC<TitleP> = (p) => {
  const {f, dur} = useLocal();
  const sweep = lerp(-40, 140, prog(f, 10, dur * 0.7));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {p.media ? <MediaLayer m={p.media} move="pull" grade="space" /> : <Background kind={p.bgKind ?? 'space'} />}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse, rgba(0,0,0,0.2) 0%, rgba(0,0,0,0.75) 100%)'}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center'}}>
        {p.series && <div style={{fontFamily: F.mono, fontSize: 28, letterSpacing: lerp(30, 14, prog(f, 0, 30)), color: C.amber, opacity: prog(f, 0, 16),
          marginBottom: 30}}>{p.series.toUpperCase()}</div>}
        <div style={{fontFamily: F.display, fontWeight: 900, fontSize: p.title.length > 30 ? 104 : 136, lineHeight: 0.98, letterSpacing: -3, color: '#fff',
          maxWidth: 1600, textTransform: 'uppercase', opacity: prog(f, 4, 18), transform: `scale(${lerp(1.08, 1, prog(f, 4, 40))})`,
          backgroundImage: `linear-gradient(100deg, #fff ${sweep - 12}%, #FFE2B0 ${sweep}%, #fff ${sweep + 12}%)`, WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent'}}>{p.title}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ end screen: built around YouTube's end-screen elements
type EndP = Base & {nextTitle?: string; nextHook?: string; series?: string; media?: MediaRef};

export const EndScreen: React.FC<EndP> = (p) => {
  const {f} = useLocal();
  const box = (x: number, y: number, w: number, h: number, label: string, d: number) => (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 18, border: `3px solid ${C.amber}`,
      boxShadow: `0 0 60px ${C.amber}44, inset 0 0 80px rgba(255,179,71,0.08)`, opacity: prog(f, d, 18), transform: `scale(${lerp(0.94, 1, prog(f, d, 22))})`}}>
      <div style={{position: 'absolute', top: -56, left: 0, fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: C.amber}}>{label}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {p.media ? <MediaLayer m={p.media} move="push" grade="space" /> : <Background kind={p.bgKind ?? 'space'} />}
      <AbsoluteFill style={{background: 'rgba(3,5,12,0.72)'}} />
      <div style={{position: 'absolute', left: 120, top: 110, right: 120}}>
        <div style={{fontFamily: F.mono, fontSize: 26, letterSpacing: 10, color: C.dim, opacity: prog(f, 0, 14)}}>{(p.series ?? '').toUpperCase()}</div>
        <div style={{fontFamily: F.display, fontWeight: 900, fontSize: (p.nextTitle ?? '').length > 34 ? 62 : 76, color: '#fff', lineHeight: 1.04, marginTop: 14,
          maxWidth: 1600, letterSpacing: -1, opacity: prog(f, 6, 18)}}>{p.nextTitle ? `Next: ${p.nextTitle}` : 'Keep watching'}</div>
        {p.nextHook && <div style={{fontFamily: F.body, fontSize: 32, color: 'rgba(255,255,255,0.78)', marginTop: 16, maxWidth: 1500, opacity: prog(f, 16, 18),
          display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'}}>{p.nextHook}</div>}
      </div>
      {box(120, 530, 880, 495 * 0.92, 'NEXT EPISODE', 20)}
      {box(1100, 530, 700, 394, 'THE SERIES', 28)}
    </AbsoluteFill>
  );
};
