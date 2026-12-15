/** Black hole proof shot: "gravity switches on". A Schwarzschild ray tracer in one WebGL2 fragment shader
 * (geometric units G = c = M = 1). Each pixel's photon is traced backwards in its own orbital plane with
 * u = 1/r, u'' = 3 s u^2 - u (RK4 in phi). s = 1 is exact GR; s = 0 gives straight lines. The blend 0 -> 1 is
 * only a visual device; the end state (s = dop = 1) is the physical image.
 * Disk crossings are analytic in phi (the equatorial plane cuts each orbital plane along one line), so only u
 * at the crossing is interpolated. The disk is a thin Gaussian slab marched locally around each crossing.
 * Light from the gas: Novikov-Thorne-like flux F ~ r^-3 (1 - sqrt(6/r)), T ~ F^(1/4); observed I = g^4 F,
 * colour = blackbody(g T); g = 1 / (u^t (1 - Omega lambda)), Keplerian Omega = r^-3/2, u^t = 1/sqrt(1 - 3/r).
 * Modes: 0 beauty, 1 shadow mask (escaped = 1, captured = 0, no disk), 2 thin-disk diagnostics
 * (R = g^4 F of the first image, G = r, B = g; stats are logged as BHDIAG lines). */
import React, {useEffect, useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import type {ShotProps} from '../lib';

const DEG = Math.PI / 180;
const sm = (a: number, b: number, x: number) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

export type BH = ShotProps & {mode?: number; spp?: number; s?: number; dop?: number; probes?: number[][]; look?: Record<string, number>};

/** Camera path (also used by the Python checks): returns position and vertical half-FOV. */
export const camAt = (t: number) => {
  const az = -8 + 1.0 * t + 1.2 * Math.max(0, t - 7) ** 2;      // degrees: slow drift, faster arc in the 7-10 s hold
  const th = 80.5 - 0.35 * Math.max(0, t - 7) ** 2;              // angle from the disk axis (80 deg = nearly edge-on)
  const r = 88 - 0.6 * t;
  return {r, az, th, fovY: 21};
};
export const strength = (t: number) => sm(3, 7, t);

const VS = `#version 300 es
in vec2 aP; out vec2 vUv; void main(){ vUv = aP*0.5+0.5; gl_Position = vec4(aP,0.,1.); }`;

const TRACE = `#version 300 es
precision highp float; precision highp sampler2D;
out vec4 o;
uniform vec2 uRes, uShift; uniform vec3 uC, uR, uU, uF; uniform float uTan, uAsp;
uniform float uS, uDop, uTime, uDisk; uniform int uMode, uSpp;
uniform sampler2D uSky, uBB; uniform mat3 uSkyRot; uniform float uSkyGain;
uniform float uStars; uniform float uRout, uH, uKappa, uT0, uClump, uRadF, uBase;
const float PI = 3.14159265358979;

float hash(vec3 p){ p = fract(p*0.3183099 + vec3(.11,.17,.13)); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vnoise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i), hash(i+vec3(1,0,0)), f.x), mix(hash(i+vec3(0,1,0)), hash(i+vec3(1,1,0)), f.x), f.y),
             mix(mix(hash(i+vec3(0,0,1)), hash(i+vec3(1,0,1)), f.x), mix(hash(i+vec3(0,1,1)), hash(i+vec3(1,1,1)), f.x), f.y), f.z); }
float ridge(vec3 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++){ float v = 1.0 - abs(2.0*vnoise(p) - 1.0); s += a*v*v*v; p = p*2.1 + vec3(3.1,1.7,5.3); a *= 0.5; } return s; }
float fbm(vec3 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++){ s += a*vnoise(p); p = p*2.03 + vec3(1.7,9.2,3.1); a *= 0.5; } return s; }

vec3 hash33(vec3 p){ p = fract(p*vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx)*p.zyx); }
float Fr(float r){ return r > 6.0 ? pow(r,-3.0)*(1.0 - sqrt(6.0/r)) / 2.6234e-4 : 0.0; }   // 1 at the peak, r = 49/6
vec3 bb(float T){ float x = clamp(log(T/1000.0)/log(40.0), 0.0, 1.0); return textureLod(uBB, vec2(x*255.0/256.0 + 0.5/256.0, 0.5), 0.0).rgb; }

float gfac(float r, float lam){
  float om = pow(r, -1.5);
  float ut = inversesqrt(max(1.0 - (1.0 + 2.0*uS)/r, 1e-4));          // s=1: 1/sqrt(1-3/r) (GR); s=0: special relativity
  float gD = 1.0/(ut*(1.0 - om*lam)) * inversesqrt(1.0 - 2.0*uS/length(uC));   // static camera at finite r
  return mix(1.0, gD, uDop);
}
vec3 src(float r, float lam){ float F = Fr(r); float g = gfac(r, lam); return pow(g, 4.0)*F*bb(g*uT0*pow(F, 0.25)); }

float dens(vec3 p, out float r, out float heat){
  heat = 1.0;
  r = length(p.xz);
  float sig = uH*r;
  float vz = exp(-0.5*p.y*p.y/(sig*sig));
  float phiI = atan(-p.z, p.x);                                          // inertial angle; gas moves towards +phiI
  float psi = phiI - pow(r, -1.5)*uTime;                                 // co-moving angle: Keplerian shear
  float lr = log(r);
  float rag = fbm(vec3(cos(psi)*2.2, sin(psi)*2.2, lr*4.0) + 19.0);       // ragged outer rim
  float rEdge = uRout*(1.0 + 0.4*(rag - 0.5));
  float edge = smoothstep(6.0, 6.5, r)*(1.0 - smoothstep(rEdge*0.7, rEdge, r));
  if (vz*edge < 1e-3) return 0.0;
  vec3 evo = vec3(0.004, 0.0028, 0.0)*uTime;                             // turbulence re-forms, not only shears
  vec3 q = vec3(cos(psi)*5.5, sin(psi)*5.5, lr*uRadF + p.y/sig*0.3) + evo;
  float n = fbm(q);
  float n2 = fbm(vec3(cos(psi)*14.0, sin(psi)*14.0, lr*uRadF*2.6) + 7.0 + 2.0*evo);
  float big = fbm(vec3(cos(psi)*1.6, sin(psi)*1.6, lr*3.0) + 3.0 + 0.5*evo);
  float fil = ridge(vec3(cos(psi)*7.0, sin(psi)*7.0, lr*uRadF*4.5 + p.y/sig*0.2) + 31.0 + evo);   // thin sharp strands
  // two trailing logarithmic spiral density waves, pattern speed = Omega(12)
  float arm = 0.5 + 0.5*cos(2.0*(phiI - 0.024*uTime) + 2.0*2.6*lr + 1.5*(big - 0.5));
  // compact hot spots on circular orbits at their own Keplerian Omega (sheared into short arcs)
  float spot = 0.0;
  for (int k = 0; k < 9; k++){
    vec3 h = hash33(vec3(float(k)*7.3, 1.9, 4.1));
    float rk = 6.8 + 11.0*h.x*h.x, pk = 6.2832*h.y + pow(rk, -1.5)*uTime;
    float dp = mod(phiI - pk + 3.14159, 6.28318) - 3.14159;
    float a = (r - rk)/(0.35 + 0.05*rk), b = rk*dp/(1.2 + 0.25*rk);
    spot += (0.6 + 0.8*h.z)*exp(-0.5*(a*a + b*b));
  }
  float outer = smoothstep(0.45*uRout, 0.9*uRout, r);                                     // rim breaks into wisps
  float d = mix(1.0, smoothstep(0.3, 0.8, n)*(0.45 + n2)*(0.4 + 1.4*big)*(0.55 + 0.9*arm) + 1.2*spot, uClump);
  d *= mix(1.0, 0.15 + 2.2*fil*fil, outer*uClump);
  float hr = (0.3 + 1.1*smoothstep(0.3, 0.85, 0.5*n2 + 0.7*big) + 1.6*fil*fil)*(0.7 + 0.6*arm) + 3.0*spot;
  heat = mix(1.0, 0.6*pow(hr, 1.8), uClump);   // local T^4 fluctuations
  return vz*edge*(mix(uBase, 0.02, outer) + 1.5*d);
}

// Point stars on a cube-face grid, splatted in the source plane with a normalised Gaussian of width ~ the pixel footprint:
// summed over pixels a star's flux is F*(s0^2/footprint area) = F*mu, so lensing magnifies it correctly.
vec3 stars(vec3 d, float sfp){
  vec3 a = abs(d); int f; vec2 uv; float m;
  if (a.x >= a.y && a.x >= a.z){ f = d.x > 0.0 ? 0 : 1; uv = d.yz/a.x; }
  else if (a.y >= a.z){ f = d.y > 0.0 ? 2 : 3; uv = d.xz/a.y; }
  else { f = d.z > 0.0 ? 4 : 5; uv = d.xy/a.z; }
  const float N = 260.0;
  vec2 gi = floor((uv*0.5 + 0.5)*N);
  float s0 = 2.0*uTan/uRes.y, sg = max(0.7*sfp, 1e-7);
  vec3 acc = vec3(0.0);
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){
    vec2 c = gi + vec2(i, j);
    if (c.x < 0.0 || c.y < 0.0 || c.x >= N || c.y >= N) continue;
    vec3 h = hash33(vec3(c, float(f)*17.0 + 3.0));
    vec2 su = (c + 0.15 + 0.7*h.xy)/N*2.0 - 1.0;
    float sx = f < 2 ? (f == 0 ? 1.0 : -1.0) : 0.0, sy = f == 2 ? 1.0 : (f == 3 ? -1.0 : 0.0), sz = f == 4 ? 1.0 : (f == 5 ? -1.0 : 0.0);
    vec3 sd = f < 2 ? vec3(sx, su.x, su.y) : (f < 4 ? vec3(su.x, sy, su.y) : vec3(su.x, su.y, sz));
    sd = normalize(sd);
    vec3 dd = d - sd; float a2 = dot(dd, dd);
    float F = 0.25*(pow(max(h.z, 2e-3), -0.7) - 1.0);                       // many faint stars, a few bright ones
    float Ts = 3200.0 + 9000.0*fract(h.x*13.7 + h.y*7.1);
    acc += F*bb(Ts)*s0*s0/(6.2832*sg*sg)*exp(-0.5*a2/(sg*sg));
  }
  return acc;
}
vec3 sky(vec3 d, float sfp){
  vec3 q = uSkyRot*d; float lon = atan(q.x, -q.z); float lat = asin(clamp(q.y, -1.0, 1.0));
  float lod = clamp(log2(sfp/0.001047) + 3.4, 3.4, 9.0);   // panorama only as diffuse glow + dust: its stars are 0.1 deg blobs
  vec3 glow = textureLod(uSky, vec2(lon/(2.0*PI) + 0.5, 0.5 - lat/PI), lod).rgb;
  float band = dot(glow, vec3(0.2126, 0.7152, 0.0722));
  return (glow + stars(q, sfp)*uStars*(0.35 + 12.0*band))*uSkyGain; }

// returns rgb + escaped flag; d1 = (first-image g^4 F, r, g) for diagnostics
vec4 trace(vec3 d, out vec3 d1, out vec3 dO, out float w){
  d1 = vec3(0.0); dO = vec3(0.0); w = 0.0;
  float ro = length(uC); vec3 e1 = uC/ro;
  float ca = dot(d, e1); vec3 t2 = d - ca*e1; float sa = length(t2);
  vec3 e2 = sa > 1e-7 ? t2/sa : normalize(cross(e1, vec3(0.3, 1.0, 0.1)));
  sa = max(sa, 1e-7);
  float u0 = 1.0/ro, f = sqrt(1.0 - 2.0*uS*u0);
  float b = ro*sa/f;                                    // impact parameter for a static observer at ro
  float lam = -b*dot(cross(e1, e2), vec3(0,1,0));       // photon L_z/E (sign: photon moves opposite to the traced ray)
  float u = u0, du = -u0*f*ca/sa;
  float pc = mod(atan(-e1.y, e2.y), PI); if (pc < 1e-4) pc += PI;   // first phi where the ray meets y = 0
  vec3 col = vec3(0.0); float T = 1.0, phi = 0.0; const float h = 0.02;
  bool first = true;
  for (int i = 0; i < 900; i++){
    float k1u = du, k1v = 3.0*uS*u*u - u;
    float ua = u + 0.5*h*k1u, va = du + 0.5*h*k1v;
    float k2u = va, k2v = 3.0*uS*ua*ua - ua;
    float ub = u + 0.5*h*k2u, vb = du + 0.5*h*k2v;
    float k3u = vb, k3v = 3.0*uS*ub*ub - ub;
    float uc4 = u + h*k3u, vc4 = du + h*k3v;
    float k4u = vc4, k4v = 3.0*uS*uc4*uc4 - uc4;
    float un = u + h/6.0*(k1u + 2.0*k2u + 2.0*k3u + k4u);
    float dn = du + h/6.0*(k1v + 2.0*k2v + 2.0*k3v + k4v);
    if (uDisk > 0.5 && pc < phi + h){
      float s = (pc - phi)/h, s2 = s*s, s3 = s2*s;
      float uc = (2.*s3 - 3.*s2 + 1.)*u + (s3 - 2.*s2 + s)*h*du + (-2.*s3 + 3.*s2)*un + (s3 - s2)*h*dn;
      float duc = ((6.*s2 - 6.*s)*u + (3.*s2 - 4.*s + 1.)*h*du + (-6.*s2 + 6.*s)*un + (3.*s2 - 2.*s)*h*dn)/h;
      float pcc = pc; pc += PI;
      if (uc > 0.0 && uc < 0.5){
        float rc = 1.0/uc;
        if (uMode == 2){
          if (first && rc > 6.0 && rc < uRout){ d1 = vec3(pow(gfac(rc, lam), 4.0)*Fr(rc), rc, gfac(rc, lam)); return vec4(0.0); }
          first = false;
        } else if (rc > 5.8 && rc < uRout + 1.0){
          vec3 dr = cos(pcc)*e1 + sin(pcc)*e2, dt = -sin(pcc)*e1 + cos(pcc)*e2;
          vec3 P = dr*rc;
          vec3 Td = normalize(dt*rc - dr*duc*rc*rc);   // dx/dphi along the traced ray
          float L = min(3.2*uH*rc/max(abs(Td.y), 0.04), 6.0);
          const int NS = 14; float dtt = 2.0*L/float(NS);
          float jit = fract(sin(dot(gl_FragCoord.xy + phi + fract(uTime*0.618)*97.0, vec2(12.9898, 78.233)))*43758.5453);   // de-bands the slab
          for (int j = 0; j < NS; j++){
            vec3 p = P + Td*(-L + (float(j) + jit)*dtt);
            float r, heat; float rho = dens(p, r, heat);
            if (rho <= 0.0) continue;
            float a = 1.0 - exp(-uKappa*rho*dtt);
            col += T*a*heat*src(r, lam); T *= 1.0 - a;
          }
          if (T < 0.002) return vec4(col, 0.0);
        }
      }
    }
    if (un >= 0.5) return vec4(col, 0.0);                       // horizon (r = 2)
    if (un <= 0.0){                                             // escaped: asymptotic direction
      float pinf = phi + h*u/(u - un);
      dO = cos(pinf)*e1 + sin(pinf)*e2; w = T;      // sky is added in main(), where ray differentials exist
      return vec4(col, 1.0);
    }
    u = un; du = dn; phi += h;
  }
  return vec4(col, 0.0);
}

void main(){
  vec3 acc = vec3(0.0); vec3 dg = vec3(0.0); float esc = 0.0;
  // sample 0 (pixel centre) sits outside the loop: derivatives inside the loop come back as 0 on ANGLE/D3D11
  vec2 ndc = (gl_FragCoord.xy/uRes)*2.0 - 1.0 - uShift;          // uShift: lens shift (off-centre hero, round shadow)
  vec3 d1, dO; float w;
  vec4 c = trace(normalize(uF + ndc.x*uTan*uAsp*uR + ndc.y*uTan*uU), d1, dO, w);
  vec3 fx = dFdx(dO), fy = dFdy(dO);
  // source-plane angle per pixel along its long axis: lensed arcs stay continuous; the star kernel is normalised,
  // so a star's summed pixel flux is still F*mu whatever this width is
  float sfp = max(max(length(fx), length(fy)), 1e-7);
  if (uMode == 0 && w > 0.0) c.rgb += w*sky(dO, sfp);
  acc += c.rgb; esc += c.a; dg += d1;
  for (int k = 1; k < 16; k++){
    if (k >= uSpp) break;
    vec2 j = fract(vec2(0.5) + float(k)*vec2(0.7548776662, 0.5698402910));
    ndc = ((gl_FragCoord.xy - 0.5 + j)/uRes)*2.0 - 1.0 - uShift;
    c = trace(normalize(uF + ndc.x*uTan*uAsp*uR + ndc.y*uTan*uU), d1, dO, w);
    if (uMode == 0 && w > 0.0) c.rgb += w*sky(dO, sfp);
    acc += c.rgb; esc += c.a; dg += d1;
  }
  float n = float(uSpp);
  if (uMode == 1) o = vec4(vec3(esc/n), 1.0);
  else if (uMode == 2) o = vec4(dg/n, 1.0);
  else if (uMode == 3) o = vec4(clamp(log2(sfp*uRes.y/(2.0*uTan))/8.0 + 0.5, 0.0, 1.0), w, 0.0, 1.0);
  else o = vec4(acc/n, 1.0);
}`;

const DOWN = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uT; uniform vec2 uPx;
void main(){ vec3 c = texture(uT, vUv).rgb*4.0;
  c += texture(uT, vUv + uPx*vec2(-1,-1)).rgb + texture(uT, vUv + uPx*vec2(1,-1)).rgb
     + texture(uT, vUv + uPx*vec2(-1,1)).rgb + texture(uT, vUv + uPx*vec2(1,1)).rgb;
  o = vec4(c/8.0, 1.0); }`;
const UP = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uT; uniform vec2 uPx;
void main(){ vec3 c = vec3(0.0);
  c += texture(uT, vUv + uPx*vec2(-2,0)).rgb + texture(uT, vUv + uPx*vec2(2,0)).rgb
     + texture(uT, vUv + uPx*vec2(0,-2)).rgb + texture(uT, vUv + uPx*vec2(0,2)).rgb;
  c += 2.0*(texture(uT, vUv + uPx*vec2(-1,-1)).rgb + texture(uT, vUv + uPx*vec2(1,-1)).rgb
     + texture(uT, vUv + uPx*vec2(-1,1)).rgb + texture(uT, vUv + uPx*vec2(1,1)).rgb);
  o = vec4(c/12.0, 1.0); }`;
const COMP = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uHdr, uBloom; uniform float uBloomK, uExpo; uniform int uMode;
const mat3 AI = mat3(vec3(0.59719,0.07600,0.02840), vec3(0.35458,0.90834,0.13383), vec3(0.04823,0.01566,0.83777));
const mat3 AO = mat3(vec3(1.60475,-0.10208,-0.00327), vec3(-0.53108,1.10813,-0.07276), vec3(-0.07367,-0.00605,1.07602));
vec3 rrt(vec3 v){ vec3 a = v*(v + 0.0245786) - 0.000090537; vec3 b = v*(0.983729*v + 0.4329510) + 0.238081; return a/b; }
vec3 oetf(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
float h12(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)))*43758.5453); }
void main(){
  vec3 h = texture(uHdr, vUv).rgb;
  if (uMode == 1 || uMode == 3){ o = vec4(h, 1.0); return; }
  if (uMode == 2){ o = vec4(vec3(clamp(log2(max(h.r, 1e-6))/14.0 + 0.85, 0.0, 1.0)), 1.0); return; }
  vec3 c = (h + uBloomK*texture(uBloom, vUv).rgb)*uExpo/0.6;
  c = clamp(AO*rrt(AI*c), 0.0, 1.0);
  c = oetf(c) + (h12(gl_FragCoord.xy) - 0.5)/255.0;
  o = vec4(c, 1.0);
}`;

/** Blackbody colour (linear sRGB, luminance 1) for T = 1000..40000 K, log-spaced. CIE 1931 fit: Wyman et al. 2013. */
const bbLUT = () => {
  const n = 256, out = new Float32Array(n * 4);
  const g = (x: number, m: number, s1: number, s2: number) => { const t = (x - m) / (x < m ? s1 : s2); return Math.exp(-0.5 * t * t); };
  for (let i = 0; i < n; i++) {
    const T = 1000 * Math.pow(40, i / (n - 1)); let X = 0, Y = 0, Z = 0;
    for (let l = 380; l <= 780; l += 2) {
      const B = Math.pow(l, -5) / (Math.exp(1.4388e7 / (l * T)) - 1);
      X += B * (1.056 * g(l, 599.8, 37.9, 31.0) + 0.362 * g(l, 442.0, 16.0, 26.7) - 0.065 * g(l, 501.1, 20.4, 26.2));
      Y += B * (0.821 * g(l, 568.8, 46.9, 40.5) + 0.286 * g(l, 530.9, 16.3, 31.1));
      Z += B * (1.217 * g(l, 437.0, 11.8, 36.0) + 0.681 * g(l, 459.0, 26.0, 13.8));
    }
    X /= Y; Z /= Y; Y = 1;
    out.set([Math.max(0, 3.2406 * X - 1.5372 * Y - 0.4986 * Z), Math.max(0, -0.9689 * X + 1.8758 * Y + 0.0415 * Z),
             Math.max(0, 0.0557 * X - 0.2040 * Y + 1.0570 * Z), 1], i * 4);
  }
  return out;
};

const rotY = (a: number) => [Math.cos(a), 0, -Math.sin(a), 0, 1, 0, Math.sin(a), 0, Math.cos(a)];
const rotX = (a: number) => [1, 0, 0, 0, Math.cos(a), Math.sin(a), 0, -Math.sin(a), Math.cos(a)];
const rotZ = (a: number) => [Math.cos(a), Math.sin(a), 0, -Math.sin(a), Math.cos(a), 0, 0, 0, 1];
const mul = (A: number[], B: number[]) => { // column-major 3x3
  const C = new Array(9).fill(0);
  for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) for (let k = 0; k < 3; k++) C[c * 3 + r] += A[k * 3 + r] * B[c * 3 + k];
  return C;
};

let imgP: Promise<HTMLImageElement> | null = null;
const loadImg = () => imgP ??= new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = staticFile('bh_milkyway.jpg'); });

type GL = WebGL2RenderingContext;
const prog = (gl: GL, fs: string) => {
  const mk = (type: number, src: string) => { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(s)); return s; };
  const p = gl.createProgram()!; gl.attachShader(p, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs));
  gl.bindAttribLocation(p, 0, 'aP'); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('link: ' + gl.getProgramInfoLog(p));
  return p;
};
const rt = (gl: GL, w: number, h: number) => {
  const tex = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]])
    gl.texParameteri(gl.TEXTURE_2D, k, v);
  const fb = gl.createFramebuffer()!; gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  return {tex, fb, w, h};
};

export const init = (cv: HTMLCanvasElement, img: HTMLImageElement) => {
  const gl = cv.getContext('webgl2', {preserveDrawingBuffer: true, antialias: false, alpha: false})!;
  if (!gl.getExtension('EXT_color_buffer_float')) throw new Error('no float render targets');
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  console.log('BHGL ' + (ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)));
  const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const sky = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, sky);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, img);
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const bb = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, bb);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, 256, 1, 0, gl.RGBA, gl.FLOAT, bbLUT());
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  const W = cv.width, H = cv.height;
  const mips = [1, 2, 3, 4, 5, 6].map((k) => rt(gl, Math.max(1, W >> k), Math.max(1, H >> k)));
  return {gl, sky, bb, hdr: rt(gl, W, H), mips, trace: prog(gl, TRACE), down: prog(gl, DOWN), up: prog(gl, UP), comp: prog(gl, COMP), W, H};
};

/** ov: per-frame overrides used by other compositions (the reel): camera, bending s, Doppler dop, lens shift (ndc). */
export type Ov = {cam?: {r: number; az: number; th: number; fovY: number}; s?: number; dop?: number; shift?: [number, number]};
export const draw = (S: ReturnType<typeof init>, t: number, p: BH, ov: Ov = {}) => {
  const {gl, W, H} = S; const mode = p.mode ?? 0; const L = {expo: 0.45, bloom: 0.08, sky: 0.5, stars: 1.0, T0: 5600, H: 0.014, kappa: 2.6, base: 0.4,
    rout: 22, clump: 1, radF: 8, shear: 70, skyYaw: 20, skyRoll: 30, skyPitch: 10, ...(p.look ?? {})};
  const c = ov.cam ?? camAt(t), s = ov.s ?? p.s ?? strength(t), dop = ov.dop ?? p.dop ?? strength(t);
  const th = c.th * DEG, az = c.az * DEG;
  const C = [c.r * Math.sin(th) * Math.sin(az), c.r * Math.cos(th), c.r * Math.sin(th) * Math.cos(az)];
  const n = Math.hypot(...C); const F = C.map((x) => -x / n);
  const Rr = [F[1] * 0 - F[2] * 1, F[2] * 0 - F[0] * 0, F[0] * 1 - F[1] * 0]; const rn = Math.hypot(...Rr); const R = Rr.map((x) => x / rn);
  const U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]];
  const skyRot = mul(rotZ(L.skyRoll * DEG), mul(rotX(L.skyPitch * DEG), rotY(L.skyYaw * DEG)));

  gl.disable(gl.BLEND);
  gl.useProgram(S.trace); const P = S.trace; const u = (k: string) => gl.getUniformLocation(P, k);
  gl.uniform2f(u('uRes'), W, H); gl.uniform2fv(u('uShift'), ov.shift ?? [0, 0]); gl.uniform3fv(u('uC'), C); gl.uniform3fv(u('uR'), R); gl.uniform3fv(u('uU'), U); gl.uniform3fv(u('uF'), F);
  gl.uniform1f(u('uTan'), Math.tan((c.fovY / 2) * DEG)); gl.uniform1f(u('uAsp'), W / H);
  gl.uniform1f(u('uS'), s); gl.uniform1f(u('uDop'), dop); gl.uniform1f(u('uTime'), L.shear + 14 * t); gl.uniform1f(u('uDisk'), mode === 1 ? 0 : 1);
  gl.uniform1i(u('uMode'), mode); gl.uniform1i(u('uSpp'), p.spp ?? 4);
  gl.uniformMatrix3fv(u('uSkyRot'), false, skyRot); gl.uniform1f(u('uSkyGain'), L.sky); gl.uniform1f(u('uStars'), L.stars);
  gl.uniform1f(u('uRout'), L.rout); gl.uniform1f(u('uH'), L.H); gl.uniform1f(u('uKappa'), L.kappa); gl.uniform1f(u('uT0'), L.T0); gl.uniform1f(u('uClump'), L.clump); gl.uniform1f(u('uRadF'), L.radF); gl.uniform1f(u('uBase'), L.base);
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, S.sky); gl.uniform1i(u('uSky'), 0);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, S.bb); gl.uniform1i(u('uBB'), 1);
  gl.bindFramebuffer(gl.FRAMEBUFFER, S.hdr.fb); gl.viewport(0, 0, W, H);
  const t0 = performance.now();
  gl.enable(gl.SCISSOR_TEST);
  const strip = 60;   // short draws keep each GPU submission far below the Windows 2 s watchdog
  for (let y = 0; y < H; y += strip) { gl.scissor(0, y, W, strip); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); }
  gl.disable(gl.SCISSOR_TEST);
  const ms = performance.now() - t0;

  if (mode === 2) {   // diagnostics read straight from the float target
    const px = new Float32Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.FLOAT, px);
    const st = {L: [0, 0], R: [0, 0], gmax: [0, 0, 0, 0], gmin: [9, 0, 0, 0]};
    for (let i = 0; i < W * H; i++) {
      const I = px[i * 4], r = px[i * 4 + 1], g = px[i * 4 + 2];
      if (r < 6 || r > 8 || I <= 0) continue;
      const x = i % W, side = x < W / 2 ? st.L : st.R; side[0] += I; side[1]++;
      if (g > st.gmax[0]) st.gmax = [g, I, r, i]; if (g < st.gmin[0]) st.gmin = [g, I, r, i];
    }
    const probes = (p.probes ?? []).map(([x, y]) => { const i = ((H - 1 - y) * W + x) * 4; return [x, y, px[i], px[i + 1], px[i + 2]]; });
    console.log('BHDIAG ' + JSON.stringify({t, cam: c, C, s, dop, meanL: st.L[0] / st.L[1], nL: st.L[1], meanR: st.R[0] / st.R[1], nR: st.R[1],
      gmax: st.gmax, gmin: st.gmin, probes}));
  }

  // bloom: dual-filter pyramid, then additive upsampling back to mip 1
  const pass = (pr: WebGLProgram, src: WebGLTexture, sw: number, sh: number, dst: {fb: WebGLFramebuffer; w: number; h: number}, k = 1) => {
    gl.useProgram(pr); gl.bindFramebuffer(gl.FRAMEBUFFER, dst.fb); gl.viewport(0, 0, dst.w, dst.h);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, src); gl.uniform1i(gl.getUniformLocation(pr, 'uT'), 0);
    gl.uniform2f(gl.getUniformLocation(pr, 'uPx'), k * 0.5 / sw, k * 0.5 / sh); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  let prev = S.hdr;
  for (const m of S.mips) { pass(S.down, prev.tex, prev.w, prev.h, m, 2); prev = m; }
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  for (let k = S.mips.length - 1; k > 0; k--) pass(S.up, S.mips[k].tex, S.mips[k].w, S.mips[k].h, S.mips[k - 1], 2);
  gl.disable(gl.BLEND);

  gl.useProgram(S.comp); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H);
  const cu = (k: string) => gl.getUniformLocation(S.comp, k);
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, S.hdr.tex); gl.uniform1i(cu('uHdr'), 0);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, S.mips[0].tex); gl.uniform1i(cu('uBloom'), 1);
  gl.uniform1f(cu('uBloomK'), L.bloom); gl.uniform1f(cu('uExpo'), L.expo); gl.uniform1i(cu('uMode'), mode);
  gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
  console.log(`BHTIME t=${t.toFixed(3)} trace_ms=${ms.toFixed(0)} total_ms=${(performance.now() - t0).toFixed(0)}`);
};

/** The tracer on a canvas, redrawn every frame; `ov` (computed by the parent per frame) steers it. */
export const BHCanvas: React.FC<{p: BH; ov?: Ov}> = ({p, ov = {}}) => {
  const frame = useCurrentFrame(); const t = frame / p.fps;
  const cv = useRef<HTMLCanvasElement>(null);
  const S = useRef<ReturnType<typeof init> | null>(null);
  const cur = useRef({t, ov}); cur.current = {t, ov};
  const [handle] = React.useState(() => delayRender('black hole init', {timeoutInMilliseconds: 120000}));
  useEffect(() => {
    loadImg().then((img) => { S.current = init(cv.current!, img); draw(S.current, cur.current.t, p, cur.current.ov); continueRender(handle); });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useLayoutEffect(() => { if (S.current) draw(S.current, t, p, ov); }, [frame]); // eslint-disable-line react-hooks/exhaustive-deps
  return <canvas ref={cv} width={p.width} height={p.height} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} />;
};

export const BlackHoleProof: React.FC<ShotProps> = (props) =>
  <AbsoluteFill style={{background: '#000'}}><BHCanvas p={props as BH} /></AbsoluteFill>;
