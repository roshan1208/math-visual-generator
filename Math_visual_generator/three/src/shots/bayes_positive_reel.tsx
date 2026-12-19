/** bayes_test reel v2 hero (vertical 1080x1920): "You tested positive" (REELS_PLANS #33).
 * One continuous crane: a home test on a bathroom counter (T line still darkening) -> up and out through the open
 * window -> high over a sunlit town square of exactly 1,000 people (architect-model figures, real sun shadows).
 * One is sick (red). A scanner sweeps the square: the sick one and 10 healthy people test positive (amber), one per
 * quarter beat, counted 1 -> 11. The 11 lift out and land in a row in front of the town hall; one wears the white
 * "YOU" ring. Payoff: 10 drain to green, 1 stays red; the bet's 99% chip cracks as "9%" slams in.
 * Times come from shots.json events (vars). Everything is a pure function of t (any frame renders alone). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RectAreaLightUniformsLib} from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';
import {Cam, rng} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {clamp01, lerp, mixCam, projectN, RigN, smooth, smoother, softTex} from './screen_yellow_common';

// ---- palette (paper_lab look over the midnight identity; colour = meaning only) ----
const INK = '#1E1B16', CREAM = '#F6F1E7', ACC = '#C2410C';
const RED = '#E0293B', AMBER = '#F5A01A', GREEN = '#2DAF62';
const SERIF = "Constantia, 'Palatino Linotype', Georgia, serif", SANSF = "Corbel, 'Segoe UI', sans-serif";
const AXIS = 470;                                   // text column centre (design px), clear of the right safe zone

// ---- world (metres; y up; the camera ends up looking north = -z) ----
const TOP = 7.9;                                    // counter top (second storey; floor at 7.0)
const FZ0 = 34.0, FZ1 = 34.28, SKIN = 34.3;         // our facade (faces the square, -z), interior tile skin
const WIN = {x0: -0.6, x1: 0.6, y0: 8.05, y1: 9.45};
const ROOM = {x0: -1.5, x1: 1.5, y0: 7.0, y1: 10.0, z1: 37.5};
const TEST = new THREE.Vector3(0.2, TOP, 34.75);
const TEST_YAW = -0.28;                              // the cassette lies diagonally on the counter
const SUN = new THREE.Vector3(0.42, 0.77, 0.48).normalize();   // from the south-east, 50 deg up (behind our building)
const CROWD = {a: 11, b: 21.5, zc: -3.5};
const N = 1000;
const LINE = {cx: -0.45, dx: 0.39, z: 25.2, back: 0.95};   // the 11 positives' group photo: 6 in front, 5 behind (zigzag)
const POP_OFF = [0.5, 1.0, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0, 3.25, 3.5];  // scan hits after `scan`; [0] = the sick one
const SCAN_DUR = 4.0;
const Z0 = CROWD.zc + CROWD.b + 0.6, Z1 = CROWD.zc - CROWD.b - 0.6;              // the scan rises up the frame: near edge -> far edge
const scanZ = (dt: number) => Z0 + (Z1 - Z0) * dt / SCAN_DUR;

const TONES = ['#ECE8E0', '#DED8CD', '#D2CCC1', '#E5DFD5', '#D8D3CB', '#CBC6BC'];  // architect-model neutrals
const HAIR = ['#3A2E26', '#5A4636', '#2B2522', '#8B6E4E', '#B9A58A', '#6F6A66'];
const FACADES = ['#E8D5B5', '#D9A88B', '#C9D3C0', '#EAD9A6', '#D7DCE3', '#EFE6D8', '#D8B9A8', '#E3C9A0'];

const bumpAt = (t: number, t0: number, life = 0.3) => (t < t0 ? 0 : Math.exp(-(t - t0) / life));
const css = (c: THREE.Color) => `#${c.getHexString()}`;

// ---------------------------------------------------------------------------------------------------------------
// crowd: exactly 1,000 people in an oval, seeded; 11 positives placed so the scan line meets each on its beat
type Person = {x: number; z: number; yaw: number; s: number; tone: number; hair: number; ph: number; e: number};
type Crowd = {people: Person[]; pos: number[]; sick: number; slot: number[]; you: number};
const buildCrowd = (): Crowd => {
  let sp = 0.95, people: Person[] = [];
  for (let iter = 0; iter < 40; iter++) {
    const r = rng(1208 + iter);
    people = [];
    const cell = new Map<string, Person[]>();
    const key = (x: number, z: number) => `${Math.floor(x / 0.6)},${Math.floor(z / 0.6)}`;
    for (let gx = -CROWD.a; gx <= CROWD.a + 1e-6; gx += sp) for (let gz = CROWD.zc - CROWD.b; gz <= CROWD.zc + CROWD.b + 1e-6; gz += sp) {
      // a loose grid: big jitter, but nobody closer than 0.56 m to a neighbour
      let x = 0, z = 0, ok = false;
      for (let tr = 0; tr < 6 && !ok; tr++) {
        x = gx + (r() - 0.5) * sp * 0.9; z = gz + (r() - 0.5) * sp * 0.9; ok = true;
        const cx = Math.floor(x / 0.6), cz = Math.floor(z / 0.6);
        for (let a = -1; a <= 1 && ok; a++) for (let b = -1; b <= 1 && ok; b++)
          for (const o of cell.get(`${cx + a},${cz + b}`) ?? []) if ((o.x - x) ** 2 + (o.z - z) ** 2 < 0.56 ** 2) { ok = false; break; }
      }
      if (!ok) continue;
      const e = (x / CROWD.a) ** 2 + ((z - CROWD.zc) / CROWD.b) ** 2;
      if (e > 1) continue;
      const pp = {x, z, e, yaw: r() * 6.283, s: 0.93 + r() * 0.14, tone: Math.floor(r() * TONES.length), hair: Math.floor(r() * HAIR.length), ph: r() * 6.283};
      people.push(pp); const kk = key(x, z); cell.set(kk, [...(cell.get(kk) ?? []), pp]);
    }
    if (people.length >= N) break;
    sp *= 0.985;
  }
  people.sort((a, b) => a.e - b.e);
  people = people.slice(0, N);
  const XS = [-2.5, 5.0, -6.0, 2.0, -2.0, 6.5, -5.0, 3.5, -7.0, 0.5, 5.5];
  const pos: number[] = [];
  POP_OFF.forEach((off, k) => {
    const zT = scanZ(off);
    const half = CROWD.a * Math.sqrt(Math.max(0, 1 - ((zT - CROWD.zc) / CROWD.b) ** 2)) * 0.78;
    const xT = Math.max(-half, Math.min(half, XS[k]));
    let best = -1, bd = 1e9;
    people.forEach((p, i) => { const d = (p.x - xT) ** 2 + (p.z - zT) ** 2; if (d < bd && !pos.includes(i)) { bd = d; best = i; } });
    people[best].z = zT;                              // the scan meets this one exactly on its beat
    pos.push(best);
  });
  // group-photo slots left to right by where each one stood; then the sick one takes front-row slot 4 and YOU
  // (a false alarm) front-row slot 6, so both are in plain view
  const order = pos.map((_, k) => k).sort((a, b) => people[pos[a]].x - people[pos[b]].x);
  const swapTo = (k: number, s: number) => { const i = order.indexOf(k); [order[i], order[s]] = [order[s], order[i]]; };
  swapTo(0, 4);
  const youK = order[6] === 0 ? order[8] : order[6];
  swapTo(youK, 6);
  const slot: number[] = []; order.forEach((k, s) => { slot[k] = s; });
  const you = pos[youK];                          // a person index (one of the 10 false alarms)
  return {people, pos, sick: pos[0], slot, you};
};
const lineAt = (s: number) => new THREE.Vector3(LINE.cx + (s - 5) * LINE.dx, 0, LINE.z - (s % 2) * LINE.back);

// ---------------------------------------------------------------------------------------------------------------
// textures (canvas, cached per page)
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true, repeat = false) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const tx = new THREE.CanvasTexture(c);
  if (srgb) tx.colorSpace = THREE.SRGBColorSpace;
  if (repeat) { tx.wrapS = tx.wrapT = THREE.RepeatWrapping; }
  tx.anisotropy = 16; tx.needsUpdate = true;
  return tx;
};
const noise = (g: CanvasRenderingContext2D, w: number, h: number, n: number, a: number, seed: number, dark = true) => {
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    g.fillStyle = dark ? `rgba(0,0,0,${a * r()})` : `rgba(255,255,255,${a * r()})`;
    const s = 1 + r() * 2; g.fillRect(r() * w, r() * h, s, s);
  }
};
let TX: Record<string, THREE.Texture> | null = null;
const textures = () => {
  if (TX) return TX;
  // one facade bay: 3 m wide x 3.5 m floor, 128 px/m; window 1.2 x 1.4 m, sill 1.05 m above the floor
  const facade = canvasTex(384, 448, (g) => {
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, 384, 448);
    noise(g, 384, 448, 9000, 0.06, 3);
    g.fillStyle = 'rgba(0,0,0,0.05)'; g.fillRect(0, 436, 384, 12);                  // floor band
    const wx = 115, wy = 134, ww = 154, wh = 180;
    g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(wx - 10, wy - 8, ww + 20, wh + 16);   // reveal shadow
    const gl = g.createLinearGradient(0, wy, 0, wy + wh);
    gl.addColorStop(0, '#8fa4b6'); gl.addColorStop(0.45, '#5b6c7b'); gl.addColorStop(1, '#46525e');
    g.fillStyle = gl; g.fillRect(wx, wy, ww, wh);
    g.fillStyle = 'rgba(210,230,245,0.22)'; g.beginPath(); g.moveTo(wx, wy); g.lineTo(wx + ww * 0.55, wy); g.lineTo(wx, wy + wh * 0.6); g.fill();
    g.strokeStyle = '#f4f1ea'; g.lineWidth = 8; g.strokeRect(wx, wy, ww, wh);
    g.lineWidth = 6; g.beginPath(); g.moveTo(wx + ww / 2, wy); g.lineTo(wx + ww / 2, wy + wh); g.stroke();
    g.fillStyle = '#f7f4ee'; g.fillRect(wx - 14, wy + wh + 2, ww + 28, 12);            // sill
    g.fillStyle = 'rgba(0,0,0,0.16)'; g.fillRect(wx - 14, wy + wh + 14, ww + 28, 6);
  }, true, true);
  // paving: 6 m tile of offset flagstones
  const paving = canvasTex(1024, 1024, (g) => {
    const r = rng(77);
    g.fillStyle = '#8f877a'; g.fillRect(0, 0, 1024, 1024);
    const rows = 10, rh = 1024 / rows;
    for (let j = 0; j < rows; j++) {
      let x = (j % 2) * -60 - r() * 40;
      while (x < 1024) {
        const w = 90 + r() * 90, v = 158 + r() * 26, wm = (r() - 0.5) * 10;
        g.fillStyle = `rgb(${v + 6 + wm},${v + wm},${v - 10 + wm})`;
        g.fillRect(x + 2, j * rh + 2, w - 4, rh - 4);
        x += w;
      }
    }
    noise(g, 1024, 1024, 60000, 0.07, 9);
    noise(g, 1024, 1024, 20000, 0.05, 10, false);
  }, true, true);
  // the test's printed top face (21 x 72 mm -> 512 x 1756 px): result-window bevel, sample well, C / T / S
  const testTop = canvasTex(512, 1756, (g) => {
    g.clearRect(0, 0, 512, 1756);
    const px = 512 / 21;                               // px per mm
    const wx = 256 - 2.9 * px, wy = 19.5 * px, ww = 5.8 * px, wh = 21 * px;   // window: 5.8 x 21 mm, plane y -4.5..16.5 mm
    const bev = g.createLinearGradient(wx - 14, 0, wx + ww + 14, 0);
    bev.addColorStop(0, 'rgba(0,0,0,0.05)'); bev.addColorStop(0.5, 'rgba(0,0,0,0.0)'); bev.addColorStop(1, 'rgba(0,0,0,0.12)');
    g.fillStyle = 'rgba(0,0,0,0.16)';
    g.beginPath(); g.roundRect(wx - 14, wy - 14, ww + 28, wh + 28, 20); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.0)';
    g.save(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.roundRect(wx, wy, ww, wh, 10); g.fill(); g.restore();
    const wellY = (36 + 22) * px;
    g.fillStyle = 'rgba(0,0,0,0.14)'; g.beginPath(); g.arc(256, wellY, 5.2 * px, 0, Math.PI * 2); g.fill();
    g.save(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.arc(256, wellY, 4.1 * px, 0, Math.PI * 2); g.fill(); g.restore();
    g.fillStyle = 'rgba(70,70,74,0.75)'; g.font = `600 ${3.6 * px}px Corbel, 'Segoe UI', sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('C', wx - 3.6 * px, wy + 5 * px);
    g.fillText('T', wx - 3.6 * px, wy + 15 * px);
    g.fillText('S', 256 - 7.6 * px, wellY);
    g.fillStyle = 'rgba(0,0,0,0.06)';
    for (let i = 0; i < 5; i++) { g.beginPath(); g.roundRect(256 - 4 * px, (5 + i * 1.6) * px, 8 * px, 0.6 * px, 4); g.fill(); }   // grip ribs
  }, true, false);
  // soft-edged test line (pink-red dye), alpha only
  // alpha maps below are read from luminance (three's alphaMap uses the green channel): white on black
  const testLine = canvasTex(128, 32, (g) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, 128, 32);
    const gr = g.createLinearGradient(0, 0, 0, 32);
    gr.addColorStop(0, '#000'); gr.addColorStop(0.3, '#f2f2f2'); gr.addColorStop(0.7, '#f2f2f2'); gr.addColorStop(1, '#000');
    g.fillStyle = gr; g.fillRect(4, 0, 120, 32);
    noise(g, 128, 32, 400, 0.25, 4);
  }, false, false);
  // subway tiles for the bathroom wall (10 x 20 cm; 1 m tile)
  const tiles = canvasTex(512, 512, (g) => {
    g.fillStyle = '#d9d6cf'; g.fillRect(0, 0, 512, 512);
    const r = rng(5);
    for (let j = 0; j < 10; j++) for (let i = -1; i < 6; i++) {
      const x = i * 102.4 + (j % 2) * 51.2, y = j * 51.2, v = 238 + r() * 8;
      g.fillStyle = `rgb(${v},${v - 1},${v - 4})`; g.fillRect(x + 2, y + 2, 98.4, 47.2);
      g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(x + 4, y + 4, 94, 6);
    }
  }, true, true);
  // quartz counter: white with a faint speckle
  // light oak (the counter): long soft grain along x, 0.5 m tile
  const quartz = canvasTex(1024, 1024, (g) => {
    const r = rng(21);
    g.fillStyle = '#c49a6c'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 260; i++) {
      const y = r() * 1024, a = 0.03 + r() * 0.07, w = 1 + r() * 5, amp = 4 + r() * 10, f = 0.002 + r() * 0.004, ph = r() * 6.28;
      g.strokeStyle = r() < 0.6 ? `rgba(120,80,40,${a})` : `rgba(255,240,215,${a * 1.2})`; g.lineWidth = w;
      g.beginPath(); for (let x = 0; x <= 1024; x += 16) { const yy = y + amp * Math.sin(x * f * 6.28 + ph); x === 0 ? g.moveTo(x, yy) : g.lineTo(x, yy); } g.stroke();
    }
    noise(g, 1024, 1024, 9000, 0.05, 22);
  }, true, true);
  // contact shadow (rounded rectangle, blurred)
  const contact = canvasTex(128, 256, (g) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, 128, 256);
    g.filter = 'blur(14px)'; g.fillStyle = '#e6e6e6';
    g.beginPath(); g.roundRect(30, 26, 68, 204, 20); g.fill();
  }, false, false);
  // ground ring glow
  const ringGlow = canvasTex(256, 256, (g) => {
    const gr = g.createRadialGradient(128, 128, 30, 128, 128, 128);
    gr.addColorStop(0, '#000'); gr.addColorStop(0.5, '#e6e6e6'); gr.addColorStop(0.62, '#595959'); gr.addColorStop(1, '#000');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }, false, false);
  // the scanner's band (soft across its depth)
  const band = canvasTex(8, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#000'); gr.addColorStop(0.47, '#8c8c8c'); gr.addColorStop(0.5, '#fff');
    gr.addColorStop(0.53, '#8c8c8c'); gr.addColorStop(1, '#000');
    g.fillStyle = gr; g.fillRect(0, 0, 8, 256);
  }, false, false);
  const curtain = canvasTex(8, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#000'); gr.addColorStop(1, '#e6e6e6');
    g.fillStyle = gr; g.fillRect(0, 0, 8, 256);
  }, false, false);
  TX = {facade, paving, testTop, testLine, tiles, quartz, contact, ringGlow, band, curtain};
  return TX;
};

/** A box (world coordinates) whose UVs follow the world, so a repeating facade texture lines up across blocks:
 * u = (s + 1.5) / 3 along the face, v = y / 3.5 (one window bay per 3 m, one floor per 3.5 m). */
const blockGeo = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => {
  const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0);
  g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i));
    const s = nx > 0.5 ? p.getZ(i) : p.getX(i);
    if (ny > 0.5) uv.setXY(i, p.getX(i) / 6, p.getZ(i) / 6);
    else uv.setXY(i, (s + 1.5) / 3, p.getY(i) / 3.5);
  }
  return g;
};
type Block = [number, number, number, number, number, number, string];   // x0 x1 y0 y1 z0 z1 colour

const buildBlocks = (): Block[] => {
  const r = rng(31), out: Block[] = [];
  const pick = () => FACADES[Math.floor(r() * FACADES.length)];
  // south row (ours in the middle: x -4.5..4.5, 12 m, with the bathroom window and the room cut out)
  const south: [number, number, number][] = [[-31, -21, 13.5], [-21, -12, 11], [-12, -4.5, 14.5], [4.5, 13.5, 13], [13.5, 22, 15.5], [22, 31, 12]];
  south.forEach(([a, b, h]) => out.push([a, b, 0, h, FZ0, 46, pick()]));
  // north row (the town hall in the middle, taller)
  const north: [number, number, number][] = [[-31, -22, 14], [-22, -13, 12.5], [-13, -6, 16], [-6, 6, 19.5], [6, 13, 13], [13, 22, 15], [22, 31, 12]];
  north.forEach(([a, b, h], i) => out.push([a, b, 0, h, -50, -37, i === 3 ? '#EFE6D8' : pick()]));
  // west and east rows
  for (const side of [-1, 1]) {
    let z = -37;
    const widths = [9, 11, 8, 12, 10, 11, 10, 10];
    for (const w of widths) {
      const z1 = Math.min(34, z + w), h = 11 + r() * 6;
      out.push(side < 0 ? [-44, -30, 0, h, z, z1, pick()] : [30, 44, 0, h, z, z1, pick()]);
      z = z1; if (z >= 34) break;
    }
  }
  return out;
};

// ---------------------------------------------------------------------------------------------------------------
// scene pieces
const SceneSetup: React.FC = () => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    RectAreaLightUniformsLib.init();
    const pm = new THREE.PMREMGenerator(gl);
    const tx = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return tx;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = 0.32;
  scene.background = new THREE.Color('#dfe9f1');
  if (!(scene.fog instanceof THREE.FogExp2)) scene.fog = new THREE.FogExp2('#e3eaee', 0.0025);
  return null;
};

const skyMat = () => new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `varying vec3 vD; void main(){ float h = clamp(vD.y, 0.0, 1.0);
    vec3 hor = vec3(0.90, 0.93, 0.95), zen = vec3(0.47, 0.66, 0.86);
    gl_FragColor = vec4(mix(hor, zen, pow(h, 0.55)), 1.0); }`,
});

const Sun: React.FC<{focus: THREE.Vector3; span: number}> = ({focus, span}) => {
  const light = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#FFEFD6', 3.6);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0002; l.shadow.radius = 2;
    return l;
  }, []);
  light.position.copy(focus.clone().add(SUN.clone().multiplyScalar(90)));
  light.target.position.copy(focus); light.target.updateMatrixWorld();
  const c = light.shadow.camera as THREE.OrthographicCamera;
  c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.near = 1; c.far = 200; c.updateProjectionMatrix();
  light.shadow.normalBias = 0.01 + span * 0.0015;
  return <><primitive object={light} /><primitive object={light.target} /></>;
};

const Town: React.FC = () => {
  const tx = textures();
  const blocks = React.useMemo(buildBlocks, []);
  const roof = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#9a7466', roughness: 0.9}), []);
  const mats = React.useMemo(() => Object.fromEntries(FACADES.map((c) => [c, new THREE.MeshStandardMaterial({map: tx.facade, color: c, roughness: 0.88})])), [tx]);
  const geos = React.useMemo(() => blocks.map(([a, b, c, d, e, f]) => blockGeo(a, b, c, d, e, f)), [blocks]);
  // our building: facade with the one real window, the mass around the room
  const ours = React.useMemo(() => {
    const H = 12, X0 = -4.5, X1 = 4.5, Z1 = 46;
    const fac = [blockGeo(X0, WIN.x0, 0, H, FZ0, FZ1), blockGeo(WIN.x1, X1, 0, H, FZ0, FZ1), blockGeo(WIN.x0, WIN.x1, 0, WIN.y0, FZ0, FZ1),
      blockGeo(WIN.x0, WIN.x1, WIN.y1, H, FZ0, FZ1)];
    const mass = [blockGeo(X0, ROOM.x0, 0, H, FZ1, Z1), blockGeo(ROOM.x1, X1, 0, H, FZ1, Z1), blockGeo(ROOM.x0, ROOM.x1, 0, ROOM.y0, FZ1, Z1),
      blockGeo(ROOM.x0, ROOM.x1, ROOM.y1, H, FZ1, Z1), blockGeo(ROOM.x0, ROOM.x1, ROOM.y0, ROOM.y1, ROOM.z1, Z1)];
    return {fac, mass};
  }, []);
  const ourMat = mats['#EFE6D8'];
  const trees = React.useMemo(() => {
    const pts: [number, number, number][] = [];
    const r = rng(12);
    for (let z = -29; z <= 27; z += 7) { pts.push([-24.5, z, 0.9 + r() * 0.25]); pts.push([24.5, z + 3, 0.9 + r() * 0.25]); }
    for (const x of [-20, -13.5, 13.5, 20]) pts.push([x, -33, 0.95 + r() * 0.2]);
    return pts;
  }, []);
  const trunk = React.useMemo(() => { const g = new THREE.CylinderGeometry(0.14, 0.2, 2.8, 10); g.translate(0, 1.4, 0); return g; }, []);
  const crown = React.useMemo(() => { const g = new THREE.IcosahedronGeometry(2.3, 2); g.scale(1, 0.85, 1); g.translate(0, 4.4, 0); return g; }, []);
  const trunkMat = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#6b5544', roughness: 0.95}), []);
  const crownMat = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#6f8d4f', roughness: 0.92}), []);
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[220, 220, 1, 1]} />
        <meshStandardMaterial map={tx.paving} roughness={0.92} color="#ffffff" />
      </mesh>
      <PavingRepeat />
      {geos.map((g, i) => (
        <mesh key={i} geometry={g} material={[mats[blocks[i][6]], mats[blocks[i][6]], roof, roof, mats[blocks[i][6]], mats[blocks[i][6]]]} castShadow receiveShadow />
      ))}
      {ours.fac.map((g, i) => <mesh key={`f${i}`} geometry={g} material={[ourMat, ourMat, roof, ourMat, ourMat, ourMat]} castShadow receiveShadow />)}
      {ours.mass.map((g, i) => <mesh key={`m${i}`} geometry={g} material={[ourMat, ourMat, roof, ourMat, ourMat, ourMat]} castShadow receiveShadow />)}
      {trees.map(([x, z, s], i) => (
        <group key={`t${i}`} position={[x, 0, z]} scale={[s, s, s]}>
          <mesh geometry={trunk} material={trunkMat} castShadow receiveShadow />
          <mesh geometry={crown} material={crownMat} castShadow receiveShadow />
        </group>
      ))}
    </>
  );
};
/** the paving texture repeats every 6 m on the 220 m ground plane */
const PavingRepeat: React.FC = () => { const tx = textures(); tx.paving.repeat.set(220 / 6, 220 / 6); return null; };

/** The bathroom: tiled wall with the window (right sash closed, frosted; left sash swung in), quartz counter. */
const Bathroom: React.FC = () => {
  const tx = textures();
  const tileMat = React.useMemo(() => { const m = new THREE.MeshStandardMaterial({map: tx.tiles, roughness: 0.32, color: '#ffffff'}); return m; }, [tx]);
  const skin = React.useMemo(() => {
    const g = [blockGeo(ROOM.x0, WIN.x0, ROOM.y0, ROOM.y1, FZ1, SKIN), blockGeo(WIN.x1, ROOM.x1, ROOM.y0, ROOM.y1, FZ1, SKIN),
      blockGeo(WIN.x0, WIN.x1, ROOM.y0, WIN.y0, FZ1, SKIN), blockGeo(WIN.x0, WIN.x1, WIN.y1, ROOM.y1, FZ1, SKIN)];
    g.forEach((x) => { const uv = x.attributes.uv; const p = x.attributes.position; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) + 0.5, p.getY(i)); });
    return g;
  }, []);
  const quartz = React.useMemo(() => { tx.quartz.repeat.set(2, 2); return new THREE.MeshPhysicalMaterial({map: tx.quartz, roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.25}); }, [tx]);
  const white = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#f4f2ee', roughness: 0.45}), []);
  const frost = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#eef3f6', emissive: '#e9f1f7', emissiveIntensity: 1.25, roughness: 0.6,
    transparent: true, opacity: 0.97}), []);
  const area = React.useMemo(() => {
    const l = new THREE.RectAreaLight('#f2f7ff', 2.2, WIN.x1 - WIN.x0, WIN.y1 - WIN.y0);
    l.position.set(0, (WIN.y0 + WIN.y1) / 2, FZ1 + 0.02); l.lookAt(0, (WIN.y0 + WIN.y1) / 2, 40); return l;
  }, []);
  // late-day sun through the open sash: a spot just inside the window, so it lights only the counter
  const beam = React.useMemo(() => {
    // in the window opening, 23 deg above the counter: a long, crisp shadow toward the camera; the cone points into
    // the room only, so the shaded facade outside stays unlit
    const l = new THREE.SpotLight('#FFDCA8', 11, 3, 0.5, 0.75, 2);
    l.position.set(-0.31, 8.25, 34.1); l.target.position.copy(TEST); l.target.updateMatrixWorld();
    l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 0.2; l.shadow.camera.far = 2.5;
    l.shadow.bias = -0.0004; l.shadow.normalBias = 0.003; l.shadow.radius = 4;
    return l;
  }, []);
  const bar = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
    <mesh position={[(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]} material={white} castShadow receiveShadow><boxGeometry args={[x1 - x0, y1 - y0, z1 - z0]} /></mesh>;
  const f = 0.06, zF0 = 34.13, zF1 = 34.22;
  const sash = (w: number, frosted: boolean) => (
    <>
      {bar(0, w, 0, f * 0.8, -0.02, 0.02)}{bar(0, w, WIN.y1 - WIN.y0 - 2 * f - f * 0.8, WIN.y1 - WIN.y0 - 2 * f, -0.02, 0.02)}
      {bar(0, f * 0.8, 0, WIN.y1 - WIN.y0 - 2 * f, -0.02, 0.02)}{bar(w - f * 0.8, w, 0, WIN.y1 - WIN.y0 - 2 * f, -0.02, 0.02)}
      {frosted && <mesh position={[w / 2, (WIN.y1 - WIN.y0 - 2 * f) / 2, 0]} material={frost}><planeGeometry args={[w - f * 1.6, WIN.y1 - WIN.y0 - 2 * f - f * 1.6]} /></mesh>}
    </>
  );
  const sw = (WIN.x1 - WIN.x0) / 2 - f;
  return (
    <>
      {skin.map((g, i) => <mesh key={i} geometry={g} material={tileMat} receiveShadow />)}
      {/* side walls, back wall, ceiling (painted) */}
      <mesh position={[ROOM.x0 + 0.001, (ROOM.y0 + ROOM.y1) / 2, (SKIN + ROOM.z1) / 2]} rotation={[0, Math.PI / 2, 0]} material={tileMat}><planeGeometry args={[ROOM.z1 - SKIN, 3]} /></mesh>
      <mesh position={[ROOM.x1 - 0.001, (ROOM.y0 + ROOM.y1) / 2, (SKIN + ROOM.z1) / 2]} rotation={[0, -Math.PI / 2, 0]} material={tileMat}><planeGeometry args={[ROOM.z1 - SKIN, 3]} /></mesh>
      <mesh position={[0, ROOM.y1 - 0.001, (SKIN + ROOM.z1) / 2]} rotation={[Math.PI / 2, 0, 0]} material={white}><planeGeometry args={[3, ROOM.z1 - SKIN]} /></mesh>
      {/* window: outer frame in the reveal, right sash closed (frosted), left sash swung into the room */}
      {bar(WIN.x0, WIN.x1, WIN.y0, WIN.y0 + f, zF0, zF1)}{bar(WIN.x0, WIN.x1, WIN.y1 - f, WIN.y1, zF0, zF1)}
      {bar(WIN.x0, WIN.x0 + f, WIN.y0, WIN.y1, zF0, zF1)}{bar(WIN.x1 - f, WIN.x1, WIN.y0, WIN.y1, zF0, zF1)}
      <group position={[0, WIN.y0 + f, 34.17]}>{sash(sw, true)}</group>
      <group position={[WIN.x0 + f, WIN.y0 + f, 34.2]} rotation={[0, -1.45, 0]}>{sash(sw, true)}</group>
      {/* sill */}
      <mesh position={[0, WIN.y0 - 0.012, SKIN + 0.03]} material={quartz} receiveShadow castShadow><boxGeometry args={[1.36, 0.024, 0.08]} /></mesh>
      {/* counter + cabinet */}
      <mesh position={[0, TOP - 0.02, (SKIN + 34.92) / 2]} material={quartz} receiveShadow castShadow><boxGeometry args={[1.9, 0.04, 34.92 - SKIN]} /></mesh>
      <mesh position={[0, (ROOM.y0 + TOP - 0.04) / 2, (SKIN + 34.9) / 2]} material={white} receiveShadow><boxGeometry args={[1.86, TOP - 0.04 - ROOM.y0, 34.9 - SKIN - 0.03]} /></mesh>
      <primitive object={area} />
      <primitive object={beam} /><primitive object={beam.target} />
    </>
  );
};

/** The lateral-flow test (21 x 72 x 5.5 mm), C line printed, T line darkening in by `tline` (0..1). */
const TestKit: React.FC<{tline: number}> = ({tline}) => {
  const tx = textures();
  // moulded cassette: a rounded rectangle (21 x 72 mm, 3 mm corners) extruded 4 mm with a 0.75 mm bevel = 5.5 mm tall
  const body = React.useMemo(() => {
    const w = 0.021 - 0.0015, d = 0.072 - 0.0015, r = 0.0025, sh = new THREE.Shape();
    sh.moveTo(-w / 2 + r, -d / 2); sh.lineTo(w / 2 - r, -d / 2); sh.quadraticCurveTo(w / 2, -d / 2, w / 2, -d / 2 + r);
    sh.lineTo(w / 2, d / 2 - r); sh.quadraticCurveTo(w / 2, d / 2, w / 2 - r, d / 2); sh.lineTo(-w / 2 + r, d / 2);
    sh.quadraticCurveTo(-w / 2, d / 2, -w / 2, d / 2 - r); sh.lineTo(-w / 2, -d / 2 + r); sh.quadraticCurveTo(-w / 2, -d / 2, -w / 2 + r, -d / 2);
    const g = new THREE.ExtrudeGeometry(sh, {depth: 0.004, bevelEnabled: true, bevelThickness: 0.00075, bevelSize: 0.00075, bevelSegments: 5, curveSegments: 10});
    g.rotateX(-Math.PI / 2); g.translate(0, 0.00075, 0);   // shape plane -> the counter; extrusion goes up; base at y = 0
    g.computeVertexNormals();
    return g;
  }, []);
  const plastic = React.useMemo(() => new THREE.MeshPhysicalMaterial({color: '#fbfaf7', roughness: 0.45, clearcoat: 0.25, clearcoatRoughness: 0.4}), []);
  const top = React.useMemo(() => new THREE.MeshStandardMaterial({map: tx.testTop, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2}), [tx]);
  const membrane = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#ffffff', emissive: '#fff8f4', emissiveIntensity: 0.18, roughness: 0.95}), []);
  const well = React.useMemo(() => new THREE.MeshStandardMaterial({color: '#d9d3ca', roughness: 0.9}), []);
  const lineMat = (o: number) => new THREE.MeshStandardMaterial({color: '#9c0b3a', alphaMap: tx.testLine, transparent: true, opacity: o, roughness: 0.9,
    polygonOffset: true, polygonOffsetFactor: -4});
  const cMat = React.useMemo(() => lineMat(1), [tx]);
  const tMat = React.useMemo(() => lineMat(0), [tx]);
  tMat.opacity = tline;
  const contactMat = React.useMemo(() => new THREE.MeshBasicMaterial({color: '#000000', alphaMap: tx.contact, transparent: true, opacity: 0.38, depthWrite: false,
    polygonOffset: true, polygonOffsetFactor: -1}), [tx]);
  const y = 0.00275, mm = 0.001;
  return (
    <group position={TEST} rotation={[0, TEST_YAW, 0]}>
      <mesh position={[0, 0.00025, 0]} rotation={[-Math.PI / 2, 0, 0]} material={contactMat}><planeGeometry args={[0.03, 0.084]} /></mesh>
      <mesh geometry={body} material={plastic} castShadow receiveShadow />
      <group position={[0, 2 * y + 0.00002, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        {/* membrane in the result window (5.8 x 21 mm, centred +6 mm); the well at -22 mm, toward the camera */}
        <mesh position={[0, 6 * mm, 0.00001]} material={membrane}><planeGeometry args={[5.8 * mm, 21 * mm]} /></mesh>
        <mesh position={[0, -22 * mm, 0.00001]} material={well}><circleGeometry args={[4.1 * mm, 40]} /></mesh>
        <mesh position={[0, 11.5 * mm, 0.00003]} material={cMat}><planeGeometry args={[5.4 * mm, 1.7 * mm]} /></mesh>
        <mesh position={[0, 1.5 * mm, 0.00003]} material={tMat}><planeGeometry args={[5.4 * mm, 1.7 * mm]} /></mesh>
        <mesh position={[0, 0, 0.00005]} material={top}><planeGeometry args={[0.0205, 0.0715]} /></mesh>
      </group>
    </group>
  );
};
// printed face: canvas y (mm from the far end) = 36 - plane y; window 19.5..40.5 mm, C at +11.5, T at +1.5, well at -22.

/** 1,000 figures (instanced: body + head), sun shadows. State colours are set per frame. */
type People = {body: THREE.InstancedMesh; head: THREE.InstancedMesh};
const usePeople = () => React.useMemo((): People => {
  const legs = new THREE.CapsuleGeometry(0.13, 0.6, 4, 12); legs.translate(0, 0.43, 0);
  const torso = new THREE.CapsuleGeometry(0.2, 0.36, 4, 14); torso.scale(1.12, 1, 0.74); torso.translate(0, 1.11, 0);
  const bodyG = mergeGeometries([legs, torso])!;
  const headG = new THREE.SphereGeometry(0.128, 20, 14); headG.translate(0, 1.67, 0);
  const body = new THREE.InstancedMesh(bodyG, new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.78}), N);
  const head = new THREE.InstancedMesh(headG, new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.7}), N);
  for (const m of [body, head]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); }
  const c = new THREE.Color();
  for (let i = 0; i < N; i++) { body.setColorAt(i, c.set('#ffffff')); head.setColorAt(i, c.set('#ffffff')); }
  return {body, head};
}, []);

const Ring: React.FC<{at: THREE.Vector3; color: string; o: number; r?: number; w?: number; glow?: number}> = ({at, color, o, r = 0.5, w = 0.12, glow = 1}) => {
  if (o <= 0.003) return null;
  const tx = textures();
  return (
    <group position={[at.x, 0.03, at.z]} rotation={[-Math.PI / 2, 0, 0]}>
      <mesh renderOrder={5}><ringGeometry args={[r, r + w, 48]} /><meshBasicMaterial color={color} transparent opacity={o} toneMapped={false} depthWrite={false} /></mesh>
      <mesh renderOrder={4} position={[0, 0, -0.005]}><planeGeometry args={[r * 4.2, r * 4.2]} />
        <meshBasicMaterial color={color} alphaMap={tx.ringGlow} transparent opacity={0.75 * o * glow} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
    </group>
  );
};

const Flash: React.FC<{t: number; t0: number; x: number; y: number; color: string; W: number; H: number; power?: number}> = ({t, t0, x, y, color, W, H, power = 1}) => {
  const a = bumpAt(t, t0, 0.22) * (t >= t0 ? 1 : 0) * power;
  if (a < 0.01) return null;
  return <div style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', opacity: Math.min(1, a),
    background: `radial-gradient(circle at ${x}px ${y}px, ${color} 0%, ${color}88 ${0.12 * H}px, transparent ${0.5 * Math.max(W, H)}px)`}} />;
};

// ---------------------------------------------------------------------------------------------------------------
export const BayesPositiveReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const crowd = React.useMemo(buildCrowd, []);
  const people = usePeople();
  const sky = React.useMemo(skyMat, []);
  const pops = POP_OFF.map((o) => v.scan + o);

  // ---- camera: test close-up -> crane up and out of the window -> overhead -> dive to the row -> slow push
  const WINC = TEST.clone().add(new THREE.Vector3(-0.0011, 0, 0.0038));      // just below the result window, toward the well
  const C0 = {pos: WINC.clone().add(new THREE.Vector3(0.042, 0.158, 0.116)), look: WINC.clone(), fov: 32};
  const C0b = {pos: WINC.clone().add(new THREE.Vector3(0.037, 0.142, 0.104)), look: WINC.clone(), fov: 32};
  const path = React.useMemo(() => new THREE.CatmullRomCurve3([C0b.pos.clone(), new THREE.Vector3(0.14, 8.28, 34.8), new THREE.Vector3(-0.28, 8.8, 34.12),
    new THREE.Vector3(-0.25, 10.5, 30.8), new THREE.Vector3(0.0, 22, 31.5), new THREE.Vector3(0.0, 35, 35), new THREE.Vector3(0.0, 42, 36)], false, 'centripetal'), []);
  const L_OUT = new THREE.Vector3(-0.3, 1.5, 4), L_SQ = new THREE.Vector3(0, 0, -4);
  const OV0 = {pos: new THREE.Vector3(0.0, 42, 36), look: L_SQ.clone(), fov: 40};
  const OV1 = {pos: new THREE.Vector3(1.0, 40.5, 34.8), look: new THREE.Vector3(0.4, 0, -3.6), fov: 40};
  const LN0 = {pos: new THREE.Vector3(LINE.cx, 5.7, 33.3), look: new THREE.Vector3(LINE.cx, 1.05, 24.4), fov: 58};
  const LN1 = {pos: new THREE.Vector3(LINE.cx + 0.2, 5.3, 32.7), look: new THREE.Vector3(LINE.cx, 1.05, 24.4), fov: 56};
  let cam: Cam;
  if (t < v.pull) cam = mixCam(C0, C0b, smoother(t / v.pull));
  else if (t < v.square) {
    const s = smoother((t - v.pull) / (v.square - v.pull)), lam = 4.4;
    const u = (Math.exp(lam * s) - 1) / (Math.exp(lam) - 1);       // exponential speed-up: a power-of-ten pull-back
    const pos = path.getPointAt(u);
    // blend look *directions* (a blend of look points cut through the wall): at the test -> out over the square
    // -> down at the crowd
    const w1 = smoother((pos.y - 8.04) / (8.7 - 8.04)), w2 = smoother((pos.y - 10.5) / (40 - 10.5));
    const dTest = C0b.look.clone().sub(pos).normalize(), dOut = L_OUT.clone().sub(pos).normalize(), dSq = L_SQ.clone().sub(pos).normalize();
    const dir = dTest.clone().lerp(dOut, w1).normalize().lerp(dSq, w2).normalize();
    const look = pos.clone().add(dir.multiplyScalar(6));
    cam = {pos, look, fov: lerp(32, 40, smoother((pos.y - 8.6) / 30))};
  } else cam = mixCam(OV0, OV1, smooth((t - v.square) / (v.gather - v.square)));
  if (t >= v.gather) {
    const kd = smoother((t - v.gather) / 2.0);
    cam = mixCam(cam, LN0, kd);
    if (t > v.gather + 2.0) cam = mixCam(LN0, LN1, smooth((t - v.gather - 2.0) / (v.dur - v.gather - 2.0)));
  }
  const shake = (t0: number, amp: number) => { const a = bumpAt(t, t0, 0.18) * amp; return new THREE.Vector3(Math.sin(t * 61) * a, Math.sin(t * 47 + 1) * a, 0); };
  const sh = shake(v.drop, 0.05).add(shake(v.nine, 0.07));
  cam = {pos: cam.pos.clone().add(sh), look: cam.look.clone().add(sh), fov: cam.fov};
  const camD = cam.pos.distanceTo(cam.look);

  // ---- people: positions, the 11 lifting out to the row, state colours
  const posOf = (i: number): {at: THREE.Vector3; yaw: number; lift: number} => {
    const pp = crowd.people[i], kk = crowd.pos.indexOf(i);
    const sway = Math.sin(t * 1.3 + pp.ph) * 0.012;
    const base = new THREE.Vector3(pp.x + sway, 0, pp.z);
    if (kk < 0) return {at: base, yaw: pp.yaw, lift: 0};
    const s = crowd.slot[kk], g0 = v.gather + 0.06 * s, u = clamp01((t - g0) / 1.5);
    const e = smoother(u), dst = lineAt(s);
    const at = base.clone().lerp(dst, e);
    at.y = 2.6 * Math.sin(Math.PI * e);
    return {at, yaw: lerp(pp.yaw, Math.round(pp.yaw / Math.PI) * Math.PI, e), lift: Math.sin(Math.PI * e)};
  };
  const cascadeAt = (s: number) => {
    const order = [...Array(11).keys()].filter((x) => x !== crowd.slot[0]);
    return v.drop + 0.0625 * order.indexOf(s);
  };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), cB = new THREE.Color(), cH = new THREE.Color();
  const cRed = new THREE.Color(RED), cAmb = new THREE.Color(AMBER), cGrn = new THREE.Color(GREEN);
  const state: {at: THREE.Vector3; col: string; o: number; you: boolean; sick: boolean}[] = [];
  for (let i = 0; i < N; i++) {
    const pp = crowd.people[i], {at, yaw} = posOf(i), kk = crowd.pos.indexOf(i);
    let pop = 0;
    cB.set(TONES[pp.tone]); cH.set(HAIR[pp.hair]);
    if (i === crowd.sick) {
      const red = smooth((t - v.square) / 0.35);
      cB.lerp(cRed, red).multiplyScalar(1 + 0.35 * red);
      pop = bumpAt(t, pops[0], 0.15) * (t >= pops[0] ? 1 : 0);
    } else if (kk > 0) {
      const amb = smooth((t - pops[kk]) / 0.06), grn = smooth((t - cascadeAt(crowd.slot[kk])) / 0.12);
      const c = cAmb.clone().lerp(cGrn, grn);
      cB.lerp(c, amb).multiplyScalar(1 + 0.3 * amb);
      pop = (bumpAt(t, pops[kk], 0.15) * (t >= pops[kk] ? 1 : 0)) + 0.6 * bumpAt(t, cascadeAt(crowd.slot[kk]), 0.12) * (t >= cascadeAt(crowd.slot[kk]) ? 1 : 0);
    }
    const s = pp.s * (1 + 0.22 * pop);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
    m4.compose(at, q, sc.set(s, pp.s * (1 + 0.1 * pop), s));
    people.body.setMatrixAt(i, m4); people.head.setMatrixAt(i, m4);
    people.body.setColorAt(i, cB); people.head.setColorAt(i, cH);
  }
  people.body.instanceMatrix.needsUpdate = true; people.head.instanceMatrix.needsUpdate = true;
  people.body.instanceColor!.needsUpdate = true; people.head.instanceColor!.needsUpdate = true;

  // rings under the sick one and the positives
  const rings: React.ReactNode[] = [];
  crowd.pos.forEach((i, kk) => {
    const {at, lift} = posOf(i);
    const sick = kk === 0;
    const on = sick ? smooth((t - v.square) / 0.35) : smooth((t - pops[kk]) / 0.08);
    if (on <= 0.003) return;
    const ringPop = 1 + 0.6 * bumpAt(t, sick ? v.square : pops[kk], 0.25);
    const grn = sick ? 0 : smooth((t - cascadeAt(crowd.slot[kk])) / 0.12);
    const col = sick ? RED : css(cAmb.clone().lerp(cGrn, grn));
    const pulse = sick ? 1 + 0.15 * Math.sin(t * 5.5) : 1;
    const big = camD > 30 ? 1.4 : 0.8;                // larger from high up; smaller in the group photo
    const o = on * (1 - 0.7 * lift) * (sick ? 1 : 1 - 0.8 * grn);
    rings.push(<Ring key={kk} at={at} color={col} o={o} r={0.42 * ringPop * pulse * big} w={0.12 * big}
      glow={sick ? 1.3 + 0.6 * bumpAt(t, v.drop, 0.6) : camD > 30 ? 1 : 0.4} />);
    if (i === crowd.you) {
      const yo = smooth((t - v.you) / 0.25);
      rings.push(<Ring key="you" at={at} color="#ffffff" o={yo} r={0.44 * (1 + 0.5 * bumpAt(t, v.you, 0.2))} w={0.09} glow={0.3} />);
    }
  });

  // ---- scanner: a light band + curtain sweeping the square from the top of the frame to the bottom
  const sdt = t - v.scan, scanO = smooth(sdt / 0.25) * (1 - smooth((sdt - SCAN_DUR + 0.2) / 0.3));
  const sz = scanZ(Math.min(Math.max(sdt, 0), SCAN_DUR));
  const tx = textures();

  // ---- T line, sun shadow focus
  const tline = 0.45 + 0.55 * smooth(t / 1.0);
  const span = Math.max(1.5, Math.min(38, camD * 0.58));

  // ---- HUD helpers
  const youAt = projectN(posOf(crowd.you).at.clone().add(new THREE.Vector3(0, 2.05, 0)), cam, W, H);
  const sickAt = projectN(posOf(crowd.sick).at.clone().add(new THREE.Vector3(0, 1.0, 0)), cam, W, H);
  const rowAt = projectN(new THREE.Vector3(LINE.cx, 1.0, LINE.z), cam, W, H);
  const count = pops.filter((x) => t >= x).length;
  const lastPop = pops.filter((x) => t >= x).pop() ?? -9;

  // panels: a soft cream band behind the top text (and the bottom line at the end)
  const topPanel = 1 - 0.0 * smooth((t - v.pull) / 0.4);
  const botPanel = smooth((t - v.cta) / 0.4);
  const tagO = 1 - smooth((t - v.pull) / 0.3);
  const chipsO = smooth((t - v.chips) / 0.25) * (1 - smooth((t - v.pull - 0.1) / 0.35));
  const counterO = smooth((t - v.scan) / 0.3) * (1 - smooth((t - v.drop + 0.35) / 0.25));
  const youO = smooth((t - v.you) / 0.25) * (1 - smooth((t - v.cta + 0.3) / 0.25));
  const chip99O = smooth((t - v.drop) / 0.2);
  const crack = clamp01((t - v.nine) / 0.9);
  const nineO = smooth((t - v.nine) / 0.08);
  const nineS = t < v.nine ? 1.8 : 1 + 0.8 * Math.exp(-(t - v.nine) / 0.07) * Math.cos((t - v.nine) * 28);

  // the bet's ring: 9% -> 50% -> settles on 99%
  const CH = [{t: '99%', x: AXIS - 226}, {t: '50%', x: AXIS}, {t: '9%', x: AXIS + 226}];
  const ringX = t < v.chips + 0.5 ? CH[2].x : lerp(lerp(CH[2].x, CH[1].x, smoother((t - v.chips - 0.5) / 0.25)), CH[0].x, smoother((t - v.lock + 0.25) / 0.25));
  const ringO = smooth((t - v.chips - 0.45) / 0.15);
  const ringSet = bumpAt(t, v.lock, 0.12) * (t >= v.lock ? 1 : 0);

  return (
    <AbsoluteFill style={{background: '#dfe9f1'}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.92}}
        shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneSetup />
        <RigN cam={cam} />
        <mesh material={sky}><sphereGeometry args={[300, 32, 16]} /></mesh>
        <Sun focus={cam.look.clone()} span={span} />
        <hemisphereLight args={['#dfeaf7', '#a89a82', 0.42]} />
        <Town />
        <Bathroom />
        <TestKit tline={tline} />
        <primitive object={people.body} />
        <primitive object={people.head} />
        {rings}
        {scanO > 0.01 && <>
          <mesh position={[0, 0.04, sz]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={6}>
            <planeGeometry args={[2 * CROWD.a + 8, 5]} />
            <meshBasicMaterial color="#dff6ff" alphaMap={tx.band} transparent opacity={0.85 * scanO} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} />
          </mesh>
          <mesh position={[0, 1.8, sz]} renderOrder={7}>
            <planeGeometry args={[2 * CROWD.a + 8, 3.6]} />
            <meshBasicMaterial color="#e8f8ff" alphaMap={tx.curtain} transparent opacity={0.42 * scanO} toneMapped={false} depthWrite={false} side={THREE.DoubleSide}
              blending={THREE.AdditiveBlending} />
          </mesh>
        </>}
      </ThreeCanvas>

      <Flash t={t} t0={v.square} x={sickAt.x} y={sickAt.y} color="#ff8a8a" W={W} H={H} power={0.35} />
      <Flash t={t} t0={v.drop} x={rowAt.x} y={rowAt.y} color="#fff6e0" W={W} H={H} power={0.55} />
      <Flash t={t} t0={v.nine} x={AXIS * k} y={420 * k} color="#ffffff" W={W} H={H} power={0.7} />

      {/* a soft haze over the top safe band (keeps scenery there soft), and cream bands behind the text */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 260 * k,
        background: 'linear-gradient(to bottom, rgba(240,238,232,0.85) 0%, rgba(240,238,232,0.6) 60%, rgba(240,238,232,0) 100%)'}} />
      {/* cream band behind the top text */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 150 * k, height: 560 * k, opacity: topPanel,
        background: 'linear-gradient(to bottom, rgba(246,241,231,0) 0%, rgba(246,241,231,0.78) 18%, rgba(246,241,231,0.72) 62%, rgba(246,241,231,0) 100%)'}} />
      {botPanel > 0.01 && <div style={{position: 'absolute', left: 0, right: 0, top: 1240 * k, height: 300 * k, opacity: botPanel,
        background: 'linear-gradient(to bottom, rgba(246,241,231,0) 0%, rgba(246,241,231,0.8) 30%, rgba(246,241,231,0.8) 70%, rgba(246,241,231,0) 100%)'}} />}

      {/* "99% ACCURATE": a printed tag beside the test */}
      {tagO > 0.01 && <div style={{position: 'absolute', left: (AXIS - 175) * k, top: 470 * k, width: 350 * k, opacity: tagO, textAlign: 'center'}}>
        <span style={{display: 'inline-block', padding: `${10 * k}px ${26 * k}px`, borderRadius: 999, background: INK, color: CREAM,
          whiteSpace: 'nowrap', fontFamily: SANSF, fontWeight: 700, fontSize: 44 * k, letterSpacing: 3 * k, boxShadow: `0 ${6 * k}px ${20 * k}px rgba(0,0,0,0.25)`}}>99% ACCURATE</span>
      </div>}

      {/* the bet: ARE YOU SICK?  99% · 50% · 9%, a ring settles on 99% */}
      {chipsO > 0.01 && <div style={{position: 'absolute', inset: 0, opacity: chipsO}}>
        <div style={{position: 'absolute', left: (AXIS - 400) * k, width: 800 * k, top: 1160 * k, textAlign: 'center', fontFamily: SERIF, fontWeight: 700,
          fontSize: 62 * k, color: INK, textShadow: `0 0 ${18 * k}px rgba(246,241,231,0.95), 0 0 ${8 * k}px rgba(246,241,231,0.95)`}}>ARE YOU SICK?</div>
        {CH.map((c, i) => {
          const sl = smoother((t - v.chips - 0.1 * i) / 0.3);
          const picked = i === 0 && t >= v.lock;
          return <div key={i} style={{position: 'absolute', left: (c.x - 100) * k, top: (1262 + (1 - sl) * 60) * k, width: 200 * k, height: 108 * k, opacity: sl,
            borderRadius: 26 * k, background: CREAM, boxShadow: `0 ${8 * k}px ${24 * k}px rgba(0,0,0,0.22)`, display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: SERIF, fontWeight: 700, fontSize: 66 * k, color: picked ? ACC : INK}}>{c.t}</div>;
        })}
        {ringO > 0.01 && <div style={{position: 'absolute', left: (ringX - 116) * k, top: (1246 - 6 * ringSet) * k, width: 232 * k, height: (140 + 12 * ringSet) * k,
          borderRadius: 34 * k, border: `${7 * k}px solid ${ACC}`, boxSizing: 'border-box', opacity: ringO, transform: `scale(${1 + 0.06 * ringSet})`}} />}
      </div>}

      {/* the sick one: a red marker while the headline names it */}
      {(() => {
        const o = smooth((t - v.square) / 0.3) * (1 - smooth((t - v.scan - 0.3) / 0.4));
        if (o < 0.01 || !sickAt.vis) return null;
        const bob = Math.sin((t - v.square) * 6) * 6 * k;
        return <div style={{position: 'absolute', left: sickAt.x, top: sickAt.y - 46 * k + bob, opacity: o, transform: 'translate(-50%, -100%)',
          width: 0, height: 0, borderLeft: `${22 * k}px solid transparent`, borderRight: `${22 * k}px solid transparent`, borderTop: `${30 * k}px solid ${RED}`,
          filter: `drop-shadow(0 ${3 * k}px ${6 * k}px rgba(0,0,0,0.35))`}} />;
      })()}

      {/* POSITIVE counter */}
      {counterO > 0.01 && <div style={{position: 'absolute', left: (AXIS - 260) * k, width: 520 * k, top: 236 * k, opacity: counterO, display: 'flex', justifyContent: 'center'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22 * k, padding: `${8 * k}px ${34 * k}px`, borderRadius: 999, background: AMBER,
          boxShadow: `0 ${8 * k}px ${26 * k}px rgba(0,0,0,0.25)`}}>
          <span style={{fontFamily: SANSF, fontWeight: 700, fontSize: 48 * k, letterSpacing: 3 * k, color: INK}}>POSITIVE</span>
          <span style={{fontFamily: SERIF, fontWeight: 700, fontSize: 96 * k, lineHeight: 1.05, color: INK, display: 'inline-block', minWidth: 110 * k, textAlign: 'center',
            transform: `scale(${1 + 0.25 * bumpAt(t, lastPop, 0.1)})`}}>{count}</span>
        </div>
      </div>}

      {/* YOU pin over the white ring */}
      {youO > 0.01 && youAt.vis && <div style={{position: 'absolute', left: youAt.x, top: youAt.y, opacity: youO, transform: `translate(-50%, -100%) scale(${1 + 0.3 * bumpAt(t, v.you, 0.15)})`}}>
        <div style={{padding: `${6 * k}px ${22 * k}px`, borderRadius: 999, background: '#ffffff', fontFamily: SANSF, fontWeight: 700, fontSize: 48 * k, letterSpacing: 3 * k, color: INK,
          boxShadow: `0 ${6 * k}px ${18 * k}px rgba(0,0,0,0.3)`}}>YOU</div>
        <div style={{width: 0, height: 0, margin: '0 auto', borderLeft: `${14 * k}px solid transparent`, borderRight: `${14 * k}px solid transparent`, borderTop: `${16 * k}px solid #ffffff`}} />
      </div>}

      {/* the bet's 99% chip comes back as the row resolves, then cracks when 9% lands */}
      {chip99O > 0.01 && crack < 1 && (() => {
        const fall = Math.max(0, t - v.nine), dy = 900 * fall * fall, rot = 40 * fall, sep = 60 * smooth(fall / 0.25);
        const o = chip99O * (1 - smooth((fall - 0.4) / 0.4));
        const half = (side: -1 | 1) => (
          <div key={side} style={{position: 'absolute', left: (AXIS - 130 + side * sep) * k, top: (300 + dy) * k, width: 260 * k, height: 132 * k, opacity: o,
            transform: `rotate(${side * rot}deg)`, transformOrigin: side < 0 ? '0% 100%' : '100% 100%',
            clipPath: side < 0 ? 'polygon(0 0, 52% 0, 44% 35%, 56% 62%, 47% 100%, 0 100%)' : 'polygon(52% 0, 100% 0, 100% 100%, 47% 100%, 56% 62%, 44% 35%)',
            borderRadius: 30 * k, background: CREAM, boxShadow: `0 ${8 * k}px ${24 * k}px rgba(0,0,0,0.22)`, display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: SERIF, fontWeight: 700, fontSize: 84 * k, color: INK, textDecoration: t >= v.nine ? 'none' : 'none'}}>
            99%</div>
        );
        const shakeX = t < v.nine ? Math.sin(t * 70) * 6 * smooth((t - v.drop - 0.1) / 0.3) : 0;
        if (t < v.nine) return <div style={{position: 'absolute', left: (AXIS - 130 + shakeX) * k, top: 300 * k, width: 260 * k, height: 132 * k, opacity: o,
          borderRadius: 30 * k, background: CREAM, boxShadow: `0 ${8 * k}px ${24 * k}px rgba(0,0,0,0.22)`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: SERIF, fontWeight: 700, fontSize: 84 * k, color: INK}}>99%</div>;
        return <>{half(-1)}{half(1)}</>;
      })()}

      {/* 9% slams in */}
      {nineO > 0.01 && <div style={{position: 'absolute', left: (AXIS - 300) * k, width: 600 * k, top: 222 * k, textAlign: 'center', opacity: nineO,
        transform: `scale(${nineS})`, transformOrigin: '50% 60%', fontFamily: SERIF, fontWeight: 700, fontSize: 330 * k, lineHeight: 1, color: RED,
        textShadow: `0 ${6 * k}px ${30 * k}px rgba(120,10,20,0.25), 0 0 ${50 * k}px rgba(255,255,255,0.9)`}}>9%</div>}
    </AbsoluteFill>
  );
};
