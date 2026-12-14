/** einstein_tile shot 3 ("spectre:twenty-eighth" → "ending"): a glazed floor of spectres (curved edges, one handedness,
 * one glaze: no mirror tiles anywhere). It opens low and close on a single curved edge, the key light coming up as
 * the date is read; on "spectre" the camera rises slowly over a crest of light to reveal the floor; then a low glide
 * toward the horizon ("One shape. No mirror images.") that comes to rest before the dissolve. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT} from '../lib';
import {Env, Grout, Lights, SceneBg, breathe, buildInstanced, camAt, glaze, kf, tileGeometry, toWorld, useBg, useSpectres} from './einstein_tile_common';

export const SPECTRE_GLAZE = '#D79672';   // shows as terracotta ~#B4562F on the floor (instanced: base^2), one glaze only

export const EinsteinTileSpectre: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const d = useSpectres(), bg = useBg();
  const floor = React.useMemo(() => {
    if (!d) return null;
    const items: number[][] = [];
    for (let i = 0; i < d.n; i++) {
      const x = d.t[3 * i], y = d.t[3 * i + 1];
      if (Math.hypot(x - 18, y - 10) < 110) items.push([x, y, d.t[3 * i + 2]]);
    }
    const geo = tileGeometry(d.outline, 1, false, 0.03, 0.028);
    return buildInstanced(geo, glaze(SPECTRE_GLAZE, 0.36, 0.16), items, SPECTRE_GLAZE, 0.07, 23);
  }, [d]);
  const pal = p.palette;
  if (!d || !bg || !floor) return <AbsoluteFill style={{background: pal.BG}} />;

  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tSpec = W('spectre'), tOne = W('One'), tEnd = p.dur, tRest = tEnd - 1.1;

  const dir = new THREE.Vector2(Math.cos(0.55), Math.sin(0.55));
  const s = kf(t, [[0, 0], [tSpec, 2.5], [tOne, 7], [tRest, 16]]);
  const h = kf(t, [[0, 0.75], [tSpec - 0.2, 0.9], [tSpec + 2.6, 7.5], [tOne + 1.5, 3.2], [tRest, 2.2]]);
  const reach = kf(t, [[0, 3.2], [tSpec + 2.6, 26], [tRest, 30]]);
  const px = -4 + dir.x * s, py = -3 + dir.y * s;
  const pos = toWorld(px, py, h).add(breathe(t, t < tRest ? 0.8 : kf(t, [[tRest, 0.8], [tEnd, 0]])));
  const look = toWorld(px + dir.x * reach, py + dir.y * reach, 0);
  const cam = camAt(pos, look, kf(t, [[0, 34], [tSpec + 2.6, 44]]));
  const key = kf(t, [[0, 1.4], [tSpec - 0.6, 2.2], [tSpec + 1.2, 3.4]]);
  const kaz = kf(t, [[0, -70], [tSpec + 2.6, -40]]);
  const focus = look.clone().lerp(pos, 0.4).setY(0);
  const fogFar = kf(t, [[0, 40], [tSpec + 2.6, 110], [tRest, 95]]);

  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}
        shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBg tex={bg} fogNear={fogFar * 0.25} fogFar={fogFar} />
        <Env intensity={0.6} />
        <Rig cam={cam} />
        <Lights focus={focus} span={kf(t, [[0, 6], [tSpec + 2.6, 26]])} az={kaz} el={18} power={key} />
        <Grout />
        <primitive object={floor} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
