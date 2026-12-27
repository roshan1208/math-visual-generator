/** moon_orbit_sun reel hero (vertical 1080x1920): "Does the Moon's whole orbit fit inside the Sun?" (REELS_PLANS #65,
 * standalone: reels/moon_orbit_sun). Straight top-down over the Earth-Moon system, everything at one true scale:
 *  0-2.5 s   the orbit (r 384,400 km), Earth (R 6,371 km) and the Moon (R 1,737 km) with marker rings; the real Sun's limb
 *            (R 695,700 km) surges up from the bottom of the frame, a white-gold wall; it reaches the orbit right behind the Moon
 *  2.5-12    the wall climbs the tall frame in surges while the Moon (time-lapse: one orbit per 20 s) runs ahead of it;
 *            Earth goes under at 7.5 s; the wall catches the Moon at the top of the orbit on the payoff: 100% inside
 *  12-14.5   the camera cranes out while the Sun settles with its centre on Earth: the orbit sits at 0.553 of its radius
 *  14.5-17.5 the room to spare (311,300 km) measured top and bottom; 17.5-20 back to frame 0 (seamless picture).
 * The Sun's face: NASA SDO/HMI flattened continuum (real sunspot, faculae, mottle) x a per-channel quadratic limb-darkening
 * law, a true-scale granulation grain (~1,300 km cells), a spicule fringe and prominences sized in km, camera glare outside.
 * Per-frame scale / Earth height / Sun offset / Moon angle: reels/moon_orbit_sun/make_spec.py (-> data/moon_orbit_sun_tl.json). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import type {HeroCtx} from '../kit/heroes';
import TLraw from './data/moon_orbit_sun_tl.json';

const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; fps: number; R_SUN: number; A_MOON: number; R_EARTH: number;
  R_MOON: number; X0: number; spare_sweep: [number, number]; times: Record<string, number>; frames: number[][]};
const EV = TL.ev;
const DW = 1080, DH = 1920;
const INK = '#FFF6E0', ICE = '#8FE3FF', HALO = 'rgba(4,12,32,0.78)';
const FONT = "'Eras Demi ITC', 'Eras Bold ITC', 'Century Gothic', sans-serif";
export const MO_NOTE = 'TRUE SCALE · LOUPES ×16 · SUN: NASA SDO';

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));

/** px per km, Earth's screen y, the Sun's centre below Earth (km), the Moon's angle (deg), the orbit's share inside */
const stateAt = (t: number) => {
  const F = TL.frames, f = clamp01(t / TL.dur) * (F.length - 1), i = Math.min(F.length - 2, Math.floor(f)), u = f - i;
  const a = F[i], b = F[i + 1], L = (j: number) => a[j] + (b[j] - a[j]) * u;
  let dm = b[4] - a[4]; if (dm < -180) dm += 360; if (dm > 180) dm -= 360;
  return {s: L(1) / 1e6, ey: L(2), yc: L(3), moon: a[4] + dm * u, cover: L(5)};
};

const useTex = (file: string, srgb = true) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 16; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

// a clip-space quad: vP = design px (1080 x 1920, y down)
const SUN_VS = /* glsl */ `
varying vec2 vP;
void main() { vP = vec2((position.x + 1.0) * 0.5 * ${DW}.0, (1.0 - position.y) * 0.5 * ${DH}.0); gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const SUN_FS = /* glsl */ `
uniform sampler2D uFace; uniform vec2 uC; uniform float uR, uS, uT, uFlare, uK;
varying vec2 vP;
const float TAU = 6.2831853;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec2 h22(vec2 p) { return vec2(h21(p), h21(p + 17.17)); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
// granulation: bright cells, dark lanes (Worley F2-F1); feature points circle with a 20 s period (seamless loop)
float gran(vec2 p, float cyc) {
  vec2 i = floor(p), f = fract(p); float d1 = 9.0, d2 = 9.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 g = vec2(float(x), float(y)), o = h22(i + g);
    o = 0.5 + 0.36 * sin(TAU * (cyc * uT / 20.0 + o));
    float d = length(g + o - f);
    if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
  }
  return smoothstep(0.0, 0.45, d2 - d1);
}
// convection cells for the meso/supergranule scales: warped (not polygons), each cell its own brightness, soft dark lanes
float mottle(vec2 p, float cyc) {
  p += 0.45 * vec2(fbm(p * 0.6), fbm(p * 0.6 + 5.2)) - 0.22;
  vec2 i = floor(p), f = fract(p); float d1 = 9.0, d2 = 9.0; vec2 id = vec2(0.0);
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 g = vec2(float(x), float(y)), o = h22(i + g);
    o = 0.5 + 0.34 * sin(TAU * (cyc * uT / 20.0 + o));
    float d = length(g + o - f);
    if (d < d1) { d2 = d1; d1 = d; id = i + g; } else if (d < d2) d2 = d;
  }
  float lane = smoothstep(0.0, 0.55, d2 - d1);
  float br = 0.55 + 0.45 * h21(id + 0.5 + floor(cyc * uT / 20.0) * 0.0);
  return lane * (0.7 + 0.3 * sin(TAU * (uT / 20.0 + h21(id))) * 0.5 + 0.15) * br;
}
vec3 knee(vec3 c) { return mix(c, 0.86 + 0.14 * (1.0 - exp(-(c - 0.86) / 0.14)), step(0.86, c)); }
// the disc's colour against mu (display space): a hot gold core (never clipped white), gold, orange, a deep red-orange limb. The mu dependence follows
// the measured limb darkening (the centre-to-limb drop is ~70% in the visible); the hues are the grade.
vec3 ramp(float mu) {
  vec3 c0 = vec3(0.50, 0.11, 0.03), c1 = vec3(0.80, 0.29, 0.06), c2 = vec3(0.95, 0.49, 0.12), c3 = vec3(0.99, 0.65, 0.22),
       c4 = vec3(1.00, 0.79, 0.41), c5 = vec3(1.00, 0.91, 0.66);
  if (mu < 0.08) return mix(c0, c1, smoothstep(0.0, 0.08, mu));
  if (mu < 0.25) return mix(c1, c2, smoothstep(0.08, 0.25, mu));
  if (mu < 0.45) return mix(c2, c3, smoothstep(0.25, 0.45, mu));
  if (mu < 0.70) return mix(c3, c4, smoothstep(0.45, 0.70, mu));
  return mix(c4, c5, smoothstep(0.70, 1.0, mu));
}
vec3 toS(vec3 c) { return pow(max(c, 0.0), vec3(1.0 / 2.2)); }
void main() {
  vec2 d = vP - uC; float r = length(d), rho = r / uR;
  float aa = 0.8 / uK;                                     // ~1 output pixel of edge softness
  float h = max(r - uR, 0.0);                              // design px above the limb
  float hk = h / uS;                                       // ... in km
  float th = atan(d.y, d.x);
  float Rk = uR / uS;                                      // the Sun's radius in km (695,700)
  // sky (linear): deep navy, lifted by the camera's glare around the Sun (the K-corona itself is a millionth of the disc)
  vec3 sky = mix(vec3(0.0018, 0.0030, 0.0100), vec3(0.0032, 0.0050, 0.0150), clamp(vP.y / ${DH}.0, 0.0, 1.0));
  float streak = 0.7 + 0.6 * fbm(vec2(th * 4.0, 1.7));
  float breathe = 1.0 + 0.10 * sin(TAU * uT / 5.0) + 0.05 * sin(TAU * uT / 2.5 + 1.3);   // the glare breathes (periods divide 20 s)
  float g = (0.34 * exp(-h / 22.0) + 0.09 * exp(-h / 120.0) * streak + 0.03 * exp(-h / 420.0)) * (1.0 + 0.6 * uFlare) * breathe;
  // coronal streamers: faint rays out to about one solar radius (stylised: the eye never sees them beside the disc)
  float ray = pow(fbm(vec2(th * 5.0, 0.4)), 3.0) * 2.2 + 0.25 * pow(fbm(vec2(th * 17.0, 3.1)), 2.0);
  float cor = 0.045 * ray * exp(-h / (0.55 * uR)) * smoothstep(0.0, 30.0, h) * breathe;
  vec3 lin = sky + g * vec3(1.0, 0.70, 0.40) + cor * vec3(1.0, 0.86, 0.66);
  // a sparse star field, drowned where the glare is bright
  vec2 sc = floor(vP / 16.0), sf = fract(vP / 16.0);
  float sh = h21(sc + 31.0);
  if (sh > 0.972) {
    vec2 sp = h22(sc + 7.0) * 0.8 + 0.1;
    float sd = length(sf - sp) * 16.0;
    float sb = (0.15 + 0.85 * h21(sc + 2.0)) * exp(-sd * sd * 1.6 * uK) * exp(-(g + cor) * 30.0);
    lin += sb * mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.9, 0.75), h21(sc + 5.0)) * 0.35;
  }
  // above the limb, sized in km: a spicule crown (~9,000 km) and prominences (arches and hedgerows, to ~80,000 km)
  float up = step(0.0, r - uR);
  float sx = th * Rk;                                      // km along the limb
  float spic = exp(-hk / 4200.0) * (0.35 + 0.65 * smoothstep(0.35, 0.8, vn(vec2(sx / 1400.0, hk / 9000.0 - uT * 0.15))));
  lin += up * spic * vec3(1.0, 0.36, 0.16) * 0.9;
  float pro = 0.0;
  for (int k = 0; k < 7; k++) {
    float fk = float(k);
    float a0 = (fk + 0.37 * h21(vec2(fk, 3.0))) * TAU / 7.0;
    float w = 40000.0 + 70000.0 * h21(vec2(fk, 5.0)), H = 22000.0 + 55000.0 * h21(vec2(fk, 9.0));
    float kind = h21(vec2(fk, 7.0));
    if (k == 0) { a0 = -0.25 * TAU + 0.12; w = 125000.0; H = 70000.0; kind = 0.0; }    // the big arch on the limb seen at frame 0
    if (k == 1) { a0 = -0.25 * TAU - 0.75; w = 90000.0; H = 50000.0; kind = 1.0; }     // and a hedgerow further along
    if (k > 1 && abs(atan(sin(a0 + 0.25 * TAU - 0.12), cos(a0 + 0.25 * TAU - 0.12))) < 0.6) continue;   // keep the big arch alone
    float x = atan(sin(th - a0), cos(th - a0)) * Rk;      // km from the prominence's foot-centre along the limb
    float xn = x / (0.5 * w);
    if (abs(xn) > 1.3) continue;
    float wob = 0.18 * sin(TAU * uT / 20.0 + fk);
    float n = fbm(vec2(x / 9000.0 + fk * 13.0, hk / 7000.0 - wob));
    if (kind < 0.5) {                        // an arch: a bright loop of plasma over the limb
      float ha = H * sqrt(max(0.0, 1.0 - xn * xn));
      float band = exp(-pow((hk - ha) / (4000.0 + 9000.0 * n), 2.0)) * smoothstep(1.05, 0.8, abs(xn));
      float fil = smoothstep(0.30, 0.72, fbm(vec2(xn * 7.0 + fk * 5.0, hk / 5000.0 + wob * 2.0)));   // broken into strands
      float ha2 = 0.72 * ha;                                  // a second, lower loop of the arcade
      float band2 = exp(-pow((hk - ha2) / (3500.0 + 6000.0 * n), 2.0)) * smoothstep(0.9, 0.6, abs(xn)) * 0.7;
      pro += (band + band2) * fil * (0.6 + 0.9 * n);
    } else {                                               // a hedgerow: a frayed curtain rising from the limb
      float cur = smoothstep(0.45, 0.75, n) * exp(-hk / (0.55 * H)) * smoothstep(1.0, 0.6, abs(xn));
      pro += cur * 1.2;
    }
  }
  lin += up * pro * vec3(1.0, 0.34, 0.16) * 1.15;
  vec3 col = toS(lin);
  // the disc
  if (rho < 1.0 + aa / uR) {
    float rr = min(rho, 1.0);
    float mu = sqrt(max(0.0, 1.0 - rr * rr));
    vec2 q = d / uR;
    float face = texture2D(uFace, vec2(0.5 + 0.5 * q.x, 0.5 - 0.5 * q.y)).r * 255.0 / 160.0;
    vec2 km = d / uS;
    float cellPx = 1300.0 * uS * uK;                       // granules are ~1,300 km: grain only where it resolves
    float gr = (gran(km / 1300.0, 2.0) * 2.0 - 1.0) * smoothstep(1.2, 3.2, cellPx);
    // the churning cell pattern at the meso/supergranule scales (5,000-30,000 km, real flows), contrast enhanced so it reads
    float meso = (mottle(km / 8000.0, 1.0) - 0.5) * smoothstep(1.5, 4.0, 8000.0 * uS * uK);
    float sup = mottle(km / 32000.0 + 3.7, 1.0) - 0.5;
    float detail = pow(max(face, 0.0), 1.25) * (1.0 + 0.07 * gr * mu + 0.22 * meso * (0.35 + 0.65 * mu) + 0.07 * sup);
    vec3 disc = ramp(mu) * detail * (1.0 + 0.06 * uFlare) * (0.97 + 0.03 * breathe);
    disc = knee(disc);                                                  // a soft shoulder: detail survives in the hot core
    float m = 1.0 - smoothstep(uR - aa, uR + aa, r);
    col = mix(col, min(disc, 1.0), m);
  }
  gl_FragColor = vec4(col, 1.0);
}`;

export const MoonOrbitSunReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const face = useTex('moon_orbit_sun/mo_sun.jpg', false);
  const earthImg = staticFile('moon_orbit_sun/mo_earth.png'), moonImg = staticFile('moon_orbit_sun/mo_moon.png');
  const st = stateAt(t);
  const S = st.s, ex = TL.X0, ey = st.ey;
  const rO = TL.A_MOON * S, rS = TL.R_SUN * S, rE = TL.R_EARTH * S, rM = TL.R_MOON * S;
  const cx = ex, cy = ey + st.yc * S;
  const ma = st.moon * Math.PI / 180;
  const mx = ex + rO * Math.cos(ma), my = ey - rO * Math.sin(ma);
  // glare flares on the bet, contact, Earth and the payoff; the bet's flare swells in over the last 0.4 s (seamless loop)
  const flare = [EV.bet, EV.touch, EV.earth, EV.payoff].reduce((acc, e) => acc + (t >= e ? Math.exp(-(t - e) * 3.0) : 0), 0)
    + Math.exp(-(TL.dur - t) * 8.0);

  const mat = React.useMemo(() => new THREE.ShaderMaterial({
    vertexShader: SUN_VS, fragmentShader: SUN_FS, depthTest: false, depthWrite: false,
    uniforms: {uFace: {value: null}, uC: {value: new THREE.Vector2()}, uR: {value: 1}, uS: {value: 1}, uT: {value: 0}, uFlare: {value: 0}, uK: {value: 1}},
  }), []);
  const U = mat.uniforms;
  U.uFace.value = face; U.uC.value.set(cx, cy); U.uR.value = rS; U.uS.value = S; U.uT.value = t % TL.dur; U.uFlare.value = Math.min(1.2, flare); U.uK.value = k;

  // where the limb crosses the orbit (two points), while the wall is partway over it
  const cross: [number, number][] = [];
  const dd = cy - ey;
  if (dd > 0 && dd < rO + rS && dd > rS - rO) {
    const a = (rO * rO - rS * rS + dd * dd) / (2 * dd), hh = Math.sqrt(Math.max(0, rO * rO - a * a));
    cross.push([ex - hh, ey + a], [ex + hh, ey + a]);
  }
  const inside = (x: number, y: number) => Math.hypot(x - cx, y - cy) < rS;
  const moonIn = inside(mx, my), earthIn = inside(ex, ey);

  const pay = t - EV.payoff;
  const pulse = pay > 0 && pay < 1.5 ? pay / 1.5 : -1;
  const spareU = smooth((t - TL.spare_sweep[0]) / (TL.spare_sweep[1] - TL.spare_sweep[0]));
  const spareO = win(t, TL.spare_sweep[0] - 0.05, EV.retract - 0.1, 0.2);
  const ringE = 36, ringM = 26;
  const trail = Array.from({length: 18}, (_, i) => {
    const a0 = ma - (i * 2.2) * Math.PI / 180, a1 = ma - ((i + 1) * 2.2) * Math.PI / 180;
    return {d: `M${(ex + rO * Math.cos(a0)) * k} ${(ey - rO * Math.sin(a0)) * k} A${rO * k} ${rO * k} 0 0 0 ${(ex + rO * Math.cos(a1)) * k} ${(ey - rO * Math.sin(a1)) * k}`,
      o: 0.85 * (1 - i / 18)};
  });

  const ov = (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
      <defs>
        <filter id="moglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={4 * k} /></filter>
        <filter id="moglow2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={10 * k} /></filter>
        <radialGradient id="moearth" cx="40%" cy="38%" r="70%"><stop offset="0%" stopColor="#CFE8FF" /><stop offset="45%" stopColor="#3F86E0" /><stop offset="100%" stopColor="#123C7A" /></radialGradient>
      </defs>
      {/* the orbit: a dark halo (reads on the white-gold face) under a cool ICE line (reads on the sky) */}
      <circle cx={ex * k} cy={ey * k} r={rO * k} fill="none" stroke={HALO} strokeWidth={14 * k} />
      <circle cx={ex * k} cy={ey * k} r={rO * k} fill="none" stroke={ICE} strokeWidth={18 * k} opacity={0.55} filter="url(#moglow2)" />
      <circle cx={ex * k} cy={ey * k} r={rO * k} fill="none" stroke={ICE} strokeWidth={6.2 * k} />
      <circle cx={ex * k} cy={ey * k} r={rO * k} fill="none" stroke="#F2FEFF" strokeWidth={2 * k} opacity={0.8} />
      {/* the Moon's wake along its orbit */}
      {trail.map((s, i) => <path key={i} d={s.d} fill="none" stroke="#E8FBFF" strokeWidth={5 * k} strokeLinecap="round" opacity={s.o} />)}
      {/* where the wall crosses the orbit */}
      {cross.map(([x, y], i) => <g key={i}>
        <circle cx={x * k} cy={y * k} r={16 * k} fill={ICE} opacity={0.55} filter="url(#moglow2)" />
        <circle cx={x * k} cy={y * k} r={6.5 * k} fill="#F4FDFF" stroke={HALO} strokeWidth={2.5 * k} />
      </g>)}
      {/* the payoff: the whole orbit lights up (100% inside) */}
      {pulse >= 0 && <circle cx={ex * k} cy={ey * k} r={rO * k} fill="none" stroke="#E6FCFF" strokeWidth={(16 * (1 - pulse) + 3) * k}
        opacity={0.95 * (1 - pulse)} filter="url(#moglow)" />}
      {/* room to spare: measured from the orbit to the limb, top and bottom */}
      {spareO > 0.01 && <g opacity={spareO}>
        {[-1, 1].map((sg) => {
          const y0 = ey + sg * rO, y1 = ey + sg * (rO + (rS - rO) * spareU);
          return <g key={sg}>
            <line x1={ex * k} y1={y0 * k} x2={ex * k} y2={y1 * k} stroke={HALO} strokeWidth={13 * k} strokeLinecap="round" />
            <line x1={ex * k} y1={y0 * k} x2={ex * k} y2={y1 * k} stroke={ICE} strokeWidth={6 * k} strokeLinecap="round" />
            {[y0, ...(spareU > 0.98 ? [y1] : [])].map((yy, j) => <g key={j}>
              <line x1={(ex - 30) * k} y1={yy * k} x2={(ex + 30) * k} y2={yy * k} stroke={HALO} strokeWidth={11 * k} strokeLinecap="round" />
              <line x1={(ex - 30) * k} y1={yy * k} x2={(ex + 30) * k} y2={yy * k} stroke={ICE} strokeWidth={5 * k} strokeLinecap="round" />
            </g>)}
          </g>;
        })}
      </g>}
      {/* Earth and the Moon at true size, inside marker rings (true scale: Earth ~13 px, the Moon ~3.5 px across) */}
      <circle cx={ex * k} cy={ey * k} r={rE * 3.2 * k} fill="#6FB6FF" opacity={0.45} filter="url(#moglow)" />
      <circle cx={ex * k} cy={ey * k} r={(rE + 1.2) * k} fill={HALO} />
      <circle cx={ex * k} cy={ey * k} r={rE * k} fill="url(#moearth)" />
      <circle cx={mx * k} cy={my * k} r={(rM + 1.2) * k} fill={HALO} />
      <circle cx={mx * k} cy={my * k} r={rM * k} fill="#E4E4E0" />
      {[[ex, ey, ringE, earthIn], [mx, my, ringM, moonIn]].map(([x, y, rr, inn], i) => <g key={i}>
        <circle cx={(x as number) * k} cy={(y as number) * k} r={(rr as number) * k} fill="none" stroke={HALO} strokeWidth={8 * k} />
        <circle cx={(x as number) * k} cy={(y as number) * k} r={(rr as number) * k} fill="none" stroke={inn ? '#FFFFFF' : ICE} strokeWidth={3.4 * k} />
      </g>)}
    </svg>
  );

  // in-place loupes (x16, the same for both): a real Blue Marble Earth and the LRO Moon at true scale to each other
  const MAG = 16, LE = 118, LM0 = 62, LM1 = 42;
  const open = (a: number, b: number) => smooth((t - a) / 0.5) * (1 - smooth((t - b) / 0.6));
  const uE = Math.max(t < 3 ? 1 - smooth((t - 2.2) / 0.6) : 0, open(EV.earth - 0.2, EV.earth + 1.3));
  const uM = Math.max(t < 3 ? 1 - smooth((t - 2.2) / 0.6) : 0, open(EV.payoff - 1.4, EV.payoff + 0.6));
  const LM = t < 6 ? LM0 : LM1;
  const loupe = (key: string, x: number, y: number, u: number, R0: number, ring: number, body: number, img: string, inn: boolean) => {
    if (u < 0.01) return null;
    const rr = ring + (R0 - ring) * u, b = body * MAG * u + body * (1 - u);
    return <div key={key} style={{position: 'absolute', left: (x - rr) * k, top: (y - rr) * k, width: 2 * rr * k, height: 2 * rr * k, borderRadius: '50%',
      overflow: 'hidden', opacity: Math.min(1, u * 3),
      background: inn ? 'radial-gradient(circle at 50% 45%, #FFD27A, #F0902A 70%, #C8561A)' : 'radial-gradient(circle at 50% 62%, #1A2C55, #070C1C 72%)',
      boxShadow: `0 0 0 ${5 * k}px ${ICE}, 0 0 0 ${9 * k}px rgba(4,12,32,0.8), 0 0 ${28 * k}px ${8 * k}px rgba(143,227,255,0.55)`}}>
      <img src={img} style={{position: 'absolute', left: (rr - b) * k, top: (rr - b) * k, width: 2 * b * k, height: 2 * b * k}} />
      {u > 0.6 && <div style={{position: 'absolute', left: 0, width: '100%', bottom: 6 * k, textAlign: 'center', fontFamily: FONT, fontSize: 30 * k,
        color: INK, opacity: (u - 0.6) / 0.4, textShadow: '0 1px 6px rgba(0,0,0,0.95)'}}>×{MAG}</div>}
    </div>;
  };
  const loupes = [loupe('le', ex, ey, uE, LE, ringE, rE, earthImg, earthIn), loupe('lm', mx, my, uM, LM, ringM, rM, moonImg, moonIn)];

  const labels: React.ReactNode[] = [];
  const label = (key: string, txt: string, o: number, x: number, y: number, size = 62) => o > 0.01 && labels.push(
    <div key={key} style={{position: 'absolute', left: (x - 300) * k, top: y * k, width: 600 * k, textAlign: 'center', opacity: o,
      transform: `translateY(${(1 - o) * 10 * k}px)`}}>
      <span style={{fontFamily: FONT, fontSize: size * k, lineHeight: 1.0, color: INK, letterSpacing: 2 * k, whiteSpace: 'nowrap',
        background: 'rgba(6,12,30,0.55)', padding: `${4 * k}px ${16 * k}px ${7 * k}px`, borderRadius: 12 * k,
        textShadow: `0 ${2 * k}px ${10 * k}px rgba(0,0,0,0.9)`}}>{txt}</span>
    </div>);
  label('earth0', 'EARTH', win(t, -1, 2.4, 0.2), ex, ey - LE - 86);
  label('moon0', 'MOON', win(t, -1, 2.4, 0.2), mx, my - LM0 - 86);
  label('earth1', 'EARTH', win(t, EV.earth - 0.15, EV.earth + 1.5, 0.2), ex, ey - LE - 86);
  label('moon1', 'MOON', win(t, EV.payoff - 1.2, EV.payoff + 0.6, 0.2), mx, my + LM1 + 16);
  labels.push(<div key="note" style={{position: 'absolute', left: 52 * k, top: 1452 * k, fontFamily: FONT, fontSize: 32 * k, color: '#EAF4FF',
    opacity: 0.85, letterSpacing: 2 * k, whiteSpace: 'nowrap', textShadow: '0 2px 8px rgba(0,0,0,0.95)', background: 'rgba(6,12,30,0.5)',
    padding: `${3 * k}px ${12 * k}px`, borderRadius: 9 * k}}>{MO_NOTE}</div>);

  const flash = pay > -0.03 && pay < 1.5 ? Math.exp(-Math.max(0, pay) * 2.6) * smooth((pay + 0.03) / 0.03) : 0;
  return (
    <AbsoluteFill style={{background: '#070B18'}}>
      {face && <ThreeCanvas width={W} height={H} gl={{antialias: false, toneMapping: THREE.NoToneMapping}}>
        <mesh material={mat} frustumCulled={false}><planeGeometry args={[2, 2]} /></mesh>
      </ThreeCanvas>}
      {ov}
      <div style={{position: 'absolute', inset: 0}}>{loupes}</div>
      <div style={{position: 'absolute', inset: 0}}>{labels}</div>
      {flash > 0.01 && <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${mx / DW * 100}% ${my / DH * 100}%, rgba(200,245,255,0.75), transparent 30%)`,
        opacity: flash * 0.6, mixBlendMode: 'screen'}} />}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, transparent 60%, rgba(2,6,18,0.38) 100%)'}} />
    </AbsoluteFill>
  );
};
