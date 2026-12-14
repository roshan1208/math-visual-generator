/** card_shuffle thumbnail stills (plain generic card faces: index + suit pips, no brand or court art).
 * view "A": a freshly shuffled deck fanned on felt: an order that has probably never existed before.
 * view "B": all 52 cards fanned into a full wheel. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'], SUITS = ['♠', '♥', '♦', '♣'];
const face = (rank: string, suit: string) => canvasTex(360, 504, (g) => {
  const red = suit === '♥' || suit === '♦', col = red ? '#D62828' : '#1A1A1A';
  g.fillStyle = '#FFFDF8'; g.fillRect(0, 0, 360, 504);
  g.strokeStyle = '#E2DDD2'; g.lineWidth = 6; g.strokeRect(8, 8, 344, 488);
  g.fillStyle = col; g.textAlign = 'center'; g.font = 'bold 76px Georgia'; g.fillText(rank, 52, 82); g.font = '62px Segoe UI Symbol'; g.fillText(suit, 52, 146);
  g.save(); g.translate(308, 422); g.rotate(Math.PI); g.font = 'bold 76px Georgia'; g.fillText(rank, 0, 0); g.font = '62px Segoe UI Symbol'; g.fillText(suit, 0, 64); g.restore();
  g.font = (rank.length > 1 || 'JQKA'.includes(rank) ? '190px' : '170px') + ' Segoe UI Symbol';
  g.fillText(suit, 180, 320);
});
const back = () => canvasTex(360, 504, (g) => {
  g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, 360, 504); g.fillStyle = '#1D3FBF'; g.fillRect(16, 16, 328, 472);
  g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 3;
  for (let i = -504; i < 504; i += 22) { g.beginPath(); g.moveTo(16, 16 + i); g.lineTo(344, 344 + i); g.stroke(); g.beginPath(); g.moveTo(344, 16 + i); g.lineTo(16, 344 + i); g.stroke(); }
});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const deck = useMemo(() => {     // a seeded shuffle (Fisher–Yates)
    const r = rng((p.seed as number) ?? 1982), d = SUITS.flatMap((s) => RANKS.map((k) => [k, s]));
    for (let i = d.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [d[i], d[j]] = [d[j], d[i]]; }
    return d;
  }, [p.seed]);
  const mats = useMemo(() => deck.map(([k, s]) => new THREE.MeshPhysicalMaterial({map: face(k, s), roughness: 0.35, clearcoat: 0.5, clearcoatRoughness: 0.2})), [deck]);
  const backMat = useMemo(() => new THREE.MeshPhysicalMaterial({map: back(), roughness: 0.35, clearcoat: 0.5}), []);
  const edge = useMemo(() => new THREE.MeshStandardMaterial({color: '#F4F1EA', roughness: 0.6}), []);
  const felt = useMemo(() => canvasTex(1024, 1024, (g) => {
    g.fillStyle = (p.felt as string) ?? '#0B6B3A'; g.fillRect(0, 0, 1024, 1024); const q = rng(2);
    for (let i = 0; i < 60000; i++) { const v = (q() - 0.5) * 40; g.fillStyle = `rgba(${128 + v},${128 + v},${128 + v},0.06)`; g.fillRect(q() * 1024, q() * 1024, 1 + q() * 2, 1); }
  }), [p.felt]);
  const CW = 0.63, CH = 0.88;
  const card = (i: number, pos: THREE.Vector3, rotY: number, key: string) => (
    <group key={key} position={pos} rotation={[-Math.PI / 2, 0, rotY]}>
      {/* the card is a thin box: face on top (+z of the group before the -90° tilt) */}
      <mesh castShadow receiveShadow material={[edge, edge, edge, edge, mats[i], backMat]}><boxGeometry args={[CW, CH, 0.004]} /></mesh>
    </group>
  );
  if (view === 'A') {
    const spread = (p.spread as number) ?? 2.4;          // radians of the fan
    const pivot = new THREE.Vector3(0, 0, 1.0);
    return (
      <Stage p={p} orbit={[5.2, 90, 55, 30]} look={(p.look as number[]) ?? [0, 0, -0.2]}>
        {deck.map((_, i) => { const t = -spread / 2 + (spread * i) / 51;
          const c = pivot.clone().add(new THREE.Vector3(Math.sin(t) * 1.25, 0.004 + i * 0.0045, -Math.cos(t) * 1.25));
          return card(i, c, -t, `c${i}`); })}
        {/* the top of the deck, splayed large in the foreground like a hand */}
        {[0, 1, 2, 3, 4].map((k) => { const t = -0.5 + k * 0.25, H = (p.hand as number[]) ?? [0.9, 0.35, 1.55];
          return <group key={`h${k}`} position={[H[0] + Math.sin(t) * 0.55, H[1] + k * 0.006, H[2] - Math.cos(t) * 0.55]} scale={(p.handS as number) ?? 1.3}>
            <group rotation={[-Math.PI / 2 + 0.5, 0, -t]}>
              <mesh castShadow receiveShadow material={[edge, edge, edge, edge, mats[51 - k], backMat]}><boxGeometry args={[CW, CH, 0.004]} /></mesh>
            </group>
          </group>; })}
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial map={felt} roughness={0.95} /></mesh>
      </Stage>
    );
  }
  return (
    <Stage p={p} orbit={[6.2, 90, 72, 30]} look={(p.look as number[]) ?? [0, 0, 0]}>
      {deck.map((_, i) => { const t = (i / 52) * Math.PI * 2;
        const c = new THREE.Vector3(Math.sin(t) * 1.55, 0.004 + i * 0.0045, -Math.cos(t) * 1.55);
        return card(i, c, -t, `w${i}`); })}
      <ShadowFloor opacity={0.35} />
    </Stage>
  );
};
export const ThumbCardShuffle = batchable(Thumb);
