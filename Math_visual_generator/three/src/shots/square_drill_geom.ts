/** square_drill: exact 2D geometry of the Reuleaux bit in its square guide (pure, no React/three; node-testable).
 *
 * Units: the bit's constant width W = 1 = the guide square's side. 2D (x, y) with the square centred at the origin.
 * In the 3D world, 2D (x, y) -> world (x, ·, -y), so top-down with screen-up = -z shows 2D exactly.
 * θ = rotation of the bit (θ = 0: one vertex pointing +y). The bit's centre for a given θ is the offset that pushes
 * the rotated Reuleaux flush against the left and bottom walls; constant width then makes it touch right and top too
 * (the same construction as verify.py). Over one turn the centre circles 3 times the opposite way (4 ellipse arcs).
 */
export type V2 = [number, number];
export const W = 1;
export const RC = W / Math.sqrt(3);          // circumradius of the Reuleaux triangle
const TAU = Math.PI * 2;

export const verts = (th: number): V2[] =>
  [0, 1, 2].map((k) => { const a = th + Math.PI / 2 + (k * TAU) / 3; return [RC * Math.cos(a), RC * Math.sin(a)] as V2; });

/** Boundary, counter-clockwise: arc k is centred on vertex k and runs from vertex k+1 to vertex k+2. */
export const reuleaux = (th: number, nPerArc = 64): V2[] => {
  const vs = verts(th); const out: V2[] = [];
  for (let k = 0; k < 3; k++) {
    const c = vs[k], a = vs[(k + 1) % 3];
    const t0 = Math.atan2(a[1] - c[1], a[0] - c[0]);
    for (let i = 0; i < nPerArc; i++) { const t = t0 + (Math.PI / 3) * (i / nPerArc); out.push([c[0] + W * Math.cos(t), c[1] + W * Math.sin(t)]); }
  }
  return out;
};

/** Exact support function h(u) = max over the boundary of p·u (u a unit vector). */
export const support = (th: number, ux: number, uy: number): number => {
  const vs = verts(th); let h = -1e9;
  for (const v of vs) h = Math.max(h, v[0] * ux + v[1] * uy);
  for (const v of vs) {   // the arc centred on v faces away from v, spanning ±30° around -v
    const n = Math.hypot(v[0], v[1]);
    if ((-v[0] * ux - v[1] * uy) / n >= Math.cos(Math.PI / 6) - 1e-12) h = Math.max(h, v[0] * ux + v[1] * uy + W);
  }
  return h;
};

/** Centre of the bit when it is turned by θ inside the guide square [-W/2, W/2]². */
export const centre = (th: number): V2 => [-W / 2 + support(th, -1, 0), -W / 2 + support(th, 0, -1)];

/** The drill's cross-section: the Reuleaux triangle with one concave flute just ahead of each vertex (the bit turns
 *  clockwise seen from above, so each vertex's leading side is the end of the arc before it). The vertices and most
 *  of every arc are untouched, so the cutting corners and the width are the true Reuleaux ones. */
export const fluted = (nPerArc = 72, s0 = 0.64, s1 = 0.93, depth = 0.085): V2[] => {
  const vs = verts(0); const out: V2[] = [];
  for (let k = 0; k < 3; k++) {
    const c = vs[k], a = vs[(k + 1) % 3];
    const t0 = Math.atan2(a[1] - c[1], a[0] - c[0]);
    for (let i = 0; i < nPerArc; i++) {
      const s = i / nPerArc, t = t0 + (Math.PI / 3) * s;
      let r = W;
      if (s > s0 && s < s1) r -= depth * Math.pow(Math.sin((Math.PI * (s - s0)) / (s1 - s0)), 0.75);
      out.push([c[0] + r * Math.cos(t), c[1] + r * Math.sin(t)]);
    }
  }
  return out;
};

/** The region the bit sweeps in one turn, as a polygon (polar max radius per ray from the square's centre). */
export const swept = (rays = 1440, thSteps = 2160, nPerArc = 120): V2[] => {
  const rmax = new Float64Array(rays), bx = new Float64Array(rays), by = new Float64Array(rays);
  for (let j = 0; j < thSteps; j++) {
    const th = ((TAU / 3) * j) / thSteps; const [cx, cy] = centre(th);
    for (const [x, y] of reuleaux(th, nPerArc)) {
      const px = x + cx, py = y + cy;
      let f = Math.atan2(py, px); if (f < 0) f += TAU;
      const b = Math.min(rays - 1, Math.floor((f / TAU) * rays));
      const r = Math.hypot(px, py); if (r > rmax[b]) { rmax[b] = r; bx[b] = px; by[b] = py; }
    }
  }
  const out: V2[] = [];   // each ray keeps the farthest swept point actually found in it (no angle snapping)
  for (let b = 0; b < rays; b++) if (rmax[b] > 0) out.push([Math.max(-W / 2, Math.min(W / 2, bx[b])), Math.max(-W / 2, Math.min(W / 2, by[b]))]);
  return out;
};

export const area = (P: V2[]) => { let a = 0; for (let i = 0; i < P.length; i++) { const [x0, y0] = P[i], [x1, y1] = P[(i + 1) % P.length]; a += x0 * y1 - x1 * y0; } return Math.abs(a) / 2; };

/** The uncut sliver in the corner (sx, sy) = (±1, ±1): the corner point plus the swept outline where it leaves the walls. */
export const sliver = (S: V2[], sx: number, sy: number, eps = 2e-4): V2[] => {
  const cx = (sx * W) / 2, cy = (sy * W) / 2;
  const pts = S.filter(([x, y]) => x * sx > 0 && y * sy > 0 && Math.abs(x) < W / 2 - eps && Math.abs(y) < W / 2 - eps);
  pts.sort((p, q) => Math.atan2(p[1], p[0]) - Math.atan2(q[1], q[0]));
  return [[cx, cy], ...pts];
};
