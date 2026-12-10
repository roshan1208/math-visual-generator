import React from 'react';
import {AbsoluteFill} from 'remotion';
import {icons} from 'lucide-react';
import {Background} from '../fx/Backgrounds';
import {BottomShade, MediaLayer} from '../lib/Media';
import {C, F, lerp, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

type Base = {bgKind?: string; bgMedia?: MediaRef};
type Node = {label: string; icon?: string; sub?: string};

const pascal = (s: string) => s.replace(/(^|[-_ ]+)([a-z0-9])/gi, (_, __, c) => c.toUpperCase());
export const Icon: React.FC<{name?: string; size?: number; color?: string; stroke?: number}> = ({name, size = 64, color = C.cream, stroke = 2}) => {
  const Cmp = (name && (icons as any)[pascal(name)]) || (icons as any).Circle;
  return <Cmp size={size} color={color} strokeWidth={stroke} />;
};

const asNodes = (xs: any[]): Node[] => (xs ?? []).map((x) => (typeof x === 'string' ? {label: x} : x));

// ------------------------------------------------------------------ diagram
type DiaP = Base & {style?: string; nodes: (Node | string)[]; center?: Node | string; title?: string};

const NodeCard: React.FC<{n: Node; x: number; y: number; e: number; active: number; w?: number; k?: number}> = ({n, x, y, e, active, w = 300, k = 1}) => {
  const {pal} = useLocal();
  return (
    <div style={{position: 'absolute', left: x - (w * k) / 2, top: y - 110 * k, width: w * k, textAlign: 'center', opacity: e,
      transform: `scale(${0.85 + 0.15 * e})`}}>
      <div style={{width: 130 * k, height: 130 * k, borderRadius: 40 * k, margin: '0 auto', display: 'flex', alignItems: 'center', justifyContent: 'center',
        background: active > 0.5 ? pal.accent : pal.panel, border: `3px solid ${active > 0.5 ? pal.accent : pal.line}`,
        boxShadow: active > 0.5 ? `0 0 50px ${pal.accent}77` : '0 20px 50px rgba(0,0,0,0.25)'}}>
        <Icon name={n.icon} size={66 * k} color={active > 0.5 ? C.ink : pal.fg} />
      </div>
      <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 40 * k, lineHeight: 1.1, color: pal.fg, marginTop: 26 * k}}>{n.label}</div>
      {n.sub && <div style={{fontFamily: F.body, fontSize: 26 * k, color: pal.sub, marginTop: 8}}>{n.sub}</div>}
    </div>
  );
};

export const Diagram: React.FC<DiaP> = (p) => {
  const {f, dur, pal} = useLocal();
  const nodes = asNodes(p.nodes).slice(0, 6);
  const n = Math.max(1, nodes.length);
  const style = p.style ?? 'flow';
  const step = (dur * 0.75) / n;
  const act = (i: number) => prog(f, 6 + i * step, 10);
  let pos: [number, number][] = [];
  if (style === 'cycle' || style === 'hub') {
    const rx = style === 'hub' ? 620 : 560, ry = style === 'hub' ? 330 : 300;
    pos = nodes.map((_, i) => {
      const a = -Math.PI / 2 + (2 * Math.PI * i) / n;
      return [960 + rx * Math.cos(a), 560 + ry * Math.sin(a)];
    });
  } else {
    const gap = Math.min(n <= 3 ? 560 : 440, 1560 / Math.max(1, n - 1));
    const x0 = 960 - (gap * (n - 1)) / 2;
    pos = nodes.map((_, i) => [x0 + i * gap, 560 + (n > 3 ? (i % 2 ? 60 : -60) : 0)]);
  }
  const center = p.center ? (typeof p.center === 'string' ? {label: p.center} : p.center) : null;
  const dash = -(f * 3) % 60;
  const edges: [number, number][] = style === 'hub' ? [] : nodes.slice(0, style === 'cycle' ? n : n - 1).map((_, i) => [i, (i + 1) % n]);
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind ?? 'grid'} media={p.bgMedia} />
      {p.title && <div style={{position: 'absolute', left: 120, top: 100, fontFamily: F.display, fontWeight: 800, fontSize: 54, color: pal.fg, opacity: prog(f, 0, 14)}}>{p.title}</div>}
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {style === 'hub' && center && pos.map(([x, y], i) => {
          const e = prog(f, 6 + i * step * 0.5, 16);
          return <line key={i} x1={960} y1={560} x2={lerp(960, x, e)} y2={lerp(560, y, e)} stroke={pal.accent2} strokeWidth={5} strokeDasharray="14 16"
            strokeDashoffset={dash} opacity={0.8} />;
        })}
        {edges.map(([a, b], i) => {
          const [x1, y1] = pos[a], [x2, y2] = pos[b];
          const e = prog(f, 6 + (i + 0.6) * step, 14);
          const mx = (x1 + x2) / 2 + (style === 'cycle' ? (y2 - y1) * 0.18 : 0), my = (y1 + y2) / 2 - (style === 'cycle' ? (x2 - x1) * 0.18 : 40);
          const k = 0.62;
          const ex = lerp(x1, x2, k), ey = lerp(y1, y2, k);
          return (
            <g key={i} opacity={e}>
              <path d={`M ${lerp(x1, x2, 0.2)} ${lerp(y1, y2, 0.2)} Q ${mx} ${my} ${lerp(x1, x2, 0.8)} ${lerp(y1, y2, 0.8)}`} fill="none"
                stroke={act(b) > 0.5 ? pal.accent : pal.accent2} strokeWidth={6} strokeDasharray="16 14" strokeDashoffset={dash} />
              <circle cx={ex} cy={ey} r={0} fill={pal.accent} />
            </g>
          );
        })}
      </svg>
      {center && style === 'hub' && (
        <div style={{position: 'absolute', left: 960 - 150, top: 560 - 150, width: 300, height: 300, borderRadius: 150, background: pal.accent,
          display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 90px ${pal.accent}66`,
          transform: `scale(${prog(f, 0, 18)})`}}>
          <Icon name={center.icon} size={76} color={C.ink} />
          <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 40, color: C.ink, textAlign: 'center', padding: '10px 30px 0', lineHeight: 1.05}}>{center.label}</div>
        </div>
      )}
      {nodes.map((nd, i) => <NodeCard key={i} n={nd} x={pos[i][0]} y={pos[i][1]} e={prog(f, 4 + i * step, 16)} active={act(i)}
        k={style === 'flow' ? (n <= 3 ? 1.4 : n <= 4 ? 1.2 : 1) : n <= 4 ? 1.15 : 1} />)}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ compare (split with real imagery, not empty boxes)
type Side = {title: string; sub?: string; media?: MediaRef; value?: string};
type CmpP = Base & {left: Side; right: Side; verdict?: string};

export const Compare: React.FC<CmpP> = (p) => {
  const {f, dur, pal} = useLocal();
  const half = (s: Side, i: number) => {
    const e = prog(f, i * 8 - 4, 22);
    return (
      <div style={{position: 'absolute', top: 0, bottom: 0, left: i ? 960 : 0, width: 960, overflow: 'hidden',
        clipPath: i ? `inset(0 0 0 ${(1 - e) * 100}%)` : `inset(0 ${(1 - e) * 100}% 0 0)`}}>
        {s.media ? <MediaLayer m={s.media} move={i ? 'panL' : 'panR'} grade={i ? 'warm' : 'cool'} /> : (
          <AbsoluteFill style={{background: i ? 'linear-gradient(160deg, #3A2410, #160C06)' : 'linear-gradient(160deg, #13224A, #070B18)'}} />
        )}
        <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.15) 60%)'}} />
        <div style={{position: 'absolute', left: 90, right: 90, bottom: p.verdict ? 230 : 130}}>
          {s.value && <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 150, color: i ? C.amber : '#9DB7FF', lineHeight: 1}}>{s.value}</div>}
          <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 70, color: '#fff', textTransform: 'uppercase', lineHeight: 1.02, marginTop: 10}}>{s.title}</div>
          {s.sub && <div style={{fontFamily: F.body, fontSize: 34, color: 'rgba(255,255,255,0.8)', marginTop: 14}}>{s.sub}</div>}
        </div>
      </div>
    );
  };
  const vs = prog(f, 14, 14);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {half(p.left, 0)}
      {half(p.right, 1)}
      <div style={{position: 'absolute', left: 955, top: 0, width: 10, height: 1080, background: pal.accent, transform: `scaleY(${vs})`}} />
      <div style={{position: 'absolute', left: 960 - 62, top: 440, width: 124, height: 124, borderRadius: 62, background: C.ink, border: `5px solid ${pal.accent}`,
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.display, fontWeight: 900, fontSize: 46, color: pal.accent,
        transform: `scale(${vs})`}}>VS</div>
      {p.verdict && (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 80, textAlign: 'center', opacity: prog(f, dur * 0.55, 16)}}>
          <span style={{background: C.amber, color: C.ink, fontFamily: F.display, fontWeight: 900, fontSize: 48, padding: '14px 34px', borderRadius: 14}}>{p.verdict}</span>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ list
type ListP = Base & {title?: string; items: (Node | string)[]; style?: string};

export const List: React.FC<ListP> = (p) => {
  const {f, dur, pal} = useLocal();
  const items = asNodes(p.items).slice(0, 6);
  const n = Math.max(1, items.length);
  const step = (dur * 0.7) / n;
  const latest = Math.min(n - 1, Math.floor(Math.max(0, f - 6) / step));
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      <div style={{position: 'absolute', left: 230, top: 0, bottom: 0, right: 200, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
        {p.title && (
          <div style={{marginBottom: 50, opacity: prog(f, 0, 14)}}>
            <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 70, color: pal.fg, textTransform: 'uppercase', letterSpacing: 1}}>{p.title}</div>
            <div style={{width: 220 * prog(f, 4, 18), height: 8, background: pal.accent, borderRadius: 4, marginTop: 18}} />
          </div>
        )}
        {items.map((it, i) => {
          const e = prog(f, 6 + i * step, 14);
          const hot = i === latest;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 36, marginBottom: 34, opacity: e * (hot ? 1 : 0.55),
              transform: `translateX(${(1 - e) * -50}px)`}}>
              <div style={{width: 92, height: 92, borderRadius: 26, flex: '0 0 auto', display: 'flex', alignItems: 'center', justifyContent: 'center',
                background: hot ? pal.accent : pal.panel, border: `2px solid ${hot ? pal.accent : pal.line}`}}>
                {p.style === 'number' ? (
                  <span style={{fontFamily: F.display, fontWeight: 900, fontSize: 48, color: hot ? C.ink : pal.fg}}>{i + 1}</span>
                ) : (
                  <Icon name={it.icon ?? (p.style === 'check' ? 'check' : 'chevron-right')} size={50} color={hot ? C.ink : pal.fg} stroke={2.6} />
                )}
              </div>
              <div>
                <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 58, color: pal.fg, lineHeight: 1.1}}>{it.label}</div>
                {it.sub && <div style={{fontFamily: F.body, fontSize: 30, color: pal.sub, marginTop: 6}}>{it.sub}</div>}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const _unused = BottomShade;
