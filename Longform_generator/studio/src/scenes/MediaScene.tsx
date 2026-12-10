import React, {useContext} from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {Background, MediaBackdrop} from '../fx/Backgrounds';
import {Annotation, BottomShade, Credit, MediaLayer, Stamp, Tag} from '../lib/Media';
import {C, F, SceneCtx, expo, prog, useLocal} from '../theme';
import type {MediaRef} from '../types';

type P = {
  media: MediaRef; media2?: MediaRef; frame?: string; move?: string; grade?: string;
  tag?: string; sub?: string; stamp?: string; caption?: string; label?: string; label2?: string;
  annotate?: {type?: string; at: [number, number]; label?: string; d?: number};
};

const Overlays: React.FC<{p: P; light?: boolean}> = ({p, light}) => (
  <>
    {p.stamp && <Stamp text={p.stamp} />}
    {p.tag && <Tag text={p.tag} sub={p.sub} light={light} />}
    {p.annotate && <Annotation {...p.annotate} />}
    <Credit text={p.media?.credit} />
  </>
);

const Full: React.FC<{p: P; letterbox?: boolean}> = ({p, letterbox}) => {
  const {f} = useLocal();
  const bar = letterbox ? 132 * expo(Math.min(1, Math.max(0, (f + 6) / 18))) : 0;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <MediaLayer m={p.media} move={p.move} grade={p.grade} />
      <BottomShade />
      {letterbox && (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: bar, background: '#000'}} />
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: bar, background: '#000'}} />
        </>
      )}
      <Overlays p={p} />
    </AbsoluteFill>
  );
};

/** Old broadcast monitor: archival footage reads as evidence, not stock. */
const Monitor: React.FC<{p: P}> = ({p}) => {
  const {f} = useLocal();
  const e = prog(f, -6, 22);
  return (
    <AbsoluteFill>
      <Background kind="ink" />
      <div style={{position: 'absolute', left: 300, top: 120, width: 1320, height: 780, borderRadius: 46, padding: 30,
        background: 'linear-gradient(160deg, #2A2F3D 0%, #12151E 60%, #0A0C12 100%)', boxShadow: '0 40px 120px rgba(0,0,0,0.7), inset 0 2px 0 rgba(255,255,255,0.08)',
        transform: `scale(${0.94 + 0.06 * e})`, opacity: e}}>
        <div style={{position: 'relative', width: '100%', height: '100%', borderRadius: 26, overflow: 'hidden', boxShadow: 'inset 0 0 80px rgba(0,0,0,0.9)'}}>
          <MediaLayer m={p.media} move={p.move ?? 'still'} grade={p.grade ?? 'archival'} />
          <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0px, rgba(0,0,0,0.22) 2px, transparent 2px, transparent 5px)'}} />
          <AbsoluteFill style={{background: 'radial-gradient(ellipse, rgba(255,255,255,0.05) 0%, transparent 60%, rgba(0,0,0,0.6) 100%)'}} />
        </div>
      </div>
      {p.caption && (
        <div style={{position: 'absolute', top: 935, width: '100%', textAlign: 'center', fontFamily: F.mono, fontSize: 26, letterSpacing: 6,
          color: C.dim, textTransform: 'uppercase', opacity: prog(f, 10, 16)}}>{p.caption}</div>
      )}
      {p.stamp && <Stamp text={p.stamp} />}
      {p.tag && <Tag text={p.tag} sub={p.sub} />}
      <Credit text={p.media?.credit} />
    </AbsoluteFill>
  );
};

/** Print on a desk: for photos of people, places, documents of the past. */
const Polaroid: React.FC<{p: P}> = ({p}) => {
  const {f, dur} = useLocal();
  const e = prog(f, -4, 24);
  const drift = (f / dur) * 1.2;
  return (
    <AbsoluteFill>
      <Background kind={p.grade === 'archival' ? 'paper' : 'ink'} />
      <div style={{position: 'absolute', left: 440, top: 70, width: 1040, height: 900, background: '#F8F5EE', padding: '34px 34px 120px',
        boxShadow: '0 30px 90px rgba(0,0,0,0.5)', transform: `translateY(${(1 - e) * 120}px) rotate(${-3.2 + 2 * e + drift}deg)`, opacity: Math.min(1, e * 1.6)}}>
        <div style={{position: 'relative', width: '100%', height: '100%', overflow: 'hidden'}}>
          <MediaLayer m={p.media} move={p.move ?? 'push'} grade={p.grade} />
        </div>
        {(p.caption || p.tag) && (
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 30, textAlign: 'center', fontFamily: F.serif, fontStyle: 'italic', fontSize: 44,
            color: '#2B2B33'}}>{p.caption ?? p.tag}</div>
        )}
        <div style={{position: 'absolute', left: 380, top: -26, width: 280, height: 58, background: 'rgba(255,240,200,0.55)', transform: 'rotate(-2deg)',
          boxShadow: '0 2px 6px rgba(0,0,0,0.12)'}} />
      </div>
      {p.stamp && <Stamp text={p.stamp} />}
      <Credit text={p.media?.credit} />
    </AbsoluteFill>
  );
};

/** Floating framed window over a blurred copy of itself. */
const Window: React.FC<{p: P}> = ({p}) => {
  const {f} = useLocal();
  const e = prog(f, -6, 24);
  return (
    <AbsoluteFill>
      <MediaBackdrop m={p.media} dim={0.35} />
      <div style={{position: 'absolute', left: 230, top: 110, width: 1460, height: 822, borderRadius: 26, overflow: 'hidden',
        border: '2px solid rgba(255,255,255,0.18)', boxShadow: '0 50px 140px rgba(0,0,0,0.65)', transform: `scale(${0.92 + 0.08 * e})`, opacity: e}}>
        <MediaLayer m={p.media} move={p.move} grade={p.grade} />
        <BottomShade o={0.8} />
        {p.tag && <Tag text={p.tag} sub={p.sub} d={10} />}
      </div>
      {p.stamp && <Stamp text={p.stamp} />}
      {p.annotate && <Annotation {...p.annotate} />}
      <Credit text={p.media?.credit} />
    </AbsoluteFill>
  );
};

const Split: React.FC<{p: P}> = ({p}) => {
  const {f} = useLocal();
  const a = prog(f, -4, 20), b = prog(f, 6, 20);
  const label = (t: string | undefined, d: number) => t ? (
    <div style={{position: 'absolute', left: 60, bottom: 70, fontFamily: F.display, fontWeight: 900, fontSize: 58, color: '#fff', textTransform: 'uppercase',
      opacity: prog(f, d, 16), textShadow: '0 4px 20px rgba(0,0,0,0.6)'}}>{t}</div>
  ) : null;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 954, height: 1080, overflow: 'hidden', clipPath: `inset(0 ${(1 - a) * 100}% 0 0)`}}>
        <MediaLayer m={p.media} move="panR" grade={p.grade} /><BottomShade />{label(p.label, 12)}
      </div>
      <div style={{position: 'absolute', left: 966, top: 0, width: 954, height: 1080, overflow: 'hidden', clipPath: `inset(0 0 0 ${(1 - b) * 100}%)`}}>
        <MediaLayer m={p.media2 ?? p.media} move="panL" grade={p.grade} /><BottomShade />{label(p.label2, 20)}
      </div>
      <div style={{position: 'absolute', left: 954, top: 0, width: 12, height: 1080, background: C.amber, transform: `scaleY(${b})`}} />
      {p.tag && (p.label || p.label2 ? (
        <div style={{position: 'absolute', top: 80, left: 0, right: 0, textAlign: 'center', opacity: prog(f, 14, 16)}}>
          <span style={{background: 'rgba(8,11,22,0.78)', color: '#fff', fontFamily: F.display, fontWeight: 900, fontSize: 48, padding: '12px 30px',
            borderRadius: 12, letterSpacing: 1, textTransform: 'uppercase', border: `2px solid ${C.amber}`}}>{p.tag}</span>
        </div>
      ) : <Tag text={p.tag} />)}
    </AbsoluteFill>
  );
};

export const MediaScene: React.FC<P> = (p) => {
  switch (p.frame) {
    case 'letterbox': return <Full p={p} letterbox />;
    case 'monitor': return <Monitor p={p} />;
    case 'polaroid': return <Polaroid p={p} />;
    case 'window': return <Window p={p} />;
    case 'split': return <Split p={p} />;
    default: return <Full p={p} />;
  }
};

/** Rapid sequence of clips inside one scene (cold opens, "and it happened again, and again"). */
export const Montage: React.FC<{items: MediaRef[]; grade?: string; tag?: string; sub?: string; stamp?: string}> = ({items, grade, tag, sub, stamp}) => {
  const {f, dur} = useLocal();
  const {lead, bg} = useContext(SceneCtx);
  const n = Math.max(1, items.length);
  const slot = Math.floor(dur / n);
  const i = Math.min(n - 1, Math.max(0, Math.floor(f / slot)));
  const local = f - i * slot;
  const flash = local < 3 && i > 0 ? 1 - local / 3 : 0;
  const moves = ['push', 'panL', 'pull', 'panR', 'rise'];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {items.map((m, k) => {
        const start = k === 0 ? 0 : k * slot + lead;
        const len = k === 0 ? slot + lead : k === n - 1 ? dur - k * slot + 30 : slot;
        return (
          <Sequence key={k} from={start} durationInFrames={len}>
            <SceneCtx.Provider value={{lead: k === 0 ? lead : 0, dur: slot, bg}}>
              <MediaLayer m={m} move={moves[k % moves.length]} grade={grade} seed={`mo${k}`} />
            </SceneCtx.Provider>
          </Sequence>
        );
      })}
      <BottomShade />
      <AbsoluteFill style={{background: '#fff', opacity: flash * 0.35}} />
      {stamp && <Stamp text={stamp} />}
      {tag && <Tag text={tag} sub={sub} />}
      <Credit text={items[i]?.credit} />
    </AbsoluteFill>
  );
};
