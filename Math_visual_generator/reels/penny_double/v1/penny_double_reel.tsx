/** penny_double reel hero (vertical 1080x1920): "$1 million now, or 1¢ doubled for 30 days?" (REELS_PLANS #64, standalone:
 * reels/penny_double). A sunlit retro kitchen: a wall calendar flips day by day; a briefcase holds $1,000,000 (100 bundles
 * of 100 plain bills, no real currency design); a generic copper coin (US-cent size, no real design) on the table.
 * Each day's pile (2^(n-1) cents) is drawn at its TRUE volume, coins square-packed in neat stacks (make_spec.py):
 *  days 1-8 one stack · 9-14 stacks of 128 side by side · 15-21 a block on the table · 22-27 the kitchen fills
 *  (level = volume / free floor area; day 27: 1.4 cm under the ceiling) · 28-29 the house bursts · day 30 = the payoff:
 *  day 30's pile stacked in ONE column, 816 km tall: the camera rides its top coin up to orbit.
 * World units: metres; the kitchen floor centre is the origin, the back wall at z = -1.7, the cutaway front at z = +1.7. */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Rig, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Env, canvasTex} from './pizza_table';
import TLraw from './data/penny_double_tl.json';

type Kind = 'stack' | 'stacks' | 'block' | 'room' | 'burst' | 'column';
type Day = {n: number; t: number; cents: number; money: string; kind: Kind; nx?: number; nz?: number; per?: number; level?: number; vol?: number; height?: number};
const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; coin: {d: number; t: number}; room: Record<string, number>;
  days: Day[]; note: [number, number]; chips_hide: [number, number]; stack: number; top_km: string};
const DAYS = TL.days, EV = TL.ev, RM = TL.room;
const D_C = TL.coin.d, R_C = TL.coin.d / 2, T_C = TL.coin.t;
const TABLE_Y = RM.table_h;
const P0 = new THREE.Vector3(-0.02, TABLE_Y, -0.06);              // day 1's coin; copies go beside it (+x) and in front (+z)
const TABLE = {x0: -0.65, x1: 0.65, z0: -0.58, z1: 0.58, th: 0.045};
const CASE = {x: -0.24, z: -0.30, w: 0.36, d: 0.34, h: 0.125, lid: 0.045};
const BUNDLE = {l: 0.156, w: 0.066, h: 0.011};                    // a $10,000 bundle of 100 bills; 2 x 5 x 10 = 100 bundles
const HW = RM.w / 2, HD = RM.d / 2, WALL = 0.15;
const RIDGE = 4.55, EAVE_Y = 2.95, EAVE_X = 2.35;
const MOUND_R = 2.5, MOUND_Y = RM.h + 0.15;
const T_SPACE = 15.25, T_ORBIT = 16.5;
const TOP_M = DAYS[29].height ?? 816043.8;
const INK = '#FFF8EC', ACC = '#F08A4B';
const FONT = "'Gill Sans Ultra Bold Condensed', 'Gill Sans MT', sans-serif";
const LAB = "'Segoe UI Semibold', 'Segoe UI', sans-serif";
const R_EARTH = 6371000;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const bounceOut = (x: number) => {
  const t = clamp01(x), n = 7.5625, d = 2.75;
  if (t < 1 / d) return n * t * t;
  if (t < 2 / d) { const s = t - 1.5 / d; return n * s * s + 0.75; }
  if (t < 2.5 / d) { const s = t - 2.25 / d; return n * s * s + 0.9375; }
  const s = t - 2.625 / d; return n * s * s + 0.984375;
};
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------- textures ----------
const useTex = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; setTex(t); }, undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
const rep = (t: THREE.Texture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };

const useTextures = () => React.useMemo(() => {
  const copper = (g: CanvasRenderingContext2D, w: number, h: number, r: () => number) => {
    g.fillStyle = '#E3976B'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < w * h / 60; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '120,60,30' : '255,210,170'},${0.04 + r() * 0.06})`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1); }
  };
  // a generic coin face: raised rim, a ring of dots, a plain star (no real coin's design)
  const faceCol = canvasTex(512, 512, (g, r) => {
    copper(g, 512, 512, r);
    const gr = g.createRadialGradient(200, 190, 20, 256, 256, 260); gr.addColorStop(0, 'rgba(255,225,190,0.35)'); gr.addColorStop(1, 'rgba(90,40,20,0.25)');
    g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
    g.strokeStyle = 'rgba(110,55,28,0.55)'; g.lineWidth = 6; g.beginPath(); g.arc(256, 256, 226, 0, 7); g.stroke();
    g.fillStyle = 'rgba(120,60,30,0.45)';
    for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; g.beginPath(); g.arc(256 + 190 * Math.cos(a), 256 + 190 * Math.sin(a), 7, 0, 7); g.fill(); }
    g.beginPath();
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 48 : 118; g.lineTo(256 + rr * Math.cos(a), 256 + rr * Math.sin(a)); }
    g.closePath(); g.fillStyle = 'rgba(255,214,170,0.35)'; g.fill(); g.strokeStyle = 'rgba(110,55,28,0.5)'; g.lineWidth = 4; g.stroke();
  }, 7);
  const faceBump = canvasTex(512, 512, (g) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512);
    g.strokeStyle = '#fff'; g.lineWidth = 26; g.beginPath(); g.arc(256, 256, 243, 0, 7); g.stroke();
    g.fillStyle = '#9a9a9a';
    for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; g.beginPath(); g.arc(256 + 190 * Math.cos(a), 256 + 190 * Math.sin(a), 8, 0, 7); g.fill(); }
    g.beginPath();
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 48 : 118; g.lineTo(256 + rr * Math.cos(a), 256 + rr * Math.sin(a)); }
    g.closePath(); g.fillStyle = '#bbb'; g.fill();
  }, 8, false);
  // one coin's edge (tile = one coin thick): dark seam, a bright bevel highlight on each rim, copper body with tooling marks
  const edge = canvasTex(64, 32, (g, r) => {
    const gr = g.createLinearGradient(0, 0, 0, 32);
    gr.addColorStop(0, '#2E160A'); gr.addColorStop(0.07, '#6E3A20'); gr.addColorStop(0.16, '#FFD9B8'); gr.addColorStop(0.3, '#E8A47A');
    gr.addColorStop(0.62, '#C9805A'); gr.addColorStop(0.84, '#F7BE96'); gr.addColorStop(0.94, '#7A4126'); gr.addColorStop(1, '#2E160A');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 32);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '90,40,20' : '255,220,190'},${0.05 + r() * 0.08})`; g.fillRect(r() * 64, r() * 32, 2 + r() * 6, 1); }
  }, 9);
  const rough = canvasTex(256, 256, (g, r) => {
    g.fillStyle = '#9a9a9a'; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 2500; i++) { const v = Math.round(90 + r() * 140); g.fillStyle = `rgba(${v},${v},${v},0.35)`; g.beginPath(); g.arc(r() * 256, r() * 256, 1 + r() * 6, 0, 7); g.fill(); }
  }, 26, false);
  rep(rough, 3, 3);
  const skyDome = canvasTex(2048, 1024, (g, r) => {
    const gr = g.createLinearGradient(0, 0, 0, 1024);
    gr.addColorStop(0, '#2C69B5'); gr.addColorStop(0.3, '#6AA3DA'); gr.addColorStop(0.46, '#C6DCEB'); gr.addColorStop(0.5, '#E4EAE4'); gr.addColorStop(1, '#BCC7B4');
    g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
    for (let i = 0; i < 80; i++) {                       // soft cumulus: sunlit tops, blue-grey bellies, thinning toward the horizon
      const cx = r() * 2048, cy = 230 + r() * 260, sx = 60 + r() * 170, sy = 22 + r() * 40 * (1 - (cy - 230) / 400);
      for (let k = 0; k < 8; k++) {
        const x = cx + (r() - 0.5) * sx * 1.6, y = cy + (r() - 0.5) * sy * 0.8, rr = sy * (0.6 + r() * 0.8);
        const c = g.createRadialGradient(x, y - rr * 0.35, 0, x, y, rr * 1.4);
        c.addColorStop(0, 'rgba(255,252,246,0.95)'); c.addColorStop(0.55, 'rgba(230,236,244,0.7)'); c.addColorStop(1, 'rgba(196,212,232,0)');
        g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rr * 1.4 * Math.max(1, sx / sy * 0.4), rr * 1.4, 0, 0, 7); g.fill();
      }
    }
  }, 27);
  const grout = canvasTex(512, 512, (g) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, 512, 512); g.fillStyle = '#000';
    for (let i = 0; i <= 8; i++) { g.fillRect(i * 64 - 3, 0, 6, 512); g.fillRect(0, i * 64 - 3, 512, 6); }
  }, 28, false);
  rep(grout, RM.w / 2.4, RM.d / 2.4);
  const splashDraw = (bump: boolean) => (g: CanvasRenderingContext2D, r: () => number) => {
    g.fillStyle = bump ? '#000' : '#CFC8BA'; g.fillRect(0, 0, 2048, 320);
    for (let y = 0; y < 320; y += 49) for (let x = 0; x < 2048; x += 49) {
      g.fillStyle = bump ? '#fff' : (((x / 49) + (y / 49)) % 9 === 0 ? `hsl(158,38%,${68 + r() * 4}%)` : `hsl(44,28%,${93 + r() * 4}%)`);
      g.fillRect(x + 3, y + 3, 43, 43);
      if (!bump) { const h = g.createLinearGradient(x, y, x + 43, y + 43); h.addColorStop(0, 'rgba(255,255,255,0.45)'); h.addColorStop(1, 'rgba(0,0,0,0.05)'); g.fillStyle = h; g.fillRect(x + 3, y + 3, 43, 43); }
    }
  };
  const splash = canvasTex(2048, 320, splashDraw(false), 29), splashBump = canvasTex(2048, 320, splashDraw(true), 29, false);
  const beam = canvasTex(64, 256, (g) => {
    const gx = g.createLinearGradient(0, 0, 64, 0); gx.addColorStop(0, 'rgba(255,230,190,0)'); gx.addColorStop(0.5, 'rgba(255,230,190,1)'); gx.addColorStop(1, 'rgba(255,230,190,0)');
    g.fillStyle = gx; g.fillRect(0, 0, 64, 256);
    g.globalCompositeOperation = 'destination-in';
    const gy = g.createLinearGradient(0, 0, 0, 256); gy.addColorStop(0, 'rgba(0,0,0,0.2)'); gy.addColorStop(0.25, 'rgba(0,0,0,1)'); gy.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gy; g.fillRect(0, 0, 64, 256);
  }, 30);
  const blob = canvasTex(128, 128, (g) => {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(20,10,4,1)'); gr.addColorStop(0.5, 'rgba(20,10,4,0.55)'); gr.addColorStop(1, 'rgba(20,10,4,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }, 31);
  // a cross-section of neat stacks (tile = one stack wide, one coin thick): rounded shading across, seam on top
  const cut = canvasTex(64, 32, (g) => {
    const gx = g.createLinearGradient(0, 0, 64, 0); gx.addColorStop(0, '#5A2E18'); gx.addColorStop(0.18, '#C47A50'); gx.addColorStop(0.45, '#F4B488');
    gx.addColorStop(0.8, '#B86E46'); gx.addColorStop(1, '#4E2814');
    g.fillStyle = gx; g.fillRect(0, 0, 64, 32);
    g.fillStyle = 'rgba(50,22,10,0.7)'; g.fillRect(0, 0, 64, 4);
  }, 10);
  // the top of a block: a grid of coin faces (tile = one stack)
  const tops = canvasTex(128, 128, (g, r) => {
    g.fillStyle = '#3A1C0E'; g.fillRect(0, 0, 128, 128);
    const gr = g.createRadialGradient(54, 50, 6, 64, 64, 62); gr.addColorStop(0, '#FFC9A0'); gr.addColorStop(0.7, '#E0956A'); gr.addColorStop(1, '#8A4A2A');
    g.fillStyle = gr; g.beginPath(); g.arc(64, 64, 61, 0, 7); g.fill();
    g.strokeStyle = 'rgba(100,50,25,0.6)'; g.lineWidth = 3; g.beginPath(); g.arc(64, 64, 52, 0, 7); g.stroke();
    void r;
  }, 11);
  const floor = canvasTex(1024, 1024, (g, r) => {
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
      g.fillStyle = (i + j) % 2 ? `hsl(158,${32 + r() * 6}%,${70 + r() * 4}%)` : `hsl(42,${40 + r() * 8}%,${91 + r() * 3}%)`;
      g.fillRect(i * 128, j * 128, 128, 128);
    }
    g.fillStyle = 'rgba(255,255,255,0.05)'; for (let i = 0; i < 4000; i++) g.fillRect(r() * 1024, r() * 1024, 2, 2);
  }, 12);
  rep(floor, RM.w / 2.4, RM.d / 2.4);
  const wall = canvasTex(2048, 1366, (g, r) => {
    // back wall, 4.2 x 2.8 m: cream paint, a white-and-mint tile splashback between counter (0.9 m) and wall cabinets
    g.fillStyle = '#F3E9D6'; g.fillRect(0, 0, 2048, 1366);
    const y0 = 1366 * (1 - 1.55 / 2.8), y1 = 1366 * (1 - 0.88 / 2.8);
    const tw = 40;
    for (let y = y0; y < y1; y += tw) for (let x = 0; x < 2048; x += tw) {
      g.fillStyle = ((x / tw + Math.round(y / tw)) % 7 === 0) ? '#9ED6C2' : `hsl(45,30%,${93 + r() * 4}%)`;
      g.fillRect(x + 2, y + 2, tw - 4, tw - 4);
    }
    g.fillStyle = 'rgba(255,240,215,0.25)'; g.fillRect(0, 0, 2048, y0);
  }, 13);
  const side = canvasTex(1024, 700, (g, r) => {
    g.fillStyle = '#F2E6CF'; g.fillRect(0, 0, 1024, 700);
    for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(150,120,80,${r() * 0.04})`; g.fillRect(r() * 1024, r() * 700, 3, 3); }
    g.fillStyle = '#9ED6C2'; g.fillRect(0, 700 * (1 - 1.0 / 2.8), 1024, 10);
  }, 14);
  const cab = canvasTex(2048, 420, (g) => {
    // base cabinet fronts: 7 mint doors with brass pulls
    g.fillStyle = '#7FC7AF'; g.fillRect(0, 0, 2048, 420);
    for (let i = 0; i < 7; i++) {
      const x = i * 2048 / 7;
      g.fillStyle = '#8FD3BC'; g.fillRect(x + 12, 16, 2048 / 7 - 24, 388);
      g.strokeStyle = 'rgba(30,80,64,0.45)'; g.lineWidth = 5; g.strokeRect(x + 30, 36, 2048 / 7 - 60, 348);
      g.fillStyle = '#C9A24A'; g.beginPath(); g.arc(x + (i % 2 ? 50 : 2048 / 7 - 50), 80, 10, 0, 7); g.fill();
    }
  }, 15);
  const upper = canvasTex(1024, 512, (g) => {
    g.fillStyle = '#7FC7AF'; g.fillRect(0, 0, 1024, 512);
    for (let i = 0; i < 3; i++) {
      const x = i * 1024 / 3;
      g.fillStyle = '#8FD3BC'; g.fillRect(x + 10, 12, 1024 / 3 - 20, 488);
      g.strokeStyle = 'rgba(30,80,64,0.45)'; g.lineWidth = 5; g.strokeRect(x + 28, 30, 1024 / 3 - 56, 452);
      g.fillStyle = '#C9A24A'; g.beginPath(); g.arc(x + 1024 / 3 - 46, 440, 9, 0, 7); g.fill();
    }
  }, 16);
  const windowTex = canvasTex(1024, 1024, (g, r) => {
    const sky = g.createLinearGradient(0, 0, 0, 1024); sky.addColorStop(0, '#9CCBF0'); sky.addColorStop(0.7, '#E8F3FA'); sky.addColorStop(1, '#FFF6E2');
    g.fillStyle = sky; g.fillRect(0, 0, 1024, 1024);
    g.fillStyle = 'rgba(120,170,110,0.6)';
    for (let i = 0; i < 30; i++) { g.beginPath(); g.ellipse(r() * 1024, 820 + r() * 200, 80 + r() * 120, 60 + r() * 70, 0, 0, 7); g.fill(); }
    g.fillStyle = '#FBF5EA';
    g.fillRect(0, 0, 1024, 34); g.fillRect(0, 990, 1024, 34); g.fillRect(0, 0, 34, 1024); g.fillRect(990, 0, 34, 1024);
    g.fillRect(495, 0, 34, 1024); g.fillRect(0, 495, 1024, 34);
  }, 17);
  const wood = canvasTex(1024, 1024, (g, r) => {
    g.fillStyle = '#B9814C'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 300; i++) {
      const y = r() * 1024, a = 0.05 + r() * 0.12;
      g.strokeStyle = r() < 0.55 ? `rgba(95,55,25,${a})` : `rgba(235,195,140,${a})`; g.lineWidth = 1 + r() * 4;
      g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + Math.sin(x * 0.008 + i) * 7 + (r() - 0.5) * 3);
      g.stroke();
    }
  }, 18);
  const siding = canvasTex(512, 512, (g, r) => {
    for (let i = 0; i < 16; i++) {
      g.fillStyle = `hsl(46,${62 + r() * 6}%,${80 + r() * 4}%)`; g.fillRect(0, i * 32, 512, 32);
      g.fillStyle = 'rgba(120,90,40,0.22)'; g.fillRect(0, i * 32 + 28, 512, 4);
    }
  }, 19);
  rep(siding, 3, 3);
  const shingle = canvasTex(512, 512, (g, r) => {
    for (let row = 0; row < 16; row++) for (let c = -1; c < 9; c++) {
      g.fillStyle = `hsl(${10 + r() * 8},${48 + r() * 10}%,${36 + r() * 8}%)`;
      g.fillRect(c * 64 + (row % 2) * 32 + 2, row * 32 + 2, 60, 30);
      g.fillStyle = 'rgba(30,10,5,0.35)'; g.fillRect(c * 64 + (row % 2) * 32, row * 32 + 28, 64, 4);
    }
  }, 20);
  rep(shingle, 4, 4);
  const lawn = canvasTex(1024, 1024, (g, r) => {
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#6E9E47' : '#5E8D3D'; g.fillRect(0, i * 128, 1024, 128); }
    for (let i = 0; i < 40000; i++) { g.fillStyle = `hsla(${80 + r() * 30},${35 + r() * 25}%,${24 + r() * 28}%,0.7)`; g.fillRect(r() * 1024, r() * 1024, 1.5, 3 + r() * 3); }
  }, 21);
  rep(lawn, 30, 30);
  const sky = canvasTex(16, 512, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#4D93D9'); gr.addColorStop(0.55, '#9BC9EE'); gr.addColorStop(1, '#EAF3F7');
    g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
  }, 22);
  // a plain $100 bill bundle seen from above: pale green paper, a border, a blank oval, a mustard band (no portraits, no numbers)
  const bill = canvasTex(256, 600, (g, r) => {
    g.fillStyle = '#D5E2CC'; g.fillRect(0, 0, 256, 600);
    for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(60,100,70,${r() * 0.08})`; g.fillRect(r() * 256, r() * 600, 1, 4); }
    g.strokeStyle = 'rgba(50,95,65,0.7)'; g.lineWidth = 8; g.strokeRect(14, 14, 228, 572);
    g.strokeStyle = 'rgba(50,95,65,0.35)'; g.lineWidth = 3; g.strokeRect(28, 28, 200, 544);
    g.fillStyle = 'rgba(240,246,232,0.9)'; g.beginPath(); g.ellipse(128, 160, 70, 92, 0, 0, 7); g.fill();
    g.strokeStyle = 'rgba(50,95,65,0.5)'; g.lineWidth = 4; g.stroke();
    g.fillStyle = '#C9A04C'; g.fillRect(0, 270, 256, 66); g.fillStyle = 'rgba(120,80,20,0.5)'; g.fillRect(0, 296, 256, 6);
  }, 23);
  const paper = canvasTex(64, 128, (g, r) => {
    g.fillStyle = '#E6EDDF'; g.fillRect(0, 0, 64, 128);
    for (let y = 0; y < 128; y += 2) { g.fillStyle = `rgba(80,110,80,${0.12 + r() * 0.12})`; g.fillRect(0, y, 64, 1); }
    g.fillStyle = '#C9A04C'; g.fillRect(26, 0, 12, 128);
  }, 24);
  const glint = canvasTex(128, 128, (g) => {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,214,160,0.9)'); gr.addColorStop(0.35, 'rgba(255,170,100,0.35)'); gr.addColorStop(1, 'rgba(255,150,80,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }, 25);
  return {rough, skyDome, grout, splash, splashBump, beam, blob, glint, faceCol, faceBump, edge, cut, tops, floor, wall, side, cab, upper, windowTex, wood, siding, shingle, lawn, sky, bill, paper};
}, []);
type Tex = ReturnType<typeof useTextures>;

const useCalendar = () => React.useMemo(() => Array.from({length: 31}, (_, i) => canvasTex(512, 680, (g, r) => {
  g.fillStyle = '#FBF6EC'; g.fillRect(0, 0, 512, 680);
  g.fillStyle = '#C9473A'; g.fillRect(0, 0, 512, 170);
  g.fillStyle = '#FFF4E6'; g.font = `96px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('DAY', 256, 96);
  g.fillStyle = '#2B2520'; g.font = `${i >= 10 ? 380 : 420}px ${FONT}`; g.fillText(String(i), 256, 445);
  g.fillStyle = '#6E6258';
  for (let k = 0; k < 2; k++) { g.beginPath(); g.arc(150 + 212 * k, 26, 14, 0, 7); g.fill(); }
  for (let k = 0; k < 60; k++) { g.fillStyle = `rgba(120,100,80,${r() * 0.05})`; g.fillRect(r() * 512, 170 + r() * 510, 40, 2); }
}, 100 + i)), []);

// ---------- geometry ----------
const coinGeo = (() => {
  const R = R_C, T = T_C;
  const P = [[0, 0], [R - 0.0003, 0], [R, 0.0003], [R, T - 0.0003], [R - 0.0003, T], [R - 0.0008, T], [R - 0.001, T - 0.00012], [0, T - 0.00012]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  return new THREE.LatheGeometry(P, 48);
})();
const colGeo = (() => { const g = new THREE.CylinderGeometry(R_C, R_C, 1, 24, 1, false); g.translate(0, 0.5, 0); return g; })();
const faceGeo = (() => { const g = new THREE.CircleGeometry(R_C - 0.001, 48); g.rotateX(-Math.PI / 2); return g; })();
const unitBox = (() => { const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, 0.5, 0); return g; })();
const moundGeo = (() => {
  const P: THREE.Vector2[] = [];
  for (let i = 0; i <= 24; i++) { const r = i / 24; P.push(new THREE.Vector2(r, 1 - r * r)); }
  return new THREE.LatheGeometry(P.reverse(), 64);
})();
const moundH = (t: number) => (t < 13.5 ? 0 : t < 14.25 ? lerp(0, 2.0, easeOut((t - 13.5) / 0.6)) : lerp(2.0, 3.3, easeOut((t - 14.25) / 0.5)));
const moundTop = (t: number, r = 0) => MOUND_Y + moundH(t) * (1 - (r / MOUND_R) ** 2);
const COL_X = 0.3;
const colTopHouse = (t: number) => moundTop(t, COL_X) + (Math.exp(Math.max(0, t - EV.payoff) * 9) - 1) * 2.1;

const grid = (nx: number, nz: number, i: number, j: number) => { void nx; void nz; return v3(P0.x + i * D_C, P0.y, P0.z + j * D_C); };

// ---------- camera keys (house scene) ----------
type CK = {t: number; pos: number[]; look: number[]; fov: number};
const KEYS: CK[] = [
  {t: 0.0, pos: [0.041, 0.792, 0.006], look: [-0.2, 0.70, -0.25], fov: 50},     // macro: the coin's face, the case of cash soft behind
  {t: 1.25, pos: [0.0, 0.81, 0.36], look: [-0.08, 1.03, -1.7], fov: 55},        // table level: the calendar behind, clear of the chips
  {t: 3.9, pos: [0.02, 0.86, 0.62], look: [-0.06, 1.0, -1.7], fov: 55},
  {t: 6.9, pos: [0.12, 0.92, 0.85], look: [-0.02, 0.96, -1.7], fov: 52},
  {t: 8.3, pos: [0.45, 1.15, 1.75], look: [0.12, 1.00, -1.7], fov: 52},
  {t: 9.75, pos: [0.72, 1.58, 3.0], look: [0.12, 1.36, -1.7], fov: 50},
  {t: 10.7, pos: [0.8, 1.0, 16.5], look: [0.0, 2.55, 0], fov: 42},             // outside, low on the lawn, looking up at the house
  {t: 13.3, pos: [0.7, 1.05, 17.5], look: [0.0, 2.75, 0], fov: 42},
  {t: 14.95, pos: [0.5, 1.3, 21.0], look: [0.0, 4.4, 0], fov: 44},
];
const camAt = (t: number) => {
  let i = 0;
  while (i < KEYS.length - 2 && t >= KEYS[i + 1].t) i++;
  const a = KEYS[i], b = KEYS[i + 1], u = smoother((t - a.t) / (b.t - a.t));
  const pos = v3(lerp(a.pos[0], b.pos[0], u), lerp(a.pos[1], b.pos[1], u), lerp(a.pos[2], b.pos[2], u));
  // turn the view direction (not the look-at point), so the subject stays in the safe band through every move
  const da = v3(a.look[0] - a.pos[0], a.look[1] - a.pos[1], a.look[2] - a.pos[2]), db = v3(b.look[0] - b.pos[0], b.look[1] - b.pos[1], b.look[2] - b.pos[2]);
  const dist = lerp(da.length(), db.length(), u);
  const look = da.normalize().lerp(db.normalize(), u).normalize().multiplyScalar(dist).add(pos);
  // never a dead frame: a slow creep forward and a gentle sideways drift, scaled by how far out we are
  const d = pos.distanceTo(look);
  pos.x += 0.012 * d * Math.sin(t * 0.7);
  pos.add(look.clone().sub(pos).normalize().multiplyScalar(0.006 * d * Math.sin(t * 1.3 + 0.4)));
  const sh = 0.03 * d / 16 * (pulse(t, 13.5, 0.35) + 0.6 * pulse(t, 14.25, 0.3));     // the house bursting shakes the lens
  pos.x += sh * Math.sin(t * 73); pos.y += sh * Math.cos(t * 61);
  let fov = lerp(a.fov, b.fov, u);
  if (t >= EV.payoff) {                                   // the whip: look up after the column's top
    const w = smooth((t - EV.payoff) / 0.3);
    look.y = lerp(look.y, Math.min(colTopHouse(t), 400), w);
    pos.y += 3 * w; fov = lerp(fov, 32, w);
  }
  return {pos, look, fov};
};

// ---------- the kitchen + house ----------
const House: React.FC<{tx: Tex; t: number; cal: THREE.Texture[]; day: number; flip: number}> = ({tx, t, cal, day, flip}) => {
  const roofS = Math.max(0, t - 13.5);
  const roofOn = roofS < 1.4;
  const slope = Math.hypot(EAVE_X, RIDGE - EAVE_Y), ang = Math.atan2(RIDGE - EAVE_Y, EAVE_X);
  const panel = (sgn: number) => {
    const cx = sgn * EAVE_X / 2 + sgn * (-2.4 * roofS), cy = (EAVE_Y + RIDGE) / 2 + 7 * roofS - 4.9 * roofS * roofS;
    return <mesh key={sgn} position={[cx, cy, 0]} rotation={[0.4 * roofS * sgn, 0, -sgn * ang + sgn * 1.4 * roofS]}>
      <boxGeometry args={[slope + 0.25, 0.12, RM.d + 0.5]} />
      <meshStandardMaterial map={tx.shingle} roughness={0.85} />
    </mesh>;
  };
  const calTop = 1.39, calH = 0.45, calW = 0.34, calX = 0.2;
  return (
    <group>
      {/* lawn, foundation, floor */}
      <mesh rotation-x={-Math.PI / 2} position={[0, -0.03, 0]} receiveShadow><planeGeometry args={[520, 520]} /><meshStandardMaterial map={tx.lawn} roughness={1} /></mesh>
      <mesh position={[0, -0.18, -0.08]}><boxGeometry args={[RM.w + 2 * WALL + 0.3, 0.3, RM.d + 0.45]} /><meshStandardMaterial color="#B9B2A6" roughness={0.9} /></mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.002, 0]} receiveShadow><planeGeometry args={[RM.w, RM.d]} /><meshStandardMaterial map={tx.floor} roughness={0.22} bumpMap={tx.grout} bumpScale={1.5} /></mesh>
      <mesh position={[0, 1.225, -HD + 0.003]}><planeGeometry args={[RM.w, 0.65]} /><meshStandardMaterial map={tx.splash} bumpMap={tx.splashBump} bumpScale={2} roughness={0.12} envMapIntensity={1.2} /></mesh>
      <Props tx={tx} />
      <Blob tx={tx} x={0} y={0} z={(TABLE.z0 + TABLE.z1) / 2} w={1.9} d={1.6} o={0.35} />
      {t < 10.6 && <Shafts tx={tx} t={t} />}
      <Garden tx={tx} />
      {/* back wall (interior face + body), side walls (interior faces, butter siding outside), ceiling slab */}
      <mesh position={[0, RM.h / 2, -HD]}><planeGeometry args={[RM.w, RM.h]} /><meshStandardMaterial map={tx.wall} roughness={0.8} /></mesh>
      <mesh position={[0, RM.h / 2, -HD - WALL / 2 - 0.001]}><boxGeometry args={[RM.w + 2 * WALL, RM.h, WALL]} /><meshStandardMaterial map={tx.siding} roughness={0.8} /></mesh>
      {[-1, 1].map((s) => <group key={s}>
        <mesh position={[s * HW, RM.h / 2, 0]} rotation-y={-s * Math.PI / 2}><planeGeometry args={[RM.d, RM.h]} /><meshStandardMaterial map={tx.side} roughness={0.85} /></mesh>
        <mesh position={[s * (HW + WALL / 2 + 0.001), RM.h / 2, -WALL / 2]}><boxGeometry args={[WALL, RM.h, RM.d + WALL]} />
          <meshStandardMaterial attach="material-0" map={tx.siding} roughness={0.8} /><meshStandardMaterial attach="material-1" map={tx.siding} roughness={0.8} />
          <meshStandardMaterial attach="material-2" color="#F6EEDF" /><meshStandardMaterial attach="material-3" color="#F6EEDF" />
          <meshStandardMaterial attach="material-4" color="#FBF5EA" roughness={0.9} /><meshStandardMaterial attach="material-5" map={tx.siding} />
        </mesh>
      </group>)}
      {t < 13.5 && <mesh position={[0, RM.h + 0.075, -WALL / 2]}><boxGeometry args={[RM.w + 2 * WALL, 0.15, RM.d + WALL]} /><meshStandardMaterial color="#FBF5EA" roughness={0.9} /></mesh>}
      {/* attic: back gable wall and the roof */}
      {roofOn && <mesh position={[0, 0, -HD - 0.01]}>
        <shapeGeometry args={[new THREE.Shape([new THREE.Vector2(-EAVE_X, EAVE_Y), new THREE.Vector2(EAVE_X, EAVE_Y), new THREE.Vector2(0, RIDGE)])]} />
        <meshStandardMaterial color="#7A5638" roughness={0.9} side={THREE.DoubleSide} /></mesh>}
      {roofOn && panel(-1)}{roofOn && panel(1)}
      {/* base cabinets + countertop; wall cabinets; window; calendar */}
      <mesh position={[0, 0, -HD + RM.cab_d / 2]} scale={[RM.w, 0.86, RM.cab_d]} geometry={unitBox}>
        <meshStandardMaterial attach="material-4" map={tx.cab} roughness={0.5} />
        {[0, 1, 2, 3, 5].map((m) => <meshStandardMaterial key={m} attach={`material-${m}`} color="#86CBB4" roughness={0.5} />)}
      </mesh>
      <mesh position={[0, 0.86, -HD + RM.cab_d / 2 + 0.015]} scale={[RM.w, 0.04, RM.cab_d + 0.03]} geometry={unitBox}><meshStandardMaterial color="#F4EEE2" roughness={0.3} /></mesh>
      <mesh position={[(RM.up_x0 + RM.up_x1) / 2, RM.up_y0, -HD + RM.up_d / 2]} scale={[RM.up_x1 - RM.up_x0, RM.up_y1 - RM.up_y0, RM.up_d]} geometry={unitBox}>
        <meshStandardMaterial attach="material-4" map={tx.upper} roughness={0.5} />
        {[0, 1, 2, 3, 5].map((m) => <meshStandardMaterial key={m} attach={`material-${m}`} color="#86CBB4" roughness={0.5} />)}
      </mesh>
      <mesh position={[1.32, 1.66, -HD + 0.004]}><planeGeometry args={[1.1, 1.22]} /><meshBasicMaterial map={tx.windowTex} toneMapped={false} color="#F4F1EA" /></mesh>
      <mesh position={[calX, calTop - calH / 2, -HD + 0.006]}><planeGeometry args={[calW, calH]} /><meshStandardMaterial map={cal[day]} roughness={0.7} /></mesh>
      {flip > 0 && flip < 0.8 && <group position={[calX, calTop, -HD + 0.012]} rotation-x={-Math.PI * 0.5 * smooth(flip / 0.5)}>
        <mesh position={[0, -calH / 2, 0]}><planeGeometry args={[calW, calH]} />
          <meshStandardMaterial map={cal[Math.max(1, day - 1)]} roughness={0.7} transparent opacity={1 - smooth(flip / 0.3)} depthWrite={false} /></mesh>
      </group>}
      {/* the table */}
      <mesh position={[(TABLE.x0 + TABLE.x1) / 2, TABLE_Y - TABLE.th, (TABLE.z0 + TABLE.z1) / 2]} scale={[TABLE.x1 - TABLE.x0, TABLE.th, TABLE.z1 - TABLE.z0]}
        geometry={unitBox} castShadow receiveShadow><meshStandardMaterial map={tx.wood} roughness={0.42} /></mesh>
      {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => (
        <mesh key={i} position={[a * (TABLE.x1 - 0.07), 0, (TABLE.z0 + TABLE.z1) / 2 + b * ((TABLE.z1 - TABLE.z0) / 2 - 0.07)]} scale={[0.05, TABLE_Y - TABLE.th, 0.05]}
          geometry={unitBox} castShadow><meshStandardMaterial map={tx.wood} roughness={0.5} /></mesh>))}
    </group>
  );
};

/** Soft contact shadow (ambient occlusion under an object resting on a surface). */
const Blob: React.FC<{tx: Tex; x: number; y: number; z: number; w: number; d: number; o: number}> = ({tx, x, y, z, w, d, o}) => (
  <mesh rotation-x={-Math.PI / 2} position={[x, y + 0.0009, z]} scale={[w, d, 1]} renderOrder={1}><planeGeometry args={[1, 1]} />
    <meshBasicMaterial map={tx.blob} transparent opacity={o} depthWrite={false} /></mesh>);

/** Counter props that sell a real kitchen: an enamel kettle, a fruit bowl, a potted plant (all < 0.01 m^3, ignored in the volume). */
const Props: React.FC<{tx: Tex}> = ({tx}) => {
  const g = React.useMemo(() => ({
    kettle: new THREE.LatheGeometry([[0, 0], [0.085, 0], [0.105, 0.05], [0.1, 0.13], [0.06, 0.18], [0.02, 0.19], [0, 0.19]].map(([a, b]) => new THREE.Vector2(a, b)), 40),
    bowl: new THREE.LatheGeometry([[0, 0], [0.06, 0], [0.13, 0.05], [0.15, 0.085], [0.145, 0.088], [0.12, 0.05], [0, 0.012]].map(([a, b]) => new THREE.Vector2(a, b)), 40),
  }), []);
  const fruit = [[-0.05, 0.06, 0.0, '#F08A2A'], [0.045, 0.06, 0.03, '#F29436'], [0.0, 0.06, -0.05, '#EF7F22'], [0.01, 0.105, 0.0, '#C8302A'], [-0.06, 0.07, -0.04, '#E9C445']] as const;
  return (
    <group>
      <group position={[-1.0, 0.9, -1.42]}>
        <mesh geometry={g.kettle} castShadow><meshPhysicalMaterial color="#C9433A" roughness={0.22} clearcoat={1} clearcoatRoughness={0.08} /></mesh>
        <mesh position={[0, 0.2, 0]}><sphereGeometry args={[0.018, 16, 12]} /><meshStandardMaterial color="#1E1A18" roughness={0.4} /></mesh>
        <mesh position={[0.11, 0.1, 0]} rotation-z={-0.9}><cylinderGeometry args={[0.012, 0.022, 0.12, 14]} /><meshPhysicalMaterial color="#C9433A" roughness={0.22} clearcoat={1} /></mesh>
        <mesh position={[-0.1, 0.12, 0]} rotation-z={Math.PI / 2}><torusGeometry args={[0.055, 0.01, 10, 24, Math.PI]} /><meshStandardMaterial color="#F3E8D2" roughness={0.35} /></mesh>
      </group>
      <Blob tx={tx} x={-1.0} y={0.9} z={-1.42} w={0.32} d={0.3} o={0.55} />
      <group position={[0.85, 0.9, -1.38]}>
        <mesh geometry={g.bowl} castShadow receiveShadow><meshPhysicalMaterial color="#F6F2EA" roughness={0.15} clearcoat={0.8} side={THREE.DoubleSide} /></mesh>
        {fruit.map(([x, y, z, c], i) => <mesh key={i} position={[x, y, z]} castShadow><sphereGeometry args={[i === 4 ? 0.032 : 0.038, 24, 16]} /><meshStandardMaterial color={c} roughness={0.45} /></mesh>)}
      </group>
      <Blob tx={tx} x={0.85} y={0.9} z={-1.38} w={0.4} d={0.36} o={0.5} />
      <group position={[1.85, 0.9, -1.45]}>
        <mesh position={[0, 0.07, 0]} castShadow><cylinderGeometry args={[0.09, 0.07, 0.14, 24]} /><meshStandardMaterial color="#C46A43" roughness={0.8} /></mesh>
        {Array.from({length: 11}, (_, i) => {
          const a = i * 2.4, r = 0.05 + (i % 3) * 0.03, h = 0.2 + (i % 4) * 0.05;
          return <mesh key={i} position={[Math.cos(a) * r, h, Math.sin(a) * r]} rotation={[Math.sin(a) * 0.6, a, Math.cos(a) * 0.6]} scale={[0.05, 0.13, 0.02]} castShadow>
            <sphereGeometry args={[1, 12, 10]} /><meshStandardMaterial color={i % 2 ? '#3F7A3A' : '#4E8C43'} roughness={0.6} /></mesh>;
        })}
      </group>
      <Blob tx={tx} x={1.85} y={0.9} z={-1.45} w={0.3} d={0.28} o={0.55} />
    </group>
  );
};

/** Late-morning sun shafts from the window onto the table, with dust drifting in them (kitchen shots only). */
const SHAFT_A = v3(1.32, 1.7, -1.69), SHAFT_B = v3(0.15, 0.75, 0.05);
const Shafts: React.FC<{tx: Tex; t: number}> = ({tx, t}) => {
  const dir = SHAFT_B.clone().sub(SHAFT_A), len = dir.length(), q = new THREE.Quaternion().setFromUnitVectors(v3(0, -1, 0), dir.clone().normalize());
  const mid = SHAFT_A.clone().add(SHAFT_B).multiplyScalar(0.5);
  const dust = React.useMemo(() => Array.from({length: 140}, (_, i) => ({u: hash(i * 3.3), a: hash(i * 5.1) * 6.28, r: hash(i * 7.7) * 0.22, s: 0.002 + hash(i) * 0.003, ph: hash(i * 9.1) * 6.28})), []);
  return (
    <group>
      {[-0.28, 0, 0.3].map((o, i) => (
        <mesh key={i} position={mid.clone().add(v3(o, 0, o * 0.4))} quaternion={q}>
          <planeGeometry args={[0.32 + 0.1 * i, len]} />
          <meshBasicMaterial map={tx.beam} transparent opacity={0.09 + 0.02 * Math.sin(t * 0.8 + i)} blending={THREE.AdditiveBlending} depthWrite={false} side={THREE.DoubleSide} toneMapped={false} />
        </mesh>))}
      {dust.map((d, i) => {
        const p = SHAFT_A.clone().lerp(SHAFT_B, (d.u + t * 0.01) % 1).add(v3(Math.cos(d.a + t * 0.2) * d.r, Math.sin(t * 0.5 + d.ph) * 0.03, Math.sin(d.a + t * 0.2) * d.r * 0.6));
        return <sprite key={i} position={p} scale={[d.s, d.s, 1]}><spriteMaterial map={tx.glint} transparent opacity={0.5 + 0.3 * Math.sin(t * 2 + d.ph)} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></sprite>;
      })}
    </group>
  );
};

/** Outside: a sky dome with sunlit cumulus, a mown lawn fading into haze, trees and hedges for depth, a garden path. */
const TREES = [[-8, -7, 1.2], [9, -10, 1.5], [-12, 3, 1.3], [13, 1, 1.1], [4, -18, 1.6], [-5, -22, 1.4], [-18, -12, 1.8], [20, -15, 1.7], [-26, 8, 1.5], [27, 6, 1.6]];
const Garden: React.FC<{tx: Tex}> = ({tx}) => (
  <group>
    <mesh><sphereGeometry args={[280, 64, 32]} /><meshBasicMaterial map={tx.skyDome} side={THREE.BackSide} fog={false} toneMapped={false} /></mesh>
    {TREES.map(([x, z, k], i) => (
      <group key={i} position={[x, 0, z]} scale={[k, k, k]}>
        <mesh position={[0, 1.0, 0]} castShadow><cylinderGeometry args={[0.12, 0.18, 2.0, 10]} /><meshStandardMaterial color="#5B4330" roughness={0.9} /></mesh>
        {[[0, 2.6, 0, 1.3], [0.7, 2.2, 0.3, 0.9], [-0.6, 2.3, -0.2, 1.0], [0.1, 3.2, -0.3, 0.9]].map(([a, b, c, r], j) => (
          <mesh key={j} position={[a, b, c]} castShadow><icosahedronGeometry args={[r, 2]} /><meshStandardMaterial color={j % 2 ? '#4C7A36' : '#5A8A3F'} roughness={0.95} /></mesh>))}
      </group>))}
    {[-1, 1].map((sd) => <mesh key={sd} position={[sd * 3.4, 0.45, 0.4]} castShadow><boxGeometry args={[0.7, 0.9, 4.2]} /><meshStandardMaterial color="#4F7F3A" roughness={0.95} /></mesh>)}
    <mesh rotation-x={-Math.PI / 2} position={[0.6, -0.02, 7.5]}><planeGeometry args={[1.1, 11]} /><meshStandardMaterial color="#D2C6B0" roughness={0.9} /></mesh>
  </group>
);

/** The briefcase: $1,000,000 = 100 bundles of 100 plain bills (2 x 5 x 10), open lid, leather + brass. */
const Briefcase: React.FC<{tx: Tex; y: number; x: number; z: number; rot: number}> = ({tx, y, x, z, rot}) => {
  const bundles = React.useMemo(() => {
    const mats = [new THREE.MeshStandardMaterial({map: tx.paper, roughness: 0.8}), new THREE.MeshStandardMaterial({map: tx.paper, roughness: 0.8}),
      new THREE.MeshStandardMaterial({map: tx.bill, roughness: 0.75}), new THREE.MeshStandardMaterial({map: tx.bill, roughness: 0.75}),
      new THREE.MeshStandardMaterial({map: tx.paper, roughness: 0.8}), new THREE.MeshStandardMaterial({map: tx.paper, roughness: 0.8})];
    const g = new THREE.BoxGeometry(BUNDLE.w, BUNDLE.h, BUNDLE.l);
    const m = new THREE.InstancedMesh(g, mats, 100);
    const M = new THREE.Matrix4();
    let k = 0;
    for (let layer = 0; layer < 10; layer++) for (let ix = 0; ix < 5; ix++) for (let iz = 0; iz < 2; iz++) {
      M.makeTranslation((ix - 2) * (BUNDLE.w + 0.0005) + (hash(k) - 0.5) * 0.002, 0.012 + (layer + 0.5) * BUNDLE.h, (iz - 0.5) * (BUNDLE.l + 0.001) + (hash(k + 50) - 0.5) * 0.003);
      m.setMatrixAt(k++, M);
    }
    m.castShadow = true;
    return m;
  }, [tx]);
  const leather = <meshStandardMaterial color="#4B2C1C" roughness={0.5} />;
  const lining = <meshStandardMaterial color="#6B1F2A" roughness={0.65} />;
  const brass = <meshStandardMaterial color="#D4AC55" metalness={1} roughness={0.25} />;
  const W = CASE.w, D = CASE.d, Hh = CASE.h, th = 0.012, L = CASE.lid;
  return (
    <group position={[x, y, z]} rotation-y={rot}>
      <mesh position={[0, th / 2, 0]} castShadow><boxGeometry args={[W, th, D]} />{leather}</mesh>
      <mesh position={[0, Hh / 2, D / 2 - th / 2]} castShadow><boxGeometry args={[W, Hh, th]} />{leather}</mesh>
      <mesh position={[0, Hh / 2, -D / 2 + th / 2]} castShadow><boxGeometry args={[W, Hh, th]} />{leather}</mesh>
      {[-1, 1].map((s) => <mesh key={s} position={[s * (W / 2 - th / 2), Hh / 2, 0]} castShadow><boxGeometry args={[th, Hh, D]} />{leather}</mesh>)}
      {[-1, 1].map((s) => <mesh key={`l${s}`} position={[s * 0.11, Hh - 0.012, D / 2 + 0.004]}><boxGeometry args={[0.035, 0.022, 0.008]} />{brass}</mesh>)}
      <mesh position={[0, Hh * 0.55, D / 2 + 0.018]}><torusGeometry args={[0.05, 0.009, 10, 24, Math.PI]} />{leather}</mesh>
      <primitive object={bundles} />
      <group position={[0, Hh, -D / 2]} rotation-x={-1.83}>
        <mesh position={[0, L - th / 2, D / 2]} castShadow><boxGeometry args={[W, th, D]} />{leather}</mesh>
        <mesh position={[0, L - th - 0.001, D / 2]}><boxGeometry args={[W - 2 * th, 0.002, D - 2 * th]} />{lining}</mesh>
        <mesh position={[0, L / 2, D - th / 2]}><boxGeometry args={[W, L, th]} />{leather}</mesh>
        {[-1, 1].map((s) => <mesh key={s} position={[s * (W / 2 - th / 2), L / 2, D / 2]}><boxGeometry args={[th, L, D]} />{leather}</mesh>)}
      </group>
    </group>
  );
};

// ---------- the pile ----------
const usePile = (tx: Tex) => React.useMemo(() => {
  const copper = new THREE.MeshStandardMaterial({color: '#EBA57E', metalness: 1, roughness: 0.42, roughnessMap: tx.rough, envMapIntensity: 1.5});
  const face = new THREE.MeshStandardMaterial({map: tx.faceCol, bumpMap: tx.faceBump, bumpScale: 1.6, metalness: 1, roughness: 0.38, roughnessMap: tx.rough, envMapIntensity: 1.6});
  const cap = new THREE.MeshStandardMaterial({map: tx.tops, metalness: 1, roughness: 0.34});
  const capTex = tx.faceCol;
  const capFace = new THREE.MeshStandardMaterial({map: capTex, metalness: 1, roughness: 0.38, roughnessMap: tx.rough, envMapIntensity: 1.5});
  const coins = new THREE.InstancedMesh(coinGeo, copper, 256); coins.castShadow = true; coins.receiveShadow = true;
  const cache = new Map<number, THREE.Material[]>();
  const colMats = (per: number) => {
    if (!cache.has(per)) {
      const t = tx.edge.clone(); t.needsUpdate = true; rep(t, 1, per);
      cache.set(per, [new THREE.MeshStandardMaterial({map: t, metalness: 1, roughness: 0.4, roughnessMap: tx.rough, envMapIntensity: 1.5}), capFace, capFace]);
    }
    return cache.get(per)!;
  };
  const colA = new THREE.InstancedMesh(colGeo, colMats(128), 2048); colA.castShadow = true; colA.receiveShadow = true;
  const colB = new THREE.InstancedMesh(colGeo, colMats(128), 2048); colB.castShadow = true; colB.receiveShadow = true;
  const fly = new THREE.InstancedMesh(coinGeo, copper, 900);
  // the kitchen fill: a box from the floor up to the level; front = a cross-section of neat stacks, top = coin faces
  const cutT = tx.tops.clone(); cutT.needsUpdate = true; rep(cutT, RM.w / 0.05, 40);
  const topT = tx.tops.clone(); topT.needsUpdate = true; rep(topT, RM.w / D_C, RM.d / D_C);
  const cutM = new THREE.MeshStandardMaterial({map: cutT, metalness: 0.85, roughness: 0.4});
  const topM = new THREE.MeshStandardMaterial({map: topT, metalness: 0.9, roughness: 0.38});
  const fill = new THREE.Mesh(unitBox, [cutM, cutM, topM, cutM, cutM, cutM]); fill.receiveShadow = true;
  const mT = tx.tops.clone(); mT.needsUpdate = true; rep(mT, 260, 40);
  const mound = new THREE.Mesh(moundGeo, new THREE.MeshStandardMaterial({map: mT, metalness: 0.9, roughness: 0.38}));
  const faceT = face.clone(); faceT.transparent = true;
  // instance counts change every frame: a bounding sphere cached on an early frame would cull the pile later on
  for (const m of [coins, colA, colB, fly]) m.frustumCulled = false;
  return {coins, face, faceT, colA, colB, colMats, fly, fill, cutT, mound, cap};
}, [tx]);

// ---------- space (the payoff ride) ----------
const SpaceRig: React.FC<{pos: THREE.Vector3; look: THREE.Vector3; fov: number}> = ({pos, look, fov}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = fov; c.near = 0.004; c.far = 3e7;
  c.position.copy(pos); c.lookAt(look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
const SUN_DIR = v3(-0.55, 0.62, 0.56).normalize();
const atmoMat = new THREE.ShaderMaterial({
  transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: {sun: {value: SUN_DIR}},
  vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 w = modelMatrix * vec4(position,1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: 'uniform vec3 sun; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1.0 - max(dot(vN, vV), 0.0), 3.0); float lit = 0.25 + 0.75 * smoothstep(-0.2, 0.4, dot(vN, sun)); gl_FragColor = vec4(vec3(0.35, 0.62, 1.0) * f * 1.6 * lit, f); }',
});
const kansas = (() => {                                     // the house stands in Kansas (38.5 N, 98 W): put it on top (+y)
  const lat = 38.5 * Math.PI / 180, phi = (-98 + 180) / 360 * Math.PI * 2;
  return v3(-Math.cos(phi) * Math.cos(lat), Math.sin(lat), Math.sin(phi) * Math.cos(lat));
})();
const EARTH_Q = new THREE.Quaternion().setFromUnitVectors(kansas, v3(0, 1, 0));
const starGeo = (() => {
  const n = 2600, p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const u = hash(i * 3.1) * 2 - 1, a = hash(i * 7.7) * Math.PI * 2, s = Math.sqrt(1 - u * u);
    p.set([s * Math.cos(a) * 2e7, u * 2e7, s * Math.sin(a) * 2e7], i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); return g;
})();
const altAt = (t: number) => {
  const a0 = Math.max(2, colTopHouse(T_SPACE)), u = clamp01((t - T_SPACE) / (T_ORBIT - T_SPACE));
  const e = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  return Math.exp(lerp(Math.log(a0), Math.log(TOP_M), e));
};

const Space: React.FC<{t: number; tx: Tex; earth: THREE.Texture | null; clouds: THREE.Texture | null; cloud: THREE.Texture | null; pile: ReturnType<typeof usePile>}> = ({t, tx, earth, clouds, cloud, pile}) => {
  const alt = altAt(t);
  const top = React.useMemo(() => {
    const m = new THREE.InstancedMesh(coinGeo, new THREE.MeshStandardMaterial({color: '#E9A27C', metalness: 1, roughness: 0.3, transparent: true}), 14);
    m.renderOrder = 10; m.frustumCulled = false;
    const M = new THREE.Matrix4();
    for (let i = 0; i < 14; i++) { M.makeTranslation((hash(i) - 0.5) * 0.0006, -(i + 1) * T_C, (hash(i + 9) - 0.5) * 0.0006); m.setMatrixAt(i, M); }
    return m;
  }, []);
  const seamT = React.useMemo(() => { const s = tx.edge.clone(); s.needsUpdate = true; return rep(s, 1, Math.round(0.5 / T_C)); }, [tx]);
  // camera: from below the rising top coin (sky behind it) round to above it, looking down 22 deg past it to the Earth
  const u = smoother((t - T_SPACE) / (T_ORBIT - T_SPACE + 0.5));
  const az = lerp(0.2, 0.55, u) + 0.05 * Math.sin(t * 0.4), el = lerp(-0.95, 0.40, u), dist = lerp(0.3, 0.11, u) * (1 - 0.04 * smooth((t - T_ORBIT) / 3));
  const pos = v3(dist * Math.cos(el) * Math.sin(az), dist * Math.sin(el), dist * Math.cos(el) * Math.cos(az));
  const look = v3(0, -0.004, 0);
  const shake = 0.002 * (1 - smooth((t - T_SPACE) / 1.2));
  pos.x += shake * Math.sin(t * 61); pos.y += shake * Math.cos(t * 47);
  const k = clamp01(Math.log10(Math.max(alt, 10) / 3000) / Math.log10(100000 / 3000));   // 0 at 3 km .. 1 at 100 km
  const sky = new THREE.Color('#5E9FE0').lerp(new THREE.Color('#0B1E45'), smooth(k * 1.4)).lerp(new THREE.Color('#000004'), smooth((k - 0.45) / 0.55));
  const clouds3d = Array.from({length: 26}, (_, i) => {
    const h = 1200 + hash(i * 5.3) * 8000, rr = 300 + hash(i * 2.9) * 2600, a = hash(i * 8.1) * Math.PI * 2;
    return {p: v3(rr * Math.cos(a), h - alt, rr * Math.sin(a)), s: 1400 + hash(i) * 1800};
  });
  return (
    <>
      <SpaceRig pos={pos} look={look} fov={46} />
      <color attach="background" args={[sky]} />
      <points geometry={starGeo} renderOrder={0}><pointsMaterial color="#FFFFFF" size={1.6} sizeAttenuation={false} transparent opacity={0.85 * smooth((k - 0.6) / 0.4)} depthTest={false} depthWrite={false} /></points>
      <group position={[0, -(R_EARTH + alt), 0]} quaternion={EARTH_Q}>
        <mesh renderOrder={1}><sphereGeometry args={[R_EARTH, 192, 128]} /><meshStandardMaterial map={earth} roughness={1} metalness={0} depthTest={false} depthWrite={false} /></mesh>
        <mesh renderOrder={2}><sphereGeometry args={[R_EARTH + 7000, 160, 100]} />
          <meshStandardMaterial color="#FFFFFF" alphaMap={clouds} transparent opacity={0.9} roughness={1} depthTest={false} depthWrite={false} /></mesh>
        <mesh renderOrder={3} material={atmoMat}><sphereGeometry args={[R_EARTH + 70000, 160, 100]} /></mesh>
      </group>
      {alt < 14000 && cloud && clouds3d.map((c, i) => (
        <sprite key={i} position={c.p} scale={[c.s, c.s * 0.6, 1]} renderOrder={4}>
          <spriteMaterial map={cloud} transparent opacity={0.85} depthWrite={false} depthTest={false} />
        </sprite>))}
      <directionalLight color="#FFF6E8" intensity={3.2} position={SUN_DIR.clone().multiplyScalar(10)} />
      <ambientLight intensity={0.06} />
      <group renderOrder={10}>
        <mesh renderOrder={11} position={[0, -0.0001, 0]} geometry={faceGeo} material={pile.faceT} />
        <primitive object={top} />
        <mesh renderOrder={10} position={[0, -0.5, 0]} scale={[1, 0.5 - 15 * T_C, 1]} geometry={colGeo}><meshStandardMaterial map={seamT} metalness={1} roughness={0.34} transparent /></mesh>
        <mesh renderOrder={10} position={[0, -alt, 0]} scale={[1, Math.max(0.01, alt - 0.5), 1]} geometry={colGeo}><meshStandardMaterial color="#C98258" metalness={1} roughness={0.4} transparent /></mesh>
      </group>
    </>
  );
};

// ---------- the hero ----------
export const PennyDoubleReel: React.FC<HeroCtx> = ({p, t, k}) => {
  const W = p.width, H = p.height;
  const tx = useTextures();
  const cal = useCalendar();
  const pile = usePile(tx);
  const earth = useTex('sf_earth.jpg'), clouds = useTex('sf_clouds.jpg'), cloud = useTex('pf_cloud.png');

  let di = 0;
  for (let i = 0; i < DAYS.length; i++) if (DAYS[i].t <= t + 1e-6) di = i;
  const cur = DAYS[di], prev = di > 0 ? DAYS[di - 1] : cur;
  const u = di > 0 ? clamp01((t - cur.t) / 0.24) : 1;
  const flip = di > 0 ? clamp01((t - cur.t) / 0.22) : 1;
  const space = t >= T_SPACE;

  // ---- the pile, this frame
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(1, 1, 1), E = new THREE.Euler();
  pile.coins.count = 0; pile.colA.count = 0; pile.colB.count = 0; pile.fly.count = 0;
  let faceY = -1, faceX = P0.x, faceZ = P0.z, faceTilt = new THREE.Euler();
  let level = 0;
  if (cur.kind === 'stack') {
    const n = cur.per!, old = di > 0 ? prev.per! : 1;
    for (let i = 0; i < n; i++) {
      const drop = i >= old ? (1 - bounceOut(u)) * (0.05 + 0.0006 * i) : 0;
      let y = P0.y + i * T_C + drop;
      E.set(0, hash(i) * 6, 0);
      if (cur.n === 1) {                                  // frame 0: the coin has just landed and is still settling
        const w = 0.16 * Math.exp(-t * 2.6) * Math.sin(t * 17 + 1.1);
        E.set(w, 0, 0.6 * w); y += Math.abs(w) * R_C;
      }
      M.compose(v3(P0.x + (hash(i + 3) - 0.5) * 0.0007, y, P0.z + (hash(i + 7) - 0.5) * 0.0007), Q.setFromEuler(E), S);
      pile.coins.setMatrixAt(pile.coins.count++, M);
      if (i === n - 1) { faceY = y + T_C - 0.00012 + 0.00002; faceX = P0.x; faceZ = P0.z; faceTilt = E.clone(); }
    }
    pile.coins.instanceMatrix.needsUpdate = true;
  } else if (cur.kind === 'stacks' || cur.kind === 'block' || (cur.kind === 'room' && cur.n === 22 && u < 1)) {
    const c = cur.kind === 'room' ? prev : cur;
    const pr = cur.kind === 'room' ? prev : (prev.kind === 'stack' ? {nx: 1, nz: 1, per: prev.per} as Day : prev);
    const sink = cur.kind === 'room' ? 1 - smooth(u / 0.9) : 1;
    if (cur.kind !== 'room' && c.per! === pr.per! * 2) {
      // taller: a copy of the block drops onto it
      const h = pr.per! * T_C;
      pile.colA.material = pile.colMats(u < 1 ? pr.per! : c.per!); pile.colB.material = pile.colMats(pr.per!);
      for (let i = 0; i < c.nx!; i++) for (let j = 0; j < c.nz!; j++) {
        const g = grid(c.nx!, c.nz!, i, j);
        M.compose(g, Q.identity(), v3(1, u < 1 ? h : 2 * h, 1)); pile.colA.setMatrixAt(pile.colA.count++, M);
        if (u < 1) { M.compose(v3(g.x, g.y + h + (1 - bounceOut(u)) * 0.3, g.z), Q.identity(), v3(1, h, 1)); pile.colB.setMatrixAt(pile.colB.count++, M); }
      }
    } else {
      // wider: the whole layout is copied and slides out beside itself
      const per = cur.kind === 'room' ? c.per! : c.per!;
      const h = per * T_C * sink;
      pile.colA.material = pile.colMats(per);
      const alongX = c.nx! === pr.nx! * 2 || cur.kind === 'room';
      const uu = cur.kind === 'room' ? 1 : smoother(u);
      for (let i = 0; i < c.nx!; i++) for (let j = 0; j < c.nz!; j++) {
        const end = grid(c.nx!, c.nz!, i, j);
        let pos = end;
        if (cur.kind !== 'room') {
          const half = alongX ? i >= pr.nx! : j >= pr.nz!;
          const si = alongX ? i % pr.nx! : i, sj = alongX ? j : j % pr.nz!;
          const start = grid(pr.nx!, pr.nz!, si, sj);
          pos = start.clone().lerp(end, uu);
          if (half) pos.y += Math.sin(Math.PI * uu) * 0.012;
        }
        M.compose(pos, Q.identity(), v3(1, Math.max(1e-4, h), 1)); pile.colA.setMatrixAt(pile.colA.count++, M);
      }
    }
    pile.colA.instanceMatrix.needsUpdate = true; pile.colB.instanceMatrix.needsUpdate = true;
  }
  if (cur.kind === 'room') level = lerp(prev.kind === 'room' ? prev.level! : 0, cur.level!, easeOut(u / 0.8));
  if (cur.kind === 'burst' || cur.kind === 'column') level = lerp(DAYS[26].level!, RM.h, easeOut((t - DAYS[27].t) / 0.3));
  // the burst: coins fountain out of the broken roof
  if (t >= 13.5 && !space) {
    for (let i = 0; i < 900; i++) {
      const tl = 13.5 + hash(i * 1.7) * 1.5, s = t - tl;
      if (s < 0) continue;
      const x0 = (hash(i * 2.3) - 0.5) * 3.6, z0 = (hash(i * 4.1) - 0.5) * 2.6;
      const vx = x0 * 1.2 + (hash(i * 5.9) - 0.5) * 3, vy = 6 + hash(i * 3.3) * 8, vz = z0 * 0.8 + (hash(i * 6.7) - 0.5) * 2;
      const y = moundTop(tl, Math.min(MOUND_R, Math.hypot(x0, z0))) + vy * s - 4.9 * s * s;
      if (y < 0.01) continue;
      E.set(s * 9 + i, s * 5, s * 7);
      M.compose(v3(x0 + vx * s, y, z0 + vz * s), Q.setFromEuler(E), v3(2.5, 2.5, 2.5));
      pile.fly.setMatrixAt(pile.fly.count++, M);
    }
    pile.fly.instanceMatrix.needsUpdate = true;
  }
  if (level > 0) {
    pile.fill.position.set(0, 0, 0.0025); pile.fill.scale.set(RM.w - 0.01, Math.min(level, RM.h), RM.d - 0.005);
    pile.cutT.repeat.set(RM.w / 0.05, Math.min(level, RM.h) / 0.05);
  }
  const mh = moundH(t);
  pile.mound.position.set(0, MOUND_Y, 0); pile.mound.scale.set(MOUND_R, Math.max(1e-3, mh), MOUND_R);

  // the briefcase rides the coin level once it covers the table; in the burst it is thrown up onto the heap
  let caseY = Math.max(TABLE_Y, level), caseX = CASE.x, caseZ = CASE.z, caseRot = 0.12;
  if (t >= 13.5) {
    const s = clamp01((t - 13.5) / 0.7);
    caseX = lerp(CASE.x, -0.75, s); caseZ = lerp(CASE.z, 0.4, s);
    caseY = lerp(level, moundTop(t, 0.85), easeOut(s)) + Math.sin(Math.PI * s) * 1.5;
    caseRot = 0.12 + 0.6 * s;
  }

  const lay = cur.kind === 'stack' ? {nx: 1, nz: 1} : (cur.kind === 'stacks' || cur.kind === 'block') ? {nx: cur.nx!, nz: cur.nz!} : null;
  const foot = lay ? [P0.x + (lay.nx - 1) * D_C / 2, P0.z + (lay.nz - 1) * D_C / 2, lay.nx * D_C * 1.9 + 0.025, lay.nz * D_C * 1.9 + 0.025] : null;
  const cam = camAt(t);
  const coinPx = project(v3(P0.x, P0.y + 0.002, P0.z), cam, W, H);
  const dof = 1 - smooth((t - 0.35) / 0.9);
  const colTop = colTopHouse(t);
  const dayN = cur.n;

  // overlays
  const noteO = win(t, TL.note[0], TL.note[1], 0.3);
  const whyO = win(t, EV.why, TL.dur + 1, 0.35);
  const streak = win(t, T_SPACE - 0.1, T_SPACE + 0.1, 0.08);

  return (
    <AbsoluteFill style={{background: '#EFE3CF'}}>
      <div style={{position: 'absolute', inset: 0, filter: space ? 'contrast(1.08) saturate(1.1)' : 'contrast(1.06) saturate(1.08) brightness(1.01)'}}>
        <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
          gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: space ? 1.0 : 0.95}}>
          {!space && <>
            <fog attach="fog" args={['#D4E2EA', 30, 270]} />
            <Env intensity={0.45} />
            <Rig cam={cam} />
            <Sun t={t} />
            <hemisphereLight args={['#CFE2FF', '#9C7A55', 0.36]} />
            <House tx={tx} t={t} cal={cal} day={dayN} flip={flip} />
            <Briefcase tx={tx} y={caseY} x={caseX} z={caseZ} rot={caseRot} />
            {caseY <= TABLE_Y + 1e-6 && <Blob tx={tx} x={caseX} y={TABLE_Y} z={caseZ} w={0.56} d={0.5} o={0.6} />}
            {foot && <Blob tx={tx} x={foot[0]} y={TABLE_Y} z={foot[1]} w={foot[2]} d={foot[3]} o={0.7} />}
            <primitive object={pile.coins} />
            <primitive object={pile.colA} />
            <primitive object={pile.colB} />
            {faceY > 0 && <mesh geometry={faceGeo} material={pile.face} position={[faceX, faceY, faceZ]} rotation={faceTilt} />}
            {/* frame 0: a soft warm glint on the one coin, so the eye finds it beside the case */}
            {t < 1.6 && <sprite position={[P0.x, P0.y + 0.004, P0.z]} scale={[0.075, 0.075, 1]}>
              <spriteMaterial map={tx.glint} transparent opacity={0.55 * (1 - smooth((t - 0.6) / 1.0)) * (0.8 + 0.2 * Math.sin(t * 9))} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></sprite>}
            {level > 0 && <primitive object={pile.fill} />}
            {mh > 0.002 && <primitive object={pile.mound} />}
            {t >= 13.5 && <primitive object={pile.fly} />}
            {t >= EV.payoff && <>
              <mesh position={[COL_X, moundTop(t, COL_X), 0]} scale={[1, colTop - moundTop(t, COL_X), 1]} geometry={colGeo}>
                <meshStandardMaterial color="#E9A27C" metalness={1} roughness={0.3} /></mesh>
              {/* where the true 1.9 cm column is thinner than a pixel it is drawn as a copper glow line */}
              <mesh position={[COL_X, (colTop + moundTop(t, COL_X)) / 2, 0.02]}><planeGeometry args={[0.07, colTop - moundTop(t, COL_X)]} />
                <meshBasicMaterial color="#FFC08A" transparent opacity={0.85} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>
            </>}
          </>}
          {space && <>
            <Env intensity={0.25} />
            <Space t={t} tx={tx} earth={earth} clouds={clouds} cloud={cloud} pile={pile} />
          </>}
        </ThreeCanvas>
      </div>
      {dof > 0.01 && <div style={{position: 'absolute', inset: 0, backdropFilter: `blur(${(18 * dof * k).toFixed(2)}px)`,
        maskImage: `radial-gradient(ellipse ${260 * k}px ${190 * k}px at ${coinPx.x}px ${coinPx.y}px, transparent 45%, black 100%)`,
        WebkitMaskImage: `radial-gradient(ellipse ${260 * k}px ${190 * k}px at ${coinPx.x}px ${coinPx.y}px, transparent 45%, black 100%)`}} />}
      {/* small print, once: the counter is each day's pile alone */}
      {noteO > 0.01 && <div style={{position: 'absolute', left: 90 * k, width: 900 * k, top: 1360 * k, textAlign: 'center', opacity: noteO}}>
        <span style={{display: 'inline-block', fontFamily: LAB, fontWeight: 600, fontSize: 46 * k, lineHeight: 1.18, color: INK, padding: `${10 * k}px ${26 * k}px`,
          borderRadius: 16 * k, background: 'rgba(22,58,48,0.62)'}}>each day's pile alone,<br />not a running total</span>
      </div>}
      {whyO > 0.01 && <div style={{position: 'absolute', left: 50 * k, width: 870 * k, top: 512 * k, textAlign: 'center', opacity: whyO,
        transform: `translateY(${(1 - easeOut((t - EV.why) / 0.5)) * 24 * k}px)`}}>
        <span style={{display: 'inline-block', fontFamily: FONT, fontSize: 64 * k, letterSpacing: 1 * k, color: INK, padding: `${6 * k}px ${30 * k}px`,
          borderRadius: 40 * k, background: 'rgba(22,58,48,0.6)', boxShadow: `0 0 ${30 * k}px rgba(240,138,75,0.45)`}}>
          DAY 30, STACKED: <span style={{color: ACC}}>{TL.top_km}</span></span>
      </div>}
      {/* frame-0 hit, the lead-flip flash (day 28), the payoff bloom, the whip streak, vignette */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 62%, rgba(255,240,215,0.6), transparent 60%)',
        opacity: pulse(t, 0, 0.12) * 0.5, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 55%, ${ACC}AA, transparent 60%)`,
        opacity: 0.5 * pulse(t, DAYS[27].t, 0.35) + 0.6 * pulse(t, EV.payoff, 0.45), mixBlendMode: 'screen'}} />
      {streak > 0.01 && <div style={{position: 'absolute', inset: 0, opacity: streak,
        background: 'repeating-linear-gradient(90deg, rgba(255,250,240,0.0) 0px, rgba(255,250,240,0.55) 6px, rgba(255,250,240,0.0) 22px)', filter: `blur(${3 * k}px)`}} />}
      <div style={{position: 'absolute', inset: 0, background: space ? 'radial-gradient(ellipse at 50% 55%, transparent 55%, rgba(0,0,0,0.45) 100%)'
        : 'radial-gradient(ellipse at 50% 58%, transparent 52%, rgba(70,45,20,0.38) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Late-morning sun: in the kitchen it comes through the back-right window (warm, soft shadows toward the lens); as the camera
 * pulls out of the house it swings to a high front-right key so the cutaway and the garden are lit. Cool sky fill, warm coin rim. */
const Sun: React.FC<{t: number}> = ({t}) => {
  const l = React.useMemo(() => {
    const d = new THREE.DirectionalLight('#FFD7A6', 3.6);
    d.castShadow = true; d.target.position.set(0, 0.8, 0);
    d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0002; d.shadow.normalBias = 0.01; d.shadow.radius = 5;
    const c = d.shadow.camera as THREE.OrthographicCamera; c.left = -7; c.right = 7; c.top = 7; c.bottom = -7; c.near = 0.5; c.far = 40;
    return d;
  }, []);
  const k = smooth((t - 10.0) / 0.8);
  l.position.copy(v3(3.4, 4.6, -5.2).lerp(v3(5.5, 9.0, 6.0), k));
  l.intensity = lerp(3.6, 3.3, k);
  l.target.updateMatrixWorld();
  return <>
    <primitive object={l} /><primitive object={l.target} />
    <directionalLight color="#C6DAFF" intensity={0.75} position={[-3, 2.5, 4.5]} />
    <directionalLight color="#FFE6C8" intensity={1.3} position={[1.5, 2.6, -4.2]} />
  </>;
};
