/** paper_fold reel: the world the stack rises through, in metres (y up, the desk top at y = 0, the stack on x = z = 0).
 * Paris at night around a sixth-floor room (street at y = -GROUND), the Eiffel Tower 1.3 km away, a moonlit cloud deck,
 * a jet, the Space Station, Earth (ray-traced night side: NASA Black Marble city lights, a thin sunlit rim) and the Moon
 * (LRO colour map). Every material that writes depth includes three's log-depth chunks: one frame can hold a 5 cm paper
 * block a metre from the lens and the Moon 380,000 km away. Pure functions of the props: no state, seeded randomness. */
import React, {useMemo} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {rng} from '../lib';
import TLJ from './data/paper_fold_reel_tl.json';

export const GROUND = TLJ.ground;                    // desk top above the street (m)
export const R_E = TLJ.r_earth, R_M = TLJ.r_moon, MOON_D = TLJ.moon_dist;
export const EARTH_C = new THREE.Vector3(0, -GROUND - R_E, 0);
// the Moon sits straight above the stack (centre-to-centre distance MOON_D), set back from the column by a hair more
// than its radius, so the column passes just in front of its limb
export const MOON_C = new THREE.Vector3(-(R_M + 600e3), MOON_D - R_E - GROUND, 0);
export const SUN_DIR = new THREE.Vector3(0.0872, -0.9962, 0.0).normalize();   // full Moon: the Sun is behind Earth, 5 deg off
export const EIFFEL = new THREE.Vector3(-362, -GROUND, -1352);   // 1.4 km away, 15 deg left of the window's view
export const ROOF = 2.85;                            // our roof, above the desk top
export const CEIL = 2.25;

// ------------------------------------------------------------------------------------------------ textures
export const useTex = (files: string[]) => {
  const [tex, setTex] = React.useState<Record<string, THREE.Texture> | null>(null);
  const [h] = React.useState(() => delayRender('pf textures'));
  React.useEffect(() => {
    const out: Record<string, THREE.Texture> = {};
    let left = files.length;
    files.forEach((f) => new THREE.TextureLoader().load(staticFile(f), (t) => {
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
      out[f] = t; if (--left === 0) setTex(out);
    }, undefined, (e) => cancelRender(e)));
  }, []);  // eslint-disable-line react-hooks/exhaustive-deps
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

const LDV = `#include <common>\n#include <logdepthbuf_pars_vertex>\n`;
const LDF = `#include <logdepthbuf_pars_fragment>\n`;

// ------------------------------------------------------------------------------------------------ sky + Earth (screen pass)
/** One full-screen pass drawn first: the sky (night gradient with light pollution near the ground, black in space),
 * stars, and Earth by ray casting (exact limb at any altitude; the surface altitude term is computed in float64 on the
 * CPU). Everything else draws over it; nothing in the reel is ever behind Earth. */
export const skyEarthMat = () => new THREE.ShaderMaterial({
  depthTest: false, depthWrite: false,
  uniforms: {
    uInvProj: {value: new THREE.Matrix4()}, uCamRot: {value: new THREE.Matrix3()}, uOC: {value: new THREE.Vector3()},
    uC: {value: 0}, uR: {value: R_E}, uE2W: {value: new THREE.Matrix3()}, uSun: {value: SUN_DIR.clone()},
    uNight: {value: null}, uDay: {value: null}, uAlt: {value: 0}, uEarthO: {value: 1}, uStarO: {value: 0.3}, uMoonDir: {value: new THREE.Vector3(0, 1, 0)},
    uCityK: {value: 1}, uParis: {value: null}, uPatch: {value: new THREE.Vector4(-8, 12, 40, 56)},
  },
  vertexShader: `varying vec2 vNdc; void main(){ vNdc = position.xy; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `
    uniform mat4 uInvProj; uniform mat3 uCamRot; uniform vec3 uOC; uniform float uC; uniform float uR; uniform mat3 uE2W;
    uniform vec3 uSun; uniform sampler2D uNight; uniform sampler2D uDay; uniform float uAlt; uniform float uEarthO; uniform float uStarO;
    uniform vec3 uMoonDir; uniform float uCityK; uniform sampler2D uParis; uniform vec4 uPatch;
    varying vec2 vNdc;
    float h31(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
    float vnoise(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
      return mix(mix(mix(h31(i), h31(i+vec3(1,0,0)), f.x), mix(h31(i+vec3(0,1,0)), h31(i+vec3(1,1,0)), f.x), f.y),
                 mix(mix(h31(i+vec3(0,0,1)), h31(i+vec3(1,0,1)), f.x), mix(h31(i+vec3(0,1,1)), h31(i+vec3(1,1,1)), f.x), f.y), f.z); }
    // the GPU returns linear values; a further 2.2 power is a deliberate contrast curve (dark ground, bright city cores)
    vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
    void main(){
      vec4 v = uInvProj * vec4(vNdc, -1.0, 1.0);          // the near plane: the far plane loses precision at 3e9
      vec3 d = normalize(uCamRot * normalize(v.xyz / v.w));
      // ---- sky: light-polluted near the ground, black above the air
      float air = exp(-uAlt / 9000.0);
      float up = max(d.y, 0.0);
      vec3 zen = vec3(0.0025, 0.0040, 0.0110), hor = vec3(0.0100, 0.0120, 0.0230), glow = vec3(0.030, 0.016, 0.008);
      vec3 sky = mix(hor, zen, pow(up, 0.45)) + glow * exp(-up * 9.0) * 0.55;
      vec3 col = sky * air;
      // stars (hash on the direction, two sizes), dimmed by the city glow
      vec3 sd = d * 900.0; vec3 cell = floor(sd); float hs = h31(cell);
      vec3 fc = fract(sd) - 0.5; float s = smoothstep(0.17, 0.0, length(fc)) * step(0.9955, hs) * (0.4 + 0.6 * h31(cell + 7.0));
      col += vec3(0.9, 0.93, 1.0) * s * uStarO * (1.0 - 0.85 * air);
      // ---- Earth
      float b = dot(uOC, d);
      float disc = b * b - uC;
      float r2 = dot(uOC, uOC) - b * b;               // squared closest-approach radius of the ray
      float hmin = sqrt(max(r2, 0.0)) - uR;
      vec3 earth = vec3(0.0); float hit = 0.0;
      if (disc > 0.0 && b < 0.0) {
        float t = -b - sqrt(disc);
        // c / (-b + sqrt(disc)) is the stable form of the near root
        t = uC / (-b + sqrt(disc));
        vec3 p = uOC + d * t; vec3 n = normalize(p);
        vec3 e = uE2W * n;                           // Earth-fixed
        float lat = asin(clamp(e.y, -1.0, 1.0)), lon = atan(e.z, e.x);
        vec2 uv = vec2(0.5 + lon / 6.2831853, 0.5 + lat / 3.1415927);
        vec3 night = lin(texture2D(uNight, uv).rgb);
        // 500 m lights around Paris, blended in over half a degree at the patch's edges
        float latD = degrees(lat), lonD = degrees(lon);
        vec2 puv = vec2((lonD - uPatch.x) / (uPatch.y - uPatch.x), (latD - uPatch.z) / (uPatch.w - uPatch.z));
        float pw = smoothstep(0.0, 0.03, puv.x) * smoothstep(1.0, 0.97, puv.x) * smoothstep(0.0, 0.035, puv.y) * smoothstep(1.0, 0.965, puv.y);
        if (pw > 0.0) night = mix(night, lin(texture2D(uParis, clamp(puv, 0.0, 1.0)).rgb), pw);
        vec3 day = lin(texture2D(uDay, uv).rgb);
        float cl = smoothstep(0.42, 0.85, dot(day, vec3(0.3, 0.45, 0.25)) * 1.6);   // clouds, from the day map
        float sunN = dot(n, uSun);
        float lit = smoothstep(-0.03, 0.12, sunN);
        // city lights: the 3 km map plus fine speckle, so it stays crisp below 100 km
        float k1 = vnoise(p * (1.0 / 900.0)), k2 = vnoise(p * (1.0 / 140.0));
        float graze = smoothstep(0.02, 0.25, clamp(-dot(d, n), 0.0, 1.0));      // no bright smear along the horizon
        float lights = max(night.r * 0.6 + night.g * 0.4 - 0.012, 0.0) * mix(0.45 + 1.3 * k1 * k2, 0.8 + 0.4 * k2, pw) * uCityK * graze;
        vec3 lightsC = vec3(1.0, 0.62, 0.28) * lights * 2.4 * (1.0 - 0.75 * cl);
        float moonN = max(dot(n, uMoonDir), 0.0);
        vec3 moonlit = (vec3(0.010, 0.013, 0.020) + cl * vec3(0.040, 0.046, 0.060)) * moonN;
        earth = mix(lightsC + moonlit, day * 1.15, lit);
        // haze toward the limb
        float mu = clamp(-dot(d, n), 0.0, 1.0);
        float rimSun = smoothstep(-0.25, 0.15, sunN);
        earth = mix(earth, vec3(0.05, 0.11, 0.25) * (0.06 + rimSun), pow(1.0 - mu, 6.0) * 0.8);
        hit = 1.0;
      }
      // ---- atmosphere seen edge-on: sunlit rim (forward scattering) + a faint green airglow line at ~95 km
      vec3 pc = uOC + d * max(-b, 0.0); vec3 nc = normalize(pc);
      float sunC = dot(nc, uSun);
      float shell = exp(-max(hmin, 0.0) / 7500.0) * smoothstep(-80000.0, 0.0, hmin + 60000.0 * hit);
      float fwd = pow(max(dot(d, uSun), 0.0), 6.0);
      vec3 rim = vec3(0.30, 0.55, 1.0) * shell * smoothstep(-0.35, 0.2, sunC) * (0.35 + 3.0 * fwd);
      rim += vec3(1.0, 0.55, 0.25) * shell * smoothstep(-0.12, 0.05, sunC) * smoothstep(0.25, -0.05, sunC) * 0.8;
      float ag = exp(-pow((hmin - 95000.0) / 9000.0, 2.0)) * (1.0 - hit * 0.5);
      rim += vec3(0.10, 0.32, 0.16) * ag * 0.16;
      rim *= step(30000.0, uAlt) * smoothstep(30000.0, 120000.0, uAlt);
      col = mix(col, earth, hit * uEarthO) + rim * uEarthO;
      gl_FragColor = vec4(pow(max(col, 0.0), vec3(1.0 / 2.2)), 1.0);
    }`,
});

/** Earth-fixed <- world rotation: Paris (48.86 N, 2.35 E) straight up (+y), north toward -z. */
export const E2W = (() => {
  const lat = 48.86 * Math.PI / 180, lon = 2.35 * Math.PI / 180;
  const P = new THREE.Vector3(Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon));
  const E = new THREE.Vector3(-Math.sin(lon), 0, Math.cos(lon));
  const N = new THREE.Vector3(-Math.sin(lat) * Math.cos(lon), Math.cos(lat), -Math.sin(lat) * Math.sin(lon));
  // columns: world x (east) -> E, world y (up) -> P, world z (south) -> -N
  return new THREE.Matrix3().set(E.x, P.x, -N.x, E.y, P.y, -N.y, E.z, P.z, -N.z);
})();

export const SkyEarth: React.FC<{mat: THREE.ShaderMaterial}> = ({mat}) => {
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); return g; }, []);
  return <mesh geometry={geo} material={mat} frustumCulled={false} renderOrder={-100} />;
};

/** Per-frame uniforms for the screen pass (camera in world metres, float64 here). */
export const updateSkyEarth = (mat: THREE.ShaderMaterial, cam: THREE.PerspectiveCamera, camPos: THREE.Vector3, o: {earthO: number; starO: number; moonDir: THREE.Vector3; cityK: number}) => {
  const u = mat.uniforms;
  u.uInvProj.value.copy(cam.projectionMatrixInverse);
  u.uCamRot.value.setFromMatrix4(cam.matrixWorld);
  const oc = camPos.clone().sub(EARTH_C);
  u.uOC.value.copy(oc);
  const alt = camPos.y + GROUND;                        // above the street; close enough to Earth's surface here
  const h = oc.length() - R_E;
  u.uC.value = h * (2 * R_E + h);                       // |oc|^2 - R^2 without cancellation
  u.uAlt.value = Math.max(alt, 0);
  u.uEarthO.value = o.earthO; u.uStarO.value = o.starO; u.uMoonDir.value.copy(o.moonDir); u.uCityK.value = o.cityK;
};

// ------------------------------------------------------------------------------------------------ the Moon
export const moonMat = (map: THREE.Texture) => new THREE.ShaderMaterial({
  uniforms: {uMap: {value: map}, uSun: {value: SUN_DIR.clone()}, uFull: {value: 0}, uGain: {value: 1}},
  vertexShader: LDV + `varying vec3 vN; void main(){ vN = normalize(mat3(modelMatrix) * normal);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    #include <logdepthbuf_vertex>
  }`,
  fragmentShader: LDF + `uniform sampler2D uMap; uniform vec3 uSun; uniform float uFull; uniform float uGain; varying vec3 vN;
    void main(){
      #include <logdepthbuf_fragment>
      vec3 n = normalize(vN);
      // Moon-fixed: the near side (lon 0) faces Earth (-y), north = -z
      vec3 toE = vec3(0.0, -1.0, 0.0), north = vec3(0.0, 0.0, -1.0), east = cross(north, toE);
      float lat = asin(clamp(dot(n, north), -1.0, 1.0)), lon = atan(dot(n, east), dot(n, toE));
      vec3 alb = pow(texture2D(uMap, vec2(0.5 + lon / 6.2831853, 0.5 + lat / 3.1415927)).rgb, vec3(1.35));
      float l = mix(max(dot(n, uSun), 0.0), 1.0, uFull);
      vec3 c = alb * l * 1.55 * uGain;
      gl_FragColor = vec4(pow(c, vec3(1.0 / 2.2)), 1.0);
    }`,
});

// ------------------------------------------------------------------------------------------------ glow sprites
let _glow: THREE.Texture | null = null;
export const glowTex = () => {
  if (_glow) return _glow;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.12, 'rgba(255,255,255,0.6)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.14)');
  gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _glow = new THREE.CanvasTexture(c); return _glow;
};
export const Glow: React.FC<{pos: THREE.Vector3; size: number; color: string; o: number; order?: number}> = ({pos, size, color, o, order = 50}) =>
  o > 0.002 ? (
    <sprite position={pos} scale={[size, size, 1]} renderOrder={order}>
      <spriteMaterial map={glowTex()} color={color} transparent opacity={o} depthWrite={false} depthTest blending={THREE.AdditiveBlending} toneMapped={false} />
    </sprite>) : null;

// ------------------------------------------------------------------------------------------------ a screen-width line
/** A line from A to B drawn at least `px` pixels wide (camera-facing strip): the stack seen from far away, the
 * Eiffel Tower's beacon beams. Width in pixels is uniform; the strip writes log depth. */
export const beamMat = (color: string, additive = true) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
  uniforms: {uA: {value: new THREE.Vector3()}, uB: {value: new THREE.Vector3()}, uPx: {value: 2}, uRes: {value: new THREE.Vector2(1080, 1920)},
    uViewRot: {value: new THREE.Matrix4()},
    uCol: {value: new THREE.Color(color)}, uO: {value: 1}, uFadeB: {value: 0}},
  vertexShader: LDV + `uniform vec3 uA; uniform vec3 uB; uniform float uPx; uniform vec2 uRes; uniform mat4 uViewRot; varying float vK; varying float vS;
    void main(){
      // uA, uB are camera-relative (float64 subtraction on the CPU); position.x in {0,1} picks the end, position.y the side
      vec4 a = projectionMatrix * uViewRot * vec4(uA, 1.0), b = projectionMatrix * uViewRot * vec4(uB, 1.0);
      // clip the segment where it crosses behind the camera (w must stay positive)
      float wn = max(1e-3, 2e-3 * max(abs(a.w), abs(b.w)));
      if (a.w < wn) a = mix(a, b, (wn - a.w) / (b.w - a.w));
      if (b.w < wn) b = mix(b, a, (wn - b.w) / (a.w - b.w));
      vec2 sa = a.xy / a.w * uRes * 0.5, sb = b.xy / b.w * uRes * 0.5;
      vec2 dir = normalize(sb - sa + 1e-6); vec2 nrm = vec2(-dir.y, dir.x);
      vec4 p = position.x < 0.5 ? a : b;
      p.xy += nrm * position.y * uPx / uRes * p.w * 2.0;
      gl_Position = p; vK = position.x; vS = position.y;
      #include <logdepthbuf_vertex>
    }`,
  fragmentShader: LDF + `uniform vec3 uCol; uniform float uO; uniform float uFadeB; varying float vK; varying float vS;
    void main(){
      #include <logdepthbuf_fragment>
      float edge = 1.0 - smoothstep(0.35, 1.0, abs(vS));
      float f = mix(1.0, smoothstep(0.0, 1.0, vK), uFadeB);
      gl_FragColor = vec4(uCol * edge * uO * f, edge * uO * f);
    }`,
});
const BEAM_GEO = (() => { const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, -1, 0, 1, 1, 0, 0, 1, 0]), 3)); return g; })();
export const Beam: React.FC<{mat: THREE.ShaderMaterial; a: THREE.Vector3; b: THREE.Vector3; cam: THREE.PerspectiveCamera; px: number; o: number; w: number; h: number; order?: number}> =
  ({mat, a, b, cam, px, o, w, h, order = 40}) => {
    mat.uniforms.uA.value.copy(a).sub(cam.position); mat.uniforms.uB.value.copy(b).sub(cam.position);
    mat.uniforms.uViewRot.value.copy(cam.matrixWorldInverse).setPosition(0, 0, 0);
    mat.uniforms.uPx.value = px; mat.uniforms.uO.value = o;
    mat.uniforms.uRes.value.set(w, h);
    return o > 0.002 ? <mesh geometry={BEAM_GEO} material={mat} frustumCulled={false} renderOrder={order} /> : null;
  };

// ------------------------------------------------------------------------------------------------ Paris
type Bld = {x: number; z: number; w: number; d: number; h: number};
const AVENUES: [number, number, number][] = [   // (angle, offset, half-width): straight avenues fanning from the Eiffel Tower
  [0.52, 0, 22], [1.05, 0, 20], [-0.35, 0, 20], [2.1, 0, 18], [1.57 + 0.52, 0, 16],
];
const inAvenue = (x: number, z: number) => AVENUES.some(([a, , hw]) => {
  const dx = x - EIFFEL.x, dz = z - EIFFEL.z;
  return Math.abs(-Math.sin(a) * dx + Math.cos(a) * dz) < hw && Math.hypot(dx, dz) > 420;
});
const CHAMP_A = Math.atan2(-EIFFEL.z, -EIFFEL.x);         // the park runs from the tower toward us
const inPark = (x: number, z: number) => {
  const dx = x - EIFFEL.x, dz = z - EIFFEL.z;
  const al = Math.cos(CHAMP_A) * dx + Math.sin(CHAMP_A) * dz, ac = -Math.sin(CHAMP_A) * dx + Math.cos(CHAMP_A) * dz;
  return (al > -260 && al < 880 && Math.abs(ac) < 160) || Math.hypot(dx, dz) < 170;
};
/** The Seine: a gentle curve behind the tower (as seen from us). Returns the signed distance to its centre line. */
const SEINE_A = CHAMP_A + Math.PI / 2;
export const seineD = (x: number, z: number) => {
  const dx = x - EIFFEL.x, dz = z - EIFFEL.z;
  const al = Math.cos(SEINE_A) * dx + Math.sin(SEINE_A) * dz, ac = -Math.sin(SEINE_A) * dx + Math.cos(SEINE_A) * dz;
  return ac - (-330 + 0.00012 * al * al);
};
const inSeine = (x: number, z: number) => Math.abs(seineD(x, z)) < 95;

export const CITY = (() => {
  const r = rng(1889);
  const out: Bld[] = [];
  const lamps: number[] = [];
  const PX = 92, PZ = 96, ST = 14;
  const R = 2900;
  for (let i = -Math.ceil(R / PX); i <= Math.ceil(R / PX); i++) for (let j = -Math.ceil(R / PZ); j <= Math.ceil(R / PZ); j++) {
    // irregular blocks: each one shrinks by its own amount (wider streets, little squares), some become plazas
    const own = i === 0 && j === 0;
    const jx0 = own ? 0 : r() * 10, jx1 = own ? 0 : r() * 10, jz0 = own ? 0 : r() * 10, jz1 = own ? 0 : r() * 10;
    const x0 = -39 + i * PX + jx0, z0 = -0.45 + j * PZ + jz0, x1 = -39 + i * PX + PX - ST - jx1, z1 = -0.45 + j * PZ + PZ - ST - jz1;
    if (!own && r() < 0.07) continue;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    if (Math.hypot(cx, cz) > R) continue;
    // street lamps along this block's two street sides
    for (let s = x0; s < x1 + ST; s += 26) { lamps.push(s, -GROUND + 7, z0 - 2.5); lamps.push(s + 13, -GROUND + 7, z0 - ST + 2.5); }
    for (let s = z0; s < z1 + ST; s += 26) { lamps.push(x0 - 2.5, -GROUND + 7, s); lamps.push(x0 - ST + 2.5, -GROUND + 7, s + 13); }
    // perimeter buildings, 16 m deep, around a courtyard
    const dep = 16;
    const side = (ax: number, az: number, bx: number, bz: number, nx: number, nz: number) => {
      const L = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / L, uz = (bz - az) / L;
      let s = 0;
      while (s < L - 4) {
        const w = Math.min(L - s, 11 + r() * 13);
        const mx = ax + ux * (s + w / 2) + nx * dep / 2, mz = az + uz * (s + w / 2) + nz * dep / 2;
        const h = 17 + r() * 4 + (r() < 0.08 ? 6 : 0);
        out.push({x: mx, z: mz, w: Math.abs(ux) > 0.5 ? w : dep, d: Math.abs(ux) > 0.5 ? dep : w, h});
        s += w;
      }
    };
    side(x0, z0, x1, z0, 0, 1); side(x0, z1, x1, z1, 0, -1);
    side(x0, z0 + dep, x0, z1 - dep, 1, 0); side(x1, z0 + dep, x1, z1 - dep, -1, 0);
  }
  // our building: the stack stands on its top floor, the window looking north (-z) over the street
  const kept = out.filter((b) => !(Math.abs(b.x) < 16 && b.z < 22 && b.z > -1) && !inAvenue(b.x, b.z) && !inPark(b.x, b.z) && !inSeine(b.x, b.z));
  kept.push({x: 0.5, z: 7.6, w: 17, d: 16.1, h: GROUND + ROOF});
  for (let k = 0; k < kept.length; k++) { const b = kept[k]; if (Math.abs(b.x) < 30 && b.z < -14 && b.z > -32) b.h = 20.4 + 0.6 * Math.sin(b.x); }
  kept.push({x: -12.5, z: 7.6, w: 9, d: 16.1, h: GROUND + ROOF - 1.2}, {x: 13.5, z: 7.6, w: 9, d: 16.1, h: GROUND + ROOF + 0.8});
  // avenue lamps
  AVENUES.forEach(([a, , hw]) => { for (let s = 420; s < 3000; s += 30) for (const sg of [-1, 1]) {
    const x = EIFFEL.x + Math.cos(a) * s - Math.sin(a) * sg * (hw - 3), z = EIFFEL.z + Math.sin(a) * s + Math.cos(a) * sg * (hw - 3);
    if (Math.hypot(x, z) < 2900) lamps.push(x, -GROUND + 8, z);
  } });
  return {blds: kept, lamps: new Float32Array(lamps.filter((_, i) => true))};
})();

export const buildingMat = () => new THREE.ShaderMaterial({
  uniforms: {uMoon: {value: new THREE.Vector3(0, 1, 0)}, uFogD: {value: 2500}, uFog: {value: new THREE.Vector3(0.006, 0.008, 0.016)}, uWin: {value: 1}},
  vertexShader: LDV + `attribute vec4 aB; varying vec3 vL; varying vec3 vN; varying vec4 vB; varying float vDist;
    void main(){
      vec4 lp = vec4(position * vec3(aB.x, aB.z, aB.y), 1.0);
      vL = lp.xyz; vB = aB; vN = normal;
      vec4 mv = modelViewMatrix * instanceMatrix * lp;
      vDist = length(mv.xyz);
      gl_Position = projectionMatrix * mv;
      #include <logdepthbuf_vertex>
    }`,
  fragmentShader: LDF + `uniform vec3 uMoon; uniform float uFogD; uniform vec3 uFog; uniform float uWin; varying vec3 vL; varying vec3 vN; varying vec4 vB; varying float vDist;
    float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
    void main(){
      #include <logdepthbuf_fragment>
      vec3 n = normalize(vN);
      float moon = max(dot(n, uMoon), 0.0);
      vec3 c;
      if (n.y > 0.5) {
        c = vec3(0.004, 0.0045, 0.006) + vec3(0.016, 0.018, 0.023) * moon;       // zinc roof
        float ch = step(0.92, h21(floor(vL.xz / 3.0) + vB.w));                     // chimney pots
        c += ch * vec3(0.006);
      } else {
        c = vec3(0.007, 0.0065, 0.006) + vec3(0.024, 0.022, 0.020) * moon;       // limestone at night
        float along = abs(n.x) > 0.5 ? vL.z : vL.x;
        vec2 cell = vec2(floor(along / 3.3), floor((vL.y - 3.5) / 3.1));
        vec2 f = vec2(fract(along / 3.3), fract((vL.y - 3.5) / 3.1));
        float win = step(0.28, f.x) * step(f.x, 0.72) * step(0.22, f.y) * step(f.y, 0.80) * step(3.5, vL.y) * step(vL.y, vB.z - 2.0);
        float rnd = h21(cell + vB.w * 17.0 + n.x * 3.0);
        float on = step(0.74, rnd);
        vec3 warm = mix(vec3(1.0, 0.62, 0.30), vec3(1.0, 0.80, 0.55), h21(cell + 3.1));
        c = mix(c, vec3(0.002, 0.0025, 0.004), win);
        c += win * on * warm * 0.85 * uWin;
        c += vec3(0.05, 0.028, 0.012) * smoothstep(9.0, 0.0, vL.y);              // street light wash on the ground floor
      }
      float fog = 1.0 - exp(-vDist / uFogD);
      c = mix(c, uFog, fog);
      gl_FragColor = vec4(pow(c, vec3(1.0 / 2.2)), 1.0);
    }`,
});

export const useCity = () => useMemo(() => {
  const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
  const n = CITY.blds.length;
  const aB = new Float32Array(n * 4);
  const mesh = new THREE.InstancedMesh(geo, buildingMat(), n);
  const m = new THREE.Matrix4();
  CITY.blds.forEach((b, i) => {
    m.makeTranslation(b.x, -GROUND, b.z); mesh.setMatrixAt(i, m);
    aB.set([b.w, b.d, b.h, i * 0.137], i * 4);
  });
  geo.setAttribute('aB', new THREE.InstancedBufferAttribute(aB, 4));
  mesh.frustumCulled = false;
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.BufferAttribute(CITY.lamps, 3));
  const lamps = new THREE.Points(lg, new THREE.PointsMaterial({map: glowTex(), color: '#ffa557', size: 16, sizeAttenuation: true, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.9}));
  lamps.frustumCulled = false;
  return {mesh, lamps};
}, []);

/** The ground out to 40 km: dark streets near us, then a city-light speckle that thins with distance (Earth's map
 * takes over beyond). The Seine is a dark band with a few broken reflections. */
export const groundMat = () => new THREE.ShaderMaterial({
  transparent: true, depthWrite: true,
  uniforms: {uFogD: {value: 2500}, uFog: {value: new THREE.Vector3(0.006, 0.008, 0.016)}, uE: {value: new THREE.Vector2(EIFFEL.x, EIFFEL.z)}},
  vertexShader: LDV + `varying vec2 vXZ; varying float vDist; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vXZ = w.xz;
    vec4 mv = modelViewMatrix * vec4(position, 1.0); vDist = length(mv.xyz); gl_Position = projectionMatrix * mv;
    #include <logdepthbuf_vertex>
  }`,
  fragmentShader: LDF + `uniform float uFogD; uniform vec3 uFog; uniform vec2 uE; varying vec2 vXZ; varying float vDist;
    float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
      return mix(mix(h21(i), h21(i + vec2(1,0)), f.x), mix(h21(i + vec2(0,1)), h21(i + vec2(1,1)), f.x), f.y); }
    void main(){
      #include <logdepthbuf_fragment>
      float r = length(vXZ);
      vec3 c = vec3(0.0035, 0.0033, 0.0038);
      // far city: lit street grid + speckle, density falling off with distance
      float far = smoothstep(2600.0, 3400.0, r);
      vec2 g = abs(fract(vXZ / vec2(92.0, 96.0)) - 0.5);
      float street = smoothstep(0.43, 0.49, max(g.x, g.y));
      float dens = (0.35 + 0.65 * vn(vXZ / 1800.0)) * exp(-r / 22000.0);
      float sp = step(0.86, h21(floor(vXZ / 14.0))) * (0.5 + 0.5 * h21(floor(vXZ / 14.0) + 3.0));
      float clump = smoothstep(0.35, 0.8, vn(vXZ / 700.0)) * (0.4 + 0.6 * vn(vXZ / 160.0));
      c += far * vec3(1.0, 0.6, 0.3) * (clump * 0.10 + sp * clump * 0.5) * dens;
      // near: a faint, uneven sodium wash (the lamps themselves draw the streets)
      c += (1.0 - far) * vec3(0.05, 0.026, 0.010) * (0.3 + 0.7 * vn(vXZ / 240.0)) * (0.5 + 0.5 * street);
      gl_FragColor = vec4(pow(mix(c, uFog, 1.0 - exp(-vDist / uFogD)), vec3(1.0 / 2.2)), 1.0 - smoothstep(6000.0, 12000.0, r));
    }`,
});

/** The Seine: dark water with streaks of reflected light. */
export const seineGeo = () => {
  const pts: number[] = []; const idx: number[] = [];
  const N = 120;
  for (let i = 0; i <= N; i++) {
    const al = -3200 + 6400 * i / N;
    const ac = -330 + 0.00012 * al * al;
    for (const s of [-1, 1]) {
      const a = ac + s * 85;
      const x = EIFFEL.x + Math.cos(SEINE_A) * al - Math.sin(SEINE_A) * a, z = EIFFEL.z + Math.sin(SEINE_A) * al + Math.cos(SEINE_A) * a;
      pts.push(x, -GROUND + 0.2, z);
    }
    if (i < N) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts), 3)); g.setIndex(idx);
  return g;
};

// ------------------------------------------------------------------------------------------------ the Eiffel Tower
/** 330 m of lattice drawn as lit lines (gold sodium lighting) plus lamp points; the rotating beacon is drawn by the shot. */
export const useEiffel = () => useMemo(() => {
  // half-width of the tower at height y (m): the four legs' curve, platforms at 57, 116 and 276 m
  const hw = (y: number) => y < 57 ? 62.5 - 27.5 * Math.pow(y / 57, 0.8) : y < 116 ? 35 - 15 * (y - 57) / 59 : y < 276 ? 20 * Math.pow(1 - (y - 116) / 160, 1.25) + 2.6 * (y - 116) / 160 : Math.max(0.4, 2.6 - 2.2 * (y - 276) / 48);
  const seg: number[] = [];
  const P = (x: number, y: number, z: number) => [x, y, z];
  const L = (a: number[], b: number[]) => seg.push(...a, ...b);
  const ys: number[] = []; for (let y = 0; y <= 300; y += y < 116 ? 7 : 9) ys.push(y);
  const ring = (y: number, w: number) => [P(-w, y, -w), P(w, y, -w), P(w, y, w), P(-w, y, w)];
  for (let i = 0; i + 1 < ys.length; i++) {
    const a = ring(ys[i], hw(ys[i])), b = ring(ys[i + 1], hw(ys[i + 1]));
    for (let k = 0; k < 4; k++) {
      L(a[k], b[k]);                                    // corner edges
      L(a[k], b[(k + 1) % 4]); L(a[(k + 1) % 4], b[k]); // X bracing on each face
      if (i % 2 === 0) L(a[k], a[(k + 1) % 4]);
    }
    // inner leg edges below the first platform (each leg is a tapering box)
    if (ys[i] < 57) {
      const inner = (y: number) => hw(y) - 26 * (1 - y / 57) - 6;
      const ia = ring(ys[i], inner(ys[i])), ib = ring(ys[i + 1], inner(ys[i + 1]));
      for (let k = 0; k < 4; k++) { L(ia[k], ib[k]); L(a[k], ia[k]); }
    }
  }
  // the arches between the legs
  for (let k = 0; k < 4; k++) {
    const ang = k * Math.PI / 2;
    for (let i = 0; i < 24; i++) {
      const u0 = i / 24, u1 = (i + 1) / 24;
      const arch = (u: number) => { const x = -36 + 72 * u, y = 39 * Math.sqrt(Math.max(0, 1 - (x / 37) ** 2)); return [x, y]; };
      const [x0, y0] = arch(u0), [x1, y1] = arch(u1), w0 = hw(y0), w1 = hw(y1);
      const rot = (x: number, y: number, w: number) => [Math.cos(ang) * x - Math.sin(ang) * w, y, Math.sin(ang) * x + Math.cos(ang) * w];
      L(rot(x0, y0, w0), rot(x1, y1, w1));
    }
  }
  // platforms (thicker: double rings) and the antenna
  for (const y of [57, 58.5, 116, 117.5, 276, 277]) { const r = ring(y, hw(y) + 1.5); for (let k = 0; k < 4; k++) L(r[k], r[(k + 1) % 4]); }
  L(P(0, 300, 0), P(0, 330, 0));
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(seg), 3));
  const lines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({color: '#ffb54d', transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false}));
  // lamps: along the edges, denser low down (the tower is lit from inside its lattice)
  const r = rng(1887); const lp: number[] = [];
  for (let i = 0; i < 5200; i++) {
    const y = 330 * Math.pow(r(), 1.35) * 0.92; const w = hw(y) * (0.82 + 0.18 * r());
    const side = Math.floor(r() * 4), s = (r() * 2 - 1) * w;
    const [x, z] = side === 0 ? [s, -w] : side === 1 ? [w, s] : side === 2 ? [s, w] : [-w, s];
    lp.push(x, y, z);
  }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(lp), 3));
  const pts = new THREE.Points(pg, new THREE.PointsMaterial({map: glowTex(), color: '#ffae45', size: 3.2, sizeAttenuation: true, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.75}));
  const grp = new THREE.Group(); grp.add(lines); grp.add(pts);
  grp.position.copy(EIFFEL); grp.rotation.y = -CHAMP_A + Math.PI / 4;
  grp.traverse((o) => { o.frustumCulled = false; });
  return grp;
}, []);

// ------------------------------------------------------------------------------------------------ clouds
/** A moonlit deck of billboard puffs, 1.6-2.8 km up, 30 km across, with gaps; a faint fog inside it is the shot's. */
export const cloudMat = (atlas: THREE.Texture) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false,
  uniforms: {uMap: {value: atlas}, uO: {value: 1}, uNear: {value: 150}, uMoonK: {value: 1}},
  vertexShader: LDV + `attribute vec3 aC; varying vec2 vUv; varying float vA; varying float vShade; uniform float uNear;
    void main(){
      vec4 mvC = modelViewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);
      float size = length(instanceMatrix[0].xyz);
      vec4 mv = mvC; mv.xy += position.xy * size;
      float d = length(mvC.xyz);
      vA = smoothstep(uNear * 0.4, uNear * 1.6, d) * aC.y;
      vShade = aC.z;
      float k = floor(aC.x * 4.0); vUv = (position.xy + 0.5) * 0.5 + vec2(mod(k, 2.0), floor(k / 2.0)) * 0.5;
      gl_Position = projectionMatrix * mv;
      #include <logdepthbuf_vertex>
    }`,
  fragmentShader: LDF + `uniform sampler2D uMap; uniform float uO; uniform float uMoonK; varying vec2 vUv; varying float vA; varying float vShade;
    void main(){
      #include <logdepthbuf_fragment>
      vec4 t = texture2D(uMap, vUv);
      vec3 c = pow(t.rgb, vec3(2.2)) * vec3(0.20, 0.23, 0.30) * (0.5 + 0.5 * vShade) * uMoonK;
      c += vec3(0.05, 0.03, 0.018) * (1.0 - vShade);       // city glow from below
      gl_FragColor = vec4(pow(c, vec3(1.0 / 2.2)), t.a * vA * uO);
    }`,
});

export const useClouds = (atlas: THREE.Texture | null) => useMemo(() => {
  if (!atlas) return null;
  const r = rng(2002);
  const N = 2600;
  const geo = new THREE.PlaneGeometry(1, 1);
  const aC = new Float32Array(N * 3);
  const mesh = new THREE.InstancedMesh(geo, cloudMat(atlas), N);
  const m = new THREE.Matrix4(); const q = new THREE.Quaternion(); const s = new THREE.Vector3(); const p = new THREE.Vector3();
  let i = 0;
  // cluster centres; puffs scattered around them, so the deck has real gaps; keep a hole around the column for the
  // first look down (the deck closes in with altitude anyway)
  while (i < N) {
    const cx = (r() * 2 - 1) * 16000, cz = (r() * 2 - 1) * 16000;
    const k = 6 + Math.floor(r() * 12);
    for (let j = 0; j < k && i < N; j++) {
      const x = cx + (r() * 2 - 1) * 900, z = cz + (r() * 2 - 1) * 900;
      const y = -GROUND + 1700 + r() * 900 + (Math.hypot(x, z) < 600 ? 300 : 0);
      const sz = 380 + r() * 700;
      p.set(x, y, z); s.set(sz, sz * 0.6, 1);
      m.compose(p, q, s); mesh.setMatrixAt(i, m);
      aC.set([r(), 0.55 + 0.45 * r(), Math.min(1, Math.max(0, (y + GROUND - 1700) / 900))], i * 3);
      i++;
    }
  }
  geo.setAttribute('aC', new THREE.InstancedBufferAttribute(aC, 3));
  mesh.frustumCulled = false;
  return mesh;
}, [atlas]);


/** The cloud deck as a layer of procedural cloud (fbm), seen from below as a dark ceiling with city glow and from above
 * as a moonlit sea with gaps over the lights. Two layers (2.2 and 2.65 km) give it depth. */
export const cloudDeckMat = (seed: number) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide,
  uniforms: {uO: {value: 1}, uAbove: {value: 1}, uSeed: {value: seed}, uMoon: {value: new THREE.Vector3(0, 1, 0)}, uCov: {value: 0.5}},
  vertexShader: LDV + `varying vec2 vXZ; varying float vDist; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vXZ = w.xz;
    vec4 mv = modelViewMatrix * vec4(position, 1.0); vDist = length(mv.xyz); gl_Position = projectionMatrix * mv;
    #include <logdepthbuf_vertex>
  }`,
  fragmentShader: LDF + `uniform float uO; uniform float uAbove; uniform float uSeed; uniform vec3 uMoon; uniform float uCov; varying vec2 vXZ; varying float vDist;
    float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
      return mix(mix(h21(i), h21(i + vec2(1,0)), f.x), mix(h21(i + vec2(0,1)), h21(i + vec2(1,1)), f.x), f.y); }
    float fbm(vec2 p){ float a = 0.5, s = 0.0; mat2 r = mat2(0.8, -0.6, 0.6, 0.8);
      for (int i = 0; i < 7; i++) { s += a * vn(p); p = r * p * 2.03 + 17.1; a *= 0.5; } return s; }
    void main(){
      #include <logdepthbuf_fragment>
      vec2 q = vXZ / 5200.0 + uSeed * 13.7;
      float big = fbm(q * 0.35);
      float n = fbm(q + vec2(big * 1.6));
      float cov = smoothstep(uCov, uCov + 0.11, n * 0.75 + big * 0.45);
      float detail = fbm(q * 6.0);
      float r = length(vXZ);
      float edge = 1.0 - smoothstep(140000.0, 260000.0, r);
      // pixels that cover a large area get the average (no shimmer from far away)
      float lump = fbm(q * 2.3 + 4.0);
      vec3 top = vec3(0.125, 0.140, 0.180) * (0.25 + 1.5 * pow(detail, 1.6) + 0.6 * lump) * (0.45 + 0.55 * cov);
      vec3 bottom = vec3(0.020, 0.016, 0.016) + vec3(0.05, 0.026, 0.012) * (0.6 + 0.4 * detail);   // city glow underneath
      vec3 c = mix(bottom, top, uAbove);
      gl_FragColor = vec4(pow(c, vec3(1.0 / 2.2)), cov * edge * uO * (0.82 + 0.18 * detail));
    }`,
});

// ------------------------------------------------------------------------------------------------ the Space Station + a jet
export const useISS = () => useMemo(() => {
  const g = new THREE.Group();
  const body = new THREE.MeshStandardMaterial({color: '#c9ccd2', roughness: 0.5, metalness: 0.3});
  const panel = new THREE.MeshStandardMaterial({color: '#7a5a2a', roughness: 0.35, metalness: 0.6, emissive: '#2a1d0c', emissiveIntensity: 0.4});
  const rad = new THREE.MeshStandardMaterial({color: '#e8eaee', roughness: 0.7});
  const box = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number) => {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); g.add(o); };
  box(109, 2.5, 2.5, body, 0, 0, 0);                                         // truss
  for (const x of [-48, -34, 34, 48]) for (const s of [-1, 1]) box(12, 0.2, 35, panel, x, 0, s * 19);   // solar wings
  for (const x of [-14, 14]) box(3, 0.15, 13, rad, x, 0, 9);                // radiators
  const cyl = new THREE.CylinderGeometry(2.1, 2.1, 1, 16);
  for (const [z, L] of [[-8, 14], [8, 18], [24, 10], [-22, 12]] as [number, number][]) {
    const o = new THREE.Mesh(cyl, body); o.scale.set(1, L, 1); o.rotation.x = Math.PI / 2; o.position.set(0, -2.5, z); g.add(o);
  }
  const o2 = new THREE.Mesh(cyl, body); o2.scale.set(1, 16, 1); o2.rotation.z = Math.PI / 2; o2.position.set(0, -2.5, 8); g.add(o2);
  g.traverse((o) => { o.frustumCulled = false; });
  return g;
}, []);

// ------------------------------------------------------------------------------------------------ helpers
export const ldMaterialStd = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);

/** Per-frame camera: position, look direction and fov; near/far scaled to the nearest thing that matters. */
export const RigPF: React.FC<{pos: THREE.Vector3; look: THREE.Vector3; fov: number; near: number; roll?: number; onCam?: (c: THREE.PerspectiveCamera) => void}> =
  ({pos, look, fov, near, roll = 0, onCam}) => {
    const {camera} = useThree();
    const c = camera as THREE.PerspectiveCamera;
    c.fov = fov; c.near = near; c.far = 3e9;
    c.position.copy(pos); c.up.set(Math.sin(roll), Math.cos(roll), 0); c.lookAt(look); c.updateProjectionMatrix(); c.updateMatrixWorld();
    if (onCam) onCam(c);
    return null;
  };
