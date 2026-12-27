/** pizza_size thumbnail stills: the video's own procedural pizzas (pizza_table.tsx Pizza) on a transparent studio
 * floor, world units = inches. props.pizzas: [[d, x, z, y, tiltX°, tiltZ°, seed]] (y lifts a pizza off the floor:
 * airborne pizzas get a softer, wider shadow from the key light). Camera/lights from thumb_common Stage. */
import React from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Pizza} from './pizza_table';
import {ShadowFloor, Stage, batchable} from './thumb_common';

type P = [number, number, number, number?, number?, number?, number?];
const DEF: P[] = [[12, -15, 7, 0, 0, 0, 11], [12, -15, -7, 0, 0, 0, 23], [18, 6, 0, 0, 0, 0, 37]];
const D2R = Math.PI / 180;

const Thumb: React.FC<ShotProps> = (p) => {
  const pz = (p.pizzas as P[]) ?? DEF;
  return (
    <Stage p={{keyS: 30, soft: 4, ...p}} orbit={[60, 90, 40, 30]} look={[-4, 0, 0]} far={160}>
      {pz.map(([d, x, z, y = 0, tx = 0, tz = 0, seed = 11], i) => (
        <group key={i} position={[x, y, z]} rotation={[tx * D2R, 0, tz * D2R]}>
          <Pizza d={d} pos={new THREE.Vector3(0, 0, 0)} seed={seed} />
        </group>
      ))}
      <ShadowFloor opacity={(p.shadow as number) ?? 0.3} size={400} />
    </Stage>
  );
};
export const ThumbPizzaSize = batchable(Thumb);
