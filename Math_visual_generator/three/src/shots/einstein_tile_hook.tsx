/** einstein_tile shot 1 (0 → "myth"). Frame 0: ONE glazed ivory hat alone on the joint bed, its shape clear, light
 * glinting on the glaze ("This is one tile."). On "thousands" its copies drop into place in a wave spreading out
 * from it, the real tiling, while the camera pulls back and up; the counter shows the true number of tiles laid so
 * far (TILES 1 → 54,289; SHAPES stays 1). On "Look for the place" the camera swoops to a low glide toward the hazy
 * horizon; on the twist it sinks lower so dark mirror-glaze hats pass close; it comes to rest before the dissolve. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, cue, useT, win} from '../lib';
import {Env, Grout, Lights, SceneBg, breathe, camAt, hatCentre, kf, toWorld, useBg, useHatFloor, useHats} from './einstein_tile_common';

const GLIDE = new THREE.Vector2(Math.cos(0.42), Math.sin(0.42));   // glide direction (data plane)
const FILL = 3.4;                                                   // seconds for the wave to reach the far edge
const DROP = 0.45;                                                  // one tile's drop into place

export const HOOK_CAM = (H: THREE.Vector3, t: number) => {          // frame 0 camera, shared with the finale
  const az = -2.05, dist = 6.4 - 0.25 * Math.min(1, t / 3), el = 0.74;
  return {pos: H.clone().add(new THREE.Vector3(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)).multiplyScalar(dist)),
          look: H.clone().add(new THREE.Vector3(0, 0.05, 0)), fov: 30};
};

export const EinsteinTileHook: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const d = useHats(), bg = useBg();
  const floor = useHatFloor(d);
  const spot = React.useMemo(() => {
    const s = new THREE.SpotLight('#FFE9C8', 0, 30, 0.25, 0.85, 2);
    s.castShadow = true; s.shadow.mapSize.set(2048, 2048); s.shadow.bias = -0.0004;
    return s;
  }, []);
  const pal = p.palette, ink = pal.INK ?? '#1E1B16', amber = pal.AMBER ?? '#C2410C', dim = pal.DIM ?? '#7A7163';
  const arr = React.useMemo(() => {
    if (!d || !floor) return null;
    const [hx, hy] = hatCentre(d, d.hero);
    const dist = (items: number[][]) => Float32Array.from(items, ([x, y]) => Math.hypot(x - hx, y - hy));
    const dO = dist(floor.itemsO), dM = dist(floor.itemsM);
    let rmax = 0; dO.forEach((v) => { rmax = Math.max(rmax, v); }); dM.forEach((v) => { rmax = Math.max(rmax, v); });
    return {dO, dM, rmax, heroK: floor.idxO.indexOf(d.hero)};
  }, [d, floor]);
  if (!d || !bg || !floor || !arr) return <AbsoluteFill style={{background: pal.BG}} />;

  const W = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tT = W('thousands'), tLook = W('Look', 1, 'hook'), tWont = W('won\'t', 1, 'hook');
  const tTwist = p.sections.twist ?? tWont + 8, tDarker = W('darker'), tEnd = p.dur;
  const tRest = tEnd - 1.3;

  // ---- the wave of tiles: arrival time grows with the square root of the distance (radius ~ time^2)
  const arrive = (dd: number) => tT + 0.1 + FILL * Math.sqrt(dd / arr.rmax);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3();
  let placed = 0;
  const lay = (mesh: THREE.InstancedMesh, items: number[][], dist: Float32Array, hero: number) => {
    for (let i = 0; i < items.length; i++) {
      const k = i === hero ? 1 : Math.min(1, Math.max(0, (t - arrive(dist[i])) / DROP));
      if (k > 0) placed++;
      const e = 1 - (1 - k) * (1 - k);
      q.setFromAxisAngle(up, items[i][2]);
      sc.setScalar(k <= 0 ? 0 : 0.86 + 0.14 * e);
      v.set(items[i][0], (1 - e) * 0.9, -items[i][1]);
      mesh.setMatrixAt(i, m.compose(v, q, sc));
    }
    mesh.instanceMatrix.needsUpdate = true;
  };
  lay(floor.ord, floor.itemsO, arr.dO, arr.heroK);
  lay(floor.mir, floor.itemsM, arr.dM, -1);

  // ---- camera: one tile -> pull back over the spreading floor -> low glide
  const [hx, hy] = hatCentre(d, d.hero);
  const H = toWorld(hx, hy);
  const close = HOOK_CAM(H, t);
  const az = -2.05;
  const over = {pos: H.clone().add(new THREE.Vector3(Math.cos(az) * 30, 27, Math.sin(az) * 30)), look: H.clone().add(new THREE.Vector3(4, 0, -3))};
  const s = kf(t, [[tLook, 0], [tTwist, 13], [tRest, 22]]);
  const gx = hx + GLIDE.x * (s - 5), gy = hy + GLIDE.y * (s - 5);
  const h = kf(t, [[tLook, 2.3], [tTwist, 2.1], [tDarker + 0.4, 1.45], [tRest, 1.4]]);
  const reach = kf(t, [[tLook, 15], [tDarker, 11], [tRest, 10]]);
  const glide = {pos: toWorld(gx, gy, h), look: toWorld(gx + GLIDE.x * reach, gy + GLIDE.y * reach, 0)};

  const a = kf(t, [[tT - 0.1, 0], [tT + 3.8, 1]]);
  const b = kf(t, [[tLook - 0.2, 0], [tLook + 3.2, 1]]);
  const pos = close.pos.clone().lerp(over.pos, a).lerp(glide.pos, b);
  const look = close.look.clone().lerp(over.look, a).lerp(glide.look, b);
  pos.add(breathe(t, t < tRest ? 0.8 : kf(t, [[tRest, 0.8], [tEnd, 0]])));
  const fov = kf(t, [[tT - 0.1, 30], [tT + 3.8, 40], [tLook + 3.2, 46]]);
  const cam = camAt(pos, look, fov);

  // frame 0: a soft pool of warm light on the one tile (fades as the floor arrives)
  spot.position.copy(H).add(new THREE.Vector3(2.6, 8.5, 3.4));
  spot.target.position.copy(H); spot.target.updateMatrixWorld();
  spot.intensity = 170 * kf(t, [[tT + 0.3, 1], [tT + 2.6, 0]]);

  const focus = look.clone().lerp(pos, 0.3).setY(0);
  const span = kf(t, [[tT, 4.5], [tT + 3.8, 42], [tLook + 3.2, 18]]);
  const fogFar = kf(t, [[tT, 600], [tT + 3.8, 160], [tLook + 3.2, 72]]);

  // ---- the counter: the real number of tiles laid so far
  const hud = win(t, -1, tWont + 2.2, 0.6);
  const sz = p.width / 26;
  const block = (label: string, val: string, color: string) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', minWidth: sz * 5.2}}>
      <div style={{fontFamily: 'Tahoma, sans-serif', fontSize: sz * 0.32, letterSpacing: sz * 0.1, color: dim}}>{label}</div>
      <div style={{fontFamily: 'Rockwell, Georgia, serif', fontWeight: 700, fontSize: sz, color, lineHeight: 1.05,
                   fontVariantNumeric: 'tabular-nums', textShadow: '0 0 22px rgba(243,236,224,1), 0 0 8px rgba(243,236,224,1)'}}>{val}</div>
    </div>
  );

  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}
        shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBg tex={bg} fogNear={fogFar * 0.12} fogFar={fogFar} />
        <Env intensity={kf(t, [[tT, 0.9], [tT + 2.0, 0.55]])} />
        <Rig cam={cam} />
        <Lights focus={focus} span={span} power={kf(t, [[tT, 1.1], [tT + 2.2, 3.2]])}
          fill={kf(t, [[tT, 0.38], [tT + 2.2, 0.9]])} />
        <primitive object={spot} />
        <primitive object={spot.target} />
        <Grout />
        <primitive object={floor.ord} />
        <primitive object={floor.mir} />
      </ThreeCanvas>
      <div style={{position: 'absolute', top: p.height * 0.05, left: 0, right: 0, display: 'flex', justifyContent: 'center',
                   gap: sz * 1.4, opacity: hud}}>
        {block('TILES', placed.toLocaleString('en-US'), ink)}
        {block('SHAPES', '1', amber)}
      </div>
    </AbsoluteFill>
  );
};
