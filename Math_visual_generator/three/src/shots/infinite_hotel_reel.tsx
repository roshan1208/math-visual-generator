/** infinite_hotel: a 20 s vertical reel, "Full hotel. New guest." An endless hotel corridor in the long video's paper
 * palette (cream, teal doors, brass), a guest with a suitcase at every door, to the vanishing point. The elevator brings
 * one more guest. The bell: every guest hops one door up (room s -> s + 1), a wave that runs off to infinity. Room 1 is
 * empty, the sign's NO goes dark, the new guest takes room 1, NO lights again: the corridor is frame 0 once more.
 * Every surface is lit analytically (ceiling downlights, the warm spill from every doorway, wall washers, corner
 * occlusion, haze), so the corridor can run 330 m deep at no cost.
 * Timing: data/infinite_hotel_reel_tl.json (videos/infinite_hotel/reel/timeline.py). */
import React, {useMemo} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {ShotProps, useT} from '../lib';
import TLJ from './data/infinite_hotel_reel_tl.json';

// ------------------------------------------------------------------------------------------------ data
const TL = TLJ as typeof TLJ;
const DUR = TL.dur, FPS = 60, D = TL.D, HW = TL.HW, HC = TL.HC, GX = TL.GX, NS = TL.NS, ZE = TL.ZE, HOP = TL.hop;
const ZN = 10, ZF = -330;                                   // corridor extent (behind the camera -> deep haze)
const NUMS = 40;                                            // room numbers drawn on the flags (beyond: too far to read)
const FONT = 'IHGothic';
const INK = '#1E1B16', DIM = '#7A7163', AMBER = '#C2410C', CREAM = '#F6F0E4';
const C = (h: string) => new THREE.Color(h);                // linear (ColorManagement converts from sRGB)
const COL = {
  wall: C('#EDE4D3'), teal: C('#0F766E'), tealD: C('#0D5E58'), brass: C('#C8A96A'), ink: C('#2A2622'), coat: C('#252A33'), head: C('#3A332D'),
  wood: C('#9A7651'), cream: C('#F4ECDD'), haze: C('#F5EFE4'), tan: C('#B98A52'), amber: C(AMBER), room: C('#EDBB80'),
  lift: C('#FBF3E6'),
};

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
const fi = (t: number) => Math.min(TL.cz.length - 1, Math.max(0, Math.round(t * FPS)));
/** Is t inside [a, b] on the loop (a > b means the span runs across the seam)? */
const inSpan = (t: number, a: number, b: number) => (a <= b ? t >= a && t <= b : t >= a || t <= b);
const since = (t: number, a: number) => ((t - a) % DUR + DUR) % DUR;

// ------------------------------------------------------------------------------------------------ camera
const camAt = (t: number) => {
  const i = fi(t), yaw = (TL.yaw[i] * Math.PI) / 180;
  return {pos: new THREE.Vector3(TL.cx[i], TL.cam_y, TL.cz[i]), dir: new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw))};
};
const SHIFT_Y = 70 / 1920;                                  // the horizon sits a little above centre: more floor
const threeCam = (t: number, w: number, h: number) => {
  const c = camAt(t);
  const cam = new THREE.PerspectiveCamera(TL.fov, w / h, 0.05, 800);
  cam.position.copy(c.pos); cam.lookAt(c.pos.clone().add(c.dir));
  cam.setViewOffset(w, h, 0, SHIFT_Y * h, w, h);
  cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
};
const Rig: React.FC<{t: number}> = ({t}) => {
  const {camera, size} = useThree();
  const p = camera as THREE.PerspectiveCamera, ref = threeCam(t, size.width, size.height);
  p.fov = ref.fov; p.near = ref.near; p.far = ref.far; p.position.copy(ref.position); p.quaternion.copy(ref.quaternion);
  p.setViewOffset(size.width, size.height, 0, SHIFT_Y * size.height, size.width, size.height);
  p.updateProjectionMatrix(); p.updateMatrixWorld();
  return null;
};
const proj = (v: THREE.Vector3, cam: THREE.PerspectiveCamera, w: number, h: number) => {
  const p = v.clone().project(cam);
  return {x: (p.x * 0.5 + 0.5) * w, y: (-p.y * 0.5 + 0.5) * h, front: p.z < 1};
};

// ------------------------------------------------------------------------------------------------ shaders
const VERT = `varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec3 vIC;
void main(){
  mat4 m = modelMatrix;
  #ifdef USE_INSTANCING
  m = modelMatrix * instanceMatrix;
  #endif
  vec4 w = m * vec4(position, 1.0); vW = w.xyz; vN = normalize(mat3(m) * normal); vUv = uv;
  vIC = vec3(1.0);
  #ifdef USE_INSTANCING_COLOR
  vIC = instanceColor;
  #endif
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

const NOISE = `
float hash(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i+vec3(0,0,0)),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y), f.z); }
float fbm(vec3 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++){ s += a*noise(p); p *= 2.03; a *= 0.5; } return s; }`;

/** The corridor's light, the same for every surface: ambient sky, the ceiling downlights (one between every two doors),
 * the warm spill through every doorway (the opening's shape traced to a light inside the room), the elevator's spill,
 * corner occlusion. Everything is periodic in z, so it costs the same 300 m deep as at the camera. */
const LIGHT = `
uniform vec3 uCam; uniform float uElev; uniform vec3 uHaze;
const float D = ${D.toFixed(3)}; const float HW = ${HW.toFixed(3)}; const float HC = ${HC.toFixed(3)}; const float ZE = ${ZE.toFixed(3)};
vec3 lightAt(vec3 p, vec3 n){
  vec3 c = mix(vec3(0.42,0.36,0.30), vec3(0.70,0.68,0.64), n.y*0.5 + 0.5) * 0.62;
  float k0 = floor(-p.z/D - 0.5);
  for (int i = -1; i <= 2; i++){
    float k = k0 + float(i);
    if (k < -4.0) continue;
    vec3 L = vec3(0.0, HC - 0.04, -(k + 0.5)*D) - p;
    float d2 = dot(L, L); vec3 l = L*inversesqrt(d2);
    c += vec3(1.0, 0.91, 0.78) * max(dot(n, l), 0.0) * pow(max(l.y, 0.0), 1.3) * 2.6 / (1.0 + d2*0.75);
  }
  float m0 = floor(-p.z/D + 0.5);
  for (int i = -1; i <= 1; i++){
    float m = m0 + float(i);
    if (m < 0.0) continue;
    float zn = -m*D;
    vec3 S = vec3(-HW - 1.1, 1.5, zn);
    vec3 L = S - p; float d2 = dot(L, L); vec3 l = L*inversesqrt(d2);
    float s = (-HW - p.x) / (S.x - p.x);
    vec3 q = p + s*L;
    float mask = smoothstep(0.56, 0.40, abs(q.z - zn)) * smoothstep(2.25, 1.95, q.y) * step(-HW + 0.002, p.x);
    c += vec3(1.0, 0.70, 0.40) * max(dot(n, l), 0.0) * mask * 2.4 / (0.6 + d2*0.7);
  }
  if (uElev > 0.001){
    vec3 S = vec3(HW + 1.2, 1.5, ZE); vec3 L = S - p; float d2 = dot(L, L); vec3 l = L*inversesqrt(d2);
    float s = (HW - p.x) / (S.x - p.x); vec3 q = p + s*L;
    float w = 0.55*uElev;
    float mask = smoothstep(w + 0.05, w - 0.05, abs(q.z - ZE)) * smoothstep(2.3, 2.0, q.y) * step(p.x, HW - 0.002);
    c += vec3(1.0, 0.96, 0.88) * max(dot(n, l), 0.0) * mask * 3.2 / (0.6 + d2*0.7);
  }
  float dx = HW - abs(p.x);
  float ao = 1.0 - 0.42*exp(-dx/0.22)*exp(-p.y/0.22) - 0.22*exp(-dx/0.3)*exp(-(HC - p.y)/0.3);
  return c*ao;
}
vec3 fogIt(vec3 col, vec3 p){
  float f = 1.0 - exp(-length(p - uCam)*0.0068);
  return mix(col, uHaze, f);
}`;

const OUT = `gl_FragColor = vec4(col, 1.0);
  #include <colorspace_fragment>`;

const baseUniforms = () => ({uCam: {value: new THREE.Vector3()}, uElev: {value: 0}, uHaze: {value: COL.haze}});

/** Floor, walls, ceiling: one plane each, patterned and lit in the shader. kind: 0 floor, 1 left wall, 2 right wall, 3 ceiling. */
const shellMat = (kind: number) => new THREE.ShaderMaterial({
  uniforms: {...baseUniforms(), uFig: {value: Array.from({length: 50}, () => new THREE.Vector4())},
    uRing: {value: new THREE.Vector3()}, uTeal: {value: COL.teal}, uTealD: {value: COL.tealD}, uWall: {value: COL.wall},
    uWood: {value: COL.wood}, uCream: {value: COL.cream}, uBrass: {value: COL.brass}, uInk: {value: COL.ink}, uAmber: {value: COL.amber}},
  vertexShader: VERT,
  fragmentShader: `${NOISE}
  ${LIGHT}
  uniform vec4 uFig[50]; uniform vec3 uRing; uniform vec3 uTeal, uTealD, uWall, uWood, uCream, uBrass, uInk, uAmber;
  varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec3 vIC;
  vec3 wallAlb(vec3 p){
    float g = fbm(vec3(p.z*9.0, p.y*9.0, p.x)) - 0.5, g2 = noise(vec3(p.z*140.0, p.y*140.0, 3.0)) - 0.5;
    vec3 c = uWall*(1.0 + 0.07*g + 0.035*g2);                                    // paper grain
    if (p.y < 0.98){                                                             // teal wainscot with framed panels
      float u = fract(p.z/(D*0.5) + 0.25);
      float fr = max(smoothstep(0.035, 0.02, min(u, 1.0 - u)), smoothstep(0.03, 0.02, min(abs(p.y - 0.16), abs(p.y - 0.84))) * step(0.04, min(u, 1.0 - u)));
      float inPanel = step(0.16, p.y)*step(p.y, 0.84);
      c = uTealD*(1.0 + 0.05*g2) * mix(1.0, 1.12, inPanel) * mix(1.0, 0.72, fr);
    }
    if (abs(p.y - 1.0) < 0.022) c = uBrass*(1.05 + 0.25*smoothstep(0.022, 0.0, abs(p.y - 1.006)));   // brass rail
    if (p.y < 0.11) c = uInk*1.25;                                               // skirting
    if (p.y > HC - 0.13) c = uCream*1.04;                                        // cornice
    return c;
  }
  float sconce(vec3 p, out float body){                                         // wall washers between the doors
    float zs = -(floor(-p.z/D - 0.5) + 0.5)*D;
    float near = -(floor(-p.z/D) + 0.5)*D;
    zs = abs(p.z - zs) < abs(p.z - near) ? zs : near;
    float dz = p.z - zs, dy = p.y - 1.85;
    body = smoothstep(0.075, 0.06, length(vec2(dz*1.0, dy*0.62)));
    float spread = 0.03 + 0.11*abs(dy);
    return exp(-dz*dz/(spread*spread)) * exp(-abs(dy)*0.85) * step(zs, -0.5);
  }
  void main(){
    vec3 p = vW, col;
    int kind = ${kind};
    if (kind == 0){
      vec3 n = vec3(0.0, 1.0, 0.0);
      float ax = abs(p.x), nn = noise(vec3(p.x*70.0, p.z*70.0, 1.0)), nf = fbm(vec3(p.x*6.0, p.z*1.5, 2.0));
      vec3 alb;
      if (ax < 0.95){                                                            // the runner: teal, cream border, a quiet lattice
        alb = uTeal*(0.80 + 0.14*nn + 0.08*nf);
        vec2 q = vec2(p.x/0.32, p.z/0.32);
        float lat = smoothstep(0.06, 0.0, abs(fract(q.x + q.y) - 0.5) - 0.44) + smoothstep(0.06, 0.0, abs(fract(q.x - q.y) - 0.5) - 0.44);
        alb *= 1.0 - 0.10*clamp(lat, 0.0, 1.0)*step(ax, 0.74);
        float b = smoothstep(0.80, 0.805, ax)*smoothstep(0.87, 0.865, ax);
        alb = mix(alb, uCream*0.92, b);
        alb = mix(alb, uTealD*0.8, smoothstep(0.93, 0.95, ax));
      } else {                                                                   // oak boards along the corridor
        float pl = floor(p.x/0.13), seg = floor((p.z + hash(vec3(pl, 1.0, 2.0))*7.0)/2.1);
        float seam = smoothstep(0.004, 0.0, min(fract(p.x/0.13), 1.0 - fract(p.x/0.13))*0.13);
        alb = uWood*(0.84 + 0.22*hash(vec3(pl, seg, 3.0)) + 0.10*(fbm(vec3(p.x*30.0, p.z*1.2, pl)) - 0.5));
        alb *= 1.0 - 0.4*seam;
      }
      float sh = 1.0;
      for (int i = 0; i < 50; i++){
        vec4 f = uFig[i];
        if (f.w <= 0.0) continue;
        vec2 d = p.xz - f.xy; float r = f.w*(1.0 + f.z*1.4);
        sh *= 1.0 - 0.62*exp(-dot(d, d)/(r*r))/(1.0 + f.z*5.0);
      }
      col = alb*lightAt(p, n)*sh;
      if (ax > 0.95){                                                            // a soft sheen of the downlights in the boards
        vec3 V = normalize(uCam - p); float k0 = floor(-p.z/D - 0.5);
        for (int i = 0; i <= 1; i++){ vec3 L = normalize(vec3(0.0, HC, -(k0 + float(i) + 0.5)*D) - p);
          col += vec3(1.0, 0.9, 0.75)*pow(max(dot(reflect(-L, n), V), 0.0), 60.0)*0.25; }
      }
      float dr = length(p.xz - vec2(${GX.toFixed(3)}, 0.0));                    // room 1: the answer's ring and glow
      col = mix(col, uAmber*1.25, uRing.y*exp(-pow(dr - uRing.x, 2.0)/0.0016));
      col += uAmber*uRing.z*0.35*exp(-dr*dr/0.22);
    } else if (kind == 1 || kind == 2){
      float side = kind == 1 ? 1.0 : -1.0;
      vec3 n = vec3(side, 0.0, 0.0);
      if (kind == 1){                                                            // the doorways are holes
        float m = floor(-p.z/D + 0.5);
        if (m >= 0.0 && abs(p.z + m*D) < 0.5 && p.y < 2.15) discard;
      } else if (abs(p.z - ZE) < 0.55 && p.y < 2.2) discard;                     // the elevator
      vec3 alb = wallAlb(p);
      float body; float w = sconce(p, body);
      col = alb*(lightAt(p, n) + vec3(1.0, 0.78, 0.5)*w*1.3);
      col = mix(col, vec3(2.4, 2.1, 1.6), body*step(0.0, -p.z - 0.5));
    } else {
      vec3 n = vec3(0.0, -1.0, 0.0);
      float g = noise(vec3(p.x*40.0, p.z*40.0, 5.0)) - 0.5;
      vec3 alb = uCream*(1.0 + 0.03*g);
      float cove = smoothstep(0.03, 0.0, abs(abs(p.x) - (HW - 0.22)));
      alb *= 1.0 - 0.12*cove;
      col = alb*lightAt(p, n)*1.05;
      float lz = p.z + (floor(-p.z/D - 0.5) + 0.5)*D;
      float lz2 = p.z + (floor(-p.z/D + 0.5) - 0.5)*D;
      float dl = min(length(vec2(p.x, lz)), length(vec2(p.x, lz2)));
      col = mix(col, vec3(2.6, 2.4, 2.1), smoothstep(0.19, 0.17, dl));           // the downlights themselves
      col = mix(col, uBrass*0.8, smoothstep(0.215, 0.205, dl)*smoothstep(0.17, 0.18, dl));
    }
    col = fogIt(col, p);
    ${OUT}
  }`,
});

/** Painted wood, brass, clay figures: base colour (x instance colour) lit by lightAt, a ceiling glint for metals, a rim. */
const clayMat = (color: THREE.Color, metal = 0, rim = 1, map: THREE.Texture | null = null) => new THREE.ShaderMaterial({
  uniforms: {...baseUniforms(), uC: {value: color}, uMetal: {value: metal}, uRim: {value: rim}, uMap: {value: map}, uUseMap: {value: map ? 1 : 0}},
  vertexShader: VERT,
  fragmentShader: `${LIGHT}
  uniform vec3 uC; uniform float uMetal, uRim, uUseMap; uniform sampler2D uMap;
  varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec3 vIC;
  void main(){
    vec3 p = vW, n = normalize(vN), V = normalize(uCam - p);
    if (dot(n, V) < 0.0) n = -n;
    vec3 base = uC*vIC;
    if (uUseMap > 0.5) base = texture2D(uMap, vUv).rgb;
    vec3 col = base*lightAt(p, n);
    vec3 R = reflect(-V, n);
    col += base*uMetal*(0.7*pow(max(R.y, 0.0), 6.0) + 0.1) + vec3(1.0, 0.95, 0.85)*uMetal*0.8*pow(max(R.y, 0.0), 60.0);
    col += vec3(1.0, 0.88, 0.72)*pow(1.0 - max(dot(n, V), 0.0), 3.0)*0.16*uRim;
    col = fogIt(col, p);
    ${OUT}
  }`,
});

/** The rooms seen through the doorways (and the elevator car): lamp-lit warm interiors, brightest low and near the door. */
const roomMat = (color: THREE.Color, gain: number) => new THREE.ShaderMaterial({
  uniforms: {...baseUniforms(), uC: {value: color}, uG: {value: gain}},
  vertexShader: VERT,
  fragmentShader: `${LIGHT}
  uniform vec3 uC; uniform float uG; varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec3 vIC;
  void main(){
    vec3 p = vW;
    vec3 col = uC*uG*(1.12 - 0.3*smoothstep(0.2, 2.6, p.y));
    if (p.y < 0.01) col *= 0.72;
    col = fogIt(col, p);
    ${OUT}
  }`,
  side: THREE.BackSide,
});

/** The hanging lightbox sign: two painted states (full / vacancy), switched by uMix (flicker). */
const signMat = (a: THREE.Texture, b: THREE.Texture) => new THREE.ShaderMaterial({
  uniforms: {...baseUniforms(), uA: {value: a}, uB: {value: b}, uMix: {value: 0}},
  vertexShader: VERT,
  fragmentShader: `${LIGHT}
  uniform sampler2D uA, uB; uniform float uMix; varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec3 vIC;
  void main(){
    vec3 col = mix(texture2D(uA, vUv).rgb, texture2D(uB, vUv).rgb, uMix);
    col = fogIt(col, vW);
    ${OUT}
  }`,
});

// ------------------------------------------------------------------------------------------------ textures (canvas)
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
};
const numberAtlas = () => canvasTex(1024, 640, (g) => {
  for (let n = 1; n <= NUMS; n++) {
    const cx = ((n - 1) % 8) * 128, cy = Math.floor((n - 1) / 8) * 128;
    const gr = g.createLinearGradient(cx, cy, cx, cy + 128);
    gr.addColorStop(0, '#E2C78E'); gr.addColorStop(0.5, '#C8A96A'); gr.addColorStop(1, '#A88A50');
    g.fillStyle = gr; g.fillRect(cx, cy, 128, 128);
    g.strokeStyle = '#7C6235'; g.lineWidth = 5; g.strokeRect(cx + 7, cy + 7, 114, 114);
    g.fillStyle = '#1E1B16'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `700 ${n < 10 ? 80 : 66}px ${FONT}`;
    g.fillText(String(n), cx + 64, cy + 68);
  }
});
const signTex = (vacancy: boolean) => canvasTex(1200, 480, (g) => {
  g.fillStyle = '#1E1B16'; g.fillRect(0, 0, 1200, 480);
  g.strokeStyle = '#C8A96A'; g.lineWidth = 10; g.strokeRect(22, 22, 1156, 436);
  g.lineWidth = 3; g.strokeRect(40, 40, 1120, 400);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#E6CD95'; g.font = `700 112px ${FONT}`;
  g.fillText('HOTEL  ∞', 600, 160);
  g.fillStyle = '#C8A96A'; g.fillRect(380, 238, 440, 4);
  const lit = (txt: string, x: number, col: string, glow: string, on: boolean) => {
    g.font = `700 96px ${FONT}`; g.textAlign = 'left';
    if (on) { g.shadowColor = glow; g.shadowBlur = 34; g.fillStyle = col; g.fillText(txt, x, 338); g.shadowBlur = 12; g.fillText(txt, x, 338); g.shadowBlur = 0; }
    else { g.fillStyle = '#3A342C'; g.fillText(txt, x, 338); }
  };
  g.font = `700 96px ${FONT}`;
  const wNo = g.measureText('NO ').width, wVac = g.measureText('VACANCY').width, x0 = 600 - (wNo + wVac) / 2;
  lit('NO', x0, '#FFF3DC', 'rgba(255,214,150,0.95)', !vacancy);
  lit('VACANCY', x0 + wNo, vacancy ? '#FF8A4C' : '#FFF3DC', vacancy ? 'rgba(255,110,40,1)' : 'rgba(255,214,150,0.95)', true);
});

const useFonts = () => {
  const [ok, setOk] = React.useState(false);
  const [h] = React.useState(() => delayRender('fonts', {timeoutInMilliseconds: 60000}));
  React.useEffect(() => {
    Promise.all([new FontFace(FONT, `url(${staticFile('ih_gothic.ttf')})`, {weight: '400'}).load(),
      new FontFace(FONT, `url(${staticFile('ih_gothicb.ttf')})`, {weight: '700'}).load()])
      .then((fs) => { fs.forEach((f) => document.fonts.add(f)); setOk(true); continueRender(h); })
      .catch((e) => cancelRender(e));
  }, [h]);
  return ok;
};

// ------------------------------------------------------------------------------------------------ static architecture
const box = (w: number, h: number, d: number, x: number, y: number, z: number) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
const useArchitecture = () => useMemo(() => {
  const frames: THREE.BufferGeometry[] = [], rooms: THREE.BufferGeometry[] = [], jambs: THREE.BufferGeometry[] = [],
    panels: THREE.BufferGeometry[] = [], plates: THREE.BufferGeometry[] = [], knobs: THREE.BufferGeometry[] = [], nums: THREE.BufferGeometry[] = [];
  for (let m = 0; m < NS + 2; m++) {
    const z = -m * D, x = -HW;
    frames.push(box(0.05, 2.32, 0.1, x + 0.02, 1.16, z + 0.55), box(0.05, 2.32, 0.1, x + 0.02, 1.16, z - 0.55), box(0.05, 0.12, 1.2, x + 0.02, 2.21, z));
    jambs.push(box(0.2, 2.15, 0.02, x - 0.1, 1.075, z + 0.51), box(0.2, 2.15, 0.02, x - 0.1, 1.075, z - 0.51), box(0.2, 0.02, 1.02, x - 0.1, 2.16, z), box(0.22, 0.02, 1.02, x - 0.11, 0.0, z));
    rooms.push(box(2.4, 2.7, 2.3, x - 0.2 - 1.2, 1.35, z));
    panels.push(box(0.88, 2.1, 0.05, x - 0.22 - 0.44, 1.05, z - 0.47));          // the door, swung open into the room
    knobs.push(new THREE.SphereGeometry(0.035, 12, 8).translate(x - 0.22 - 0.8, 1.0, z - 0.43));
    plates.push(box(0.26, 0.24, 0.025, x + 0.155, 2.5, z + 0.7), box(0.03, 0.03, 0.025, x + 0.015, 2.5, z + 0.7));
    if (m < NUMS) {
      const g = new THREE.PlaneGeometry(0.235, 0.215).translate(x + 0.16, 2.5, z + 0.7135);
      const uv = g.getAttribute('uv') as THREE.BufferAttribute, col = m % 8, row = Math.floor(m / 8);
      for (let i = 0; i < uv.count; i++) uv.setXY(i, (col + 0.06 + uv.getX(i) * 0.88) / 8, 1 - (row + 0.06 + (1 - uv.getY(i)) * 0.88) / 5);
      nums.push(g);
    }
  }
  // the elevator: brass surround and its car
  const lift = [box(0.06, 2.42, 0.1, HW - 0.02, 1.21, ZE + 0.6), box(0.06, 2.42, 0.1, HW - 0.02, 1.21, ZE - 0.6), box(0.06, 0.16, 1.3, HW - 0.02, 2.3, ZE)];
  const g = (a: THREE.BufferGeometry[]) => mergeGeometries(a.map((x) => x.toNonIndexed()));
  return {frames: g(frames), jambs: g(jambs), rooms: g(rooms), panels: g(panels), knobs: g(knobs), plates: g(plates), nums: g(nums),
    lift: g(lift), car: new THREE.BoxGeometry(1.6, 2.5, 1.4).translate(HW + 0.85, 1.25, ZE)};
}, []);

// ------------------------------------------------------------------------------------------------ guests
type Pose = {x: number; z: number; lift: number; yaw: number; sy: number; carry: number; swing: number; tuck: number};
/** Guest s (who starts in room s) at time t: standing, mid-hop, or settled one door up. */
const guestPose = (s: number, t: number): Pose => {
  const ts = TL.hops[s - 1], z0 = -(s - 1) * D;
  const base = {x: GX, lift: 0, yaw: 0, sy: 1, carry: 0, swing: 0, tuck: 0};
  const u = (t - ts) / HOP;
  if (u <= 0) return {...base, z: z0};
  if (u >= 1) return {...base, z: z0 - D};
  const grab = smoother(u / 0.18) * (1 - smoother((u - 0.84) / 0.16));
  if (u < 0.18) { const k = u / 0.18; return {...base, z: z0, sy: 1 - 0.13 * Math.sin(Math.PI * k), carry: grab, tuck: 0}; }
  if (u < 0.84) {
    const v = (u - 0.18) / 0.66, e = v * v * (3 - 2 * v);
    return {...base, z: z0 - D * e, lift: 0.42 * Math.sin(Math.PI * v), sy: 1 + 0.06 * Math.sin(Math.PI * v), carry: grab, tuck: Math.sin(Math.PI * v),
      yaw: -0.4 * Math.sin(Math.PI * v)};
  }
  const k = (u - 0.84) / 0.16;
  return {...base, z: z0 - D, sy: 1 - 0.11 * Math.sin(Math.PI * k), carry: grab};
};
const newPose = (t: number): Pose & {vis: number; amber: number} => {
  const i = fi(t), g = TL.ng[i], gp = TL.ng[Math.max(0, i - 1)];
  const speed = Math.hypot(g[0] - gp[0], g[1] - gp[1]) * FPS;
  const carry = t < 1.0 ? 1 - smoother((t - 0.82) / 0.18) : t < 10.6 ? 0 : t < 11.82 ? smoother((t - 10.6) / 0.15) : 1 - smoother((t - 11.82) / 0.18);
  return {x: g[0], z: g[1], yaw: g[2], lift: 0, sy: 1, carry, swing: Math.sin(g[3] / 0.36 * Math.PI) * 0.42 * clamp01(speed / 1.1),
    tuck: 0, vis: g[5], amber: g[4]};
};

const PARTS = ['legL', 'legR', 'body', 'head', 'hat', 'brim', 'armL', 'armR', 'case'] as const;
const M4 = () => new THREE.Matrix4();
const partMatrix = (part: typeof PARTS[number], p: Pose) => {
  const m = M4();
  const T = (x: number, y: number, z: number) => M4().makeTranslation(x, y, z);
  const Rx = (a: number) => M4().makeRotationX(a), Ry = (a: number) => M4().makeRotationY(a), Rz = (a: number) => M4().makeRotationZ(a);
  const legLift = 0.12 * p.tuck;
  switch (part) {
    case 'legL': return m.multiply(T(-0.085, 0.68, 0)).multiply(Rx(p.swing - 0.5 * p.tuck)).multiply(T(0, -0.31 + legLift, 0));
    case 'legR': return m.multiply(T(0.085, 0.68, 0)).multiply(Rx(-p.swing - 0.5 * p.tuck)).multiply(T(0, -0.31 + legLift, 0));
    case 'body': return m.multiply(T(0, 1.06, 0)).multiply(M4().makeScale(1, 1, 0.74));
    case 'head': return T(0, 1.6, 0);
    case 'hat': return T(0, 1.685, 0);
    case 'brim': return T(0, 1.685, 0);
    case 'armL': return m.multiply(T(-0.22, 1.38, 0)).multiply(Rz(-0.1 - 0.5 * p.tuck)).multiply(Rx(-p.swing * 0.8)).multiply(T(0, -0.24, 0));
    case 'armR': return m.multiply(T(0.22, 1.38, 0)).multiply(Rz(0.1 - 0.12 * p.carry)).multiply(Rx(p.swing * 0.5 * (1 - p.carry))).multiply(T(0, -0.24, 0));
    case 'case': {
      const down = new THREE.Vector3(0.38, 0.165, 0.02), up = new THREE.Vector3(0.27, 0.55, 0);
      const v = down.lerp(up, p.carry);
      return m.multiply(T(v.x, v.y, v.z)).multiply(Ry(lerp(0, Math.PI / 2, p.carry)));
    }
  }
};
const rootMatrix = (p: Pose) => M4().makeTranslation(p.x, p.lift, p.z).multiply(M4().makeRotationY(p.yaw)).multiply(M4().makeScale(1, p.sy, 1));

const useGuestMeshes = () => useMemo(() => {
  const N = NS + 1;
  const geo: Record<typeof PARTS[number], THREE.BufferGeometry> = {
    legL: new THREE.CapsuleGeometry(0.066, 0.5, 6, 12), legR: new THREE.CapsuleGeometry(0.066, 0.5, 6, 12),
    body: new THREE.CapsuleGeometry(0.175, 0.5, 8, 20), head: new THREE.SphereGeometry(0.125, 24, 16),
    hat: new THREE.SphereGeometry(0.128, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), brim: new THREE.CylinderGeometry(0.205, 0.205, 0.018, 28),
    armL: new THREE.CapsuleGeometry(0.05, 0.4, 6, 10), armR: new THREE.CapsuleGeometry(0.05, 0.4, 6, 10),
    case: mergeGeometries([new RoundedBoxGeometry(0.4, 0.3, 0.14, 3, 0.035).toNonIndexed(),
      new THREE.BoxGeometry(0.14, 0.035, 0.03).translate(0, 0.17, 0).toNonIndexed(),
      new THREE.BoxGeometry(0.03, 0.05, 0.03).translate(-0.06, 0.16, 0).toNonIndexed(), new THREE.BoxGeometry(0.03, 0.05, 0.03).translate(0.06, 0.16, 0).toNonIndexed()]),
  };
  const ink = clayMat(COL.coat, 0, 0.12), head = clayMat(COL.head, 0, 0.12), cs = clayMat(new THREE.Color(1, 1, 1), 0.05, 0.15);
  const meshes = PARTS.map((k) => {
    const mesh = new THREE.InstancedMesh(geo[k], k === 'case' ? cs : k === 'head' ? head : ink, N);
    mesh.frustumCulled = false;
    if (k === 'case') for (let i = 0; i < N; i++) mesh.setColorAt(i, COL.tan);
    return mesh;
  });
  return {meshes, mats: [ink, head, cs]};
}, []);

// ------------------------------------------------------------------------------------------------ the world
const World: React.FC<{t: number; fontsOk: boolean}> = ({t, fontsOk}) => {
  const A = useArchitecture();
  const shells = useMemo(() => [0, 1, 2, 3].map(shellMat), []);
  const atlas = useMemo(() => (fontsOk ? numberAtlas() : null), [fontsOk]);
  const signA = useMemo(() => (fontsOk ? signTex(false) : null), [fontsOk]);
  const signB = useMemo(() => (fontsOk ? signTex(true) : null), [fontsOk]);
  const mats = useMemo(() => ({
    frame: clayMat(COL.teal, 0.05, 0.6), jamb: clayMat(COL.wall, 0, 0.3), room: roomMat(COL.room, 0.82), panel: clayMat(COL.teal, 0.05, 0.4),
    brass: clayMat(COL.brass, 0.9, 0.5), car: roomMat(COL.lift, 1.25), chain: clayMat(COL.brass, 0.8, 0.3),
  }), []);
  const nums = useMemo(() => (atlas ? clayMat(COL.brass, 0.25, 0.2, atlas) : null), [atlas]);
  const sign = useMemo(() => (signA && signB ? signMat(signA, signB) : null), [signA, signB]);
  const G = useGuestMeshes();

  const cam = camAt(t).pos;
  const open = t < 1.6 ? smoother(t / 0.3) : 1 - smoother((t - 1.6) / 0.6);
  // the sign: NO goes dark on the drop (two flickers), and lights again when the new guest is in
  const fl = (x: number, a: number) => (x < a ? 0 : x < a + 0.05 ? 1 : x < a + 0.09 ? 0 : x < a + 0.16 ? 1 : x < a + 0.2 ? 0.4 : 1);
  const vac = t >= TL.drop && t < TL.full ? fl(t, TL.drop) : t >= TL.full && t < TL.full + 0.2 ? 1 - fl(t, TL.full) : 0;
  const ringK = since(t, TL.drop), ringOn = t >= TL.drop && t < TL.drop + 1.2;
  const pool = t >= TL.drop ? smoother((t - TL.drop) / 0.25) * (1 - smoother((t - 11.7) / 0.5)) : 0;

  // guests -> instance matrices; the nearest 49 + the new guest cast contact shadows
  const figs: THREE.Vector4[] = (shells[0].uniforms.uFig.value as THREE.Vector4[]);
  const np = newPose(t);
  const poses: Pose[] = [];
  for (let s = 1; s <= NS; s++) poses.push(guestPose(s, t));
  poses.push(np);
  G.meshes.forEach((mesh, j) => {
    const part = PARTS[j];
    poses.forEach((p, i) => {
      const hide = false;
      const m = hide ? M4().makeScale(0, 0, 0) : rootMatrix(p).multiply(partMatrix(part, p));
      mesh.setMatrixAt(i, m);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (part === 'case') { mesh.setColorAt(NS, COL.tan.clone().lerp(COL.amber, np.amber)); mesh.instanceColor!.needsUpdate = true; }
  });
  for (let i = 0; i < 50; i++) {
    const p = i < 49 ? poses[i] : np;
    const on = i < 49 || Math.abs(p.x) < HW ? 1 : 0;
    figs[i].set(p.x, p.z, p.lift, on ? 0.3 : 0);
  }
  const all = [...shells, ...Object.values(mats), ...G.mats, ...(nums ? [nums] : []), ...(sign ? [sign] : [])];
  all.forEach((m) => { m.uniforms.uCam.value.copy(cam); m.uniforms.uElev.value = open; });
  shells[0].uniforms.uRing.value.set(0.15 + ringK * 1.3, ringOn ? (1 - ringK / 1.2) ** 1.5 : 0, pool);
  if (sign) sign.uniforms.uMix.value = vac;

  const doorL = ZE + 0.275 + 0.56 * open, doorR = ZE - 0.275 - 0.56 * open;
  const SZ = -2.0;
  return (
    <group>
      {/* shell: floor, left wall, right wall, ceiling */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, (ZN + ZF) / 2]}><planeGeometry args={[2 * HW, ZN - ZF]} /><primitive object={shells[0]} attach="material" /></mesh>
      <mesh rotation={[0, Math.PI / 2, 0]} position={[-HW, HC / 2, (ZN + ZF) / 2]}><planeGeometry args={[ZN - ZF, HC]} /><primitive object={shells[1]} attach="material" /></mesh>
      <mesh rotation={[0, -Math.PI / 2, 0]} position={[HW, HC / 2, (ZN + ZF) / 2]}><planeGeometry args={[ZN - ZF, HC]} /><primitive object={shells[2]} attach="material" /></mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, HC, (ZN + ZF) / 2]}><planeGeometry args={[2 * HW, ZN - ZF]} /><primitive object={shells[3]} attach="material" /></mesh>
      {/* doors */}
      <mesh geometry={A.rooms}><primitive object={mats.room} attach="material" /></mesh>
      <mesh geometry={A.jambs}><primitive object={mats.jamb} attach="material" /></mesh>
      <mesh geometry={A.frames}><primitive object={mats.frame} attach="material" /></mesh>
      <mesh geometry={A.panels}><primitive object={mats.panel} attach="material" /></mesh>
      <mesh geometry={A.knobs}><primitive object={mats.brass} attach="material" /></mesh>
      <mesh geometry={A.plates}><primitive object={mats.brass} attach="material" /></mesh>
      {nums && <mesh geometry={A.nums}><primitive object={nums} attach="material" /></mesh>}
      {/* elevator */}
      <mesh geometry={A.car}><primitive object={mats.car} attach="material" /></mesh>
      <mesh geometry={A.lift}><primitive object={mats.brass} attach="material" /></mesh>
      <mesh position={[HW + 0.03, 1.1, doorL]}><boxGeometry args={[0.03, 2.2, 0.55]} /><primitive object={mats.brass} attach="material" /></mesh>
      <mesh position={[HW + 0.03, 1.1, doorR]}><boxGeometry args={[0.03, 2.2, 0.55]} /><primitive object={mats.brass} attach="material" /></mesh>
      {/* the sign, hung from the ceiling */}
      {sign && <group position={[0, 2.5, SZ]} scale={1.3}>
        <mesh position={[0, 0, 0.026]}><planeGeometry args={[1.3, 0.52]} /><primitive object={sign} attach="material" /></mesh>
        <mesh><boxGeometry args={[1.34, 0.56, 0.05]} /><primitive object={mats.brass} attach="material" /></mesh>
        <mesh position={[-0.5, 0.31, 0]}><cylinderGeometry args={[0.008, 0.008, 0.1, 8]} /><primitive object={mats.chain} attach="material" /></mesh>
        <mesh position={[0.5, 0.31, 0]}><cylinderGeometry args={[0.008, 0.008, 0.1, 8]} /><primitive object={mats.chain} attach="material" /></mesh>
      </group>}
      {G.meshes.map((m, i) => <primitive key={i} object={m} />)}
    </group>
  );
};

// ------------------------------------------------------------------------------------------------ 2D
const GLOW = '0 0 20px rgba(246,240,228,0.95), 0 0 8px rgba(246,240,228,0.95), 0 1px 2px rgba(246,240,228,0.9)';
/** The stamp: lands big and fast, presses in, settles; leaves with a quick lift (spans may run across the seam). */
const stamp = (t: number, a: number, b: number) => {
  const len = since(b, a), k = since(t, a);
  if (k > len + 0.25) return {o: 0, s: 1};
  let o = 1, s = 1;
  if (k < 0.08) { const e = k / 0.08; s = 1.3 - 0.34 * e * e; o = Math.min(1, k / 0.035); }
  else if (k < 0.24) s = 0.96 + 0.04 * smoother((k - 0.08) / 0.16);
  if (k > len) { const e = (k - len) / 0.25; o *= 1 - e; s *= 1 + 0.04 * e; }
  return {o, s};
};
const Line: React.FC<{x: number; y: number; st: {o: number; s: number}; size: number; weight?: number; color?: string; children: React.ReactNode;
  spacing?: number; tilt?: number}> = ({x, y, st, size, weight = 700, color = INK, children, spacing = 0, tilt = 0}) =>
  st.o <= 0.003 ? null : (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${st.s}) rotate(${tilt}deg)`, opacity: st.o,
                 fontFamily: FONT, fontSize: size, fontWeight: weight, color, letterSpacing: spacing, whiteSpace: 'nowrap', textShadow: GLOW,
                 fontVariantNumeric: 'tabular-nums', lineHeight: 1.05}}>{children}</div>
  );
const fmt = (n: number) => n.toLocaleString('en-US');

export const InfiniteHotelReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const W = p.width, H = p.height, u = W / 1080;
  const fontsOk = useFonts();
  const cam = threeCam(t, W, H);
  const np = newPose(t);
  const head = proj(new THREE.Vector3(np.x, 2.1, np.z), cam, W, H);
  const n = TL.front[fi(t)];
  const X = 470 * u, Y = 350 * u;

  const full = stamp(t, TL.full_line[0], TL.full_line[1]);
  const sub = stamp(t, TL.sub[0] + 0.25, TL.sub[1]);
  const lab = stamp(t, TL.newlabel[0], TL.newlabel[1]);
  const where = stamp(t, TL.where[0], TL.where[1]);
  const move = stamp(t, TL.move[0], TL.move[1]);
  const ro = t < TL.every ? stamp(t, TL.readout[0] + 0.12, TL.every_line[1]) : stamp(t, TL.every_line[0], TL.every_line[1]);
  const evr = t >= TL.every;
  const pay = stamp(t, TL.payoff[0], TL.payoff[1]);
  const nev = stamp(t, TL.never[0], TL.never[1]);
  const fv = stamp(t, TL.fullvideo[0], TL.fullvideo[1]);
  const still = stamp(t, TL.still[0], TL.still[1]);

  return (
    <AbsoluteFill style={{background: '#F5EFE4'}}>
      {fontsOk && <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: false}} flat linear={false}>
        <Rig t={t} />
        <World t={t} fontsOk={fontsOk} />
      </ThreeCanvas>}
      {/* a warm vignette */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 46% 48%, rgba(0,0,0,0) 55%, rgba(70,50,30,0.22) 100%)'}} />

      {/* frame 0's line (spans the seam), its subline, the new guest's label */}
      <Line x={X} y={Y} st={full} size={80 * u}>…every room is full</Line>
      <Line x={X} y={Y + 74 * u} st={sub} size={38 * u} weight={700} color={'#4A433A'} spacing={0.5 * u}>Hotel ∞: infinitely many rooms</Line>
      {head.front && <Line x={head.x - 200 * u} y={head.y + 190 * u} st={lab} size={36 * u} color={AMBER}>New guest →</Line>}
      <Line x={X} y={Y} st={where} size={84 * u}>Where does he go?</Line>

      {/* the bell's rule and the wave's readout */}
      <Line x={X} y={Y} st={move} size={56 * u}>Everyone: move one room up.</Line>
      <Line x={X} y={1330 * u} st={ro} size={30 * u} weight={700} color={'#4A433A'} spacing={4 * u}>{evr ? 'EVERY GUEST' : 'GUEST IN ROOM'}</Line>
      <Line x={X} y={1392 * u} st={ro} size={(!evr && n >= 1e8 ? 42 : 56) * u}>{evr ? 'room n → room n + 1' : `${fmt(Math.max(1, n))} → ${fmt(Math.max(1, n) + 1)}`}</Line>

      {/* payoff, the open question, the sentence loop */}
      <Line x={X} y={Y} st={pay} size={86 * u}>Room 1 is <span style={{color: AMBER}}>free.</span></Line>
      <Line x={X} y={Y} st={nev} size={62 * u}>And the guest it can <i>never</i> fit?</Line>
      <Line x={X} y={Y + 80 * u} st={fv} size={38 * u} color={'#0F766E'}>Full video</Line>
      <Line x={X} y={Y - 92 * u} st={still} size={72 * u}>Still…</Line>
    </AbsoluteFill>
  );
};
