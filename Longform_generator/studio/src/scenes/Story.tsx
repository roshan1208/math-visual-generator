import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background} from '../fx/Backgrounds';
import {MediaLayer} from '../lib/Media';
import {C, F, inOut, lerp, prog, useLocal, LOOK, PAL} from '../theme';
import type {MediaRef} from '../types';

type Base = {bgKind?: string; bgMedia?: MediaRef};

// ------------------------------------------------------------------ document (real title/source, real key line; filler is grey bars, never invented text)
type DocP = Base & {style?: string; source?: string; title?: string; date?: string; author?: string; url?: string; highlight?: string; stamp?: string; note?: string};

const Bars: React.FC<{n: number; seed: number; color: string; h?: number; gap?: number; w?: number}> = ({n, seed, color, h = 22, gap = 30, w = 1000}) => (
  <div>
    {Array.from({length: n}, (_, i) => {
      const r = ((Math.sin((i + 1) * 12.9898 + seed * 78.233) * 43758.5453) % 1 + 1) % 1;
      const last = i === n - 1;
      return <div key={i} style={{height: h, width: last ? w * (0.35 + 0.3 * r) : w * (0.86 + 0.14 * r), borderRadius: h / 2, background: color, marginBottom: gap}} />;
    })}
  </div>
);

export const Document: React.FC<DocP> = (p) => {
  const {f, dur} = useLocal();
  const style = p.style ?? 'web';
  const PW = 1240;
  const serif = style === 'news' || style === 'journal' || style === 'paper';
  const paperBg = style === 'news' ? '#F3EDE0' : style === 'memo' ? '#F6F1E4' : '#FFFFFF';
  const ink = '#1B1D24';
  const grey = 'rgba(27,29,36,0.13)';
  const HL_Y = 660;                                   // the key line always sits here, whatever the header height
  const z = inOut(Math.max(0, Math.min(1, (f - dur * 0.22) / (dur * 0.26))));
  const s = lerp(0.74, 1.2, z);
  const x = (1920 - PW * s) / 2;
  const y = lerp(80, 540 - (HL_Y + 70) * s, z);
  const sweep = prog(f, dur * 0.46, 22);
  const rot = style === 'web' || style === 'journal' ? 0 : lerp(-1.6, -0.6, z);
  const enter = prog(f, -6, 22);

  const header = () => {
    switch (style) {
      case 'news':
        return (
          <div style={{textAlign: 'center'}}>
            <div style={{fontFamily: F.serif, fontWeight: 700, fontSize: 92, letterSpacing: -1, color: ink}}>{p.source}</div>
            <div style={{borderTop: `3px solid ${ink}`, borderBottom: `1px solid ${ink}`, height: 8, margin: '14px 0 18px'}} />
            <div style={{fontFamily: F.mono, fontSize: 22, letterSpacing: 4, color: '#555'}}>{(p.date ?? '').toUpperCase()}</div>
            <div style={{fontFamily: F.serif, fontWeight: 700, fontSize: 66, lineHeight: 1.08, color: ink, margin: '34px 0 40px'}}>{p.title}</div>
          </div>
        );
      case 'journal':
        return (
          <div>
            <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: F.body, fontWeight: 700, fontSize: 24, letterSpacing: 5, color: '#8A2E2E',
              textTransform: 'uppercase', borderBottom: '2px solid #8A2E2E', paddingBottom: 14}}>
              <span>{p.source}</span><span>{p.date}</span>
            </div>
            <div style={{fontFamily: F.serif, fontWeight: 700, fontSize: 58, lineHeight: 1.12, color: ink, margin: '40px 0 18px'}}>{p.title}</div>
            {p.author && <div style={{fontFamily: F.serif, fontStyle: 'italic', fontSize: 32, color: '#444', marginBottom: 34}}>{p.author}</div>}
            <div style={{fontFamily: F.body, fontWeight: 800, fontSize: 26, letterSpacing: 4, color: ink, marginBottom: 22}}>ABSTRACT</div>
          </div>
        );
      case 'memo':
        return (
          <div style={{fontFamily: F.mono, color: ink}}>
            <div style={{fontSize: 64, fontWeight: 700, letterSpacing: 10, marginBottom: 36}}>MEMORANDUM</div>
            {[['FROM', p.source ?? ''], ['DATE', p.date ?? ''], ['RE', p.title ?? '']].map(([k, v]) => (
              <div key={k} style={{fontSize: 32, marginBottom: 12}}><b style={{display: 'inline-block', width: 130}}>{k}:</b>{v}</div>
            ))}
            <div style={{borderTop: `2px solid ${ink}`, margin: '28px 0 40px'}} />
          </div>
        );
      case 'paper':
        return (
          <div>
            <div style={{fontFamily: F.body, fontWeight: 700, fontSize: 24, letterSpacing: 6, color: '#7A6A50', textTransform: 'uppercase'}}>{p.source} · {p.date}</div>
            <div style={{fontFamily: F.serif, fontWeight: 700, fontSize: 62, lineHeight: 1.1, color: ink, margin: '28px 0 46px'}}>{p.title}</div>
          </div>
        );
      default:
        return (
          <div>
            <div style={{display: 'flex', alignItems: 'center', gap: 18, marginBottom: 44}}>
              <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 40, color: ink}}>{p.source}</div>
              <div style={{flex: 1}} />
              {[90, 70, 110].map((w, i) => <div key={i} style={{width: w, height: 14, borderRadius: 7, background: grey}} />)}
            </div>
            <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 64, lineHeight: 1.08, color: ink, letterSpacing: -1}}>{p.title}</div>
            <div style={{fontFamily: F.body, fontSize: 26, color: '#666', margin: '24px 0 46px'}}>{[p.author, p.date].filter(Boolean).join('  ·  ')}</div>
          </div>
        );
    }
  };

  return (
    <AbsoluteFill>
      <Background kind={p.bgKind ?? 'ink'} media={p.bgMedia} />
      <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', transform: `translate(${x}px, ${y}px) scale(${s}) rotate(${rot}deg)`,
        opacity: enter}}>
        <div style={{width: PW, minHeight: 1700, background: paperBg, borderRadius: style === 'web' ? 18 : 4, overflow: 'hidden',
          boxShadow: '0 50px 140px rgba(0,0,0,0.55)', position: 'relative'}}>
          {style === 'web' && (
            <div style={{height: 78, background: '#E9EBF0', display: 'flex', alignItems: 'center', gap: 14, padding: '0 28px'}}>
              {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <span key={c} style={{width: 18, height: 18, borderRadius: 9, background: c}} />)}
              <div style={{marginLeft: 24, flex: 1, height: 46, borderRadius: 23, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 24px',
                fontFamily: F.mono, fontSize: 22, color: '#555'}}>🔒&nbsp; {p.url ?? ''}</div>
            </div>
          )}
          {(style === 'news' || style === 'memo' || style === 'paper') && (
            <AbsoluteFill style={{backgroundImage: `url(${staticFile('fx/paper.png')})`, backgroundSize: '1024px', opacity: 0.35, mixBlendMode: 'multiply'}} />
          )}
          <div style={{position: 'relative', padding: '70px 100px 0', height: HL_Y - 30, overflow: 'hidden'}}>
            {header()}
            <Bars n={8} seed={3} color={grey} />
          </div>
          <div style={{position: 'absolute', left: 100, right: 100, top: HL_Y}}>
            <div style={{position: 'absolute', left: -14, right: -14, top: -8, bottom: -8, background: LOOK.palette === 'classic' ? 'rgba(255,190,70,0.72)' : PAL.hl, borderRadius: 8,
              transform: `scaleX(${sweep})`, transformOrigin: 'left'}} />
            <div style={{position: 'relative', fontFamily: serif ? F.serif : style === 'memo' ? F.mono : F.body, fontWeight: 600, fontSize: style === 'memo' ? 40 : 46,
              lineHeight: 1.36, color: ink}}>{p.highlight}</div>
          </div>
          <div style={{position: 'absolute', left: 100, right: 100, top: HL_Y + 250}}>
            <Bars n={8} seed={9} color={grey} />
          </div>
          {p.stamp && (() => {
            const sp = prog(f, dur * 0.62, 10);
            return sp > 0 ? (
              <div style={{position: 'absolute', right: 130, top: HL_Y + 330, padding: '14px 34px', border: '8px solid #C8322F', borderRadius: 14, color: '#C8322F',
                fontFamily: F.display, fontWeight: 900, fontSize: 84, letterSpacing: 6, transform: `rotate(-11deg) scale(${lerp(1.7, 1, sp)})`, opacity: sp * 0.92}}>
                {p.stamp.toUpperCase()}
              </div>
            ) : null;
          })()}
        </div>
      </div>
      {p.note && (
        <div style={{position: 'absolute', right: 110, top: 96, background: C.amber, color: C.ink, fontFamily: F.display, fontWeight: 800, fontSize: 36,
          padding: '12px 24px', borderRadius: 12, opacity: prog(f, dur * 0.55, 14), boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
          transform: `translateY(${(1 - prog(f, dur * 0.55, 14)) * -16}px)`}}>{p.note}</div>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ quote
type QuoteP = Base & {text: string; who?: string; role?: string; img?: MediaRef; style?: string};

export const Quote: React.FC<QuoteP> = (p) => {
  const {f, dur, pal} = useLocal();
  const words = (p.text ?? '').split(' ');
  const size = p.text.length > 160 ? 52 : p.text.length > 100 ? 60 : 72;
  const side = p.style === 'side' && p.img;
  const per = Math.max(1.2, (dur * 0.35) / Math.max(1, words.length));
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      {side && (
        <div style={{position: 'absolute', left: 0, top: 0, width: 760, height: 1080, overflow: 'hidden'}}>
          <MediaLayer m={p.img!} move="push" grade="duotone" />
          <AbsoluteFill style={{background: `linear-gradient(90deg, transparent 55%, ${pal.bg} 100%)`}} />
        </div>
      )}
      <div style={{position: 'absolute', left: side ? 860 : 260, right: side ? 140 : 260, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
        <div style={{fontFamily: F.serif, fontWeight: 700, fontSize: 260, lineHeight: 0.6, color: pal.accent, opacity: prog(f, 0, 14), height: 120}}>“</div>
        <div style={{fontFamily: F.serif, fontWeight: 500, fontSize: size, lineHeight: 1.3, color: pal.fg}}>
          {words.map((w, i) => {
            const e = prog(f, 4 + i * per, 10);
            return <span key={i} style={{opacity: 0.12 + 0.88 * e, display: 'inline-block', marginRight: size * 0.26, filter: `blur(${(1 - e) * 4}px)`}}>{w}</span>;
          })}
        </div>
        {p.who && (
          <div style={{marginTop: 44, display: 'flex', alignItems: 'center', gap: 20, opacity: prog(f, dur * 0.35, 16)}}>
            <div style={{width: 60, height: 4, background: pal.accent}} />
            <div>
              <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 42, color: pal.accent}}>{p.who}</div>
              {p.role && <div style={{fontFamily: F.body, fontSize: 28, color: pal.sub, marginTop: 4}}>{p.role}</div>}
            </div>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ timeline (camera travels along the years)
type Ev = {when: string; what: string; img?: MediaRef};
type TimeP = Base & {events: Ev[]; title?: string};

export const Timeline: React.FC<TimeP> = (p) => {
  const {f, dur, pal} = useLocal();
  const ev = p.events ?? [];
  const n = Math.max(1, ev.length);
  const GAP = 620;
  const t = Math.max(0, Math.min(1, (f - 8) / (dur * 0.82)));
  const pos = inOut(t) * (n - 1);
  const cur = Math.round(pos);
  const ox = 960 - pos * GAP;
  const Y = 610;
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      {p.title && <div style={{position: 'absolute', left: 120, top: 100, fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: pal.sub}}>{p.title.toUpperCase()}</div>}
      <div style={{position: 'absolute', left: ox - 2000, top: Y - 3, width: (n - 1) * GAP + 4000, height: 6, background: pal.line}} />
      <div style={{position: 'absolute', left: ox, top: Y - 4, width: Math.max(0, pos * GAP), height: 8, background: pal.accent, borderRadius: 4,
        boxShadow: `0 0 16px ${pal.accent}`}} />
      {ev.map((e, i) => {
        const x = ox + i * GAP;
        const near = Math.max(0, 1 - Math.abs(i - pos));
        const passed = i <= pos + 0.02;
        return (
          <div key={i} style={{position: 'absolute', left: x, top: Y, width: 0, height: 0}}>
            <div style={{position: 'absolute', left: -18, top: -18, width: 36, height: 36, borderRadius: 18, background: passed ? pal.accent : pal.bg,
              border: `5px solid ${passed ? pal.accent : pal.sub}`, transform: `scale(${1 + 0.35 * near})`}} />
            {e.img && (
              <div style={{position: 'absolute', left: -230, top: -420, width: 460, height: 290, borderRadius: 16, overflow: 'hidden', opacity: 0.25 + 0.75 * near,
                transform: `translateY(${(1 - near) * 30}px) scale(${0.9 + 0.1 * near})`, boxShadow: '0 20px 60px rgba(0,0,0,0.5)', border: `2px solid ${pal.line}`}}>
                <MediaLayer m={e.img} move="push" grade="natural" />
              </div>
            )}
            <div style={{position: 'absolute', left: -300, width: 600, top: e.img ? 44 : -230, textAlign: 'center', display: 'flex', flexDirection: 'column',
              alignItems: 'center', gap: 18}}>
              <div style={{fontFamily: F.display, fontWeight: 900, lineHeight: 1, whiteSpace: 'nowrap', color: i === cur ? pal.accent : pal.sub,
                fontSize: (String(e.when).length <= 5 ? 70 : String(e.when).length <= 9 ? 54 : 42) * (1 + 0.6 * near)}}>{e.when}</div>
              <div style={{fontFamily: F.body, fontWeight: 600, fontSize: 36, lineHeight: 1.25, color: pal.fg, opacity: 0.2 + 0.8 * near, maxWidth: 560}}>{e.what}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const Portrait: React.FC<{src: string}> = ({src}) => <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />;
