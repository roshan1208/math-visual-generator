import React from 'react';
import {AbsoluteFill, random, staticFile, useCurrentFrame} from 'remotion';
import {C, F, LOOK, PAL, alpha, fmtNum, prog} from '../theme';

/** A faint palette-coloured wash over everything: gives each episode its own grade without touching scene code. */
export const Wash: React.FC<{o?: number}> = ({o = 0}) =>
  o > 0 ? <AbsoluteFill style={{background: PAL.wash, opacity: o, mixBlendMode: 'soft-light', pointerEvents: 'none'}} /> : null;
import type {Counter} from '../types';

export const Grain: React.FC<{o?: number}> = ({o = 0.07}) => {
  const frame = useCurrentFrame();
  const x = Math.floor(random(`gx${frame}`) * 256);
  const y = Math.floor(random(`gy${frame}`) * 256);
  return (
    <AbsoluteFill style={{backgroundImage: `url(${staticFile('fx/grain.png')})`, backgroundSize: '256px', backgroundPosition: `${x}px ${y}px`,
      opacity: o, mixBlendMode: 'overlay', pointerEvents: 'none'}} />
  );
};

export const Vignette: React.FC<{o?: number}> = ({o = 1}) => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, transparent 58%, rgba(0,0,0,0.42) 100%)', opacity: o, pointerEvents: 'none'}} />
);

/** Persistent live readout (e.g. a distance that keeps ticking up) - a recurring motif that ties chapters together. */
export const Hud: React.FC<{counters: Counter[]}> = ({counters}) => {
  const frame = useCurrentFrame();
  return (
    <>
      {counters.filter((c) => frame >= c.from && frame < c.to).map((c, i) => {
        const p = Math.min(prog(frame, c.from, 18), 1 - prog(frame, c.to - 14, 14));
        const v = c.value + c.rate * ((frame - c.from) / 30);
        const pos = c.pos ?? 'tr';
        const style: React.CSSProperties = {position: 'absolute', [pos.includes('t') ? 'top' : 'bottom']: 54,
          [pos.includes('r') ? 'right' : 'left']: 64, opacity: p, transform: `translateY(${(1 - p) * -14}px)`};
        const num = <>{fmtNum(v, c.decimals ?? 0)}<span style={{fontSize: '0.62em', color: C.amber, marginLeft: 8}}>{c.unit}</span></>;
        if (LOOK.hud === 'bracket') {
          const b = (s: React.CSSProperties) => <span style={{position: 'absolute', width: 18, height: 18, borderColor: C.amber, borderStyle: 'solid', borderWidth: 0, ...s}} />;
          return (
            <div key={i} style={style}>
              <div style={{position: 'relative', padding: '16px 26px', fontFamily: F.mono, color: C.cream, textShadow: '0 2px 12px rgba(0,0,0,0.8)'}}>
                {b({left: 0, top: 0, borderLeftWidth: 3, borderTopWidth: 3})}{b({right: 0, top: 0, borderRightWidth: 3, borderTopWidth: 3})}
                {b({left: 0, bottom: 0, borderLeftWidth: 3, borderBottomWidth: 3})}{b({right: 0, bottom: 0, borderRightWidth: 3, borderBottomWidth: 3})}
                <div style={{fontSize: 16, letterSpacing: 4, color: C.amber, textTransform: 'uppercase'}}>{c.label}</div>
                <div style={{fontSize: 34, fontWeight: 700, marginTop: 2, fontVariantNumeric: 'tabular-nums'}}>{num}</div>
              </div>
            </div>
          );
        }
        if (LOOK.hud === 'line') {
          return (
            <div key={i} style={{...style, textAlign: 'right', fontFamily: F.mono, color: C.cream, textShadow: '0 2px 14px rgba(0,0,0,0.85)'}}>
              <div style={{fontSize: 40, fontWeight: 700, fontVariantNumeric: 'tabular-nums', lineHeight: 1}}>{num}</div>
              <div style={{height: 2, marginTop: 10, background: `linear-gradient(90deg, transparent, ${C.amber})`, opacity: 0.9}} />
              <div style={{fontSize: 15, letterSpacing: 5, color: C.dim, textTransform: 'uppercase', marginTop: 8}}>{c.label}</div>
            </div>
          );
        }
        if (LOOK.hud === 'pill') {
          return (
            <div key={i} style={style}>
              <div style={{display: 'flex', alignItems: 'center', gap: 16, padding: '12px 26px 12px 20px', borderRadius: 40, background: alpha(C.ink, 0.72),
                border: `1px solid ${alpha(C.amber, 0.45)}`, fontFamily: F.mono, color: C.cream}}>
                <span style={{width: 12, height: 12, borderRadius: 6, background: C.amber, boxShadow: `0 0 14px ${C.amber}`, opacity: 0.6 + 0.4 * Math.sin(frame / 6)}} />
                <span style={{fontSize: 16, letterSpacing: 4, color: C.dim, textTransform: 'uppercase'}}>{c.label}</span>
                <span style={{fontSize: 30, fontWeight: 700, fontVariantNumeric: 'tabular-nums'}}>{num}</span>
              </div>
            </div>
          );
        }
        return (
          <div key={i} style={style}>
            <div style={{padding: '14px 22px 16px', borderRadius: 14, background: 'rgba(8,11,22,0.62)', border: '1px solid rgba(243,233,210,0.18)',
              backdropFilter: 'blur(6px)', fontFamily: F.mono, color: C.cream}}>
              <div style={{fontSize: 17, letterSpacing: 3, color: C.dim, textTransform: 'uppercase', display: 'flex', alignItems: 'center', gap: 10}}>
                <span style={{width: 9, height: 9, borderRadius: 5, background: C.red, opacity: 0.6 + 0.4 * Math.sin(frame / 6)}} />
                {c.label}
              </div>
              <div style={{fontSize: 34, fontWeight: 700, marginTop: 4, fontVariantNumeric: 'tabular-nums'}}>
                {fmtNum(v, c.decimals ?? 0)}<span style={{fontSize: 22, color: C.amber, marginLeft: 8}}>{c.unit}</span>
              </div>
            </div>
          </div>
        );
      })}
    </>
  );
};
