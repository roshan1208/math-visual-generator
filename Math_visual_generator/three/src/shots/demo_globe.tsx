/** Pipeline test shot (not for a real video): a lit globe with an atmosphere rim, an equator ring, an opposite pair
 * of points joined through the centre, crisp projected labels, and a slow camera orbit. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Stars, Tags, fresnelMat, line, orbitCam, ramp, useStars, useT, win} from '../lib';

export const DemoGlobe: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const bg = p.palette.BG ?? '#0B0E14', accent = p.palette.AMBER ?? '#FFB13B', cool = p.palette.BLUE ?? '#58C4DD';
  const k = ramp(t, 0, p.dur);
  const cam = orbitCam(new THREE.Vector3(0, 0, 0), 6.4 - 0.6 * k, (-40 + 70 * k) * DEG, (24 - 10 * k) * DEG, 38);
  const stars = useStars(3000, 400);

  // vertex colours: a smooth warm/cool field around the globe (stand-in for data on a sphere)
  const globe = useMemo(() => {
    const g = new THREE.SphereGeometry(1.6, 128, 96); const c = new THREE.Color(), a = new THREE.Color(accent), b = new THREE.Color(cool);
    const pos = g.getAttribute('position'); const col = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const f = 0.5 + 0.5 * Math.sin(2.1 * Math.atan2(z, x) + 1.3 * y) * Math.cos(0.9 * y);
      c.copy(b).lerp(a, f).multiplyScalar(0.55 + 0.45 * f); col.set([c.r, c.g, c.b], i * 3);
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); return g;
  }, [accent, cool]);
  const rim = useMemo(() => fresnelMat(cool, 2.4, 1.3), [cool]);
  const equator = useMemo(() => line(Array.from({length: 257}, (_, i) => {
    const a = (i / 256) * Math.PI * 2; return new THREE.Vector3(1.62 * Math.cos(a), 0, 1.62 * Math.sin(a)); }), '#ffffff', 0.55), []);

  const spin = t * 12 * DEG;
  const A = new THREE.Vector3(1.62 * Math.cos(spin), 0, 1.62 * Math.sin(spin)), B = A.clone().multiplyScalar(-1);
  const pair = ramp(t, 0.8, 2.0);
  const axis = useMemo(() => line([new THREE.Vector3(), new THREE.Vector3()], accent, 0.9, true), [accent]);
  (axis.geometry as THREE.BufferGeometry).setFromPoints([A.clone().multiplyScalar(pair), B.clone().multiplyScalar(pair)]);

  return (
    <AbsoluteFill style={{background: bg}}>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <Rig cam={cam} />
        <Stars geo={stars} opacity={0.6} />
        <ambientLight intensity={0.25} />
        <directionalLight position={[5, 3, 4]} intensity={2.2} />
        <mesh geometry={globe}><meshStandardMaterial vertexColors roughness={0.75} metalness={0.05} /></mesh>
        <mesh scale={1.08}><sphereGeometry args={[1.6, 96, 64]} /><primitive object={rim} attach="material" /></mesh>
        <primitive object={equator} />
        <primitive object={axis} />
        <Glow pos={A} scale={0.7 * pair} color={accent} />
        <Glow pos={B} scale={0.7 * pair} color={accent} />
      </ThreeCanvas>
      <Tags cam={cam} width={p.width} height={p.height} ink={p.palette.INK ?? '#efe2c8'} size={p.width / 50}
        occluders={[{center: new THREE.Vector3(), radius: 1.6}]}
        tags={[{at: A, text: 'POINT A', sub: '21.4°', color: accent, o: win(t, 1.6, p.dur + 1)},
               {at: B, text: 'OPPOSITE', sub: '21.4°', color: accent, o: win(t, 2.0, p.dur + 1)}]} />
    </AbsoluteFill>
  );
};

