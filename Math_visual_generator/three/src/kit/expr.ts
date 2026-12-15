/** Spec values are numbers or small expressions over named times, e.g. "back - 0.2", "HY + 1.25 * R", "dur + 1".
 * Names: the spec's events and ranges (bend0/bend1 for a range "bend"), dur, and whatever the hero exports (R, ...).
 * The spec is our own file, so a compiled Function is fine; results are cached per expression. */
export type Vars = Record<string, number>;
export type Num = number | string;

const cache = new Map<string, (v: Vars) => number>();

export const ev = (x: Num | undefined, vars: Vars, dflt = 0): number => {
  if (x === undefined) return dflt;
  if (typeof x === 'number') return x;
  let f = cache.get(x);
  if (!f) {
    const body = `with (v) { return (${x}); }`;
    // eslint-disable-next-line no-new-func
    f = new Function('v', body) as (v: Vars) => number;
    cache.set(x, f);
  }
  const r = f(vars);
  if (typeof r !== 'number' || Number.isNaN(r)) throw new Error(`spec expression "${x}" gave ${r}`);
  return r;
};
