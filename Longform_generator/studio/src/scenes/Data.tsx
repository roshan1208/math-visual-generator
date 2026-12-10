import React from 'react';
import {AbsoluteFill} from 'remotion';
import {evolvePath} from '@remotion/paths';
import {Background} from '../fx/Backgrounds';
import {MediaLayer} from '../lib/Media';
import {C, F, expo, fmtNum, inOut, lerp, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

type Base = {bgKind?: string; bgMedia?: MediaRef};

// ------------------------------------------------------------------ stat
type StatP = Base & {value: number; prefix?: string; suffix?: string; decimals?: number; label?: string; context?: string;
  style?: string; media?: MediaRef; max?: number; compare?: {value: number; label?: string; prefix?: string; suffix?: string; decimals?: number}};

const useCount = (value: number, d = 2, len = 34) => {
  const {f} = useLocal();
  return value * prog(f, d, len, expo);
};

const Num: React.FC<{v: number; p: StatP; size: number; color: string}> = ({v, p, size, color}) => (
  <span style={{fontFamily: F.display, fontWeight: 900, fontSize: size, color, letterSpacing: -size * 0.035, fontVariantNumeric: 'tabular-nums', lineHeight: 1}}>
    {p.prefix}{fmtNum(v, p.decimals ?? (Number.isInteger(p.value) ? 0 : 1))}
    {p.suffix && <span style={{fontSize: size * (p.suffix.length > 3 ? 0.32 : 0.55), marginLeft: size * 0.04, letterSpacing: 0}}>{p.suffix}</span>}
  </span>
);

export const Stat: React.FC<StatP> = (p) => {
  const {f, pal} = useLocal();
  const v = useCount(p.value);
  const v2 = useCount(p.compare?.value ?? 0, 18);
  const style = p.style ?? 'giant';
  const digits = `${p.prefix ?? ''}${fmtNum(p.value, p.decimals ?? 0)}${p.suffix ?? ''}`.length;
  const size = digits <= 4 ? 330 : digits <= 7 ? 260 : digits <= 10 ? 200 : 150;

  if (style === 'media' && p.media) {
    return (
      <AbsoluteFill style={{background: '#000'}}>
        <MediaLayer m={p.media} move="push" grade="cool" />
        <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(5,8,16,0.92) 0%, rgba(5,8,16,0.7) 45%, rgba(5,8,16,0.1) 100%)'}} />
        <div style={{position: 'absolute', left: 150, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', maxWidth: 1100}}>
          <Num v={v} p={p} size={Math.min(size, 260)} color={C.amber} />
          <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 58, color: C.white, marginTop: 24, opacity: prog(f, 12, 16), lineHeight: 1.1}}>{p.label}</div>
          {p.context && <div style={{fontFamily: F.body, fontSize: 34, color: 'rgba(255,255,255,0.72)', marginTop: 18, opacity: prog(f, 22, 16)}}>{p.context}</div>}
        </div>
      </AbsoluteFill>
    );
  }
  if (style === 'ring') {
    const max = p.max ?? 100;
    const frac = Math.max(0, Math.min(1, v / max));
    const R = 300, L = 2 * Math.PI * R;
    return (
      <AbsoluteFill>
        <Background kind={p.bgKind} media={p.bgMedia} />
        <svg width={1920} height={1080} style={{position: 'absolute'}}>
          <circle cx={620} cy={540} r={R} fill="none" stroke={pal.line} strokeWidth={42} />
          <circle cx={620} cy={540} r={R} fill="none" stroke={pal.accent} strokeWidth={42} strokeLinecap="round" strokeDasharray={L}
            strokeDashoffset={L * (1 - frac)} transform="rotate(-90 620 540)" style={{filter: `drop-shadow(0 0 18px ${pal.accent}88)`}} />
        </svg>
        <div style={{position: 'absolute', left: 320, width: 600, top: 400, textAlign: 'center'}}><Num v={v} p={p} size={210} color={pal.fg} /></div>
        <div style={{position: 'absolute', left: 1040, top: 380, width: 760}}>
          <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 70, lineHeight: 1.08, color: pal.fg, opacity: prog(f, 10, 16)}}>{p.label}</div>
          {p.context && <div style={{fontFamily: F.body, fontSize: 36, color: pal.sub, marginTop: 24, opacity: prog(f, 20, 16)}}>{p.context}</div>}
        </div>
      </AbsoluteFill>
    );
  }
  if (style === 'compare' && p.compare) {
    const c = p.compare;
    const cp: StatP = {...p, ...c, value: c.value} as StatP;
    const len = (q: StatP) => `${q.prefix ?? ''}${fmtNum(q.value, q.decimals ?? (Number.isInteger(q.value) ? 0 : 1))}${q.suffix ?? ''}`.length;
    const fit = Math.min(200, Math.floor(620 / (0.62 * Math.max(len(p), len(cp)))));   // long numbers must stay inside their 640px column
    return (
      <AbsoluteFill>
        <Background kind={p.bgKind} media={p.bgMedia} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center', alignItems: 'flex-start', gap: 140}}>
          <div style={{textAlign: 'center', width: 640, opacity: 0.85}}>
            <Num v={v} p={p} size={fit} color={pal.sub} />
            <div style={{fontFamily: F.body, fontWeight: 600, fontSize: 40, color: pal.sub, marginTop: 26}}>{p.label}</div>
          </div>
          <div style={{fontFamily: F.display, fontWeight: 900, fontSize: 120, color: pal.accent, marginTop: 40, opacity: prog(f, 12, 12),
            transform: `translateX(${(1 - prog(f, 12, 16)) * -40}px)`}}>→</div>
          <div style={{textAlign: 'center', width: 640, opacity: prog(f, 16, 12)}}>
            <Num v={v2} p={cp} size={fit} color={pal.accent} />
            <div style={{fontFamily: F.body, fontWeight: 600, fontSize: 40, color: pal.fg, marginTop: 26}}>{c.label}</div>
          </div>
        </div>
        {p.context && <div style={{position: 'absolute', bottom: 170, width: '100%', textAlign: 'center', fontFamily: F.body, fontSize: 36, color: pal.sub,
          opacity: prog(f, 30, 16)}}>{p.context}</div>}
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center'}}>
        <div style={{filter: `drop-shadow(0 0 40px ${pal.accent}44)`}}><Num v={v} p={p} size={size} color={pal.accent} /></div>
        <div style={{width: 260 * prog(f, 10, 20), height: 8, borderRadius: 4, background: pal.accent2, margin: '34px 0 30px'}} />
        <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 66, color: pal.fg, maxWidth: 1400, lineHeight: 1.1, opacity: prog(f, 12, 16),
          transform: `translateY(${(1 - prog(f, 12, 16)) * 24}px)`}}>{p.label}</div>
        {p.context && <div style={{fontFamily: F.body, fontSize: 38, color: pal.sub, marginTop: 22, maxWidth: 1300, opacity: prog(f, 24, 16)}}>{p.context}</div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ chart
type Pt = {x: string | number; y: number; label?: string};
type ChartP = Base & {kind?: string; title?: string; unit?: string; points: Pt[]; highlight?: number; threshold?: {y: number; label?: string};
  source?: string; note?: string};

export const Chart: React.FC<ChartP> = (p) => {
  const {f, dur, pal} = useLocal();
  const pts = (p.points ?? []).filter((q) => typeof q.y === 'number');
  if (pts.length < 2) return <AbsoluteFill><Background kind={p.bgKind} /></AbsoluteFill>;
  const X0 = 250, X1 = 1680, Y0 = 860, Y1 = 300;
  const ys = pts.map((q) => q.y).concat(p.threshold ? [p.threshold.y] : []);
  const vmin = Math.min(0, ...ys), vmax = Math.max(...ys) * 1.12 || 1;
  const sx = p.kind === 'bar'
    ? (i: number) => X0 + ((X1 - X0) / pts.length) * (i + 0.5)
    : (i: number) => lerp(X0, X1, pts.length === 1 ? 0.5 : i / (pts.length - 1));
  const sy = (v: number) => lerp(Y0, Y1, (v - vmin) / (vmax - vmin));
  const hl = p.highlight ?? pts.length - 1;
  const draw = prog(f, 8, Math.max(30, dur * 0.45), inOut);
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((k) => vmin + (vmax - vmin) * k);
  const header = (
    <>
      {p.title && <div style={{position: 'absolute', left: X0, top: 150, fontFamily: F.display, fontWeight: 800, fontSize: 58, color: pal.fg, opacity: prog(f, 0, 14)}}>{p.title}</div>}
      {p.source && <div style={{position: 'absolute', left: X0, bottom: 70, fontFamily: F.mono, fontSize: 20, letterSpacing: 2, color: pal.sub}}>SOURCE: {p.source.toUpperCase()}</div>}
    </>
  );
  const grid = (
    <>
      {ticks.map((v, i) => (
        <g key={i}>
          <line x1={X0} x2={X1} y1={sy(v)} y2={sy(v)} stroke={pal.line} strokeWidth={2} strokeDasharray={i ? '6 10' : undefined} />
          <text x={X0 - 24} y={sy(v) + 10} textAnchor="end" fontFamily={F.mono} fontSize={24} fill={pal.sub}>{fmtNum(v, vmax < 10 ? 1 : 0)}{p.unit ?? ''}</text>
        </g>
      ))}
      {pts.map((q, i) => (
        <text key={i} x={sx(i)} y={Y0 + 52} textAnchor="middle" fontFamily={F.body} fontWeight={600} fontSize={28} fill={i === hl ? pal.accent : pal.sub}
          opacity={prog(f, 4 + i * 2, 10)}>{String(q.x)}</text>
      ))}
    </>
  );
  if (p.kind === 'bar') {
    const bw = Math.min(170, ((X1 - X0) / pts.length) * 0.58);
    return (
      <AbsoluteFill>
        <Background kind={p.bgKind} media={p.bgMedia} />
        {header}
        <svg width={1920} height={1080} style={{position: 'absolute'}}>
          {grid}
          {pts.map((q, i) => {
            const g = prog(f, 8 + i * 5, 26);
            const h = (sy(vmin) - sy(q.y)) * g;
            const col = i === hl ? pal.accent : pal.accent2;
            return (
              <g key={i}>
                <rect x={sx(i) - bw / 2} y={sy(vmin) - h} width={bw} height={h} rx={10} fill={col} opacity={i === hl ? 1 : 0.75}
                  style={{filter: i === hl ? `drop-shadow(0 0 20px ${col}88)` : undefined}} />
                <text x={sx(i)} y={sy(vmin) - h - 22} textAnchor="middle" fontFamily={F.display} fontWeight={800} fontSize={44} fill={pal.fg} opacity={g}>
                  {fmtNum(q.y * g, Number.isInteger(q.y) ? 0 : 1)}{p.unit ?? ''}
                </text>
              </g>
            );
          })}
        </svg>
      </AbsoluteFill>
    );
  }
  const d = pts.map((q, i) => `${i ? 'L' : 'M'} ${sx(i)} ${sy(q.y)}`).join(' ');
  const ev = evolvePath(draw, d);
  const area = `${d} L ${sx(pts.length - 1)} ${sy(vmin)} L ${sx(0)} ${sy(vmin)} Z`;
  const headI = Math.min(pts.length - 1, Math.floor(draw * (pts.length - 1) + 0.001));
  const hp = prog(f, 8 + Math.max(30, dur * 0.45), 16);
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind} media={p.bgMedia} />
      {header}
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <defs>
          <linearGradient id="ar" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor={pal.accent} stopOpacity={0.35} />
            <stop offset="100%" stopColor={pal.accent} stopOpacity={0} />
          </linearGradient>
        </defs>
        {grid}
        {p.threshold && (
          <g opacity={prog(f, 4, 14)}>
            <line x1={X0} x2={X1} y1={sy(p.threshold.y)} y2={sy(p.threshold.y)} stroke={C.red} strokeWidth={4} strokeDasharray="18 14" />
            <text x={X0 + 12} y={sy(p.threshold.y) - 18} textAnchor="start" fontFamily={F.display} fontWeight={800} fontSize={34} fill={C.red}>{p.threshold.label ?? ''}</text>
          </g>
        )}
        {p.kind === 'area' && <path d={area} fill="url(#ar)" opacity={draw} />}
        <path d={d} fill="none" stroke={pal.accent} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round"
          strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} style={{filter: `drop-shadow(0 0 14px ${pal.accent}99)`}} />
        {pts.map((q, i) => i <= headI && (
          <circle key={i} cx={sx(i)} cy={sy(q.y)} r={i === hl ? 16 : 9} fill={i === hl ? pal.accent : pal.fg} />
        ))}
        {hp > 0 && <circle cx={sx(hl)} cy={sy(pts[hl].y)} r={16 + 40 * ((f % 40) / 40)} fill="none" stroke={pal.accent} strokeWidth={3} opacity={(1 - (f % 40) / 40) * hp} />}
      </svg>
      {hp > 0 && (
        <div style={{position: 'absolute', left: sx(hl), top: sy(pts[hl].y) - 40, transform: `translate(${sx(hl) > 1300 ? '-108%' : '8%'}, -100%)`,
          opacity: hp, background: pal.accent, color: C.ink, borderRadius: 12, padding: '12px 22px', fontFamily: F.display, fontWeight: 800, fontSize: 40,
          whiteSpace: 'nowrap', boxShadow: '0 10px 30px rgba(0,0,0,0.35)'}}>
          {pts[hl].label ?? `${fmtNum(pts[hl].y, Number.isInteger(pts[hl].y) ? 0 : 1)}${p.unit ?? ''}`}{p.note ? ` · ${p.note}` : ''}
        </div>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ scale (log ruler fly-through)
type ScaleItem = {label: string; value: number; display?: string; sub?: string};
type ScaleP = Base & {title?: string; items: ScaleItem[]; unit?: string};

export const Scale: React.FC<ScaleP> = (p) => {
  const {f, dur, pal} = useLocal();
  const items = (p.items ?? []).filter((i) => i.value > 0);
  if (!items.length) return <AbsoluteFill><Background kind={p.bgKind} /></AbsoluteFill>;
  const logs = items.map((i) => Math.log10(i.value));
  const lo = Math.floor(Math.min(...logs)), hi = Math.ceil(Math.max(...logs));
  const PER = Math.max(150, Math.min(520, 2600 / Math.max(1, hi - lo)));   // px per decade; huge ranges stay readable
  const xOf = (lg: number) => (lg - lo) * PER;
  const span = xOf(hi);
  const cam = lerp(xOf(logs[0]), xOf(logs[logs.length - 1]), inOut(Math.max(0, Math.min(1, (f - 10) / (dur * 0.8)))));
  const ox = 960 - cam;
  const Y = 640;
  const decades = Array.from({length: hi - lo + 1}, (_, k) => lo + k);
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind ?? 'space'} media={p.bgMedia} />
      {p.title && <div style={{position: 'absolute', left: 120, top: 110, fontFamily: F.display, fontWeight: 800, fontSize: 56, color: pal.fg, opacity: prog(f, 0, 14)}}>{p.title}</div>}
      <div style={{position: 'absolute', left: 120, top: 186, fontFamily: F.mono, fontSize: 22, letterSpacing: 4, color: pal.sub}}>LOG SCALE{p.unit ? ` · ${p.unit.toUpperCase()}` : ''}</div>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <line x1={ox - 400} x2={ox + span + 400} y1={Y} y2={Y} stroke={pal.line} strokeWidth={4} />
        {decades.map((dd) => (
          <g key={dd}>
            <line x1={ox + xOf(dd)} x2={ox + xOf(dd)} y1={Y - 26} y2={Y + 26} stroke={pal.sub} strokeWidth={3} />
            <text x={ox + xOf(dd)} y={Y + 150} textAnchor="middle" fontFamily={F.mono} fontSize={22} fill={pal.sub} opacity={0.6}>
              {`10${String(dd).replace(/-/g, '⁻').replace(/[0-9]/g, (c) => '⁰¹²³⁴⁵⁶⁷⁸⁹'[Number(c)])}`}
            </text>
            {PER > 260 && Array.from({length: 8}, (_, m) => {
              const x = ox + xOf(dd + Math.log10(m + 2));
              return <line key={m} x1={x} x2={x} y1={Y - 10} y2={Y + 10} stroke={pal.line} strokeWidth={2} />;
            })}
          </g>
        ))}
        <line x1={ox + xOf(logs[0])} x2={Math.min(960, ox + xOf(logs[logs.length - 1]))} y1={Y} y2={Y} stroke={pal.accent} strokeWidth={6}
          style={{filter: `drop-shadow(0 0 10px ${pal.accent})`}} />
      </svg>
      {items.map((it, i) => {
        const x = ox + xOf(logs[i]);
        const near = Math.max(0, 1 - Math.abs(x - 960) / 700);
        const last = i === items.length - 1;
        const on = x <= 980 ? 1 : near;
        return (
          <div key={i} style={{position: 'absolute', left: x, top: Y, transform: 'translate(-50%, -50%)', opacity: 0.25 + 0.75 * on}}>
            <div style={{width: last ? 34 : 24, height: last ? 34 : 24, borderRadius: 20, background: last ? pal.accent : pal.fg, margin: '0 auto',
              boxShadow: last ? `0 0 ${20 + 30 * near}px ${pal.accent}` : 'none'}} />
            <div style={{position: 'absolute', bottom: 70, left: '50%', transform: 'translateX(-50%)', whiteSpace: 'nowrap', textAlign: 'center'}}>
              <div style={{fontFamily: F.display, fontWeight: 800, fontSize: 30 + 26 * near, color: last ? pal.accent : pal.fg}}>{it.label}</div>
              {it.sub && <div style={{fontFamily: F.body, fontSize: 24, color: pal.sub, marginTop: 6}}>{it.sub}</div>}
            </div>
            <div style={{position: 'absolute', top: 64, left: '50%', transform: 'translateX(-50%)', whiteSpace: 'nowrap', fontFamily: F.mono,
              fontWeight: 700, fontSize: 26 + 14 * near, color: pal.sub}}>{it.display ?? fmtNum(it.value)}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
