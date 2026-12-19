/** tv_4k thumbnail stills: the real living room from tv4k_common, no timeline, two static views.
 * view "A": wide room shot (giant TV, sofa far across the floor, the glowing 4K zone patch on the floor in front of the screen).
 * view "B": close on the screen with the pixel magnifier, the real photo's pixels revealed. */
import React from 'react';
import {ShotProps} from '../lib';
import {Stage, batchable, useTex} from './thumb_common';
import {Room, Zone, TvGlow, Lens, usePx, tvSize, S_Z, pal} from './tv4k_common';

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const frame = useTex('tv4k_frame.jpg');
  const P = pal((p.palette as Record<string, string>) ?? {});
  const px = usePx();
  const scale = (p.scale as number) ?? 1;
  const s = tvSize(scale);
  if (view === 'A') {
    return (
      <Stage p={p} orbit={[6.6, 34, 20, 30]} look={[0, s.cy - 0.1, S_Z + 1.4]} far={12}>
        <Room frame={frame ?? undefined} scale={scale} tvBright={(p.tvBright as number) ?? 1.15} lamp={(p.lamp as number) ?? 1} />
        <Zone scale={scale} fill={1} edge={1} fall={0.5} reach={(p.reach as number) ?? 9} col={(p.col as string) ?? P.ICE} />
        <TvGlow col={(p.col as string) ?? P.ICE} scale={scale} o={0.9} />
      </Stage>
    );
  }
  return (
    <>
      <Stage p={p} orbit={[1.75, (p.az as number) ?? 8, (p.el as number) ?? 2, 24]} look={[0, s.cy, S_Z]} far={6}>
        <Room frame={frame ?? undefined} scale={scale} tvBright={(p.tvBright as number) ?? 1.1} lamp={(p.lamp as number) ?? 0.6} />
      </Stage>
      {px && <Lens px={px} x={(p.width as number) * ((p.lx as number) ?? 0.52)} y={(p.height as number) * ((p.ly as number) ?? 0.46)}
        r={(p.height as number) * ((p.lr as number) ?? 0.3)} n={(p.n as number) ?? 28} hole={(p.hole as number) ?? 1}
        holes={(p.holes as number) ?? 0.9} merge={(p.merge as number) ?? 0} P={P} W={p.width as number} />}
    </>
  );
};
export const ThumbTv4k = batchable(Thumb);
