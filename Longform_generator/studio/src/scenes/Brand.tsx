import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Background} from '../fx/Backgrounds';
import {MediaLayer} from '../lib/Media';
import {C, F, LOOK, alpha, lerp, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

type Base = {bgKind?: string; bgMedia?: MediaRef};

// ------------------------------------------------------------------ chapter card with a map of the whole journey
type ChapP = Base & {number: number; title: string; chapters?: string[]; kicker?: string};

const Journey: React.FC<{all: string[]; cur: number; bottom?: number}> = ({all, cur, bottom = 150}) => {
  const {f, pal} = useLocal();
  if (all.length < 2) return null;
  return (
    <div style={{position: 'absolute', left: 170, right: 170, bottom, opacity: prog(f, 14, 18)}}>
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
  );
};

/** Full-width accent band sweeps across; number + title sit inside it. */
const ChapterBand: React.FC<ChapP> = (p) => {
  const {f, pal} = useLocal();
  const n = String(p.number).padStart(2, '0');
  const e = prog(f, -4, 20);
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: 330, height: 300, background: pal.accent, transform: `scaleX(${e})`,
        transformOrigin: 'left', boxShadow: `0 30px 90px ${alpha(C.ink, 0.6)}`}} />
      <div style={{position: 'absolute', left: 170, top: 330, height: 300, display: 'flex', alignItems: 'center', gap: 60,
        clipPath: `inset(0 ${(1 - prog(f, 4, 22)) * 100}% 0 0)`}}>
        <div style={{fontFamily: F.mono, fontWeight: 700, fontSize: 64, color: C.ink, opacity: 0.75}}>{n}</div>
        <div style={{width: 3, height: 150, background: alpha(C.ink, 0.4)}} />
        <div>
          <div style={{fontFamily: F.mono, fontSize: 24, letterSpacing: 10, color: alpha(C.ink, 0.7)}}>{(p.kicker ?? 'CHAPTER').toUpperCase()}</div>
          <div style={{fontFamily: F.display, fontWeight: 900, fontSize: p.title.length > 28 ? 84 : 104, lineHeight: 1, color: C.ink, letterSpacing: -2,
            textTransform: 'uppercase', marginTop: 10, maxWidth: 1350}}>{p.title}</div>
        </div>
      </div>
    </>
  );
};

/** Film slate: centred title between expanding rules, "CHAPTER 03 / 06" readout. */
const ChapterSlate: React.FC<ChapP> = (p) => {
  const {f, pal} = useLocal();
  const all = p.chapters ?? [];
  const rule = prog(f, 0, 26);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center', paddingBottom: 90}}>
      <div style={{fontFamily: F.mono, fontSize: 26, letterSpacing: 12, color: pal.accent, opacity: prog(f, 0, 12)}}>
        {(p.kicker ?? 'CHAPTER').toUpperCase()} {String(p.number).padStart(2, '0')}{all.length ? ` / ${String(all.length).padStart(2, '0')}` : ''}
      </div>
      <div style={{width: 1100 * rule, height: 2, background: pal.line, margin: '34px 0'}} />
      <div style={{fontFamily: F.display, fontWeight: 900, fontSize: p.title.length > 28 ? 96 : 124, lineHeight: 1, color: pal.fg, letterSpacing: -2,
        textTransform: 'uppercase', maxWidth: 1600, opacity: prog(f, 4, 16), transform: `scale(${lerp(1.06, 1, prog(f, 4, 30))})`}}>{p.title}</div>
      <div style={{width: 1100 * rule, height: 2, background: pal.line, margin: '34px 0'}} />
    </AbsoluteFill>
  );
};

/** Vertical accent bar on the left, big number above a stacked title. */
const ChapterSide: React.FC<ChapP> = (p) => {
  const {f, pal} = useLocal();
  return (
    <>
      <div style={{position: 'absolute', left: 150, top: 200, width: 12, height: 520, background: pal.accent, transform: `scaleY(${prog(f, -4, 22)})`,
        transformOrigin: 'top'}} />
      <div style={{position: 'absolute', left: 210, top: 200}}>
        <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 200, lineHeight: 0.85, color: pal.accent, opacity: prog(f, 0, 14),
          transform: `translateX(${(1 - prog(f, 0, 22)) * -40}px)`}}>{String(p.number).padStart(2, '0')}</div>
        <div style={{fontFamily: F.mono, fontSize: 24, letterSpacing: 10, color: pal.sub, marginTop: 30, opacity: prog(f, 6, 14)}}>{(p.kicker ?? 'CHAPTER').toUpperCase()}</div>
        <div style={{fontFamily: F.display, fontWeight: 900, fontSize: p.title.length > 28 ? 80 : 100, lineHeight: 1.0, color: pal.fg, letterSpacing: -2,
          textTransform: 'uppercase', marginTop: 12, maxWidth: 1400, clipPath: `inset(0 ${(1 - prog(f, 8, 24)) * 100}% 0 0)`}}>{p.title}</div>
      </div>
    </>
  );
};

export const Chapter: React.FC<ChapP> = (p) => {
  const {f, pal} = useLocal();
  const n = String(p.number).padStart(2, '0');
  const all = p.chapters ?? [];
  const cur = Math.max(0, p.number - 1);
  const v = LOOK.chapter;
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      {v === 'band' ? <ChapterBand {...p} /> : v === 'slate' ? <ChapterSlate {...p} /> : v === 'side' ? <ChapterSide {...p} /> : (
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
      )}
      <Journey all={all} cur={cur} bottom={v === 'slate' ? 120 : 150} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ title sting after the cold open
type TitleP = Base & {series?: string; title: string; media?: MediaRef};

const Series: React.FC<{series?: string}> = ({series}) => {
  const {f} = useLocal();
  return series ? <div style={{fontFamily: F.mono, fontSize: 28, letterSpacing: lerp(30, 14, prog(f, 0, 30)), color: C.amber, opacity: prog(f, 0, 16),
    marginBottom: 30}}>{series.toUpperCase()}</div> : null;
};

export const TitleCard: React.FC<TitleP> = (p) => {
  const {f, dur} = useLocal();
  const v = LOOK.title;
  const size = p.title.length > 30 ? 104 : 136;
  const base: React.CSSProperties = {fontFamily: F.display, fontWeight: 900, fontSize: size, lineHeight: 0.98, letterSpacing: -3, color: '#fff',
    maxWidth: 1600, textTransform: 'uppercase'};
  let title: React.ReactNode;
  if (v === 'type') {
    const n = Math.floor(prog(f, 4, dur * 0.45, (x) => x) * p.title.length);
    title = (
      <div style={base}>
        {p.title.slice(0, n)}
        <span style={{display: 'inline-block', width: size * 0.08, height: size * 0.8, marginLeft: 8, background: C.amber, verticalAlign: -size * 0.08,
          opacity: Math.floor(f / 7) % 2 ? 1 : 0.2}} />
        <span style={{opacity: 0}}>{p.title.slice(n)}</span>
      </div>
    );
  } else if (v === 'split') {
    const words = p.title.split(' ');
    const mid = Math.ceil(words.length / 2);
    const lines = [words.slice(0, mid).join(' '), words.slice(mid).join(' ')].filter(Boolean);
    title = (
      <div style={{...base, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {lines.map((l, i) => {
          const e = prog(f, 3 + i * 5, 22);
          return <div key={i} style={{transform: `translateX(${(1 - e) * (i % 2 ? 1 : -1) * 500}px)`, opacity: e}}>{l}</div>;
        })}
        <div style={{height: 8, width: 420, marginTop: 34, background: C.amber, transform: `scaleX(${prog(f, 14, 22)})`}} />
      </div>
    );
  } else {
    const sweep = lerp(-40, 140, prog(f, 10, dur * 0.7));
    const shine = LOOK.palette === 'classic' ? '#FFE2B0' : C.amber;
    title = <div style={{...base, opacity: prog(f, 4, 18), transform: `scale(${lerp(1.08, 1, prog(f, 4, 40))})`,
      backgroundImage: `linear-gradient(100deg, #fff ${sweep - 12}%, ${shine} ${sweep}%, #fff ${sweep + 12}%)`, WebkitBackgroundClip: 'text',
      WebkitTextFillColor: 'transparent'}}>{p.title}</div>;
  }
  const iris = v === 'iris' ? prog(f, -2, 26) : 1;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{clipPath: v === 'iris' ? `circle(${iris * 80}% at 50% 50%)` : undefined}}>
        {p.media ? <MediaLayer m={p.media} move="pull" grade="space" /> : <Background kind={p.bgKind ?? 'space'} />}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse, rgba(0,0,0,0.2) 0%, rgba(0,0,0,0.75) 100%)'}} />
      {v === 'iris' && <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
        <div style={{width: 1500 * iris, height: 1500 * iris, borderRadius: '50%', border: `3px solid ${alpha(C.amber, 0.6 * (1 - prog(f, 20, 30)))}`}} />
      </AbsoluteFill>}
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center'}}>
        <Series series={p.series} />
        {v === 'iris' ? <div style={{opacity: prog(f, 8, 16), transform: `scale(${lerp(0.92, 1, prog(f, 8, 30))})`}}>{title}</div> : title}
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
      boxShadow: `0 0 60px ${C.amber}44, inset 0 0 80px ${alpha(C.amber, 0.08)}`, opacity: prog(f, d, 18), transform: `scale(${lerp(0.94, 1, prog(f, d, 22))})`}}>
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
