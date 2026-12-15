/** Timing + camera-curve templates (pulled out of the reels' hand-written camAt / win / sm helpers).
 * A curve is a sum of terms evaluated in order, so a JSON curve reproduces a hand-written one exactly:
 *   {"base": -6, "terms": [{"lin": 0.75, "until": 8}, {"step": [11, 15], "amp": 3}, {"jolt": 2, "decay": 0.12, "freq": 55, "amp": 0.8}]}
 * Term kinds:
 *   lin   rate * min(t, until)                     slow drift (until optional)
 *   step  amp * smoothstep(a, b, t)                an eased move between two times (a/b may be event expressions)
 *   sq    k * max(0, t - from)^2                   an accelerating arc
 *   jolt  amp * e^(-(t-at)/decay) * sin((t-at)*freq) after `at`   a hit nudge
 *   keys  piecewise smoothstep through [[t, v], ...] (absolute values, added to the sum)
 *   sine  amp * sin(2π t / period + phase)         breathing */
import {interpolate} from 'remotion';
import {ev, Num, Vars} from './expr';

const cl = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

/** smoothstep 0 -> 1 between a and b (the reels' `sm`). */
export const sm = (a: number, b: number, x: number) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
/** Visible between a and b with linear fades of length f (the reels' `win`, default fade 0.25 s). */
export const winL = (t: number, a: number, b: number, f = 0.25) => interpolate(t, [a, a + f, b - f, b], [0, 1, 1, 0], cl);

export type Term =
  | {lin: number; until?: Num}
  | {step: [Num, Num]; amp: number}
  | {sq: Num; k: number}
  | {jolt: Num; decay: number; freq: number; amp: number}
  | {keys: [Num, number][]}
  | {sine: number; amp: number; phase?: number};
export type Curve = number | {base: number; terms?: Term[]};

export const curve = (c: Curve, t: number, vars: Vars = {}): number => {
  if (typeof c === 'number') return c;
  let v = c.base;
  for (const term of c.terms ?? []) {
    if ('lin' in term) v += term.lin * (term.until === undefined ? t : Math.min(t, ev(term.until, vars)));
    else if ('step' in term) v += term.amp * sm(ev(term.step[0], vars), ev(term.step[1], vars), t);
    else if ('sq' in term) v += term.k * Math.max(0, t - ev(term.sq, vars)) ** 2;
    else if ('jolt' in term) {
      const at = ev(term.jolt, vars);
      v += term.amp * (t > at ? Math.exp(-(t - at) / term.decay) * Math.sin((t - at) * term.freq) : 0);
    } else if ('keys' in term) {
      const k = term.keys.map(([a, b]) => [ev(a, vars), b] as const);
      let x = k[0][1];
      for (let i = 1; i < k.length; i++) x += (k[i][1] - k[i - 1][1]) * sm(k[i - 1][0], k[i][0], t);
      v += x;
    } else if ('sine' in term) v += term.amp * Math.sin((2 * Math.PI * t) / term.sine + (term.phase ?? 0));
  }
  return v;
};

/** Evaluate a record of curves (e.g. a camera {az, th, r, fovY}) at time t. */
export const curves = <K extends string>(cs: Record<K, Curve>, t: number, vars: Vars = {}) =>
  Object.fromEntries(Object.entries(cs).map(([k, c]) => [k, curve(c as Curve, t, vars)])) as Record<K, number>;
