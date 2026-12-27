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
import {BayesPositiveReel} from '../shots/bayes_positive_reel';
import {MontyDoorsReel} from '../shots/monty_doors_reel';
import {Tv4kReel} from '../shots/tv4k_reel';
import {OrangeStackReel} from '../shots/orange_stack_reel';
import {CoinRotationReel} from '../shots/coin_rotation_reel';
import {WaterBallReel} from '../shots/water_ball_reel';
import {SaturnFloatReel} from '../shots/saturn_float_reel';
import {AntipodesReel} from '../shots/antipodes_reel';
import {IssFallingReel} from '../shots/iss_falling_reel';
import {MovingSofaReel} from '../shots/moving_sofa_reel';
import {PizzaSizeReel} from '../shots/pizza_size_reel';
import {PointNineReel} from '../shots/point_nine_reel';
import {MinusTwelfthReel} from '../shots/minus_twelfth_reel';
import {BenfordReel} from '../shots/benford_reel';
import {JumpSpaceReel} from '../shots/jump_space_reel';
import {AustraliaMoonReel} from '../shots/australia_moon_reel';
import {BetelgeuseSunsReel} from '../shots/betelgeuse_suns_reel';
import {PennyDoubleReel} from '../shots/penny_double_reel';
import {AllGoldReel} from '../shots/all_gold_reel';
import {PaperTubeReel} from '../shots/paper_tube_reel';
import {PlaneTreadmillReel} from '../shots/plane_treadmill_reel';
import {MoonOrbitSunReel} from '../shots/moon_orbit_sun_reel';
import {GaltonBoardReel} from '../shots/galton_board_reel';
import {BulletDropReel} from '../shots/bullet_drop_reel';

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

// ---- bayes_positive: the bayes_test v2 reel "You tested positive" (custom: shots/bayes_positive_reel.tsx) ----
const BayesPositiveHero: Hero = {Comp: (c) => <BayesPositiveReel {...c} />};

// ---- monty_doors: the monty_hall v2 reel "Would you switch?" with 100 doors (custom: shots/monty_doors_reel.tsx) ----
const MontyDoorsHero: Hero = {Comp: (c) => <MontyDoorsReel {...c} />};

// ---- tv4k_reel: the tv_4k reel "See 4K from 9 ft?" (custom: shots/tv4k_reel.tsx); beats from the events ----
const Tv4kReelHero: Hero = {Comp: (c) => <Tv4kReel {...c} />};

// ---- orange_stack: "Do 1.3 million Earths fit in the Sun?" (custom: shots/orange_stack_reel.tsx); beats from the events ----
const OrangeStackHero: Hero = {Comp: (c) => <OrangeStackReel {...c} />};

// ---- coin_rotation: "1 spin or 2?" a coin rolled once around its twin (custom: shots/coin_rotation_reel.tsx); beats from the events ----
const CoinRotationHero: Hero = {Comp: (c) => <CoinRotationReel {...c} />};

// ---- water_ball: "All Earth's water: bigger than the Moon?" (custom: shots/water_ball_reel.tsx); beats from the events ----
const WaterBallHero: Hero = {Comp: (c) => <WaterBallReel {...c} />};

// ---- saturn_float: "Sink or float?" every planet dropped into one ocean (custom: shots/saturn_float_reel.tsx); beats from the events ----
const SaturnFloatHero: Hero = {Comp: (c) => <SaturnFloatReel {...c} />};

// ---- antipodes_reel: "Dig down from the US: China?" (custom: shots/antipodes_reel.tsx); beats from the events ----
const AntipodesHero: Hero = {Comp: (c) => <AntipodesReel {...c} />};

// ---- iss_falling: "Is there gravity on the ISS?" (custom: shots/iss_falling_reel.tsx); beats from the events ----
const IssFallingHero: Hero = {Comp: (c) => <IssFallingReel {...c} />};

// ---- moving_sofa_reel: "Can this sofa turn the corner?" (custom: shots/moving_sofa_reel.tsx); beats from the events ----
const MovingSofaReelHero: Hero = {Comp: (c) => <MovingSofaReel {...c} />};

// ---- pizza_size_reel: "Which is more pizza?" two 12-inch vs one 18-inch (custom: shots/pizza_size_reel.tsx); beats from the events ----
const PizzaSizeReelHero: Hero = {Comp: (c) => <PizzaSizeReel {...c} />};

// ---- point_nine_reel: "Is 0.999… less than 1?" gold plates fill the gap to 1 (custom: shots/point_nine_reel.tsx); beats from the events ----
const PointNineReelHero: Hero = {Comp: (c) => <PointNineReel {...c} />};

// ---- minus_twelfth_reel: "New cup order: same level?" juice dispensers + endless cup queues (custom: shots/minus_twelfth_reel.tsx) ----
const MinusTwelfthReelHero: Hero = {Comp: (c) => <MinusTwelfthReel {...c} />};

// ---- benford_reel: "Which digit starts most numbers?" coin press + 9 sorter tubes (custom: shots/benford_reel.tsx) ----
const BenfordReelHero: Hero = {Comp: (c) => <BenfordReel {...c} />};

// ---- jump_space_reel: "Can you jump into space?" the same jump on four worlds (custom: shots/jump_space_reel.tsx) ----
const JumpSpaceReelHero: Hero = {Comp: (c) => <JumpSpaceReel {...c} />};

// ---- australia_moon_reel: winner sibling (custom: shots/australia_moon_reel.tsx) ----
const AustraliaMoonReelHero: Hero = {Comp: (c) => <AustraliaMoonReel {...c} />};

// ---- betelgeuse_suns_reel: winner sibling (custom: shots/betelgeuse_suns_reel.tsx) ----
const BetelgeuseSunsReelHero: Hero = {Comp: (c) => <BetelgeuseSunsReel {...c} />};

// ---- penny_double_reel: winner sibling (custom: shots/penny_double_reel.tsx) ----
const PennyDoubleReelHero: Hero = {Comp: (c) => <PennyDoubleReel {...c} />};

// ---- all_gold_reel: winner sibling (custom: shots/all_gold_reel.tsx) ----
const AllGoldReelHero: Hero = {Comp: (c) => <AllGoldReel {...c} />};

// ---- moon_orbit_sun_reel: "Does the Moon's whole orbit fit inside the Sun?" (custom: shots/moon_orbit_sun_reel.tsx) ----
const MoonOrbitSunReelHero: Hero = {Comp: (c) => <MoonOrbitSunReel {...c} />};

// ---- galton_board_reel: "3,000 random balls: what shape?" museum probability machine (custom: shots/galton_board_reel.tsx) ----
const GaltonBoardReelHero: Hero = {Comp: (c) => <GaltonBoardReel {...c} />};

// ---- plane_treadmill_reel: mixed five (custom: shots/plane_treadmill_reel.tsx) ----
const PlaneTreadmillReelHero: Hero = {Comp: (c) => <PlaneTreadmillReel {...c} />};

// ---- bullet_drop_reel: mixed five, "Fired or dropped: which lands first?" (custom: shots/bullet_drop_reel.tsx) ----
const BulletDropReelHero: Hero = {Comp: (c) => <BulletDropReel {...c} />};

// ---- paper_tube_reel: "Same paper: which tube holds more?" sheets roll into tubes, popcorn pour (custom: shots/paper_tube_reel.tsx) ----
const PaperTubeReelHero: Hero = {Comp: (c) => <PaperTubeReel {...c} />};

export const HEROES: Record<string, Hero> = {paper_tube_reel: PaperTubeReelHero, bullet_drop_reel: BulletDropReelHero,plane_treadmill_reel: PlaneTreadmillReelHero, galton_board_reel: GaltonBoardReelHero,australia_moon_reel: AustraliaMoonReelHero, betelgeuse_suns_reel: BetelgeuseSunsReelHero, penny_double_reel: PennyDoubleReelHero, all_gold_reel: AllGoldReelHero, moon_orbit_sun_reel: MoonOrbitSunReelHero,jump_space_reel: JumpSpaceReelHero, benford_reel: BenfordReelHero, minus_twelfth_reel: MinusTwelfthReelHero, point_nine_reel: PointNineReelHero, pizza_size_reel: PizzaSizeReelHero, moving_sofa_reel: MovingSofaReelHero, iss_falling: IssFallingHero, antipodes_reel: AntipodesHero, saturn_float: SaturnFloatHero, water_ball: WaterBallHero, coin_rotation: CoinRotationHero, orange_stack: OrangeStackHero, black_hole_disk: BlackHoleDisk, sunlight_reel: SunlightReelHero, magenta_reel: MagentaReelHero,
  bayes_positive: BayesPositiveHero, monty_doors: MontyDoorsHero, tv4k_reel: Tv4kReelHero, none: None};
