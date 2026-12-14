/** einstein_tile shot 4 ("ending" → end): the callback. It opens on exactly the hook's first frame (camera, lens and the
 * pool of light on the same single hat), now surrounded by the floor. On "Clusters" the camera rises straight up while
 * the real cluster outlines draw on the floor in amber, one level per phrase ("Clusters" → level 0, "inside" → 1,
 * "clusters" → 2, "out" → 3), each spreading outward from the hat. Lines keep a constant on-screen width; a level fades
 * once the camera is too high for it to read, so the frame stays clear. It ends high above the floor, held still. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {LineSegments2} from 'three/examples/jsm/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/examples/jsm/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
import {Rig, ShotProps, cue, useT} from '../lib';
import {Env, Grout, Lights, SceneBg, THICK, breathe, camAt, hatCentre, kf, toWorld, useBg, useHatFloor, useHats} from './einstein_tile_common';
import {HOOK_CAM} from './einstein_tile_hook';

/** Closed outlines as screen-space fat line segments, ordered by distance from c (draw-on spreads outward). */
function fatLines(polys: number[][], c: [number, number], color: string, px: number, opacity: number, y: number, W: number, H: number) {
  const segs: number[][] = [];
  for (const P of polys) {
    const n = P.length / 2;
    for (let i = 0; i < n; i++) {
      const ax = P[2 * i], ay = P[2 * i + 1], bx = P[2 * ((i + 1) % n)], by = P[2 * ((i + 1) % n) + 1];
      segs.push([ax, ay, bx, by, Math.hypot((ax + bx) / 2 - c[0], (ay + by) / 2 - c[1])]);
    }
  }
  segs.sort((a, b) => a[4] - b[4]);
  const pos: number[] = [];
  for (const [ax, ay, bx, by] of segs) pos.push(ax, y, -ay, bx, y, -by);
  const g = new LineSegmentsGeometry(); g.setPositions(pos);
  const m = new LineMaterial({color, linewidth: px, worldUnits: false, transparent: true, opacity, depthWrite: false});
  m.resolution.set(W, H);
  const mesh = new LineSegments2(g, m); mesh.renderOrder = 2; mesh.frustumCulled = false;
  return {mesh, n: segs.length, mat: m, geo: g};
}

const PX = [2.2, 3.4, 5.0, 7.5];          // line widths at 1920 px wide

export const EinsteinTileFinale: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const d = useHats(), bg = useBg();
  const floor = useHatFloor(d);
  const amber = p.palette.AMBER ?? '#C2410C';
  const k = p.width / 1920;
  const lines = React.useMemo(() => {
    if (!d) return null;
    const c = hatCentre(d, d.hero);
    return [d.c0, d.c1, d.c2, d.c3].map((L, lv) => ({
      core: fatLines(L.map((e) => e[1]), c, amber, PX[lv] * k, 1, THICK + 0.01 + 0.004 * lv, p.width, p.height),
      halo: fatLines(L.map((e) => e[1]), c, amber, PX[lv] * k * 3.0, 0.08, THICK + 0.008 + 0.004 * lv, p.width, p.height),
    }));
  }, [d, amber, k, p.width, p.height]);
  const spot = React.useMemo(() => {
    const s = new THREE.SpotLight('#FFE9C8', 0, 30, 0.25, 0.85, 2);
    s.castShadow = true; s.shadow.mapSize.set(2048, 2048); s.shadow.bias = -0.0004;
    return s;
  }, []);
  if (!d || !bg || !floor || !lines) return <AbsoluteFill style={{background: p.palette.BG}} />;

  const W = (w: string, kk = 1, s?: string) => cue(p, w, kk, s);
  const tShape = W('shape'), tC0 = W('Clusters'), tC1 = W('inside'), tC2 = W('clusters', 2), tC3 = W('out', 1),
    tAbout = W('About'), tSlide = W('Slide'), tEnd = p.dur, tHold = tEnd - 2.1;

  const [hx, hy] = hatCentre(d, d.hero);
  const Hc = toWorld(hx, hy);
  // frame 0 = the hook's frame 0 (same camera, same lens): HOOK_CAM
  const close = HOOK_CAM(Hc, 0);
  const az = -2.05, el0 = 0.74, d0 = close.pos.distanceTo(close.look);
  const h0 = Math.sin(el0) * d0, off0 = Math.cos(el0) * d0;
  const t0 = tC0 - 0.5;
  const h = kf(t, [[t0, h0], [tC1 + 0.4, 10], [tC3 + 0.4, 30], [tAbout + 2.0, 75], [tSlide, 150], [tHold, 215]]);
  const off = kf(t, [[t0, off0], [tC3, 3.0], [tHold, 0.0001]]);     // from oblique to straight down
  const pos = Hc.clone().add(new THREE.Vector3(Math.cos(az) * off, h, Math.sin(az) * off));
  const look = Hc.clone().add(new THREE.Vector3(0, kf(t, [[t0, 0.05], [tC1, 0]]), 0));
  const drift = kf(t, [[tSlide - 0.3, 0], [tHold, 1]]);                   // "Slide this floor": a slow sideways slide
  pos.add(new THREE.Vector3(drift * 6, 0, drift * 4)); look.add(new THREE.Vector3(drift * 6, 0, drift * 4));
  pos.add(breathe(t, t < tHold ? 0.7 : 0));
  const cam = camAt(pos, look, kf(t, [[t0, 30], [tC1, 40]]));
  void tShape;

  // the hook's pool of light on the same tile, fading as the camera rises
  spot.position.copy(Hc).add(new THREE.Vector3(2.6, 8.5, 3.4));
  spot.target.position.copy(Hc); spot.target.updateMatrixWorld();
  spot.intensity = 170 * kf(t, [[t0, 1], [tC1 + 0.6, 0]]);

  // draw-on per level, and fade-out once the camera is too high for a level to read
  const draw = [tC0, tC1, tC2, tC3].map((a, lv) => kf(t, [[a - 0.1, 0], [a + 1.8 + 1.2 * lv, 1]]));
  const fade = [1 - kf(h, [[34, 0], [80, 1]]), 1 - kf(h, [[95, 0], [175, 1]]), 1, 1];
  lines.forEach((L, lv) => {
    for (const part of [L.core, L.halo]) {
      part.geo.instanceCount = Math.floor(part.n * draw[lv]);
      part.mat.opacity = (part === L.core ? 1 : 0.08) * fade[lv];
      part.mesh.visible = draw[lv] > 0 && fade[lv] > 0.01;
    }
  });
  const span = Math.max(5, h * 0.9);
  const fogFar = Math.max(140, h * 3.2);

  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}
        shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBg tex={bg} fogNear={fogFar * 0.35} fogFar={fogFar} />
        <Env intensity={kf(h, [[6, 0.75], [18, 0.08]])} />
        <Rig cam={cam} />
        <Lights focus={look.clone().setY(0)} span={span} power={kf(t, [[t0, 1.1], [tC1 + 0.6, 3.2]])}
          fill={kf(t, [[t0, 0.38], [tC1 + 0.6, 0.9]])} />
        <primitive object={spot} />
        <primitive object={spot.target} />
        <Grout />
        <primitive object={floor.ord} />
        <primitive object={floor.mir} />
        {lines.map((L, lv) => (
          <React.Fragment key={lv}>
            <primitive object={L.halo.mesh} />
            <primitive object={L.core.mesh} />
          </React.Fragment>
        ))}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
