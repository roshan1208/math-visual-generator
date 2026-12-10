import React, {createContext, useContext} from 'react';
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadInterTight} from '@remotion/google-fonts/InterTight';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as loadSerif} from '@remotion/google-fonts/SourceSerif4';
import {loadFont as loadSpaceGrotesk} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as loadDMSans} from '@remotion/google-fonts/DMSans';
import {loadFont as loadSpaceMono} from '@remotion/google-fonts/SpaceMono';
import {loadFont as loadFraunces} from '@remotion/google-fonts/Fraunces';
import {loadFont as loadBarlowCondensed} from '@remotion/google-fonts/BarlowCondensed';
import {loadFont as loadBarlow} from '@remotion/google-fonts/Barlow';
import {loadFont as loadDMMono} from '@remotion/google-fonts/DMMono';
import {loadFont as loadLora} from '@remotion/google-fonts/Lora';
import {loadFont as loadArchivo} from '@remotion/google-fonts/Archivo';
import {loadFont as loadManrope} from '@remotion/google-fonts/Manrope';
import {loadFont as loadRobotoMono} from '@remotion/google-fonts/RobotoMono';
import {loadFont as loadGaramond} from '@remotion/google-fonts/EBGaramond';
import {loadFont as loadJakarta} from '@remotion/google-fonts/PlusJakartaSans';
import {loadFont as loadPlayfair} from '@remotion/google-fonts/PlayfairDisplay';

const L = {subsets: ['latin' as const]};
/** Type pairings an episode can wear (display / body / mono / serif). Widths stay close to Inter Tight or narrower so
 * text sized for the classic pairing never overflows. */
const FONTS: Record<string, {display: string; body: string; mono: string; serif: string}> = {
  classic: {
    display: loadInterTight('normal', {weights: ['600', '800', '900'], ...L}).fontFamily,
    body: loadInter('normal', {weights: ['400', '500', '600', '700'], ...L}).fontFamily,
    mono: loadMono('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
    serif: loadSerif('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
  },
  grotesk: {
    display: loadSpaceGrotesk('normal', {weights: ['500', '700'], ...L}).fontFamily,
    body: loadDMSans('normal', {weights: ['400', '500', '700'], ...L}).fontFamily,
    mono: loadSpaceMono('normal', {weights: ['400', '700'], ...L}).fontFamily,
    serif: loadFraunces('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
  },
  condensed: {
    display: loadBarlowCondensed('normal', {weights: ['600', '800', '900'], ...L}).fontFamily,
    body: loadBarlow('normal', {weights: ['400', '500', '600', '700'], ...L}).fontFamily,
    mono: loadDMMono('normal', {weights: ['400', '500'], ...L}).fontFamily,
    serif: loadLora('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
  },
  archivo: {
    display: loadArchivo('normal', {weights: ['600', '800', '900'], ...L}).fontFamily,
    body: loadManrope('normal', {weights: ['400', '500', '600', '700'], ...L}).fontFamily,
    mono: loadRobotoMono('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
    serif: loadGaramond('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
  },
  jakarta: {
    display: loadJakarta('normal', {weights: ['600', '800'], ...L}).fontFamily,
    body: loadDMSans('normal', {weights: ['400', '500', '700'], ...L}).fontFamily,
    mono: loadSpaceMono('normal', {weights: ['400', '700'], ...L}).fontFamily,
    serif: loadPlayfair('normal', {weights: ['400', '600', '700'], ...L}).fontFamily,
  },
};

export const F = {...FONTS.classic};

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

/** Per-episode look: the series brand (names, layout, voice) stays fixed; colour, type, texture and motion change. */
export type Look = {
  id?: string; palette?: string; fonts?: string; bg?: string; text?: string; chapter?: string; hud?: string; title?: string;
  wash?: number; grain?: number; vignette?: number;
};

type Pal = {ink: string; ink2: string; amber: string; blue: string; cream: string; dim: string; glowA: string; glowB: string; hl: string;
  paperAccent: string; paperAccent2: string; wash: string; light?: string};

export const PALETTES: Record<string, Pal> = {
  classic: {ink: '#0B1020', ink2: '#121A33', amber: '#FFB347', blue: '#4C7DFF', cream: '#F3E9D2', dim: '#7A83A3', glowA: 'rgba(76,125,255,0.20)',
    glowB: 'rgba(255,179,71,0.11)', hl: 'rgba(255,179,71,0.75)', paperAccent: '#E0751B', paperAccent2: '#2F5BDB', wash: '#4C7DFF'},
  ember: {ink: '#120B0A', ink2: '#24150F', amber: '#FF7A3D', blue: '#FFC857', cream: '#F7E8D8', dim: '#A08676', glowA: 'rgba(255,122,61,0.17)',
    glowB: 'rgba(255,200,87,0.10)', hl: 'rgba(255,140,70,0.62)', paperAccent: '#C4471C', paperAccent2: '#8A5A12', wash: '#FF7A3D', light: '#F5EEE6'},
  glacier: {ink: '#06121A', ink2: '#0C2331', amber: '#5CE1E6', blue: '#7AA7FF', cream: '#E6F4F8', dim: '#7394A3', glowA: 'rgba(92,225,230,0.15)',
    glowB: 'rgba(122,167,255,0.13)', hl: 'rgba(92,225,230,0.55)', paperAccent: '#0F7C8C', paperAccent2: '#2F5BDB', wash: '#3FB8D6', light: '#EEF3F6'},
  signal: {ink: '#0A0A0C', ink2: '#18181E', amber: '#FF4040', blue: '#E8E8E8', cream: '#F2F2F2', dim: '#8C8C96', glowA: 'rgba(255,64,64,0.12)',
    glowB: 'rgba(255,255,255,0.06)', hl: 'rgba(255,80,80,0.50)', paperAccent: '#C8322F', paperAccent2: '#1B1D24', wash: '#FF4040', light: '#F2F2F2'},
  aurora: {ink: '#0B0A1A', ink2: '#1A1434', amber: '#B48CFF', blue: '#3DDC97', cream: '#EEE8FF', dim: '#8A83A8', glowA: 'rgba(180,140,255,0.18)',
    glowB: 'rgba(61,220,151,0.10)', hl: 'rgba(180,140,255,0.55)', paperAccent: '#6B3FD1', paperAccent2: '#1E8C5C', wash: '#8F6BFF', light: '#F2EFF7'},
  solar: {ink: '#0D0F14', ink2: '#1C202B', amber: '#FFD23F', blue: '#FF6B6B', cream: '#FFF6E0', dim: '#8F8B7E', glowA: 'rgba(255,210,63,0.13)',
    glowB: 'rgba(255,107,107,0.10)', hl: 'rgba(255,210,63,0.70)', paperAccent: '#B8860B', paperAccent2: '#C2413B', wash: '#FFC23F', light: '#F7F2E2'},
  radar: {ink: '#07110D', ink2: '#0F231A', amber: '#57F287', blue: '#F2C14E', cream: '#E8F5EC', dim: '#7C9A8A', glowA: 'rgba(87,242,135,0.12)',
    glowB: 'rgba(242,193,78,0.10)', hl: 'rgba(87,242,135,0.50)', paperAccent: '#1E7F45', paperAccent2: '#A3720F', wash: '#3FD27A', light: '#EFF4EF'},
};

/** The look of the episode being rendered (set once by Main from the timeline; every tab renders the same props). */
export const LOOK: Required<Pick<Look, 'palette' | 'fonts' | 'bg' | 'text' | 'chapter' | 'hud' | 'title'>> & Look = {
  palette: 'classic', fonts: 'classic', bg: 'nebula', text: 'rise', chapter: 'numeral', hud: 'panel', title: 'sweep',
};
export let PAL: Pal = PALETTES.classic;

export const applyLook = (look?: Look) => {
  const l = look ?? {};
  Object.assign(LOOK, {palette: 'classic', fonts: 'classic', bg: 'nebula', text: 'rise', chapter: 'numeral', hud: 'panel', title: 'sweep'}, l);
  PAL = PALETTES[LOOK.palette] ?? PALETTES.classic;
  Object.assign(C, {ink: PAL.ink, ink2: PAL.ink2, amber: PAL.amber, blue: PAL.blue, cream: PAL.cream, dim: PAL.dim, light: PAL.light ?? '#F5F2EC'});
  Object.assign(F, FONTS[LOOK.fonts] ?? FONTS.classic);
};

/** rgba() of a #RRGGBB colour. */
export const alpha = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

export type Palette = {bg: string; fg: string; sub: string; accent: string; accent2: string; panel: string; line: string};

/** Foreground palette that reads on a given background family. */
export const paletteFor = (bg?: string): Palette => {
  if (bg === 'paper' || bg === 'light') {
    return {bg: bg === 'paper' ? C.paper : C.light, fg: C.paperInk, sub: '#5B5F6B', accent: PAL.paperAccent, accent2: PAL.paperAccent2,
      panel: 'rgba(255,255,255,0.72)', line: 'rgba(26,28,34,0.16)'};
  }
  return {bg: C.ink, fg: C.cream, sub: C.dim, accent: C.amber, accent2: C.blue, panel: 'rgba(255,255,255,0.06)',
    line: alpha(C.cream, 0.16)};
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

/** How a headline word enters, per the episode's text style. `e` = 0..1 eased progress, `size` = font size px. */
export const wordIn = (e: number, size: number, base = 0): React.CSSProperties => {
  switch (LOOK.text) {
    case 'slam': {
      const s = Math.min(1, e * 1.5);
      return {opacity: Math.min(1, e * 3), transform: `translateY(${-(1 - s) * size * 0.45}px) scale(${1.1 - 0.1 * s})`, letterSpacing: base};
    }
    case 'clip':
      return {clipPath: `inset(-10% -5% ${(1 - e) * 100}% -5%)`, transform: `translateY(${(1 - e) * size * 0.9}px)`, letterSpacing: base};
    case 'track':
      return {opacity: e, letterSpacing: base + (1 - e) * size * 0.35, filter: `blur(${(1 - e) * 5}px)`};
    default:
      return {opacity: e, transform: `translateY(${(1 - e) * size * 0.35}px)`, filter: `blur(${(1 - e) * 12}px)`, letterSpacing: base};
  }
};

export const fmtNum =(v: number, decimals = 0) =>
  v.toLocaleString('en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});
