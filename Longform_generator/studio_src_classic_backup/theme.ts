import React, {createContext, useContext} from 'react';
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadInterTight} from '@remotion/google-fonts/InterTight';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as loadSerif} from '@remotion/google-fonts/SourceSerif4';

export const F = {
  display: loadInterTight('normal', {weights: ['600', '800', '900'], subsets: ['latin']}).fontFamily,
  body: loadInter('normal', {weights: ['400', '500', '600', '700'], subsets: ['latin']}).fontFamily,
  mono: loadMono('normal', {weights: ['400', '600', '700'], subsets: ['latin']}).fontFamily,
  serif: loadSerif('normal', {weights: ['400', '600', '700'], subsets: ['latin']}).fontFamily,
};

export const C = {
  ink: '#0B1020',
  ink2: '#121A33',
  amber: '#FFB347',
  blue: '#4C7DFF',
  cream: '#F3E9D2',
  dim: '#7A83A3',
  paper: '#EEE7D8',
  paperInk: '#1A1C22',
  light: '#F5F2EC',
  red: '#FF5A4F',
  green: '#3DDC97',
  white: '#FFFFFF',
};

export type Palette = {bg: string; fg: string; sub: string; accent: string; accent2: string; panel: string; line: string};

/** Foreground palette that reads on a given background family. */
export const paletteFor = (bg?: string): Palette => {
  if (bg === 'paper' || bg === 'light') {
    return {bg: bg === 'paper' ? C.paper : C.light, fg: C.paperInk, sub: '#5B5F6B', accent: '#E0751B', accent2: '#2F5BDB',
      panel: 'rgba(255,255,255,0.72)', line: 'rgba(26,28,34,0.16)'};
  }
  return {bg: C.ink, fg: C.cream, sub: C.dim, accent: C.amber, accent2: C.blue, panel: 'rgba(255,255,255,0.06)',
    line: 'rgba(243,233,210,0.16)'};
};

export const expo = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);

/** 0..1 progress of an animation that starts at `start` frames and lasts `len` frames. */
export const prog = (f: number, start: number, len: number, e = expo) =>
  interpolate(f, [start, start + Math.max(1, len)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Scene-local time. `f` = 0 at the scene's logical start (transition lead-in frames are negative). */
export const SceneCtx = createContext({lead: 0, dur: 90, bg: 'ink' as string | undefined});
export const useLocal = () => {
  const frame = useCurrentFrame();
  const {lead, dur, bg} = useContext(SceneCtx);
  const {fps, width, height} = useVideoConfig();
  return {f: frame - lead, dur, fps, width, height, pal: paletteFor(bg), bg};
};

export const Rise: React.FC<{d?: number; len?: number; y?: number; blur?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({
  d = 0, len = 18, y = 36, blur = 10, children, style,
}) => {
  const {f} = useLocal();
  const p = prog(f, d, len);
  return React.createElement('div', {
    style: {opacity: p, transform: `translateY(${(1 - p) * y}px)`, filter: blur ? `blur(${(1 - p) * blur}px)` : undefined, ...style},
  }, children);
};

export const fmtNum = (v: number, decimals = 0) =>
  v.toLocaleString('en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});
