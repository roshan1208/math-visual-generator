import React, {useMemo} from 'react';
import {AbsoluteFill, random} from 'remotion';
import {geoDistance, geoGraticule10, geoNaturalEarth1, geoOrthographic, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import {evolvePath} from '@remotion/paths';
import world from 'world-atlas/countries-110m.json';
import {Background} from '../fx/Backgrounds';
import {C, F, inOut, lerp, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

type Base = {bgKind?: string; bgMedia?: MediaRef};
const LAND: any = feature(world as any, (world as any).objects.countries);

// ------------------------------------------------------------------ map / globe
type Pin = {lon: number; lat: number; label?: string};
type MapP = Base & {style?: string; focus?: [number, number]; pins?: Pin[]; arcs?: [number, number][]; highlight?: string[]; title?: string; zoom?: number};

export const MapScene: React.FC<MapP> = (p) => {
  const {f, dur, pal} = useLocal();
  const [lon, lat] = p.focus ?? [0, 20];
  const u = inOut(Math.max(0, Math.min(1, (f + 6) / (dur * 0.7))));
  const globe = (p.style ?? 'globe') === 'globe';
  const zoom = p.zoom ?? 1;
  const proj = globe
    ? geoOrthographic().scale(lerp(400, 470, u) * zoom).translate([960, 560]).rotate([-(lon + lerp(70, 0, u)), -lat * u, 0])
    : geoNaturalEarth1().scale(lerp(330, 330 * Math.max(1, zoom * 2.2), u)).translate([960, 560]).rotate([-lon * u * 0.3, 0]);
  if (!globe) {
    const c = proj([lon, lat]) as [number, number];
    proj.translate([960 + (960 - c[0]) * u, 560 + (560 - c[1]) * u]);
  }
  const path = geoPath(proj as any);
  const hl = new Set((p.highlight ?? []).map((s) => s.toLowerCase()));
  const center: [number, number] = [-(proj.rotate()[0]), -(proj.rotate()[1])];
  const pins = p.pins ?? [];
  const visible = (q: Pin) => !globe || geoDistance([q.lon, q.lat], center) < Math.PI / 2 - 0.05;
  return (
    <AbsoluteFill>
      <Background kind={p.bgKind ?? 'space'} media={p.bgMedia} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <defs>
          <radialGradient id="oc" cx="40%" cy="35%" r="70%">
            <stop offset="0%" stopColor="#1A2A55" /><stop offset="100%" stopColor="#060B1C" />
          </radialGradient>
        </defs>
        {globe && <circle cx={960} cy={560} r={proj.scale()} fill="url(#oc)" style={{filter: 'drop-shadow(0 0 60px rgba(76,125,255,0.35))'}} />}
        <path d={path(geoGraticule10()) ?? ''} fill="none" stroke="rgba(120,150,255,0.10)" strokeWidth={1.2} />
        {LAND.features.map((ft: any, i: number) => (
          <path key={i} d={path(ft) ?? ''} fill={hl.has(String(ft.properties?.name).toLowerCase()) ? pal.accent : '#22325E'} stroke="#3B4F8A" strokeWidth={0.8} />
        ))}
        {(p.arcs ?? []).map(([a, b], i) => {
          if (!pins[a] || !pins[b]) return null;
          const d = path({type: 'LineString', coordinates: [[pins[a].lon, pins[a].lat], [pins[b].lon, pins[b].lat]]} as any) ?? '';
          if (!d) return null;
          const ev = evolvePath(prog(f, 18 + i * 10, 30), d);
          return <path key={i} d={d} fill="none" stroke={C.amber} strokeWidth={5} strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset}
            style={{filter: `drop-shadow(0 0 8px ${C.amber})`}} />;
        })}
      </svg>
      {pins.map((q, i) => {
        if (!visible(q)) return null;
        const xy = proj([q.lon, q.lat]);
        if (!xy) return null;
        const e = prog(f, 10 + i * 8, 14);
        const ring = (f % 45) / 45;
        return (
          <div key={i} style={{position: 'absolute', left: xy[0], top: xy[1], opacity: e}}>
            <div style={{position: 'absolute', left: -12, top: -12, width: 24, height: 24, borderRadius: 12, background: C.amber, boxShadow: `0 0 20px ${C.amber}`}} />
            <div style={{position: 'absolute', left: -12 - 30 * ring, top: -12 - 30 * ring, width: 24 + 60 * ring, height: 24 + 60 * ring, borderRadius: 100,
              border: `3px solid ${C.amber}`, opacity: 1 - ring}} />
            {q.label && <div style={{position: 'absolute', left: 26, top: -26, whiteSpace: 'nowrap', fontFamily: F.display, fontWeight: 800, fontSize: 36, color: '#fff',
              textShadow: '0 3px 14px rgba(0,0,0,0.9)'}}>{q.label}</div>}
          </div>
        );
      })}
      {p.title && <div style={{position: 'absolute', left: 120, top: 100, fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: pal.sub}}>{p.title.toUpperCase()}</div>}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ space
type Body = {label: string; r: number; size?: number; color?: string};
type SpaceP = Base & {style?: string; bodies?: Body[]; probe?: {label: string}; boundary?: {label: string; r: number}; title?: string; text?: string};

const DEFAULT_BODIES: Body[] = [
  {label: 'Earth', r: 0.08, size: 14, color: '#5EA3FF'}, {label: 'Jupiter', r: 0.2, size: 30, color: '#E0B184'},
  {label: 'Saturn', r: 0.3, size: 26, color: '#E8D29A'}, {label: 'Uranus', r: 0.42, size: 20, color: '#9FE3E8'},
  {label: 'Neptune', r: 0.52, size: 20, color: '#5A7CFF'},
];

export const Space: React.FC<SpaceP> = (p) => {
  const {f, dur, pal} = useLocal();
  const stars = useMemo(() => Array.from({length: 260}, (_, i) => ({a: random(`a${i}`) * Math.PI * 2, d: random(`d${i}`), s: 0.4 + random(`s${i}`)})), []);
  if ((p.style ?? 'system') === 'warp') {
    const v = prog(f, -6, dur * 0.8);
    return (
      <AbsoluteFill style={{background: '#02030A'}}>
        <svg width={1920} height={1080} style={{position: 'absolute'}}>
          {stars.map((s, i) => {
            const d0 = ((s.d + v * 1.6 * s.s) % 1) * 1300;
            const len = 20 + 380 * v * s.s * (d0 / 1300);
            const x1 = 960 + Math.cos(s.a) * d0, y1 = 540 + Math.sin(s.a) * d0;
            const x2 = 960 + Math.cos(s.a) * (d0 + len), y2 = 540 + Math.sin(s.a) * (d0 + len);
            return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={i % 7 ? '#CFE0FF' : C.amber} strokeWidth={1.5 + 2 * s.s} opacity={0.3 + 0.7 * (d0 / 1300)} />;
          })}
        </svg>
        <AbsoluteFill style={{background: 'radial-gradient(circle, rgba(120,160,255,0.25) 0%, transparent 35%)'}} />
        {p.text && <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', fontFamily: F.display, fontWeight: 900, fontSize: 150, color: '#fff',
          letterSpacing: -3, opacity: prog(f, 10, 16), textShadow: '0 0 40px rgba(120,160,255,0.6)'}}>{p.text.toUpperCase()}</AbsoluteFill>}
      </AbsoluteFill>
    );
  }
  const bodies = p.bodies?.length ? p.bodies : DEFAULT_BODIES;
  const SX = 230, SY = 620, SCALE = 2300;
  const u = inOut(Math.max(0, Math.min(1, (f + 4) / (dur * 0.9))));
  const cam = lerp(0, -380, u);
  const t = prog(f, 4, dur * 0.85, inOut);
  const traj = `M ${SX + 0.08 * SCALE * 0.94} ${SY - 0.08 * SCALE * 0.34} C ${SX + 700} ${SY - 520}, ${SX + 1400} ${SY - 560}, ${SX + 2350} ${SY - 470}`;
  const ev = evolvePath(t, traj);
  const b = p.boundary ?? {label: 'Heliopause', r: 0.78};
  return (
    <AbsoluteFill>
      <Background kind="space" />
      <div style={{position: 'absolute', left: cam, top: 0, width: 2600, height: 1080}}>
        <svg width={2600} height={1080} style={{position: 'absolute'}}>
          <defs>
            <radialGradient id="sun"><stop offset="0%" stopColor="#FFF6D8" /><stop offset="30%" stopColor="#FFC761" /><stop offset="100%" stopColor="rgba(255,150,40,0)" /></radialGradient>
          </defs>
          <circle cx={SX} cy={SY} r={170} fill="url(#sun)" />
          {bodies.map((bd, i) => (
            <circle key={i} cx={SX} cy={SY} r={bd.r * SCALE} fill="none" stroke="rgba(160,180,255,0.22)" strokeWidth={2} opacity={prog(f, i * 3, 14)} />
          ))}
          <circle cx={SX} cy={SY} r={b.r * SCALE} fill="none" stroke={C.blue} strokeWidth={4} strokeDasharray="22 18" opacity={0.75 * prog(f, 10, 20)} />
          <path d={traj} fill="none" stroke={C.amber} strokeWidth={5} strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset}
            style={{filter: `drop-shadow(0 0 10px ${C.amber})`}} />
        </svg>
        {bodies.map((bd, i) => {
          const a = -0.42 + i * 0.16;
          const x = SX + bd.r * SCALE * Math.cos(a), y = SY + bd.r * SCALE * Math.sin(a);
          const s = bd.size ?? 16;
          return (
            <div key={i} style={{position: 'absolute', left: x, top: y, opacity: prog(f, i * 3 + 4, 14)}}>
              <div style={{position: 'absolute', left: -s, top: -s, width: s * 2, height: s * 2, borderRadius: s, background: bd.color ?? C.cream,
                boxShadow: `0 0 ${s}px ${bd.color ?? C.cream}`}} />
              <div style={{position: 'absolute', left: s + 12, top: -16, fontFamily: F.mono, fontSize: 24, color: 'rgba(230,236,255,0.85)', whiteSpace: 'nowrap'}}>{bd.label}</div>
            </div>
          );
        })}
        <div style={{position: 'absolute', left: SX + b.r * SCALE * Math.cos(0.08) - 20, top: SY + b.r * SCALE * Math.sin(0.08) + 20, fontFamily: F.mono,
          fontSize: 26, letterSpacing: 4, color: C.blue, whiteSpace: 'nowrap', transform: 'rotate(80deg)', transformOrigin: 'left top'}}>{b.label.toUpperCase()}</div>
        {p.probe && (() => {
          const pt = (() => {
            // sample the cubic for the probe's current position
            const P0 = [SX + 0.08 * SCALE * 0.94, SY - 0.08 * SCALE * 0.34], P1 = [SX + 700, SY - 520], P2 = [SX + 1400, SY - 560], P3 = [SX + 2350, SY - 470];
            const k = t, m = 1 - k;
            return [0, 1].map((j) => m * m * m * P0[j] + 3 * m * m * k * P1[j] + 3 * m * k * k * P2[j] + k * k * k * P3[j]);
          })();
          return (
            <div style={{position: 'absolute', left: pt[0], top: pt[1]}}>
              <div style={{position: 'absolute', left: -13, top: -13, width: 26, height: 26, borderRadius: 13, background: '#fff', boxShadow: `0 0 30px ${C.amber}, 0 0 8px #fff`}} />
              <div style={{position: 'absolute', left: 30, top: -60, fontFamily: F.display, fontWeight: 900, fontSize: 44, color: C.amber, whiteSpace: 'nowrap',
                textShadow: '0 3px 16px rgba(0,0,0,0.9)'}}>{p.probe.label}</div>
            </div>
          );
        })()}
      </div>
      {p.title && <div style={{position: 'absolute', left: 120, top: 100, fontFamily: F.mono, fontSize: 26, letterSpacing: 8, color: pal.sub}}>{p.title.toUpperCase()}</div>}
    </AbsoluteFill>
  );
};
