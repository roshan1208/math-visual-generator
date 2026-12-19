/** water_ball reel hero (vertical 1080x1920): "All of Earth's water: bigger than the Moon?" (REELS_PLANS #28).
 * A true-scale Earth (radius 1 = 6,371 km; no vertical stretch anywhere) whose sea level falls on the beats, from NOAA
 * ETOPO 2022 (reels/water_ball/bake.py -> wb_elev.bin + data/water_ball.json): -100 m, -1 km, -3 km, then the last
 * basins. The drained water rises in streams into one ball whose diameter is the drained volume's (the baked table);
 * the Moon (3,474.8 km) sits at the same depth so the two always compare at true scale, and slides in beside the ball
 * for the payoff. Then the fresh-water ball (273 km) and the lakes-and-rivers bead (56 km).
 * Times come from shots.json events (vars). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Cam, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Flash, Glow} from './sunlight_age_common';
import WB from './data/water_ball.json';

const C = {BG: '#02060D', INK: '#EEF7FF', DIM: '#8EA3B5', AQUA: '#4FE3F0', MOON: '#D9D4CC'};
const FONT = "'Trebuchet MS', 'Segoe UI', sans-serif";
const RE = 6371.0;                                    // km per world unit (Earth radius = 1)
const R_MOON = WB.moon_km / 2 / RE;
const D_ALL = 1385;                                   // USGS "about 1,385 km" (computed 1,383 from 1.386 billion km^3)
const D_OCEAN = WB.etopo_ocean_ball_km;
const D_FRESH = WB.usgs_ball_km.fresh, D_LAKES = WB.usgs_ball_km.lakes_rivers;
const DH = 1920;
const O = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0);
const SUN = new THREE.Vector3(-0.80, 0.34, 0.50).normalize();
const PAC = {lon: -158, lat: 8};                      // the point of the Pacific facing the camera at frame 0

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const backOut = (x: number) => { const t = clamp01(x), c = 1.6, y = t - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/** Ball diameter (km) when the sea stands at s metres (<= 0), from the baked hypsometry. */
const ballAt = (s: number) => {
  const S = WB.s_tab, B = WB.ball_tab_km;
  if (s >= 0) return 0;
  for (let i = 1; i < S.length; i++) if (S[i] <= s) { const k = (s - S[i - 1]) / (S[i] - S[i - 1]); return lerp(B[i - 1], B[i], k); }
  return B[B.length - 1];
};

// ---------- camera ----------
const frame = (target: THREE.Vector3, azDeg: number, elDeg: number, ppu: number, fov: number, sx: number, sy: number): Cam => {
  const az = azDeg * Math.PI / 180, el = elDeg * Math.PI / 180;
  const d = (DH / 2) / (ppu * Math.tan(fov * Math.PI / 360));
  const back = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  const fwd = back.clone().negate();
  const right = fwd.clone().cross(UP).normalize(), up = right.clone().cross(fwd).normalize();
  const look = target.clone().add(right.multiplyScalar(-(sx - 540) / ppu)).add(up.multiplyScalar((sy - 960) / ppu));
  return {pos: look.clone().add(back.multiplyScalar(d)), look, fov};
};
const mixLog = (a: Cam, b: Cam, k: number): Cam => {
  if (k <= 0) return a; if (k >= 1) return b;
  const look = a.look.clone().lerp(b.look, k);
  const da = a.pos.clone().sub(a.look), db = b.pos.clone().sub(b.look);
  const dist = Math.exp(lerp(Math.log(da.length()), Math.log(db.length()), k));
  const dir = da.normalize().lerp(db.normalize(), k).normalize();
  return {pos: look.clone().add(dir.multiplyScalar(dist)), look, fov: lerp(a.fov, b.fov, k)};
};
const shake = (c: Cam, t: number, t0: number, amp: number): Cam => {
  const k = t - t0; if (k < 0 || k > 0.8) return c;
  const d = c.pos.distanceTo(c.look), a = amp * d * 0.0035 * Math.exp(-k * 6) * Math.sin(k * 55);
  const v = new THREE.Vector3(a, a * 0.6, 0);
  return {pos: c.pos.clone().add(v), look: c.look.clone().add(v), fov: c.fov};
};
const Rig: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = cam.fov; c.near = 0.02; c.far = 200;
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
const Bg: React.FC = () => { const {scene} = useThree(); scene.background = new THREE.Color(C.BG); return null; };

// ---------- layout (world units; everything the ball/Moon compare sits at z = 0, the Earth's centre depth) ----------
const EARTH_SC = {x: 540, y: 1090, ppu: 330};        // frame 0: Earth centre on screen, design px per unit
const BALL = new THREE.Vector3((360 - 540) / 330, (1090 - 600) / 330, 0);
const MOON0 = new THREE.Vector3((770 - 540) / 330, (1090 - 615) / 330, 0);

// ---------- assets ----------
const useTex = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; setTex(t); },
      undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
let _elev: THREE.DataTexture | null = null;
const useElev = () => {
  const [d, setD] = React.useState<THREE.DataTexture | null>(_elev);
  const [h] = React.useState(() => (_elev ? null : delayRender('etopo')));
  React.useEffect(() => {
    if (_elev) return;
    fetch(staticFile(WB.elev.file)).then((r) => r.arrayBuffer()).then((b) => {
      const tx = new THREE.DataTexture(new Uint16Array(b), WB.elev.w, WB.elev.h, THREE.RedFormat, THREE.HalfFloatType);
      tx.magFilter = THREE.LinearFilter; tx.minFilter = THREE.LinearFilter; tx.wrapS = THREE.RepeatWrapping; tx.needsUpdate = true;
      _elev = tx; setD(tx);
    }).catch((e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (d && h !== null) continueRender(h); }, [d, h]);
  return d;
};

// ---------- Earth: Blue Marble land + ETOPO sea level ----------
const earthMat = () => new THREE.ShaderMaterial({
  uniforms: {uDay: {value: null}, uElev: {value: null}, uSea: {value: 0}, uSun: {value: SUN.clone()}, uCam: {value: new THREE.Vector3()},
    uTx: {value: new THREE.Vector2(1 / WB.elev.w, 1 / WB.elev.h)}, uWet: {value: 0}},
  vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vW;
    void main(){ vUv = uv; vN = normalize(mat3(modelMatrix)*position); vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz;
      gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform sampler2D uDay; uniform sampler2D uElev; uniform float uSea; uniform vec3 uSun; uniform vec3 uCam; uniform vec2 uTx;
    uniform float uWet;
    varying vec2 vUv; varying vec3 vN; varying vec3 vW;
    float H(vec2 uv){ return texture2D(uElev, vec2(uv.x, 1.0 - uv.y)).r; }
    void main(){
      vec3 N = normalize(vN);
      float lat = (vUv.y - 0.5) * 3.14159265;
      float h = H(vUv);
      // true-scale slope: metres of rise per metre along the ground (texel = 2 pi R / W east, pi R / H north)
      float hE = H(vUv + vec2(uTx.x, 0.0)), hW = H(vUv - vec2(uTx.x, 0.0));
      float hN = H(vUv + vec2(0.0, uTx.y)), hS = H(vUv - vec2(0.0, uTx.y));
      float dx = 6371000.0 * 6.2831853 * uTx.x * max(cos(lat), 0.05), dy = 6371000.0 * 3.14159265 * uTx.y;
      vec3 east = normalize(cross(vec3(0.0, 1.0, 0.0), N)); vec3 north = cross(N, east);
      vec3 Nr = normalize(N - east * (hE - hW) / (2.0 * dx) - north * (hN - hS) / (2.0 * dy));
      vec3 V = normalize(uCam - vW), L = normalize(uSun);
      float ndl = dot(N, L), lamb = max(dot(Nr, L), 0.0);
      float day = smoothstep(-0.08, 0.12, ndl);
      vec3 land = texture2D(uDay, vUv).rgb;
      vec3 col;
      float depth = uSea - h;                         // metres of water above the floor here
      if (h >= 0.0) {
        col = land * (0.06 + 1.05 * lamb);
      } else {
        // exposed seafloor: shelf sand -> slope -> abyssal clay; the real relief shades it (low sun, true slope)
        float d = clamp(-h / 6500.0, 0.0, 1.0);
        vec3 shelf = vec3(0.50, 0.40, 0.28), slope = vec3(0.30, 0.24, 0.19), abyss = vec3(0.13, 0.115, 0.11), trench = vec3(0.035, 0.032, 0.04);
        vec3 fl = d < 0.03 ? mix(shelf, slope, d / 0.03) : d < 0.6 ? mix(slope, abyss, (d - 0.03) / 0.57) : mix(abyss, trench, (d - 0.6) / 0.4);
        // just-drained ground stays dark and glossy for a moment (wet), then dries to its colour
        float wet = uWet * (1.0 - smoothstep(0.0, 900.0, -depth));
        fl *= mix(1.0, 0.55, wet);
        col = fl * (0.04 + 1.15 * pow(lamb, 1.4));
        if (depth > 0.0) {
          // water: turquoise over shallows, deep blue over the abyss; the floor shows through the first ~60 m
          float k = 1.0 - exp(-depth / 260.0);
          vec3 shallow = vec3(0.12, 0.58, 0.68), deep = vec3(0.02, 0.11, 0.29);
          vec3 w = mix(shallow, deep, k);
          vec3 through = col * exp(-depth / 25.0);
          float sun = max(ndl, 0.0);
          vec3 wc = w * (0.05 + 0.95 * pow(sun, 0.8)) + through;
          // sun glitter (GGX, rough sea) + sky fresnel
          vec3 Hh = normalize(L + V); float nh = max(dot(N, Hh), 0.0); float a = 0.11; float a2 = a * a;
          float dd = nh * nh * (a2 - 1.0) + 1.0; float ggx = a2 / (3.14159 * dd * dd);
          float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
          wc += vec3(1.0, 0.95, 0.86) * ggx * 0.11 * day * fres * 9.0;
          wc += vec3(0.25, 0.45, 0.75) * fres * 0.25 * day;
          // a pale shoreline where the water is only a few metres deep
          float edge = (1.0 - smoothstep(0.0, 18.0, depth)) * smoothstep(-1.0, 0.0, -h - 1.0) * step(uSea, -1.0);
          col = mix(wc, vec3(0.75, 0.88, 0.92) * (0.1 + lamb), edge * 0.55);
        }
        // the dry glint off still-wet ground
        if (depth <= 0.0 && uWet > 0.0) {
          vec3 Hh = normalize(L + V); float g = pow(max(dot(Nr, Hh), 0.0), 60.0);
          col += vec3(0.9, 0.95, 1.0) * g * 0.25 * (1.0 - smoothstep(0.0, 900.0, -depth)) * uWet * day;
        }
      }
      col *= mix(0.012, 1.0, day);
      // atmosphere haze at the limb (day side)
      float rim = pow(1.0 - max(dot(N, V), 0.0), 3.0);
      col += vec3(0.30, 0.55, 1.0) * rim * 0.55 * smoothstep(-0.2, 0.4, ndl);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});

const atmoMat = () => new THREE.ShaderMaterial({
  uniforms: {uSun: {value: SUN.clone()}, uCam: {value: new THREE.Vector3()}},
  vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN = normalize(mat3(modelMatrix)*normal); vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz;
    gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform vec3 uSun; uniform vec3 uCam; varying vec3 vN; varying vec3 vW;
    void main(){ vec3 V = normalize(uCam - vW); float f = 1.0 - abs(dot(normalize(vN), V));
      float lit = smoothstep(-0.35, 0.45, dot(normalize(vW), normalize(uSun)));
      float a = pow(f, 5.0) * 1.1 * lit; gl_FragColor = vec4(vec3(0.35, 0.62, 1.0) * a, a);
      #include <colorspace_fragment>
    }`,
  side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
});

// ---------- the water ball: deep clear water lit by one sun (forward scatter, Earthshine, glints) ----------
const ballMat = () => new THREE.ShaderMaterial({
  uniforms: {uSun: {value: SUN.clone()}, uCam: {value: new THREE.Vector3()}, uT: {value: 0}, uC: {value: new THREE.Vector3()}, uO: {value: 1}},
  vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN = normalize(mat3(modelMatrix)*normal); vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz;
    gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform vec3 uSun; uniform vec3 uCam; uniform float uT; uniform vec3 uC; uniform float uO; varying vec3 vN; varying vec3 vW;
    void main(){
      vec3 N = normalize(vN), V = normalize(uCam - vW), L = normalize(uSun);
      float nv = max(dot(N, V), 0.0), nl = dot(N, L);
      // refracted path length through the ball (thick in the middle): Beer-Lambert in deep-water blue
      float thick = nv;
      vec3 body = mix(vec3(0.015, 0.13, 0.30), vec3(0.002, 0.018, 0.06), pow(thick, 0.7));
      // light scattered inside: brightest on the sunward side and in a caustic crescent opposite the sun
      vec3 Ls = normalize(L);
      float lit = smoothstep(-0.3, 0.9, nl);
      vec3 inner = vec3(0.06, 0.42, 0.62) * lit * (0.32 - 0.26 * thick);
      float caustic = pow(max(dot(-N, Ls) * 0.5 + 0.5, 0.0), 6.0) * pow(1.0 - nv, 1.5);
      vec3 col = body + inner + vec3(0.35, 0.95, 1.0) * caustic * 1.6;
      // Earthshine from below (the planet is under the ball)
      col += vec3(0.05, 0.12, 0.22) * smoothstep(0.0, 1.0, -N.y);
      // surface: fresnel reflection of black space + a hard sun glint + a soft sheen
      vec3 Hh = normalize(L + V); float nh = max(dot(N, Hh), 0.0);
      float fres = 0.02 + 0.98 * pow(1.0 - nv, 5.0);
      col += vec3(1.0, 0.97, 0.9) * (pow(nh, 900.0) * 9.0 + pow(nh, 90.0) * 0.6) * step(0.0, nl);
      col += vec3(0.45, 0.85, 1.0) * fres * 0.8 * smoothstep(-0.5, 0.6, nl);
      gl_FragColor = vec4(col, uO);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  transparent: true,
});

// ---------- the reel ----------
export const WaterBallReel: React.FC<HeroCtx> = ({p: props, t, k, vars: v}) => {
  const W = props.width, H = props.height;
  const day = useTex('gtr_earth.jpg');
  const moonTex = useTex('pf_moon.jpg');
  const elev = useElev();
  const earth = React.useMemo(earthMat, []);
  const atmo = React.useMemo(atmoMat, []);
  const balls = React.useMemo(() => [ballMat(), ballMat(), ballMat()], []);
  const sphere = React.useMemo(() => new THREE.SphereGeometry(1, 384, 192), []);
  const ballGeo = React.useMemo(() => new THREE.SphereGeometry(1, 128, 96), []);
  const stars = React.useMemo(() => {
    const n = 1400, pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const z = hash(i * 3.1) * 2 - 1, a = hash(i * 7.7) * Math.PI * 2, r = Math.sqrt(1 - z * z);
      pos.set([r * Math.cos(a) * 80, z * 80, r * Math.sin(a) * 80], i * 3);
      const b = 0.25 + 0.75 * Math.pow(hash(i * 1.3), 4); col.set([b * 0.92, b * 0.96, b], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  const dur = v.dur;
  // the rewind (loop): everything flows back to frame 0; ease-in so the seam carries the opening's motion
  const ux = clamp01((t - v.loop) / (dur - 1 / 60 - v.loop)), uR = smoother(ux);   // lands exactly on frame 0 at the last frame
  const keep = 1 - smooth((t - v.loop) / 0.3);                        // labels leave as the rewind starts

  // ---- sea level: eased drops on the beats; the last basins empty with a slow start ----
  const drop = (t0: number, d: number) => smoother((t - t0) / d);
  const sea0 = t < v.drain1 ? 0
    : -100 * drop(v.drain1, 1.3) - 900 * drop(v.drain2, 1.5) - 2000 * drop(v.drain3, 1.6)
      - 8000 * Math.pow(clamp01((t - v.empty) / (v.close - v.empty)), 1.7);
  const sea = lerp(sea0, 0, Math.pow(uR, 0.6));
  const wet = 1;
  // ball diameter: follows the drained water a little late (the streams take time to arrive), then the rest of
  // Earth's water (ice, groundwater, lakes, air) tops it up to 1,385 km
  const lagS = t < v.drain1 ? 0 : -100 * drop(v.drain1 + 0.25, 1.4) - 900 * drop(v.drain2 + 0.25, 1.6) - 2000 * drop(v.drain3 + 0.25, 1.7)
    - 8000 * Math.pow(clamp01((t - v.empty - 0.2) / (v.close - v.empty)), 1.7);
  const seedD = 140 * smooth((t - v.lift) / 0.8);                     // the first water arriving (before the level visibly moves)
  let dBall = Math.max(seedD * (1 - smooth((t - v.drain1 - 0.6) / 0.6)), ballAt(lagS));
  if (t >= v.close) dBall = D_OCEAN;
  dBall = lerp(dBall, D_ALL, smoother((t - v.rest) / 1.0));
  dBall *= 1 - Math.pow(uR, 0.7);
  const rBall = dBall / 2 / RE;

  // wobble: each feed and the gulp shake the ball (an ellipsoid ringing down)
  const wob = (t0: number, a: number) => { const q = t - t0; return q < 0 ? 0 : a * Math.exp(-q * 3.2) * Math.sin(q * 15); };
  const w = wob(v.drain1 + 0.4, 0.05) + wob(v.drain2 + 0.4, 0.045) + wob(v.drain3 + 0.4, 0.04) + wob(v.close, 0.1) + wob(v.rest + 0.3, 0.03)
    + 0.012 * Math.sin(t * 4.1) * smooth((t - v.drain1) / 1) * (1 - smooth((t - v.moon) / 1.5));

  // ---- the Moon: at the ball's depth; slides in beside it for the payoff ----
  const slideK = smoother((t - v.slide) / (v.moon - v.slide));
  const moonEnd = new THREE.Vector3(BALL.x + D_ALL / 2 / RE + 0.05 + R_MOON, BALL.y + 0.0, 0);
  const moonPos = MOON0.clone().lerp(moonEnd, slideK);
  moonPos.y += Math.sin(Math.PI * slideK) * 0.05;
  moonPos.lerp(MOON0, uR);

  // ---- the small balls (after the payoff hold) ----
  const freshK = backOut((t - v.fresh) / 0.55) * (1 - uR), lakesK = backOut((t - v.lakes) / 0.5) * (1 - uR);
  const rF = D_FRESH / 2 / RE, rL = D_LAKES / 2 / RE;
  const freshPos = new THREE.Vector3(BALL.x - 0.02, BALL.y - D_ALL / 2 / RE - 0.055 - rF, 0.0);
  const lakesPos = new THREE.Vector3(freshPos.x, freshPos.y - 0.115, 0.0);

  // ---- camera ----
  const k0 = 1 - Math.pow(1 - clamp01(t / 2.4), 3);
  const C0 = frame(O, 90, 6, EARTH_SC.ppu, 30, EARTH_SC.x, EARTH_SC.y);
  // opening: 15% closer, pivoting on the ball/Moon line (y 600) so the text and the Moon hold still while the Earth eases back
  const PIV = MOON0.clone();
  const pivS = {x: 540 + MOON0.x * EARTH_SC.ppu, y: EARTH_SC.y - MOON0.y * EARTH_SC.ppu};
  const CAM0 = frame(PIV, 90, 6, EARTH_SC.ppu * 1.3, 30, pivS.x, pivS.y);
  let cam = mixLog(CAM0, C0, k0);
  cam = mixLog(cam, frame(O, 92, 7, EARTH_SC.ppu * 1.04, 30, EARTH_SC.x, EARTH_SC.y), smooth((t - 3) / (v.slide - 3)));
  const pairC = new THREE.Vector3((BALL.x - D_ALL / 2 / RE + moonEnd.x + R_MOON) / 2, BALL.y, 0);
  const PAY = frame(pairC, 90, 4, 960, 30, 520, 880);
  cam = mixLog(cam, PAY, smoother((t - v.slide) / (v.moon - v.slide + 0.25)));
  const SMALL = frame(new THREE.Vector3(BALL.x, BALL.y - 0.1, 0), 90, 4, 1180, 30, 660, 860);
  cam = mixLog(cam, SMALL, smoother((t - v.fresh + 0.3) / 1.4));
  cam = mixLog(cam, frame(new THREE.Vector3(BALL.x, BALL.y - 0.1, 0), 90, 4, 1250, 30, 660, 860), smooth((t - v.lakes) / (dur - v.lakes)));
  cam = shake(cam, t, v.close, 1.0);
  cam = shake(cam, t, v.moon, 1.6);
  cam = mixLog(cam, CAM0, uR);
  const camD = cam.pos.distanceTo(cam.look);
  const ppu = (DH / 2) / (camD * Math.tan(cam.fov * Math.PI / 360));

  // ---- Earth orientation: the Pacific faces the camera, turning slowly (time-lapse) ----
  const spinAt = (q: number) => -(PAC.lon + 90) - 9 + 9 * (1 - Math.exp(-q / 0.55)) + 2.2 * q;
  const spin = lerp(spinAt(t), spinAt(0), uR) * Math.PI / 180;
  const tilt = (PAC.lat) * Math.PI / 180;
  earth.uniforms.uDay.value = day; earth.uniforms.uElev.value = elev; earth.uniforms.uSea.value = sea; earth.uniforms.uWet.value = wet;
  earth.uniforms.uCam.value.copy(cam.pos); atmo.uniforms.uCam.value.copy(cam.pos);
  for (const b of balls) { b.uniforms.uCam.value.copy(cam.pos); b.uniforms.uT.value = t; }

  // ---- streams: water lifting off the drained seas into the ball ----
  const streams = React.useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(1600 * 3), 3));
    g.setAttribute('alpha', new THREE.BufferAttribute(new Float32Array(1600), 1));
    const m = new THREE.ShaderMaterial({
      uniforms: {uPx: {value: 1}},
      vertexShader: `attribute float alpha; varying float vA; uniform float uPx;
        void main(){ vA = alpha; vec4 mv = modelViewMatrix*vec4(position,1.0); gl_Position = projectionMatrix*mv; gl_PointSize = uPx * (0.6 + 0.8 * alpha); }`,
      fragmentShader: `varying float vA; void main(){ vec2 d = gl_PointCoord - 0.5; float r = length(d); if (r > 0.5) discard;
        float a = smoothstep(0.5, 0.0, r) * vA; gl_FragColor = vec4(vec3(0.6, 0.95, 1.0) * a * 1.6, a); }`,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    });
    return {g, m};
  }, []);
  const flowO = t > v.loop ? Math.sin(Math.PI * ux) : clamp01(smooth((t - v.lift) / 0.4) * (1 - smooth((t - v.close - 0.2) / 0.5)) + 0.6 * Math.exp(-Math.max(0, t - v.rest) * 2.5) * (t > v.rest ? 1 : 0));
  {
    const P = streams.g.getAttribute('position') as THREE.BufferAttribute, A = streams.g.getAttribute('alpha') as THREE.BufferAttribute;
    const rot = new THREE.Euler(tilt, spin, 0, 'YXZ');
    const q = new THREE.Quaternion().setFromEuler(rot);
    const src = WB.src as number[][];
    const camDir = cam.pos.clone().normalize();
    let n = 0;
    for (let i = 0; i < src.length && n < 1600; i++) {
      const [la, lo, hh] = src[i];
      if (hh > sea + 30 && t > v.drain1) continue;                         // dry here now: no more water rises from it
      const phi = (lo + 180) * Math.PI / 180, th = (90 - la) * Math.PI / 180;
      const p = new THREE.Vector3(-Math.cos(phi) * Math.sin(th), Math.cos(th), Math.sin(phi) * Math.sin(th)).applyQuaternion(q);
      if (p.dot(camDir) < 0.15) continue;                                  // far side
      const per = 1.3 + 0.7 * hash(i * 1.7), f0 = ((t - v.lift) / per + hash(i * 3.3)) % 1;
      const f = t > v.loop ? 1 - (((t - v.loop) / (0.5 * per) + hash(i * 3.3)) % 1) : f0;     // rewind: ball -> sea
      if (t < v.lift) continue;
      const mid = p.clone().multiplyScalar(1.35).add(BALL.clone().multiplyScalar(0.25)).add(new THREE.Vector3(0, 0.35, 0));
      const e = f * f * (3 - 2 * f);
      const a1 = p.clone().lerp(mid, e), a2 = mid.clone().lerp(BALL, e), pt = a1.lerp(a2, e);
      if (pt.distanceTo(BALL) < rBall * 0.95) continue;
      P.setXYZ(n, pt.x, pt.y, pt.z); A.setX(n, flowO * Math.sin(Math.PI * Math.min(1, f * 1.15)) * (0.5 + 0.5 * hash(i * 9.1))); n++;
    }
    streams.g.setDrawRange(0, n); P.needsUpdate = true; A.needsUpdate = true;
    streams.m.uniforms.uPx.value = 6.5 * k * Math.sqrt(ppu / 330);
  }

  if (!day || !moonTex || !elev) return null;

  // ---- 2D anchors ----
  const pt = (p: THREE.Vector3) => project(p, cam, W, H);
  const ballP = pt(BALL), moonP = pt(moonPos), freshP = pt(freshPos), lakesP = pt(lakesPos);
  const rPx = rBall * ppu * k;
  const edgeO = clamp01((ppu - 470) / 250);
  const ballLabO = smooth((t - v.drain1 - 0.3) / 0.3) * (1 - smooth((t - v.slide) / 0.3)) ;
  const ballDisp = t < v.drain1 ? 0 : dBall;
  const seaO = smooth((t - v.drain1) / 0.3) * (1 - smooth((t - v.slide) / 0.35));
  const moonLabO = smooth((t - v.moon - 0.15) / 0.3) * keep;
  const payLabO = smooth((t - v.moon) / 0.25) * keep;
  const slam = t >= v.moon ? 1 + 0.25 * Math.exp(-(t - v.moon) * 8) : 1;
  const stepSlam = (t0: number) => (t >= t0 ? 0.14 * Math.exp(-(t - t0) * 9) : 0);
  const seaSlam = 1 + stepSlam(v.drain1) + stepSlam(v.drain2) + stepSlam(v.drain3) + stepSlam(v.close);
  const seaTxt = t < v.empty + 0.2 ? `${sea < -0.5 ? '−' : ''}${fmt(-sea)} m` : t < v.close ? `${sea < -0.5 ? '−' : ''}${fmt(-sea)} m` : 'EMPTY';

  return (
    <AbsoluteFill style={{background: C.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.14}}>
        <Bg />
        <Rig cam={cam} />
        <points geometry={stars}>
          <pointsMaterial size={1.6} sizeAttenuation={false} vertexColors transparent opacity={0.75} depthWrite={false} toneMapped={false} />
        </points>
        <directionalLight position={SUN.clone().multiplyScalar(50)} intensity={3.4} color="#fff3e2" />
        <ambientLight intensity={0.015} />
        {/* Earth */}
        <group rotation={[tilt, spin, 0, 'YXZ']}>
          <mesh geometry={sphere} material={earth} />
        </group>
        <mesh geometry={sphere} material={atmo} scale={1.03} />
        {/* the Moon: true size (3,474.8 km) */}
        <mesh position={moonPos} scale={R_MOON} rotation={[0.1, -1.9 + 0.02 * t, 0]}>
          <sphereGeometry args={[1, 128, 96]} />
          <meshStandardMaterial map={moonTex} roughness={1} metalness={0} />
        </mesh>
        {/* streams + the ball */}
        <points geometry={streams.g} material={streams.m} />
        {rBall > 0.0005 && <mesh geometry={ballGeo} material={balls[0]} position={BALL} scale={[rBall * (1 + w), rBall * (1 - w), rBall * (1 + 0.5 * w)]} renderOrder={3} />}
        {t > v.fresh && <mesh geometry={ballGeo} material={balls[1]} position={freshPos} scale={rF * Math.max(0.001, freshK)} renderOrder={3} />}
        {t > v.lakes && <mesh geometry={ballGeo} material={balls[2]} position={lakesPos} scale={rL * Math.max(0.001, lakesK)} renderOrder={3} />}
        {t > v.lakes && <Glow pos={lakesPos} scale={rL * 9} color="#7fefff" o={0.6 * smooth((t - v.lakes) / 0.3)} order={6} />}
      </ThreeCanvas>

      {/* ball readout: its diameter, pinned beside it */}
      {ballLabO > 0.01 && ballDisp > 0 && (
        <div style={{position: 'absolute', left: ballP.x + rPx + 26 * k, top: ballP.y, transform: 'translateY(-50%)', opacity: ballLabO, fontFamily: FONT,
          textShadow: '0 0 16px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>
          <div style={{fontSize: 42 * k, letterSpacing: 2 * k, color: C.DIM}}>WATER BALL</div>
          <div style={{fontSize: 56 * k, fontWeight: 700, color: C.AQUA, fontVariantNumeric: 'tabular-nums'}}>{fmt(ballDisp)} km</div>
        </div>
      )}
      {/* sea-level readout */}
      {seaO > 0.01 && (
        <div style={{position: 'absolute', left: 90 * k, width: 760 * k, top: 1368 * k, textAlign: 'center', opacity: seaO, fontFamily: FONT, textShadow: '0 3px 18px rgba(0,0,0,0.95)'}}>
          <div style={{fontSize: 42 * k, letterSpacing: 4 * k, color: C.DIM}}>SEA LEVEL</div>
          <div style={{fontSize: 78 * k, fontWeight: 700, color: C.INK, lineHeight: 1.05, transform: `scale(${seaSlam})`, fontVariantNumeric: 'tabular-nums'}}>{seaTxt}</div>
        </div>
      )}
      {/* payoff labels */}
      {moonLabO > 0.01 && (
        <div style={{position: 'absolute', left: moonP.x, top: moonP.y + R_MOON * ppu * k + 22 * k, transform: 'translateX(-50%)', opacity: moonLabO * (1 - smooth((t - v.fresh + 0.2) / 0.4)),
          fontFamily: FONT, fontSize: 44 * k, letterSpacing: 3 * k, color: C.MOON, textShadow: '0 0 16px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>MOON · 3,475 km</div>
      )}
      {payLabO > 0.01 && (
        <div style={{position: 'absolute', left: ballP.x, top: ballP.y - rPx - 70 * k, transform: `translate(-50%,-50%) scale(${slam})`, opacity: payLabO,
          fontFamily: FONT, fontSize: 60 * k, fontWeight: 700, color: C.AQUA, textShadow: '0 0 18px rgba(0,0,0,0.95), 0 0 30px rgba(79,227,240,0.35)', whiteSpace: 'nowrap'}}>
          {fmt(D_ALL)} km</div>
      )}
      {t > v.fresh && (
        <div style={{position: 'absolute', left: freshP.x - rF * ppu * k - 26 * k, top: freshP.y, transform: 'translate(-100%,-50%)', opacity: smooth((t - v.fresh - 0.15) / 0.3) * keep,
          fontFamily: FONT, textAlign: 'right', textShadow: '0 0 16px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>
          <div style={{fontSize: 44 * k, fontWeight: 700, color: C.INK}}>LIQUID FRESH WATER</div>
          <div style={{fontSize: 44 * k, color: C.AQUA}}>{fmt(D_FRESH)} km</div>
        </div>
      )}
      {t > v.lakes && (
        <div style={{position: 'absolute', left: lakesP.x - 30 * k, top: lakesP.y, transform: 'translate(-100%,-50%)', opacity: smooth((t - v.lakes - 0.15) / 0.3) * keep,
          fontFamily: FONT, textAlign: 'right', textShadow: '0 0 16px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>
          <div style={{fontSize: 44 * k, fontWeight: 700, color: C.INK}}>LAKES + RIVERS</div>
          <div style={{fontSize: 44 * k, color: C.AQUA}}>{fmt(D_LAKES)} km</div>
        </div>
      )}
      {/* edge falloff once the camera is in close: keeps the Shorts UI zones (bottom 420, right 140) calm over the
          Earth's limb and the Moon's edge */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1330 * k, bottom: 0, opacity: Math.max(0.7, edgeO),
        background: 'linear-gradient(to bottom, rgba(2,6,13,0) 0%, rgba(2,6,13,0.62) 29%, rgba(2,6,13,0.8) 100%)'}} />
      {edgeO > 0.01 && <>
        <div style={{position: 'absolute', top: 0, bottom: 0, right: 0, width: 300 * k, opacity: edgeO,
          background: 'linear-gradient(to left, rgba(2,6,13,0.74) 0%, rgba(2,6,13,0.56) 47%, rgba(2,6,13,0.22) 75%, rgba(2,6,13,0) 100%)'}} />
      </>}
      <Flash t={t} t0={v.close} x={ballP.x} y={ballP.y} W={W} H={H} color="#bff6ff" power={0.45} />
      <Flash t={t} t0={v.moon} x={ballP.x} y={ballP.y} W={W} H={H} color="#d8fbff" power={1.0} />
    </AbsoluteFill>
  );
};
