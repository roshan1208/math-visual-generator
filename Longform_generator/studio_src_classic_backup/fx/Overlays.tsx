import React from 'react';
import {AbsoluteFill, random, staticFile, useCurrentFrame} from 'remotion';
import {C, F, fmtNum, prog} from '../theme';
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
