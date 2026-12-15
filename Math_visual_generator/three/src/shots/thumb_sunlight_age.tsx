/** sunlight_age thumbnail stills.
 * view "A": the Sun cut open, a bright wedge; one glowing thread tangled inside the cut, a tiny Earth far outside.
 * view "B": macro of the tangle: a ball of glowing thread, a bright photon at its tip, a short taut line beside it. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Rod, Stage, batchable, canvasTex, v3} from './thumb_common';
import {Glow, Sun, Thread, WALK_HOPS, useSunTex, walkPt} from './sunlight_age_common';

const glowTex = (col: string) => canvasTex(256, 256, (g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, col); r.addColorStop(0.35, col + '88'); r.addColorStop(1, col + '00');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256);
});
const basic = (c: string, o = 1) => new THREE.MeshBasicMaterial({color: c, toneMapped: false, transparent: o < 1, opacity: o, depthWrite: o >= 1});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const tex = useSunTex();
  const W = p.width, H = p.height, u = W / 1920;
  const glow = useMemo(() => glowTex('#FFE9B0'), []);
  if (!tex) return null;
  if (view === 'A') {
    const facing = (p.facing as number) ?? 70;
    return (
      <Stage p={p} orbit={[4.6, facing + 12, 16, 30]} look={(p.look as number[]) ?? [0.35, 0, 0]}>
        <Sun tex={tex} open={1} facing={facing} t={2} core={1.2} layers={0.6} glass={0} exposure={(p.sunE as number) ?? 1.1} boil={1} />
        <Thread n={WALK_HOPS} o={1} W={W} H={H} scale={0.9} facing={facing} ink={'#FFF4D6'} u={u * 1.7} />
        <sprite position={[0, 0, 0]} scale={[0.9, 0.9, 1]}><spriteMaterial map={glow} toneMapped={false} depthWrite={false} /></sprite>
      </Stage>
    );
  }
  const tip = walkPt(WALK_HOPS).multiplyScalar(0.8);
  return (
    <Stage p={p} orbit={[2.6, 20, 10, 30]} look={(p.look as number[]) ?? [0.25, 0.0, 0]}>
      <Thread n={WALK_HOPS} o={1} W={W} H={H} scale={0.8} facing={0} ink={'#FFF4D6'} u={u * 1.7} />
      <Rod a={v3([0, 0, 0])} b={tip} r={0.012} mat={basic('#6FD6FF')} cast={false} />
      <Glow pos={v3([0, 0, 0])} scale={0.5} color="#fff3d0" o={0.9} />
      <Glow pos={tip} scale={0.55} color="#fff3d0" o={1} />
    </Stage>
  );
};
export const ThumbSunlightAge = batchable(Thumb);
