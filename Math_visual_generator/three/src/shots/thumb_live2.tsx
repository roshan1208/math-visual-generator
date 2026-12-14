/** Thumbnail stills for live videos, part 2: monty_hall, bayes_test, infinite_hotel.
 * views: doors3, doors100, testkit, pawns, corridor, keys */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Label, ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const goatShape = () => {   // a flat goat silhouette (cut-out standee), side view, facing right
  const s = new THREE.Shape();
  const P = [[-0.55, 0], [-0.5, 0.35], [-0.6, 0.62], [-0.45, 0.72], [0.25, 0.72], [0.38, 0.85], [0.42, 1.05], [0.36, 1.18], [0.5, 1.12], [0.62, 1.0], [0.6, 0.88],
    [0.5, 0.82], [0.47, 0.66], [0.38, 0.5], [0.38, 0], [0.3, 0], [0.28, 0.4], [-0.1, 0.4], [-0.15, 0], [-0.23, 0], [-0.26, 0.38], [-0.42, 0.36], [-0.47, 0]];
  P.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath();
  return new THREE.ExtrudeGeometry(s, {depth: 0.03, bevelEnabled: false});
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'doors3';
  const M = useMemo(() => ({
    door: new THREE.MeshPhysicalMaterial({color: '#C1121F', roughness: 0.35, clearcoat: 1}),
    doorDim: new THREE.MeshPhysicalMaterial({color: '#3A2A2E', roughness: 0.6}),
    doorHot: new THREE.MeshPhysicalMaterial({color: '#FF2E3B', roughness: 0.3, clearcoat: 1, emissive: new THREE.Color('#FF1020'), emissiveIntensity: 0.6}),
    frame: new THREE.MeshPhysicalMaterial({color: '#E9C46A', metalness: 1, roughness: 0.25}),
    dark: new THREE.MeshStandardMaterial({color: '#0B0B10', roughness: 1}),
    goat: new THREE.MeshStandardMaterial({color: '#F2EFE8', roughness: 0.7}),
    stage: new THREE.MeshPhysicalMaterial({color: '#3A1F14', roughness: 0.4, clearcoat: 0.8}),
    plastic: new THREE.MeshPhysicalMaterial({color: '#FAFAFA', roughness: 0.35, clearcoat: 0.6}),
    window: new THREE.MeshStandardMaterial({color: '#F3F1EC', roughness: 0.9}),
    pawnW: new THREE.MeshPhysicalMaterial({color: '#F4F4F6', roughness: 0.3, clearcoat: 1}),
    pawnR: new THREE.MeshPhysicalMaterial({color: '#E63946', roughness: 0.2, clearcoat: 1, emissive: new THREE.Color('#A0101C'), emissiveIntensity: 0.4}),
    pawnO: new THREE.MeshPhysicalMaterial({color: '#FFA62B', roughness: 0.2, clearcoat: 1, emissive: new THREE.Color('#C46A00'), emissiveIntensity: 0.25}),
    brass: new THREE.MeshPhysicalMaterial({color: '#D9A441', metalness: 1, roughness: 0.22}),
    walnut: new THREE.MeshPhysicalMaterial({color: '#4A2C1A', roughness: 0.5, clearcoat: 0.6}),
    teal: new THREE.MeshPhysicalMaterial({color: '#0F7C7C', roughness: 0.35, clearcoat: 0.8}),
    wall: new THREE.MeshStandardMaterial({color: '#F3E3C3', roughness: 0.85}),
    carpet: new THREE.MeshStandardMaterial({color: '#9B2335', roughness: 0.95}),
    lamp: new THREE.MeshBasicMaterial({color: '#FFE2A8', toneMapped: false}),
  }), []);
  const goat = useMemo(goatShape, []);
  const testFace = useMemo(() => canvasTex(512, 1024, (g) => {
    g.fillStyle = '#FAFAFA'; g.fillRect(0, 0, 512, 1024);
    g.fillStyle = '#E9E9EC'; g.fillRect(150, 330, 212, 360);                       // result window
    g.fillStyle = '#D62839'; g.fillRect(170, 420, 172, 22); g.fillRect(170, 560, 172, 22);   // C and T lines: positive
    g.fillStyle = '#55555C'; g.font = 'bold 60px Segoe UI'; g.textAlign = 'center'; g.fillText('C', 420, 450); g.fillText('T', 420, 590);
    g.beginPath(); g.arc(256, 860, 70, 0, Math.PI * 2); g.fillStyle = '#E9E9EC'; g.fill();     // sample well
    g.font = 'bold 54px Segoe UI'; g.fillStyle = '#16161A'; g.fillText('99% ACCURATE', 256, 180);
  }), []);
  const num = (n: number) => canvasTex(256, 128, (g) => { g.fillStyle = '#E9C46A'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#1B1B1F'; g.font = 'bold 96px Georgia'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), 128, 70); });
  const nums = useMemo(() => [1, 2, 3].map(num), []);
  const plates = useMemo(() => Array.from({length: 40}, (_, i) => canvasTex(256, 128, (g) => { g.fillStyle = '#D9A441'; g.fillRect(0, 0, 256, 128);
    g.fillStyle = '#2B1A0E'; g.font = 'bold 80px Georgia'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(101 + (i % 5) * 100 + Math.floor(i / 5)), 128, 70); })), []);
  const r = rng(13);

  if (view === 'doors3') {
    const D = (i: number) => {
      const x = (i - 1) * 1.6, open = i === 2;
      return <group key={i} position={[x, 0, 0]}>
        <mesh material={M.frame} position={[0, 1.15, -0.02]}><boxGeometry args={[1.16, 2.4, 0.06]} /></mesh>
        <mesh material={M.dark} position={[0, 1.1, 0.012]}><planeGeometry args={[1.0, 2.2]} /></mesh>
        <group position={[-0.5, 1.1, 0.04]} rotation={[0, open ? -1.9 : 0, 0]}>
          <mesh material={M.door} position={[0.5, 0, 0]} castShadow><boxGeometry args={[1.0, 2.2, 0.06]} /></mesh>
          <mesh material={M.frame} position={[0.85, -0.05, 0.05]}><sphereGeometry args={[0.05, 16, 12]} /></mesh>
          <mesh position={[0.5, 0.75, 0.035]}><planeGeometry args={[0.5, 0.25]} /><meshBasicMaterial map={nums[i]} toneMapped={false} /></mesh>
        </group>
        {open && <mesh geometry={goat} material={M.goat} position={[-0.02, 0.02, 0.06]} scale={0.95} castShadow />}
      </group>;
    };
    return (
      <Stage p={p} orbit={[7.4, 90, 8, 30]} look={(p.look as number[]) ?? [-1.1, 1.2, 0]}>
        {[0, 1, 2].map(D)}
        <Label lines={['YOUR PICK']} pos={[-1.6, 2.62, 0.06]} w={1.0} bg={'#FFD23F'} fg={'#16161A'} />
        <mesh material={M.stage} position={[0, -0.05, 0.6]} receiveShadow><boxGeometry args={[8, 0.1, 3]} /></mesh>
        <spotLight position={[1.6, 4.5, 2.5]} angle={0.45} penumbra={0.6} intensity={40} castShadow target-position={[1.6, 0, 0]} />
      </Stage>
    );
  }
  if (view === 'doors100') {
    const keep = [3, 14];   // your door and the one the host leaves shut
    return (
      <Stage p={p} orbit={[11, 62, 22, 34]} look={(p.look as number[]) ?? [-1.0, 0.6, 0]}>
        {Array.from({length: 100}, (_, i) => { const row = Math.floor(i / 20), col = i % 20, x = -5.7 + col * 0.6, z = -row * 1.1, shut = keep.includes(i);
          return <group key={i} position={[x, 0, z]}>
            <mesh material={M.frame} position={[0, 0.52, -0.02]}><boxGeometry args={[0.5, 1.06, 0.04]} /></mesh>
            <mesh material={M.dark} position={[0, 0.5, 0.0]}><planeGeometry args={[0.42, 0.96]} /></mesh>
            <group position={[-0.21, 0.5, 0.02]} rotation={[0, shut ? 0 : -1.3, 0]}>
              <mesh material={shut ? M.doorHot : M.doorDim} position={[0.21, 0, 0]} castShadow><boxGeometry args={[0.42, 0.96, 0.03]} /></mesh>
            </group>
            {shut && <pointLight position={[0, 0.6, 0.5]} intensity={1.6} distance={1.6} color={'#FFD27A'} />}
          </group>; })}
        <mesh material={M.stage} position={[0, -0.03, -2]} receiveShadow><boxGeometry args={[16, 0.06, 7]} /></mesh>
      </Stage>
    );
  }
  if (view === 'testkit') {
    return (
      <Stage p={p} orbit={[5.0, 90, 58, 30]} look={(p.look as number[]) ?? [-0.9, 0, 0.1]}>
        <group rotation={[0, -0.35, 0]}>
          <mesh material={M.plastic} position={[0, 0.08, 0]} castShadow><boxGeometry args={[0.95, 0.16, 2.2]} /></mesh>
          <mesh position={[0, 0.162, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.92, 2.15]} /><meshStandardMaterial map={testFace} roughness={0.4} /></mesh>
        </group>
        <ShadowFloor opacity={0.3} />
      </Stage>
    );
  }
  if (view === 'pawns') {
    const N = 25 * 40, red = 2 * 40 + 22, orange = new Set(Array.from({length: 10}, () => Math.floor(r() * N)));
    return (
      <Stage p={p} orbit={[9, 75, 34, 30]} look={(p.look as number[]) ?? [-1.4, 0, -1]}>
        {Array.from({length: N}, (_, i) => { const row = Math.floor(i / 40), col = i % 40, x = -7.8 + col * 0.4, z = 1.8 - row * 0.4;
          const m = i === red ? M.pawnR : orange.has(i) ? M.pawnO : M.pawnW;
          return <group key={i} position={[x, 0, z]} scale={i === red ? 1.6 : 1}>
            <mesh material={m} position={[0, 0.08, 0]} castShadow={i % 3 === 0}><cylinderGeometry args={[0.1, 0.13, 0.16, 16]} /></mesh>
            <mesh material={m} position={[0, 0.27, 0]}><sphereGeometry args={[0.08, 16, 12]} /></mesh>
          </group>; })}
        <ShadowFloor opacity={0.25} />
      </Stage>
    );
  }
  if (view === 'corridor') {
    const N = 60;
    return (
      <Stage p={p} orbit={[0.01, 90, 0, 62]} look={(p.look as number[]) ?? [0, 1.45, -10]}>
        <group position={[0, 0, 4]}>
          <mesh material={M.carpet} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -60]} receiveShadow><planeGeometry args={[3, 130]} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} material={M.wall} position={[s * 1.5, 1.5, -60]} rotation={[0, -s * Math.PI / 2, 0]}><planeGeometry args={[130, 3]} /></mesh>)}
          <mesh material={M.wall} position={[0, 3, -60]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[3, 130]} /></mesh>
          {Array.from({length: N}, (_, i) => [-1, 1].map((s) => { const z = -2 - i * 2.0;
            return <group key={`${i}${s}`} position={[s * 1.49, 0, z]} rotation={[0, -s * Math.PI / 2, 0]}>
              <mesh material={M.teal} position={[0, 1.05, 0.01]}><boxGeometry args={[0.95, 2.1, 0.04]} /></mesh>
              <mesh material={M.brass} position={[0.3, 1.0, 0.05]}><sphereGeometry args={[0.04, 12, 8]} /></mesh>
              <mesh material={M.lamp} position={[0, 2.5, 0.05]}><sphereGeometry args={[0.08, 12, 8]} /></mesh>
            </group>; }))}
          {Array.from({length: N / 2}, (_, i) => <pointLight key={i} position={[0, 2.7, -3 - i * 4]} intensity={2.2} distance={6} color={'#FFD8A0'} />)}
        </group>
      </Stage>
    );
  }
  // keys: a reception key rack running off forever, every hook empty (every room taken)
  return (
    <Stage p={p} orbit={(p.orbit as number[]) ?? [3.2, 38, 4, 44]} look={(p.look as number[]) ?? [0.8, 1.4, -0.1]}>
      <mesh material={M.walnut} position={[0, 1.5, -0.1]} receiveShadow><boxGeometry args={[60, 3.2, 0.1]} /></mesh>
      {Array.from({length: 80 * 5}, (_, i) => { const row = i % 5, col = Math.floor(i / 5), x = -1.8 + col * 0.38, y = 0.35 + row * 0.55;
        return <group key={i} position={[x, y, -0.04]}>
          <mesh position={[0, 0.15, 0.03]}><planeGeometry args={[0.26, 0.13]} /><meshStandardMaterial map={plates[i % plates.length]} metalness={0.6} roughness={0.3} /></mesh>
          <mesh material={M.brass} position={[0, 0.0, 0.07]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.012, 0.012, 0.12, 8]} /></mesh>
        </group>; })}
      <mesh material={M.walnut} position={[0, -0.1, 0.6]} castShadow receiveShadow><boxGeometry args={[60, 0.2, 1.2]} /></mesh>
      <mesh material={M.brass} position={[-1.3, 0.08, 0.7]} castShadow><cylinderGeometry args={[0.12, 0.16, 0.16, 32]} /></mesh>
      <mesh material={M.brass} position={[-1.3, 0.2, 0.7]}><sphereGeometry args={[0.06, 16, 12]} /></mesh>
    </Stage>
  );
};
export const ThumbLive2 = batchable(Thumb);
