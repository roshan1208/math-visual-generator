import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useVideoConfig} from 'remotion';
import {C, LOOK, PAL, alpha, useLocal} from '../theme';
import type {MediaRef} from '../types';

const Glow: React.FC<{x: number; y: number; r: number; color: string; o: number}> = ({x, y, r, color, o}) => (
  <div style={{position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%',
    background: `radial-gradient(circle, ${color} 0%, transparent 70%)`, opacity: o}} />
);

/** Blurred, darkened copy of a clip/photo: lets graphics sit inside the documentary world instead of on a flat slide. */
export const MediaBackdrop: React.FC<{m: MediaRef; dim?: number}> = ({m, dim = 0.42}) => {
  const {fps} = useVideoConfig();
  const style: React.CSSProperties = {width: 480, height: 270, objectFit: 'cover', filter: `blur(6px) brightness(${dim}) saturate(1.15)`};
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div style={{width: 480, height: 270, transform: 'scale(4.1)', transformOrigin: '0 0'}}>
        {m.kind === 'video' ? (
          <OffthreadVideo src={staticFile(m.src)} muted trimBefore={Math.round((m.start ?? 0) * fps)} playbackRate={m.rate ?? 1} style={style} />
        ) : (
          <Img src={staticFile(m.src)} style={style} />
        )}
      </div>
    </AbsoluteFill>
  );
};

export const Background: React.FC<{kind?: string; media?: MediaRef}> = ({kind = 'ink', media}) => {
  const {f, width, height} = useLocal();
  const t = f / 30;
  if (kind === 'media' && media) return <MediaBackdrop m={media} />;
  if (kind === 'paper' || kind === 'light') {
    return (
      <AbsoluteFill style={{background: kind === 'paper' ? C.paper : C.light}}>
        <AbsoluteFill style={{backgroundImage: `url(${staticFile('fx/paper.png')})`, backgroundSize: '1024px', opacity: kind === 'paper' ? 0.55 : 0.25, mixBlendMode: 'multiply'}} />
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, rgba(255,255,255,0.55) 0%, transparent 60%, rgba(60,40,10,0.16) 100%)'}} />
      </AbsoluteFill>
    );
  }
  if (kind === 'space') {
    return (
      <AbsoluteFill style={{background: '#03050C', overflow: 'hidden'}}>
        <AbsoluteFill style={{backgroundImage: `url(${staticFile('fx/stars.png')})`, backgroundSize: '1920px 1080px',
          transform: `translate(${-t * 6}px, ${-t * 2}px) scale(1.15)`}} />
        <AbsoluteFill style={{backgroundImage: `url(${staticFile('fx/stars.png')})`, backgroundSize: '960px 540px', opacity: 0.5,
          transform: `translate(${-t * 14}px, ${-t * 4}px) scale(1.2)`}} />
        <Glow x={width * 0.78} y={height * 0.3} r={620} color={alpha(PAL.wash, 0.22)} o={1} />
        <Glow x={width * 0.18} y={height * 0.8} r={520} color="rgba(255,140,80,0.12)" o={1} />
      </AbsoluteFill>
    );
  }
  const grid = kind === 'grid';
  const style = LOOK.bg;
  const deep = style === 'film' ? '#070504' : '#060912';
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, ${C.ink2} 0%, ${C.ink} 55%, ${deep} 100%)`, overflow: 'hidden'}}>
      {(grid || style === 'blueprint') && (
        <AbsoluteFill style={{
          backgroundImage: `linear-gradient(${alpha(C.blue, 0.10)} 1px, transparent 1px), linear-gradient(90deg, ${alpha(C.blue, 0.10)} 1px, transparent 1px)`,
          backgroundSize: '80px 80px', backgroundPosition: `${-t * 8}px ${-t * 4}px`, opacity: grid ? 1 : 0.55,
          maskImage: 'radial-gradient(ellipse at 50% 50%, black 30%, transparent 80%)'}} />
      )}
      {style === 'blueprint' && (
        <AbsoluteFill style={{
          backgroundImage: `linear-gradient(${alpha(C.blue, 0.16)} 2px, transparent 2px), linear-gradient(90deg, ${alpha(C.blue, 0.16)} 2px, transparent 2px)`,
          backgroundSize: '400px 400px', backgroundPosition: `${-t * 8}px ${-t * 4}px`,
          maskImage: 'radial-gradient(ellipse at 50% 50%, black 20%, transparent 75%)'}} />
      )}
      {style === 'topo' && <Topo t={t} w={width} h={height} />}
      {style === 'scan' && (
        <>
          <AbsoluteFill style={{backgroundImage: `repeating-linear-gradient(0deg, ${alpha(C.cream, 0.035)} 0px, ${alpha(C.cream, 0.035)} 1px, transparent 1px, transparent 5px)`}} />
          <div style={{position: 'absolute', left: 0, right: 0, height: 260, top: ((t * 90) % (height + 520)) - 260,
            background: `linear-gradient(180deg, transparent, ${alpha(C.blue, 0.07)} 70%, ${alpha(C.blue, 0.16)} 100%)`}} />
        </>
      )}
      {style === 'film' && (
        <Glow x={width * (0.86 + 0.03 * Math.sin(t * 0.7))} y={height * 0.12} r={760} color={alpha(C.amber, 0.10 + 0.05 * Math.sin(t * 1.3) ** 2)} o={1} />
      )}
      <Glow x={width * (0.25 + 0.04 * Math.sin(t * 0.3))} y={height * (0.3 + 0.05 * Math.cos(t * 0.25))} r={560} color={PAL.glowA} o={style === 'nebula' ? 1 : 0.7} />
      <Glow x={width * (0.78 + 0.04 * Math.cos(t * 0.27))} y={height * (0.72 + 0.04 * Math.sin(t * 0.2))} r={480} color={PAL.glowB} o={1} />
    </AbsoluteFill>
  );
};

/** Slowly drifting contour lines: a quiet "terrain/field" texture. */
const Topo: React.FC<{t: number; w: number; h: number}> = ({t, w, h}) => (
  <svg width={w} height={h} style={{position: 'absolute', inset: 0}}>
    {[0, 1].map((c) => (
      <g key={c} transform={`translate(${w * (c ? 0.78 : 0.22)} ${h * (c ? 0.7 : 0.32)}) rotate(${t * (c ? -1.2 : 1.5)})`}>
        {Array.from({length: 11}).map((_, i) => {
          const r = 70 + i * 62;
          const pts = Array.from({length: 48}).map((__, k) => {
            const a = (k / 48) * Math.PI * 2;
            const rr = r * (1 + 0.09 * Math.sin(a * 3 + i * 0.7 + c) + 0.05 * Math.sin(a * 5 - i + t * 0.05));
            return `${(Math.cos(a) * rr * 1.25).toFixed(1)},${(Math.sin(a) * rr).toFixed(1)}`;
          });
          return <polygon key={i} points={pts.join(' ')} fill="none" stroke={alpha(i % 4 === 0 ? C.amber : C.cream, i % 4 === 0 ? 0.10 : 0.05)} strokeWidth={i % 4 === 0 ? 2 : 1.2} />;
        })}
      </g>
    ))}
  </svg>
);
