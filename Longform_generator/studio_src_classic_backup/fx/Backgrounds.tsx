import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useVideoConfig} from 'remotion';
import {C, useLocal} from '../theme';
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
        <Glow x={width * 0.78} y={height * 0.3} r={620} color="rgba(76,125,255,0.22)" o={1} />
        <Glow x={width * 0.18} y={height * 0.8} r={520} color="rgba(255,140,80,0.12)" o={1} />
      </AbsoluteFill>
    );
  }
  const grid = kind === 'grid';
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, ${C.ink2} 0%, ${C.ink} 55%, #060912 100%)`, overflow: 'hidden'}}>
      {grid && (
        <AbsoluteFill style={{
          backgroundImage: 'linear-gradient(rgba(76,125,255,0.10) 1px, transparent 1px), linear-gradient(90deg, rgba(76,125,255,0.10) 1px, transparent 1px)',
          backgroundSize: '80px 80px', backgroundPosition: `${-t * 8}px ${-t * 4}px`,
          maskImage: 'radial-gradient(ellipse at 50% 50%, black 30%, transparent 80%)'}} />
      )}
      <Glow x={width * (0.25 + 0.04 * Math.sin(t * 0.3))} y={height * (0.3 + 0.05 * Math.cos(t * 0.25))} r={560} color="rgba(76,125,255,0.20)" o={1} />
      <Glow x={width * (0.78 + 0.04 * Math.cos(t * 0.27))} y={height * (0.72 + 0.04 * Math.sin(t * 0.2))} r={480} color="rgba(255,179,71,0.11)" o={1} />
    </AbsoluteFill>
  );
};
