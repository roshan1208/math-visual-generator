/** Heroes: the one custom picture a spec shot is built around (a ray tracer, a globe, a phone...). This is the only
 * part of a templated shot that is new code. A hero adapter maps the spec's params (camera curves, switches) onto the
 * custom component and exports vars (e.g. R, the hero's on-screen radius) that overlay expressions can use.
 * Add a hero: write the component in shots/<video>_*.tsx, add an adapter here, mark the shot "custom" in shots.json. */
import React from 'react';
import {ShotProps} from '../lib';
import {Curve, curves, sm} from './curve';
import {ev, Num, Vars} from './expr';
import {BH, BHCanvas} from '../shots/black_hole_proof';
import {SunlightReel} from '../shots/sunlight_age_reel';
import {MagentaReel} from '../shots/magenta_reel';

export type HeroParams = {camera?: Record<string, Curve>; switches?: Record<string, string | [Num, Num]>; at?: [Num, Num]; [k: string]: unknown};
export type HeroCtx = {p: ShotProps; t: number; k: number; vars: Vars; hp: HeroParams; W: number; H: number};
export type Hero = {vars?: (c: HeroCtx) => Vars; Comp: React.FC<HeroCtx>};

/** "bend" -> sm(bend0, bend1, t); or an explicit [a, b] pair of expressions. */
const switches = (c: HeroCtx) => Object.fromEntries(Object.entries(c.hp.switches ?? {}).map(([name, r]) => {
  const [a, b] = typeof r === 'string' ? [c.vars[`${r}0`], c.vars[`${r}1`]] : [ev(r[0], c.vars), ev(r[1], c.vars)];
  return [name, sm(a, b, c.t)];
}));

// ---- black_hole_disk: the black_hole proof shot's GPU tracer (custom: shots/black_hole_proof.tsx) ----
const bhCam = (c: HeroCtx) => curves(c.hp.camera as Record<'r' | 'az' | 'th' | 'fovY', Curve>, c.t, c.vars);
const BlackHoleDisk: Hero = {
  // R: the shadow's radius in design px at this camera (exact bent state), for arrows/labels hugging the hole
  vars: (c) => {
    const cam = bhCam(c);
    return {R: (c.H / 2) / Math.tan((cam.fovY / 2) * Math.PI / 180) * Math.tan(Math.asin(Math.sqrt(27) * Math.sqrt(1 - 2 / cam.r) / cam.r))};
  },
  Comp: (c) => {
    const [hx, hy] = [ev(c.hp.at?.[0] ?? c.W / 2, c.vars), ev(c.hp.at?.[1] ?? c.H / 2, c.vars)];
    const sw = switches(c);
    return <BHCanvas p={c.p as BH} ov={{cam: bhCam(c), s: sw.s, dop: sw.dop, shift: [(hx / c.W) * 2 - 1, ((c.H - hy) / c.H) * 2 - 1]}} />;
  },
};

// ---- none: a flat or gradient backdrop only (text-led beats, kit previews) ----
const None: Hero = {
  Comp: (c) => <div style={{position: 'absolute', inset: 0, background: String(c.hp.background ?? 'transparent')}} />,
};

// ---- sunlight_reel: the sunlight_age reel (custom: shots/sunlight_age_reel.tsx); camera and beats from the events ----
const SunlightReelHero: Hero = {Comp: (c) => <SunlightReel {...c} />};

// ---- magenta_reel: the magenta reel (custom: shots/magenta_reel.tsx); beats from the events ----
const MagentaReelHero: Hero = {Comp: (c) => <MagentaReel {...c} />};

export const HEROES: Record<string, Hero> = {black_hole_disk: BlackHoleDisk, sunlight_reel: SunlightReelHero, magenta_reel: MagentaReelHero, none: None};
