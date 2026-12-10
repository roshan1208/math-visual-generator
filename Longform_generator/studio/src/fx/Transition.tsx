import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {expo, inOut} from '../theme';
import type {Transition} from '../types';

/** Total overlap (frames) each transition needs around the cut point; half before, half after. */
export const TRANS_FRAMES: Record<string, number> = {cut: 0, fade: 14, zoom: 16, whip: 12, flash: 10, wipe: 18, dip: 20, blur: 14,
  slide: 16, glitch: 10, burn: 18, iris: 18};

const clamp = (v: number) => Math.max(0, Math.min(1, v));

const rgb = (k: number) => `drop-shadow(${k}px 0 0 rgba(255,0,70,0.75)) drop-shadow(${-k}px 0 0 rgba(0,220,255,0.75))`;

const enter = (t: Transition, p: number, w: number, h = 1080): React.CSSProperties => {
  switch (t) {
    case 'slide': {
      const e = inOut(p);
      return {transform: `translateY(${(1 - e) * h}px)`};
    }
    case 'glitch': {
      const k = (1 - p) * 26;
      return {opacity: p < 0.5 ? 0 : 1, transform: `translateX(${Math.sin(p * 61) * k}px)`, filter: rgb(k)};
    }
    case 'burn': return {opacity: clamp(p * 1.6), filter: `brightness(${1 + 1.8 * (1 - p)}) sepia(${(1 - p) * 0.85}) saturate(${1 + (1 - p)})`};
    case 'iris': {
      const e = expo(p);
      return {clipPath: `circle(${e * 80}% at 50% 50%)`};
    }
    case 'fade': return {opacity: p};
    case 'zoom': {
      const e = expo(p);
      return {opacity: clamp(p * 1.8), transform: `scale(${1.45 - 0.45 * e})`, filter: `blur(${(1 - e) * 14}px)`};
    }
    case 'whip': {
      const e = inOut(p);
      return {transform: `translateX(${(1 - e) * w}px)`, filter: `blur(${(1 - Math.abs(2 * p - 1)) * 16}px)`};
    }
    case 'flash': return {opacity: p < 0.5 ? 0 : 1, filter: `brightness(${1 + 2.6 * (1 - p)})`};
    case 'wipe': {
      const e = inOut(p);
      return {clipPath: `inset(0 ${(1 - e) * 100}% 0 0)`};
    }
    case 'dip': return {opacity: p < 0.5 ? 0 : 1, filter: `brightness(${clamp((p - 0.5) * 2)})`};
    case 'blur': return {opacity: p, filter: `blur(${(1 - p) * 22}px)`};
    default: return {};
  }
};

const exit = (t: Transition, q: number, w: number, h = 1080): React.CSSProperties => {
  switch (t) {
    case 'slide': return {transform: `translateY(${-inOut(q) * h * 0.35}px)`, filter: `brightness(${1 - 0.5 * q})`};
    case 'glitch': {
      const k = q * 26;
      return {transform: `translateX(${Math.sin(q * 53) * k}px)`, filter: rgb(k)};
    }
    case 'burn': return {filter: `brightness(${1 + 2 * q}) sepia(${q * 0.85}) saturate(${1 + q})`};
    case 'iris': return {filter: `brightness(${1 - 0.6 * q})`};
    case 'zoom': return {transform: `scale(${1 + 0.9 * expo(q)})`, filter: `blur(${q * 12}px)`};
    case 'whip': return {transform: `translateX(${-inOut(q) * w}px)`, filter: `blur(${(1 - Math.abs(2 * q - 1)) * 16}px)`};
    case 'flash': return {filter: `brightness(${1 + 2.6 * clamp(q * 2)})`};
    case 'dip': return {filter: `brightness(${clamp(1 - q * 2)})`};
    case 'blur': return {filter: `blur(${q * 22}px)`};
    default: return {};
  }
};

const merge = (a: React.CSSProperties, b: React.CSSProperties): React.CSSProperties => ({
  ...a, ...b,
  transform: [a.transform, b.transform].filter(Boolean).join(' ') || undefined,
  filter: [a.filter, b.filter].filter(Boolean).join(' ') || undefined,
});

export const SceneWrap: React.FC<{lead: number; tail: number; dur: number; tin: Transition; tout: Transition; children: React.ReactNode}> = ({
  lead, tail, dur, tin, tout, children,
}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const f = frame - lead;
  let style: React.CSSProperties = {};
  if (lead > 0 && f < lead) style = enter(tin, clamp((f + lead) / (2 * lead)), width, height);
  if (tail > 0 && f > dur - tail) style = merge(style, exit(tout, clamp((f - (dur - tail)) / (2 * tail)), width, height));
  return <AbsoluteFill style={{...style, overflow: 'hidden'}}>{children}</AbsoluteFill>;
};

export const progress01 = (frame: number, a: number, b: number) =>
  interpolate(frame, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
