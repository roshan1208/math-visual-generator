/** coin_rotation thumbnail stills (generic coins: a plain rim, a star, no real currency design).
 * view "A": a small coin (arrow on its face) at the start of its roll around a coin three times as wide, on felt,
 *           its path dotted round the big coin.
 * view "B": the same two coins lying on an unbranded answer sheet showing the five choices the 1982 question offered. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const enamel = new THREE.MeshPhysicalMaterial({color: '#D62839', metalness: 0.2, roughness: 0.25, clearcoat: 1});
const Coin: React.FC<{r: number; h: number; mat: THREE.Material; face: THREE.Material; arrow?: boolean; star?: boolean}> = ({r, h, mat, face, arrow, star}) => {
  const G = useMemo(() => {
    const rim = new THREE.TorusGeometry(r * 0.94, h * 0.32, 16, 128);
    const ridges = new THREE.CylinderGeometry(r, r, h, 180, 1, true);
    let emb: THREE.ExtrudeGeometry | null = null;
    if (arrow) {
      const s = new THREE.Shape(), w = r * 0.13, L = r * 0.62;
      s.moveTo(-w, -L * 0.55); s.lineTo(w, -L * 0.55); s.lineTo(w, L * 0.15); s.lineTo(w * 2.6, L * 0.15); s.lineTo(0, L * 0.62);
      s.lineTo(-w * 2.6, L * 0.15); s.lineTo(-w, L * 0.15); s.closePath();
      emb = new THREE.ExtrudeGeometry(s, {depth: h * 0.18, bevelEnabled: true, bevelSize: r * 0.015, bevelThickness: r * 0.015, bevelSegments: 3});
    } else if (star) {
      const s = new THREE.Shape();
      for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r * 0.2 : r * 0.48; i ? s.lineTo(rr * Math.cos(a), rr * Math.sin(a)) : s.moveTo(rr * Math.cos(a), rr * Math.sin(a)); }
      s.closePath();
      emb = new THREE.ExtrudeGeometry(s, {depth: h * 0.15, bevelEnabled: true, bevelSize: r * 0.012, bevelThickness: r * 0.012, bevelSegments: 3});
    }
    return {rim, ridges, emb};
  }, [r, h, arrow, star]);
  return (
    <group>
      <mesh material={face} castShadow receiveShadow><cylinderGeometry args={[r * 0.995, r * 0.995, h, 128]} /></mesh>
      <mesh geometry={G.ridges} material={mat} />
      <mesh geometry={G.rim} material={mat} rotation={[Math.PI / 2, 0, 0]} position={[0, h / 2, 0]} castShadow />
      {G.emb && <mesh geometry={G.emb} material={arrow ? enamel : mat} rotation={[-Math.PI / 2, 0, 0]} position={[0, h / 2, 0]} castShadow />}
    </group>
  );
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const R = 1.5, r = 0.5;
  const M = useMemo(() => ({
    gold: new THREE.MeshPhysicalMaterial({color: '#E9B949', metalness: 1, roughness: 0.18, clearcoat: 0.6}),
    goldFace: new THREE.MeshPhysicalMaterial({color: '#D9A83A', metalness: 1, roughness: 0.32}),
    silver: new THREE.MeshPhysicalMaterial({color: '#DADDE2', metalness: 1, roughness: 0.15, clearcoat: 0.6}),
    silverFace: new THREE.MeshPhysicalMaterial({color: '#C5C9CF', metalness: 1, roughness: 0.3}),
    dot: new THREE.MeshStandardMaterial({color: '#FFFFFF', roughness: 0.6, emissive: new THREE.Color('#FFFFFF'), emissiveIntensity: 0.3}),
    wood: new THREE.MeshStandardMaterial({color: '#E9C46A', roughness: 0.5}),
    graphite: new THREE.MeshStandardMaterial({color: '#2B2B2E', roughness: 0.4, metalness: 0.3}),
    pink: new THREE.MeshStandardMaterial({color: '#E58FA0', roughness: 0.8}),
    ferrule: new THREE.MeshStandardMaterial({color: '#C9CDD2', metalness: 1, roughness: 0.25}),
  }), []);
  const felt = useMemo(() => canvasTex(1024, 1024, (g) => {
    g.fillStyle = (p.felt as string) ?? '#0E8A55'; g.fillRect(0, 0, 1024, 1024); const q = rng(2);
    for (let i = 0; i < 60000; i++) { const v = (q() - 0.5) * 40; g.fillStyle = `rgba(${128 + v},${128 + v},${128 + v},0.07)`; g.fillRect(q() * 1024, q() * 1024, 1 + q() * 2, 1); }
  }), [p.felt]);
  const sheet = useMemo(() => canvasTex(1600, 2000, (g) => {
    g.fillStyle = '#FBF8F1'; g.fillRect(0, 0, 1600, 2000);
    g.fillStyle = '#B8B2A6'; for (let y = 140; y < 520; y += 46) g.fillRect(120, y, 1360 - (y % 3) * 60, 12);   // question text, as grey lines
    const ch = ['3/2', '3', '6', '9/2', '9'];
    g.font = 'bold 120px Georgia, serif'; g.textBaseline = 'middle';
    ch.forEach((t, i) => {
      const y = 760 + i * 230;
      g.strokeStyle = '#4A4540'; g.lineWidth = 9; g.beginPath(); g.ellipse(230, y, 62, 62, 0, 0, Math.PI * 2); g.stroke();
      g.fillStyle = '#4A4540'; g.font = 'bold 74px Georgia, serif'; g.textAlign = 'center'; g.fillText('ABCDE'[i], 230, y + 4);
      g.font = 'bold 130px Georgia, serif'; g.textAlign = 'left'; g.fillStyle = '#2E2A26'; g.fillText(t, 380, y + 6);
    });
  }), []);
  if (view === 'A') {
    const ang = (p.at as number) ?? -0.5;              // where the small coin sits on its loop (radians)
    const cx = (R + r) * Math.cos(ang), cz = -(R + r) * Math.sin(ang);
    const face = (p.face as number) ?? 0;             // arrow direction on the small coin (radians, 0 = away from centre)
    return (
      <Stage p={p} orbit={[7.2, 70, 52, 30]} look={[0.2, 0, 0.1]}>
        <group position={[0, 0.08, 0]}><Coin r={R} h={0.16} mat={M.gold} face={M.goldFace} star /></group>
        <group position={[cx, 0.06, cz]} rotation={[0, ang + face - Math.PI / 2, 0]}><Coin r={r} h={0.12} mat={M.silver} face={M.silverFace} arrow /></group>
        {Array.from({length: 56}, (_, i) => { const a = (i / 56) * Math.PI * 2; if (Math.abs(Math.atan2(Math.sin(a - ang), Math.cos(a - ang))) < 0.32) return null;
          return <mesh key={i} material={M.dot} position={[(R + r) * Math.cos(a), 0.012, -(R + r) * Math.sin(a)]}><cylinderGeometry args={[0.028, 0.028, 0.01, 16]} /></mesh>; })}
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial map={felt} roughness={0.95} /></mesh>
      </Stage>
    );
  }
  return (
    <Stage p={p} orbit={[7.5, 80, 58, 30]} look={[0.2, 0, 0.2]}>
      <mesh rotation={[-Math.PI / 2, 0, -0.06]} position={[-0.6, 0.003, 0.2]} receiveShadow>
        <planeGeometry args={[3.2, 4.0]} /><meshStandardMaterial map={sheet} roughness={0.9} />
      </mesh>
      <group position={[1.75, 0.08, -0.45]}><Coin r={R * 0.62} h={0.13} mat={M.gold} face={M.goldFace} star /></group>
      <group position={[1.35, 0.06, 0.95]} rotation={[0, 0.4, 0]}><Coin r={r * 0.62} h={0.09} mat={M.silver} face={M.silverFace} arrow /></group>
      {/* a pencil lying across the sheet */}
      <group position={[0.2, 0.07, 1.25]} rotation={[0, 0.5, Math.PI / 2]}>
        <mesh material={M.wood} castShadow><cylinderGeometry args={[0.07, 0.07, 2.6, 6]} /></mesh>
        <mesh material={M.ferrule} position={[0, 1.38, 0]}><cylinderGeometry args={[0.072, 0.072, 0.16, 24]} /></mesh>
        <mesh material={M.pink} position={[0, 1.52, 0]}><cylinderGeometry args={[0.068, 0.068, 0.14, 24]} /></mesh>
        <mesh material={M.wood} position={[0, -1.42, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.07, 0.24, 6]} /></mesh>
        <mesh material={M.graphite} position={[0, -1.56, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.022, 0.07, 12]} /></mesh>
      </group>
      <ShadowFloor opacity={0.3} />
    </Stage>
  );
};
export const ThumbCoinRotation = batchable(Thumb);
