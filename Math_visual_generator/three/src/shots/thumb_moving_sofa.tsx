/** moving_sofa thumbnail stills: Gerver's sofa upholstered in lime with the hallway's inner corner sitting in its bite.
 * view "A": 3/4 from the outer side, close on the bite. view "B": high plan-ish view, the sofa mid-turn in the L. */
import React from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Stage, batchable, v3} from './thumb_common';
import {APEX, Hallway, Sofa, place, toWorld, useWoodTex} from './moving_sofa_hall';

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const wood = useWoodTex();
  const pl = place((p.s as number) ?? 31);
  const apex = v3(toWorld(pl, APEX), 0.3);
  const mid = v3(toWorld(pl, [0, 0.45]), 0.25);
  const look = view === 'A' ? apex.clone().lerp(mid, 0.45) : mid;
  return (
    <Stage p={p} orbit={view === 'A' ? [3.6, 62, 36, 34] : [6.2, 70, 62, 30]} look={[look.x, look.y, look.z]} far={40}>
      <Hallway wh={(p.wh as number) ?? 1} wood={wood} slab={(p.slab as string) ?? '#2A3036'} />
      <Sofa pl={pl} glow={(p.glow as number) ?? 1} emit={0.3} lime={'#C6F432'} />
    </Stage>
  );
};
export const ThumbMovingSofa = batchable(Thumb);
