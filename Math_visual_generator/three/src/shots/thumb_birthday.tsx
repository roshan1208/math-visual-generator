/** birthday thumbnail stills.
 * view "A": a birthday cake with 23 lit candles (one per guest); two flames joined by a glowing thread (a match).
 * view "B": a year calendar pinned to cork: 23 pins, one per guest's birthday, two in the same square. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const flameTex = () => canvasTex(128, 256, (g) => {
  const gr = g.createRadialGradient(64, 170, 4, 64, 150, 110);
  gr.addColorStop(0, 'rgba(255,255,240,1)'); gr.addColorStop(0.25, 'rgba(255,220,120,0.95)'); gr.addColorStop(0.6, 'rgba(255,140,40,0.5)'); gr.addColorStop(1, 'rgba(255,80,0,0)');
  g.fillStyle = gr; g.beginPath(); g.moveTo(64, 10); g.bezierCurveTo(120, 120, 110, 240, 64, 246); g.bezierCurveTo(18, 240, 8, 120, 64, 10); g.fill();
});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const flame = useMemo(flameTex, []);
  const stripes = useMemo(() => ['#FF5DA2', '#4CC9F0', '#FFD23F', '#7BD389', '#B388FF'].map((c) => canvasTex(64, 256, (g) => {
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, 64, 256); g.strokeStyle = c; g.lineWidth = 16;
    for (let y = -64; y < 320; y += 44) { g.beginPath(); g.moveTo(0, y); g.lineTo(64, y + 40); g.stroke(); }
  })), []);
  const cork = useMemo(() => canvasTex(1024, 1024, (g) => {
    g.fillStyle = '#B98A55'; g.fillRect(0, 0, 1024, 1024); const r = rng(5);
    for (let i = 0; i < 24000; i++) { const v = r(); g.fillStyle = v < 0.5 ? 'rgba(120,80,40,0.35)' : 'rgba(230,190,140,0.35)'; g.fillRect(r() * 1024, r() * 1024, 1 + r() * 4, 1 + r() * 3); }
  }), []);
  const cal = useMemo(() => canvasTex(2048, 1024, (g) => {
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, 2048, 1024);
    g.fillStyle = '#E63946'; g.fillRect(0, 0, 2048, 90);
    g.fillStyle = '#FFFFFF'; g.font = 'bold 60px Segoe UI'; g.textAlign = 'center'; g.fillText('ONE YEAR', 1024, 66);
    const M = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], D = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    const x0 = 150, y0 = 120, cw = (2048 - x0 - 30) / 31, ch = (1024 - y0 - 20) / 12;
    g.font = 'bold 40px Segoe UI'; g.textAlign = 'left';
    M.forEach((m, i) => {
      g.fillStyle = '#333'; g.fillText(m, 24, y0 + i * ch + ch * 0.68);
      for (let d = 0; d < D[i]; d++) { g.strokeStyle = '#C9CED6'; g.lineWidth = 3; g.strokeRect(x0 + d * cw, y0 + i * ch, cw, ch);
        g.fillStyle = '#9AA1AC'; g.font = '22px Segoe UI'; g.fillText(String(d + 1), x0 + d * cw + 6, y0 + i * ch + 24); g.font = 'bold 40px Segoe UI'; }
    });
  }), []);
  const M = useMemo(() => ({
    cake: new THREE.MeshPhysicalMaterial({color: '#FFF6EE', roughness: 0.55, sheen: 0.6, sheenColor: new THREE.Color('#FFE4F0')}),
    icing: new THREE.MeshPhysicalMaterial({color: '#FF7EB6', roughness: 0.3, clearcoat: 0.8}),
    plate: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.15, clearcoat: 1}),
    wick: new THREE.MeshStandardMaterial({color: '#222'}),
    thread: new THREE.MeshBasicMaterial({color: '#FFE066', toneMapped: false, transparent: true, opacity: 0.95}),
    pinRed: new THREE.MeshPhysicalMaterial({color: '#E63946', roughness: 0.2, clearcoat: 1}),
    pinGold: new THREE.MeshPhysicalMaterial({color: '#FFC300', roughness: 0.2, clearcoat: 1, emissive: new THREE.Color('#FF9F00'), emissiveIntensity: 0.25}),
    steel: new THREE.MeshStandardMaterial({color: '#CCCCCC', metalness: 1, roughness: 0.2}),
  }), []);

  if (view === 'A') {
    const N = 23, R = 0.95, top = 0.9, pair = (p.pair as number[]) ?? [3, 15];
    const cand = Array.from({length: N}, (_, i) => { const a = (i / N) * Math.PI * 2 + 0.2, rr = i % 2 ? R : R * 0.68;
      return new THREE.Vector3(rr * Math.cos(a), top, rr * Math.sin(a)); });
    const tip = (i: number) => cand[i].clone().add(new THREE.Vector3(0, 0.42, 0));
    const a = tip(pair[0]), b = tip(pair[1]), mid = a.clone().add(b).multiplyScalar(0.5).add(new THREE.Vector3(0, 0.55, 0));
    const thread = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 64, 0.014, 8, false);
    return (
      <Stage p={p} orbit={[6.2, 70, 32, 30]} look={[0, 0.75, 0]}>
        <mesh material={M.plate} position={[0, 0.03, 0]} receiveShadow castShadow><cylinderGeometry args={[1.75, 1.6, 0.06, 96]} /></mesh>
        <mesh material={M.cake} position={[0, 0.48, 0]} castShadow receiveShadow><cylinderGeometry args={[1.3, 1.3, 0.84, 96]} /></mesh>
        <mesh material={M.icing} position={[0, 0.9, 0]}><cylinderGeometry args={[1.32, 1.32, 0.04, 96]} /></mesh>
        {Array.from({length: 36}, (_, i) => { const t = (i / 36) * Math.PI * 2, L = 0.12 + ((i * 37) % 11) / 40;
          return <mesh key={i} material={M.icing} position={[1.31 * Math.cos(t), 0.9 - L / 2, 1.31 * Math.sin(t)]}><capsuleGeometry args={[0.05, L, 6, 12]} /></mesh>; })}
        {Array.from({length: 40}, (_, i) => { const t = (i / 40) * Math.PI * 2;
          return <mesh key={i} material={M.icing} position={[1.33 * Math.cos(t), 0.1, 1.33 * Math.sin(t)]}><sphereGeometry args={[0.075, 16, 12]} /></mesh>; })}
        {cand.map((c, i) => <group key={i} position={c}>
          <mesh position={[0, 0.17, 0]} castShadow><cylinderGeometry args={[0.035, 0.035, 0.34, 16]} /><meshStandardMaterial map={stripes[i % 5]} roughness={0.5} /></mesh>
          <mesh material={M.wick} position={[0, 0.36, 0]}><cylinderGeometry args={[0.006, 0.006, 0.04, 6]} /></mesh>
          <sprite position={[0, 0.45, 0]} scale={[0.1, 0.2, 1]}><spriteMaterial map={flame} transparent depthWrite={false} toneMapped={false} blending={THREE.AdditiveBlending} /></sprite>
          <pointLight position={[0, 0.48, 0]} intensity={0.06} distance={1.2} color={'#FFB050'} />
        </group>)}
        <mesh geometry={thread} material={M.thread} />
        {[a, b].map((q, i) => <sprite key={i} position={q} scale={[0.5, 0.5, 1]}><spriteMaterial map={flame} color={'#FFE066'} transparent opacity={0.8} depthWrite={false} toneMapped={false} blending={THREE.AdditiveBlending} /></sprite>)}
        <ShadowFloor opacity={0.28} />
      </Stage>
    );
  }
  // B: calendar on cork, 23 pins
  const r = rng((p.seed as number) ?? 11);
  const W = 4.2, H = 2.1;
  const cellX = (d: number) => -W / 2 + (150 + (d + 0.5) * ((2048 - 180) / 31)) / 2048 * W;
  const cellY = (m: number) => H / 2 - (120 + (m + 0.5) * ((1024 - 140) / 12)) / 1024 * H;
  const D = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const pins: {x: number; y: number; gold: boolean}[] = [];
  const share = (p.share as number[]) ?? [6, 13];   // month, day of the shared birthday
  for (let i = 0; i < 21; i++) { const m = Math.floor(r() * 12), d = Math.floor(r() * D[m]); if (m === share[0] && d === share[1]) { i--; continue; }
    pins.push({x: cellX(d), y: cellY(m), gold: false}); }
  pins.push({x: cellX(share[1]) - 0.03, y: cellY(share[0]) + 0.012, gold: true}, {x: cellX(share[1]) + 0.03, y: cellY(share[0]) - 0.012, gold: true});
  return (
    <Stage p={p} orbit={[6.4, 90, 6, 30]} look={(p.look as number[]) ?? [0.3, 0.1, 0]}>
      <mesh position={[0, 0, -0.05]} receiveShadow><boxGeometry args={[9, 5, 0.1]} /><meshStandardMaterial map={cork} roughness={0.95} /></mesh>
      <mesh position={[0, 0, 0.004]} receiveShadow><planeGeometry args={[W, H]} /><meshStandardMaterial map={cal} roughness={0.85} /></mesh>
      {pins.map((q, i) => <group key={i} position={[q.x, q.y, 0.004]} scale={q.gold ? 1.6 : 1.25} rotation={[Math.PI / 2 - 0.35 + (r() - 0.5) * 0.3, 0, (r() - 0.5) * 0.5]}>
        <mesh material={M.steel} position={[0, -0.04, 0]}><cylinderGeometry args={[0.006, 0.002, 0.08, 8]} /></mesh>
        <mesh material={q.gold ? M.pinGold : M.pinRed} position={[0, 0.02, 0]} castShadow><cylinderGeometry args={[0.028, 0.034, 0.05, 20]} /></mesh>
        <mesh material={q.gold ? M.pinGold : M.pinRed} position={[0, 0.07, 0]} castShadow><sphereGeometry args={[0.042, 24, 16]} /></mesh>
      </group>)}
    </Stage>
  );
};
export const ThumbBirthday = batchable(Thumb);
