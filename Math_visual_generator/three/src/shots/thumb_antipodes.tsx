/** antipodes thumbnail stills.
 * view "A": the Earth with a steel skewer through its centre (the video's skewer: Madrid out to its antipode off
 *           New Zealand), a tag at each end showing the same temperature and pressure.
 * view "B": two thermometers, "here" and "opposite side", reading exactly the same. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Label, Rod, ShadowFloor, Stage, batchable, canvasTex, useEarth} from './thumb_common';

const onSphere = (lat: number, lon: number) => {   // matches THREE.SphereGeometry's default UVs on an equirect map
  const phi = ((lon + 180) * Math.PI) / 180, th = ((90 - lat) * Math.PI) / 180;
  return new THREE.Vector3(-Math.cos(phi) * Math.sin(th), Math.cos(th), Math.sin(phi) * Math.sin(th));
};

const Thermo: React.FC<{x: number; level: number; label: string}> = ({x, level, label}) => {
  const scale = useMemo(() => canvasTex(256, 1024, (g) => {
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, 256, 1024); g.fillStyle = '#2B2D33';
    for (let i = 0; i <= 40; i++) { const y = 900 - i * 20; g.fillRect(40, y - 2, i % 5 ? 40 : 70, 4); if (i % 10 === 0) { g.font = 'bold 44px Segoe UI'; g.fillText(String(i - 10) + '°', 130, y + 14); } }
  }), []);
  const M = useMemo(() => ({
    board: new THREE.MeshPhysicalMaterial({map: scale, roughness: 0.4, clearcoat: 0.6}),
    frame: new THREE.MeshPhysicalMaterial({color: '#C9A24A', metalness: 1, roughness: 0.25}),
    glass: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.25, depthWrite: false}),
    red: new THREE.MeshPhysicalMaterial({color: '#E0202E', roughness: 0.15, clearcoat: 1, emissive: new THREE.Color('#A00010'), emissiveIntensity: 0.3}),
  }), [scale]);
  const H = 3.2, y0 = -1.35, top = y0 + 0.25 + level * (H - 0.6);
  return (
    <group position={[x, 0, 0]}>
      <mesh material={M.board} position={[0, 0.05, -0.08]} castShadow receiveShadow><boxGeometry args={[0.8, H + 0.3, 0.08]} /></mesh>
      <mesh material={M.frame} position={[0, H / 2 + 0.22, -0.08]}><boxGeometry args={[0.86, 0.06, 0.12]} /></mesh>
      <mesh material={M.red} position={[0, y0, 0.05]} castShadow><sphereGeometry args={[0.13, 32, 24]} /></mesh>
      <mesh material={M.red} position={[0, (y0 + top) / 2, 0.05]}><cylinderGeometry args={[0.035, 0.035, top - y0, 16]} /></mesh>
      <mesh material={M.glass} position={[0, y0 + (H - 0.4) / 2, 0.05]}><cylinderGeometry args={[0.065, 0.065, H - 0.4, 24]} /></mesh>
      <Label lines={[label]} pos={[0, -1.9, 0.02]} w={1.3} bg={'#16161A'} fg={'#FFFFFF'} />
    </group>
  );
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const earth = useEarth();
  const steel = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#E8EAEE', metalness: 1, roughness: 0.12, clearcoat: 1}), []);
  if (view === 'A') {
    const R = 1.25;
    const P = onSphere(40.4, -3.7).normalize();                       // Madrid
    const target = new THREE.Vector3(...((p.axis as number[]) ?? [-0.88, 0.3, 0.37])).normalize();
    const q = new THREE.Quaternion().setFromUnitVectors(P, target);
    const tilt = new THREE.Quaternion().setFromAxisAngle(target, (p.spin as number) ?? 0.6);   // roll the globe about the skewer
    const Q = tilt.multiply(q);
    const a = target.clone().multiplyScalar(R * 1.9), b = target.clone().multiplyScalar(-R * 1.9);
    const tag = (p.tag as string[]) ?? ['20.0 °C', '1017.0 hPa'];
    return (
      <Stage p={p} orbit={[7.4, 90, 8, 30]} look={(p.look as number[]) ?? [0.9, 0, 0]}>
        <mesh quaternion={Q} castShadow><sphereGeometry args={[R, 128, 96]} /><meshStandardMaterial key={earth ? "tex" : "plain"} map={earth ?? null} color={earth ? "#FFFFFF" : "#2A5FA8"} roughness={0.75} /></mesh>
        <Rod a={a} b={b} r={0.03} mat={steel} />
        <mesh material={steel} position={b} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), target.clone().negate())}><coneGeometry args={[0.05, 0.16, 24]} /></mesh>
        <Label lines={tag} pos={[a.x - 0.15, a.y + 0.55, a.z + 0.2]} w={1.3} bg={'#16161A'} fg={'#FFFFFF'} accent={'#FFD23F'} />
        <Label lines={tag} pos={[b.x + 0.15, b.y - 0.45, b.z + 0.2]} w={1.3} bg={'#16161A'} fg={'#FFFFFF'} accent={'#FFD23F'} />
        <ShadowFloor y={-1.9} opacity={0.22} />
      </Stage>
    );
  }
  return (
    <Stage p={p} orbit={[7.2, 90, 4, 30]} look={(p.look as number[]) ?? [1.0, 0, 0]}>
      <Thermo x={-0.6} level={0.62} label={'HERE'} />
      <Thermo x={0.6} level={0.62} label={'OPPOSITE'} />
      <ShadowFloor y={-2.15} opacity={0.25} />
    </Stage>
  );
};
export const ThumbAntipodes = batchable(Thumb);
