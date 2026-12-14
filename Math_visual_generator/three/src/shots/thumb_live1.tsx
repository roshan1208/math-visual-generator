/** Thumbnail stills for live videos, part 1: paper_fold, time_dilation, planets_gap.
 * views: paper_tower, paper_wad, watches, gps, planets_row, neptune */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Label, Rod, ShadowFloor, Stage, batchable, canvasTex, useEarth, useTex} from './thumb_common';

const planetTex = (base: string, bands: string[], seed: number, craters = 0) => canvasTex(1024, 512, (g) => {
  g.fillStyle = base; g.fillRect(0, 0, 1024, 512); const r = rng(seed);
  for (let y = 0; y < 512 && bands.length; y += 4) { g.fillStyle = bands[Math.floor((Math.sin(y * 0.045 + r() * 0.4) * 0.5 + 0.5) * bands.length) % bands.length]; g.globalAlpha = 0.35; g.fillRect(0, y, 1024, 4); }
  g.globalAlpha = 1;
  for (let i = 0; i < craters; i++) { const x = r() * 1024, y = r() * 512, s = 2 + Math.pow(r(), 3) * 30; g.fillStyle = `rgba(0,0,0,${0.12 + r() * 0.15})`; g.beginPath(); g.arc(x, y, s, 0, Math.PI * 2); g.fill(); }
});

const dial = (time: [number, number, number], accent: string) => canvasTex(1024, 1024, (g) => {
  const c = 512; g.fillStyle = '#F4F1EA'; g.beginPath(); g.arc(c, c, 512, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#1B1B1F';
  for (let i = 0; i < 60; i++) { g.save(); g.translate(c, c); g.rotate((i / 60) * Math.PI * 2); g.fillRect(-4, -490, 8, i % 5 ? 22 : 60); g.restore(); }
  g.font = 'bold 90px Georgia'; g.textAlign = 'center'; g.textBaseline = 'middle';
  [12, 3, 6, 9].forEach((n, i) => { const a = (i / 4) * Math.PI * 2 - Math.PI / 2; g.fillText(String(n), c + 360 * Math.cos(a), c + 360 * Math.sin(a)); });
  const [h, m, s] = time;
  const hand = (ang: number, L: number, W: number, col: string) => { g.save(); g.translate(c, c); g.rotate(ang); g.fillStyle = col; g.fillRect(-W / 2, -L, W, L + 40); g.restore(); };
  hand(((h % 12) + m / 60) / 12 * Math.PI * 2, 250, 26, '#1B1B1F'); hand((m + s / 60) / 60 * Math.PI * 2, 380, 18, '#1B1B1F'); hand(s / 60 * Math.PI * 2, 420, 8, accent);
  g.fillStyle = accent; g.beginPath(); g.arc(c, c, 24, 0, Math.PI * 2); g.fill();
});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'paper_tower';
  const earth = useEarth();
  const moon = useTex('pf_moon.jpg');
  const paper = useTex('pf_paper.jpg');
  const T = useMemo(() => ({
    mercury: planetTex('#9E9890', [], 3, 900), venus: planetTex('#E9D3A2', ['#F4E3BE', '#D9B97E', '#EFD9A8'], 4),
    mars: planetTex('#C1532E', ['#A9411F', '#D06A3C'], 5, 120), jupiter: planetTex('#D8B48A', ['#B07A4E', '#EAD7B8', '#C99A6A', '#8E5A36'], 6),
    saturn: planetTex('#E3CB94', ['#CDAE70', '#EFDDB0'], 7), uranus: planetTex('#9FE1E8', ['#B7EEF2'], 8), neptune: planetTex('#3E66D6', ['#2E54C0', '#5A82E6'], 9),
    dialA: dial([10, 9, 32], '#E63946'), dialB: dial([10, 8, 47], '#E63946'),
  }), []);
  const M = useMemo(() => ({
    steel: new THREE.MeshPhysicalMaterial({color: '#E4E7EC', metalness: 1, roughness: 0.12, clearcoat: 1}),
    strap: new THREE.MeshPhysicalMaterial({color: '#2B2D33', roughness: 0.45, sheen: 0.5}),
    glass: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0, clearcoat: 1, transparent: true, opacity: 0.12, depthWrite: false}),
    gold: new THREE.MeshPhysicalMaterial({color: '#D9A441', metalness: 1, roughness: 0.25}),
    panel: new THREE.MeshPhysicalMaterial({color: '#1D3A8A', metalness: 0.6, roughness: 0.25, clearcoat: 1}),
    wood: new THREE.MeshPhysicalMaterial({color: '#8A5A34', roughness: 0.55, clearcoat: 0.4}),
    red: new THREE.MeshBasicMaterial({color: '#FF2E4D', transparent: true, opacity: 0.55, toneMapped: false, depthWrite: false}),
  }), []);
  const ball = (tex: THREE.Texture | null, r: number, pos: number[], key: string, rot = 0.3) =>
    <mesh key={key} position={[pos[0], pos[1], pos[2]]} rotation={[0.2, rot, 0.1]} castShadow>
      <sphereGeometry args={[r, 96, 64]} /><meshStandardMaterial key={tex ? 't' : 'p'} map={tex ?? null} color={tex ? '#FFFFFF' : '#8899AA'} roughness={0.8} />
    </mesh>;

  if (view === 'paper_tower' || view === 'paper_wad') {
    // a folded stack: n folds = 2^n layers of 0.1 mm; here drawn as layered slabs with paper edges
    const edge = canvasTex(512, 512, (g) => { g.fillStyle = '#FBF8F1'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 512; y += 8) { g.fillStyle = 'rgba(95,82,66,0.9)'; g.fillRect(0, y, 512, 4); } });
    edge.repeat.set(1, view === 'paper_tower' ? 120 : 0.5);   // the wad shows 32 heavy lines (128 real layers would blur to grey)
    const tall = view === 'paper_tower';
    const H = tall ? 9 : 0.55;
    const mats = [0, 1, 2, 3].map(() => new THREE.MeshStandardMaterial({map: edge, roughness: 0.9}));
    return (
      <Stage p={p} orbit={(p.orbit as number[]) ?? (tall ? [6.5, 50, -58, 64] : [2.6, 62, 22, 30])} look={(p.look as number[]) ?? (tall ? [0, 5.5, 0] : [-0.3, 0.2, 0])}>
        <mesh material={M.wood} position={[0, -0.05, 0]} receiveShadow><boxGeometry args={[tall ? 30 : 8, 0.1, tall ? 12 : 5]} /></mesh>
        <mesh position={[0, H / 2, 0]} castShadow material={[mats[0], mats[1], new THREE.MeshStandardMaterial({map: paper ?? null, color: '#FFFFFF', roughness: 0.9}), mats[2], mats[3], mats[3]]}>
          <boxGeometry args={tall ? [0.42, H, 0.3] : [1.05, H, 0.75]} />
        </mesh>
        {!tall && <>
          {/* the fold bulge on one side and a notebook beside it, as the video compares */}
          <mesh material={new THREE.MeshStandardMaterial({color: '#F4EFE4', roughness: 0.9})} position={[-0.53, H / 2, 0]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[H / 2, H / 2, 0.75, 32, 1, false, Math.PI, Math.PI]} /></mesh>
          <mesh material={new THREE.MeshPhysicalMaterial({color: '#1D3FBF', roughness: 0.5})} position={[1.0, 0.28, -1.0]} rotation={[0, -0.3, 0]} castShadow><boxGeometry args={[1.2, 0.56, 0.9]} /></mesh>
        </>}
        {tall && ball(moon, 1.1, [-1.2, 10.5, -2.2], 'moon', 1.5)}
      </Stage>
    );
  }
  if (view === 'watches') {
    const watch = (x: number, tex: THREE.Texture, key: string, rz: number) => (
      <group key={key} position={[x, 0.12, 0]} rotation={[-Math.PI / 2 + 0.05, 0, rz]}>
        <mesh material={M.steel} castShadow rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.62, 0.66, 0.22, 96]} /></mesh>
        <mesh position={[0, 0, 0.112]}><circleGeometry args={[0.54, 96]} /><meshStandardMaterial map={tex} roughness={0.4} /></mesh>
        <mesh material={M.glass} position={[0, 0, 0.13]}><circleGeometry args={[0.56, 96]} /></mesh>
        <mesh material={M.steel} position={[0.68, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.06, 0.06, 0.12, 24]} /></mesh>
        <mesh material={M.strap} position={[0, 1.05, -0.05]}><boxGeometry args={[0.48, 1.4, 0.06]} /></mesh>
        <mesh material={M.strap} position={[0, -1.05, -0.05]}><boxGeometry args={[0.48, 1.4, 0.06]} /></mesh>
      </group>);
    return (
      <Stage p={p} orbit={[5.6, 90, 60, 30]} look={(p.look as number[]) ?? [-0.9, 0, 0.2]}>
        {watch(-0.75, T.dialA, 'a', 0.08)}
        {watch(0.85, T.dialB, 'b', -0.06)}
        <ShadowFloor opacity={0.3} />
      </Stage>
    );
  }
  if (view === 'gps') {
    return (
      <Stage p={p} orbit={[9, 90, 4, 30]} look={(p.look as number[]) ?? [-1.0, 0.4, 0]}>
        {ball(earth, 4, [0, -4.6, -2], 'e', 2.6)}
        <group position={[1.4, 1.0, 0.5]} rotation={[0.3, -0.6, 0.15]}>
          <mesh material={M.gold} castShadow><boxGeometry args={[0.7, 0.7, 0.9]} /></mesh>
          {[-1, 1].map((s) => <group key={s} position={[s * 1.45, 0, 0]}>
            <mesh material={M.panel} castShadow><boxGeometry args={[2.0, 0.04, 0.8]} /></mesh>
            {[0, 1, 2, 3].map((k) => <mesh key={k} material={M.steel} position={[-0.75 + k * 0.5, 0.025, 0]}><boxGeometry args={[0.02, 0.01, 0.8]} /></mesh>)}
          </group>)}
          <Rod a={new THREE.Vector3(-0.35, 0, 0)} b={new THREE.Vector3(-0.45, 0, 0)} r={0.05} mat={M.steel} />
          <mesh material={M.steel} position={[0, -0.55, 0]}><cylinderGeometry args={[0.18, 0.28, 0.2, 24]} /></mesh>
        </group>
      </Stage>
    );
  }
  // planets between the Earth and the Moon, to scale: 1 unit = 40,000 km
  const K = 1 / 40000;
  const D = [['mercury', 4879], ['venus', 12104], ['mars', 6779], ['jupiter', 139820], ['saturn', 116460], ['uranus', 50724], ['neptune', 49244]] as [keyof typeof T, number][];
  const gap = (p.gap as number) ?? 380010;           // surface to surface, km
  let x = 6371 * K;
  const items = D.map(([n, d]) => { const c = x + (d * K) / 2; x += d * K; return {n, r: (d * K) / 2, c}; });
  const moonX = 6371 * K + gap * K + 1737 * K;
  if (view === 'planets_row') {
    return (
      <Stage p={p} orbit={[12.5, 90, 4, 34]} look={(p.look as number[]) ?? [moonX / 2, -0.8, 0]}>
        {ball(earth, 6371 * K, [0, 0, 0], 'e', 2.5)}
        {items.map((q) => ball(T[q.n] as THREE.Texture, q.r, [q.c, 0, 0], q.n))}
        <mesh position={[items[4].c, 0, 0]} rotation={[1.25, 0, 0.35]}><ringGeometry args={[items[4].r * 1.25, items[4].r * 2.2, 96]} /><meshStandardMaterial color={'#D9C08A'} side={THREE.DoubleSide} transparent opacity={0.8} /></mesh>
        {ball(moon, 1737 * K, [moonX, 0, 0], 'm')}
        <Label lines={['EARTH']} pos={[0, -0.62, 0]} w={0.9} bg={'#16161A'} fg={'#FFFFFF'} />
        <Label lines={['MOON']} pos={[moonX, -0.62, 0]} w={0.9} bg={'#16161A'} fg={'#FFFFFF'} />
        {[0, moonX].map((x, i) => <Rod key={i} a={new THREE.Vector3(x, -0.5, 0)} b={new THREE.Vector3(x, -0.12, 0)} r={0.012} mat={M.steel} cast={false} />)}
        <directionalLight position={[-3, 4, 9]} intensity={2.4} />
      </Stage>
    );
  }
  // neptune: the last planet pressed against the Moon; the overlap glows red
  const nep = items[6];
  return (
    <Stage p={p} orbit={[3.2, 90, 4, 30]} look={(p.look as number[]) ?? [nep.c + 0.25, 0.1, 0]}>
      {ball(T.uranus, items[5].r, [items[5].c, 0, 0], 'u')}
      {ball(T.neptune, nep.r, [nep.c, 0, 0], 'n')}
      {ball(moon, 1737 * K, [moonX, 0, 0], 'm')}
      {/* the overlap: at the average gap (376,000 km) the row is ~4,000 km too long */}
      <mesh material={M.red} position={[(nep.c + nep.r + moonX - 1737 * K) / 2, 0, 0.25]}><circleGeometry args={[0.11, 48]} /></mesh>
      <directionalLight position={[-3, 4, 9]} intensity={2.4} />
    </Stage>
  );
};
export const ThumbLive1 = batchable(Thumb);
