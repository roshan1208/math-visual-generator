/** einstein_tile shot 2 ("flipped" → "glove"): the camera finds a dark (mirror-glaze) hat beside an ordinary one.
 * On "hats" both lift out of the floor (their holes show the joint beneath). On "flipped" the dark tile turns over:
 * a half-turn about the floor axis at angle (θo + θm) / 2 maps its outline exactly onto the ordinary hat's, so it
 * comes to hover over its twin, unglazed bisque back up: the same shape, mirrored. On "Every" both drop back into
 * place, and the camera rises to show how many dark ones the floor needs. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT} from '../lib';
import {BISQUE, Env, Grout, IVORY, Lights, SceneBg, TEAL, THICK, breathe, camAt, glaze, hatCentre, kf, toWorld, useBg,
  sq, useHatFloor, useHats} from './einstein_tile_common';

export const EinsteinTileFlip: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const d = useHats(), bg = useBg();
  const pair = React.useMemo(() => {
    if (!d) return null;
    const m = d.mirror, [mx, my] = hatCentre(d, m);
    let best = -1, bd = 1e9;
    for (let i = 0; i < d.n; i++) {
      if (d.h[4 * i + 3]) continue;
      const [x, y] = hatCentre(d, i); const dd = Math.hypot(x - mx, y - my);
      if (dd < bd) { bd = dd; best = i; }
    }
    return {m, o: best};
  }, [d]);
  const floor = useHatFloor(d, pair ? [pair.m, pair.o] : [], 160);
  const mats = React.useMemo(() => ({teal: glaze(sq(TEAL), 0.24), ivory: glaze(sq(IVORY), 0.3),
    bisque: new THREE.MeshStandardMaterial({color: BISQUE, roughness: 0.93, side: THREE.DoubleSide})}), []);
  const under = React.useMemo(() => {
    if (!d) return null;
    // the unglazed back: the mirror outline as a flat face just under the tile, facing down
    let pts = d.outline.map(([x, y]) => new THREE.Vector2(x * d.s, -y * d.s)).reverse();
    if (THREE.ShapeUtils.isClockWise(pts)) pts = pts.reverse();
    const g = new THREE.ShapeGeometry(new THREE.Shape(pts));
    g.rotateX(Math.PI / 2);     // faces down; shape (x, y) -> world (x, +z)? fix handedness below
    g.scale(1, 1, -1);          // so shape (x, y) -> world (x, -y) like the tiles
    g.translate(0, -0.004, 0);  // just below the tile's bottom face
    return g;
  }, [d]);
  const pal = p.palette;
  if (!d || !bg || !floor || !pair || !under) return <AbsoluteFill style={{background: pal.BG}} />;

  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tHats = W('hats'), tFlip = W('flipped'), tMirror = W('Mirror'), tEvery = W('Every'), tEach = W('each'), tEnd = p.dur;
  const tRest = tEnd - 1.1;

  const hm = d.h.slice(4 * pair.m, 4 * pair.m + 4), ho = d.h.slice(4 * pair.o, 4 * pair.o + 4);
  const [cmx, cmy] = hatCentre(d, pair.m), [cox, coy] = hatCentre(d, pair.o);
  const C = toWorld((cmx + cox) / 2, (cmy + coy) / 2);

  // ordinary twin: lifts and hovers
  const liftO = kf(t, [[tHats - 0.1, 0], [tHats + 1.1, 0.7], [tEvery, 0.7], [tEvery + 1.2, 0]]);
  // dark tile: lift, flip about the axis phi while sliding over its twin, back again
  const lift = kf(t, [[tHats - 0.1, 0], [tHats + 1.0, 1.25], [tEvery + 0.2, 1.25], [tEvery + 1.5, 0]]);
  const f = kf(t, [[tFlip - 0.15, 0], [tFlip + 1.5, 1], [tEvery - 0.2, 1], [tEvery + 1.0, 0]]);
  const phi = (ho[2] + hm[2]) / 2;
  const axis = new THREE.Vector3(Math.cos(phi), 0, -Math.sin(phi));
  const q0 = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), hm[2]);
  const q = new THREE.Quaternion().setFromAxisAngle(axis, Math.PI * f).multiply(q0);
  // origin path: its own place -> over the twin (the half-turn maps local origin to local origin)
  const P0 = toWorld(hm[0], hm[1]), P1 = toWorld(ho[0], ho[1]);
  const pos = P0.clone().lerp(P1, f);
  pos.y = lift + THICK * f;   // upside down, the glaze face hangs THICK below the pivot
  const posO = toWorld(ho[0], ho[1], liftO);
  const qO = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), ho[2]);

  // camera: oblique on the pair, then rising over the floor on "each"
  const az = kf(t, [[0, -2.6], [tEvery, -2.25], [tEnd, -2.05]]);
  const dist = kf(t, [[0, 8.5], [tHats, 6.4], [tEvery + 1.0, 6.4], [tRest, 26]]);
  const el = kf(t, [[0, 0.5], [tHats, 0.45], [tEvery + 1.0, 0.5], [tRest, 0.95]]);
  const look = C.clone().add(new THREE.Vector3(0, kf(t, [[tHats, 0.2], [tHats + 1.0, 0.75], [tEvery + 1.0, 0.75], [tRest, 0]]), 0));
  const cpos = look.clone().add(new THREE.Vector3(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)).multiplyScalar(dist));
  cpos.add(breathe(t, t < tRest ? 0.8 : kf(t, [[tRest, 0.8], [tEnd, 0]])));
  const cam = camAt(cpos, look, 38);
  const span = kf(t, [[tEvery, 6], [tRest, 24]]);
  const fogFar = kf(t, [[tEvery, 70], [tRest, 120]]);
  void tMirror; void tEach;

  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}
        shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBg tex={bg} fogNear={fogFar * 0.3} fogFar={fogFar} />
        <Env intensity={0.6} />
        <Rig cam={cam} />
        <Lights focus={C.clone().setY(0)} span={span} />
        <Grout />
        <primitive object={floor.ord} />
        <primitive object={floor.mir} />
        <group position={pos} quaternion={q}>
          <mesh geometry={floor.geoM} material={mats.teal} castShadow receiveShadow />
          <mesh geometry={under} material={mats.bisque} />
        </group>
        <group position={posO} quaternion={qO}>
          <mesh geometry={floor.geoO} material={mats.ivory} castShadow receiveShadow />
        </group>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
