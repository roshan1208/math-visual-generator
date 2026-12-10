import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

const SANS = loadInter('normal', {weights: ['300', '500', '700'], subsets: ['latin']}).fontFamily;
const MONO = loadMono('normal', {weights: ['400', '600'], subsets: ['latin']}).fontFamily;

// Distances are compressed so planets and the heliopause fit one frame: r_vis = 10 * AU^0.6 (stated on screen).
const R = (au: number) => 10 * Math.pow(au, 0.6);
const DEG = Math.PI / 180;
// Ecliptic = XZ plane, +Y = ecliptic north. The heliosphere nose (the direction the Sun moves through the local
// interstellar medium, ecliptic lat ~5 deg) points along +X.
const NOSE_LAT = 5 * DEG;
const dirFrom = (dLon: number, lat: number) =>
  new THREE.Vector3(Math.cos(lat) * Math.cos(dLon), Math.sin(lat), Math.cos(lat) * Math.sin(dLon));

const PLANETS = [
  {n: 'Mercury', au: 0.39, c: '#b9b2a8'}, {n: 'Venus', au: 0.72, c: '#e8c98f'}, {n: 'Earth', au: 1, c: '#7fb4ff'},
  {n: 'Mars', au: 1.52, c: '#e0805a'}, {n: 'Jupiter', au: 5.2, c: '#e3b98a'}, {n: 'Saturn', au: 9.58, c: '#e9d6a2'},
  {n: 'Uranus', au: 19.2, c: '#9fe3ea'}, {n: 'Neptune', au: 30.1, c: '#6f8dff'},
];
// Approximate outbound directions relative to the nose (ecliptic longitude offset, latitude).
const PROBES = [
  {n: 'VOYAGER 1', sub: '≈173 AU · one light-day', au: 173, dLon: 5 * DEG, lat: 35 * DEG, c: '#ffd27a'},
  {n: 'VOYAGER 2', sub: '≈145 AU', au: 145, dLon: 35 * DEG, lat: -32 * DEG, c: '#9fd2ff'},
];
const TS_AU = 94, HP_AU = 121;

const rng = (seed: number) => () => {
  seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

/** Heliopause-like surface: radius as a function of angle from the nose, with a long tail. */
/** Comet-shaped shell along its axis x (nose at x = r0): lateral radius rises from 0 at the nose, is ~r0 beside the Sun
 * (x = 0) and levels off at W*r0 down a tail of length L*r0. Nose curvature matches a sphere of radius r0. */
const comet = (r0: number, W: number, L: number) => {
  const c = (W * W * r0) / 2;
  const rho = (x: number) => (x >= r0 ? 0 : W * r0 * Math.sqrt((r0 - x) / (r0 - x + c)));
  return {rho, r0, xEnd: -L * r0};
};

const glowTex = (() => {
  let t: THREE.Texture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas'); c.width = c.height = 256;
    const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(255,255,255,0.55)');
    gr.addColorStop(0.5, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    t = new THREE.CanvasTexture(c); return t;
  };
})();

const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity?: number}> = ({pos, scale, color, opacity = 1}) => (
  <sprite position={pos} scale={[scale, scale, 1]}>
    <spriteMaterial map={glowTex()} color={color} transparent opacity={opacity} depthWrite={false} blending={THREE.AdditiveBlending} />
  </sprite>
);

const fresnelMat = (color: string, power: number, strength: number) => new THREE.ShaderMaterial({
  uniforms: {uColor: {value: new THREE.Color(color)}, uP: {value: power}, uS: {value: strength}, uA: {value: 1}, uEnd: {value: -1000}},
  vertexShader: `varying vec3 vN; varying vec3 vV; varying float vY;
    void main(){ vY = position.y; vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 uColor; uniform float uP; uniform float uS; uniform float uA; uniform float uEnd; varying vec3 vN; varying vec3 vV; varying float vY;
    void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), uP) * smoothstep(uEnd, uEnd * 0.45, vY); gl_FragColor = vec4(uColor * f * uS * uA, 1.0); }`,
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
});

const Shell: React.FC<{r0: number; W: number; L: number; color: string; power: number; strength: number; opacity: number; grid?: boolean}> = (p) => {
  const cm = useMemo(() => comet(p.r0, p.W, p.L), [p.r0, p.W, p.L]);
  const xs = useMemo(() => Array.from({length: 121}, (_, i) => cm.r0 - (cm.r0 - cm.xEnd) * Math.pow(i / 120, 1.8)), [cm]);
  const geo = useMemo(() => new THREE.LatheGeometry(xs.map((x) => new THREE.Vector2(cm.rho(x), x)).reverse(), 128), [cm, xs]);
  const mat = useMemo(() => fresnelMat(p.color, p.power, p.strength), [p.color, p.power, p.strength]);
  mat.uniforms.uA.value = p.opacity; mat.uniforms.uEnd.value = cm.xEnd;
  // lathe axis is +Y; turn it so the nose faces +X, tilted to the nose latitude
  const rings = useMemo(() => {
    const out: THREE.BufferGeometry[] = [];
    for (let j = 1; j <= 14; j++) {                      // rings around the nose axis
      const y = cm.r0 - (cm.r0 - cm.xEnd) * Math.pow(j / 15, 1.6); const r = cm.rho(y);
      out.push(new THREE.BufferGeometry().setFromPoints(Array.from({length: 129}, (_, i) => {
        const a = (i / 128) * Math.PI * 2; return new THREE.Vector3(r * Math.cos(a), y, r * Math.sin(a)); })));
    }
    for (let m = 0; m < 12; m++) {                       // meridians nose -> tail
      const a = (m / 12) * Math.PI * 2;
      out.push(new THREE.BufferGeometry().setFromPoints(Array.from({length: 91}, (_, i) => {
        const y = xs[Math.min(120, Math.round((i / 90) * 120))]; const r = cm.rho(y); return new THREE.Vector3(r * Math.cos(a), y, r * Math.sin(a)); })));
    }
    return out;
  }, [cm, xs]);
  return (
    <group rotation={[0, 0, -Math.PI / 2 + NOSE_LAT]}>
      <mesh geometry={geo} material={mat} />
      {p.grid && rings.map((g, i) => (
        <primitive key={i} object={new THREE.Line(g, new THREE.LineBasicMaterial({color: p.color, transparent: true, opacity: 0.16 * p.opacity,
          depthWrite: false, blending: THREE.AdditiveBlending}))} />
      ))}
    </group>
  );
};

const Rig: React.FC<{pos: THREE.Vector3; look: THREE.Vector3; fov: number}> = ({pos, look, fov}) => {
  const {camera} = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = fov; cam.near = 0.5; cam.far = 20000; cam.position.copy(pos); cam.lookAt(look); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  return null;
};

const ease = Easing.bezier(0.45, 0, 0.2, 1);

export const HelioSim: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;
  const T = durationInFrames / fps;

  // camera: close over the planets -> pull out and swing round to the flank of the bubble
  const k = interpolate(t, [0.6, T - 1.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
  const dist = interpolate(k, [0, 1], [330, 2700]);
  const az = interpolate(k, [0, 1], [-70 * DEG, 72 * DEG]) + t * 2 * DEG;
  const el = interpolate(k, [0, 1], [38 * DEG, 24 * DEG]);
  const look = new THREE.Vector3(interpolate(k, [0, 1], [0, -330]), interpolate(k, [0, 1], [0, -40]), 0);
  const camPos = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(dist).add(look);
  const fov = 42;

  const stars = useMemo(() => {
    const r = rng(7); const n = 5000; const pos = new Float32Array(n * 3); const col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = r() * 2 - 1, ph = r() * Math.PI * 2, s = Math.sqrt(1 - u * u), d = 6000 + r() * 3000;
      // a denser band of stars to suggest the galactic plane, tilted ~60 deg to the ecliptic
      const band = r() < 0.45; const uu = band ? (r() - 0.5) * 0.18 : u; const ss = Math.sqrt(1 - uu * uu);
      const v = new THREE.Vector3(ss * Math.cos(ph), uu, ss * Math.sin(ph));
      if (band) v.applyAxisAngle(new THREE.Vector3(1, 0, 0), 60 * DEG);
      else v.set(s * Math.cos(ph), u, s * Math.sin(ph));
      v.multiplyScalar(d); pos.set([v.x, v.y, v.z], i * 3);
      const w = 0.35 + r() * 0.65, warm = r();
      col.set([w, w * (0.85 + warm * 0.15), w * (0.75 + (1 - warm) * 0.25)], i * 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    return g;
  }, []);

  // interstellar wind: particles streaming from the nose side past the bubble (heliosphere frame)
  const wind = useMemo(() => {
    const r = rng(11); const n = 1800;
    return Array.from({length: n}, () => ({y: (r() - 0.5) * 1600, z: (r() - 0.5) * 1600, x0: r() * 2600, sp: 0.8 + r() * 0.4}));
  }, []);
  const hp = comet(R(HP_AU), 1.5, 4); const ts = comet(R(TS_AU), 1.15, 0.9);
  const windGeo = useMemo(() => new THREE.BufferGeometry(), []);
  {
    const pos = new Float32Array(wind.length * 6); const noseDir = dirFrom(0, NOSE_LAT);
    wind.forEach((p, i) => {
      const x = 900 - ((p.x0 + t * 170 * p.sp) % 2600);
      const v = new THREE.Vector3(x, p.y, p.z);
      const ax = v.dot(noseDir); const lat = v.clone().sub(noseDir.clone().multiplyScalar(ax)); const rr = lat.length();
      const lim = hp.rho(Math.min(ax, hp.r0 * 0.999) - 12) * 1.07;
      if (ax < hp.r0 * 1.07 && rr < lim) {
        if (rr < 1e-3) lat.set(0, 1, 0);
        v.copy(noseDir.clone().multiplyScalar(ax).add(lat.setLength(lim)));
      }
      const tail = v.clone().add(new THREE.Vector3(26 * p.sp, 0, 0));
      pos.set([v.x, v.y, v.z, tail.x, tail.y, tail.z], i * 6);
    });
    windGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  }

  const orbits = useMemo(() => PLANETS.map((p) => {
    const pts: THREE.Vector3[] = []; const r = R(p.au);
    for (let i = 0; i <= 256; i++) { const a = (i / 256) * Math.PI * 2; pts.push(new THREE.Vector3(r * Math.cos(a), 0, r * Math.sin(a))); }
    return new THREE.BufferGeometry().setFromPoints(pts);
  }), []);
  const planetPos = PLANETS.map((p, i) => {
    const a = i * 1.7 + (t / (2.6 * Math.pow(p.au, 1.5))) * Math.PI * 2;
    return new THREE.Vector3(R(p.au) * Math.cos(a), 0, R(p.au) * Math.sin(a));
  });

  const probes = PROBES.map((p) => {
    const dir = dirFrom(p.dLon, p.lat); const tip = dir.clone().multiplyScalar(R(p.au));
    const grow = interpolate(t, [3.5, 7.5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
    const pts = Array.from({length: 120}, (_, i) => dir.clone().multiplyScalar(R(p.au) * (i / 119) * grow));
    return {...p, tip: dir.clone().multiplyScalar(R(p.au) * grow), full: tip, geo: new THREE.BufferGeometry().setFromPoints(pts), grow};
  });

  const bubbleIn = interpolate(t, [1.5, 5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  // screen positions for 2D labels (same camera as the 3D rig)
  const proj = (v: THREE.Vector3) => {
    const c = new THREE.PerspectiveCamera(fov, width / height, 0.5, 20000);
    c.position.copy(camPos); c.lookAt(look); c.updateMatrixWorld(); c.updateProjectionMatrix();
    const p = v.clone().project(c);
    return {x: (p.x * 0.5 + 0.5) * width, y: (-p.y * 0.5 + 0.5) * height, vis: p.z < 1};
  };
  const win = (a: number, b: number) =>
    interpolate(t, [a, a + 0.5, b - 0.5, b], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const labels: {v: THREE.Vector3; text: string; sub?: string; o: number; c?: string}[] = [
    {v: planetPos[2], text: 'EARTH', sub: '1 AU', o: win(0.4, 4.2), c: '#9fc4ff'},
    {v: planetPos[4], text: 'JUPITER', sub: '5.2 AU', o: win(0.8, 4.4)},
    {v: planetPos[7], text: 'NEPTUNE', sub: '30 AU', o: win(1.2, 5.5), c: '#9fb0ff'},
    {v: new THREE.Vector3(-30, ts.rho(-30) * 1.02, 0), text: 'TERMINATION SHOCK', sub: '≈94 AU · solar wind slows', o: win(4.6, 8.7), c: '#ffb36b'},
    {v: new THREE.Vector3(-380, -hp.rho(-380) * 0.98, 0), text: 'HELIOPAUSE', sub: '≈120 AU · edge of the bubble', o: win(5.4, T), c: '#7fb0ff'},
    ...probes.map((p) => ({v: p.full, text: p.n, sub: p.sub, o: win(8.4, T) * (p.grow > 0.95 ? 1 : 0), c: p.c})),
  ];
  const windLabel = proj(new THREE.Vector3(620, 330, 0));

  const titleO = interpolate(t, [0.2, 1.0], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#020308'}}>
      <ThreeCanvas width={width} height={height} gl={{antialias: true}}>
        <Rig pos={camPos} look={look} fov={fov} />
        <points geometry={stars}>
          <pointsMaterial size={2.2} sizeAttenuation={false} vertexColors transparent opacity={0.9} depthWrite={false} />
        </points>
        <lineSegments geometry={windGeo}>
          <lineBasicMaterial color="#d99a60" transparent opacity={0.45 * bubbleIn} depthWrite={false} blending={THREE.AdditiveBlending} />
        </lineSegments>
        <Shell r0={R(TS_AU)} W={1.15} L={0.9} color="#ff9a4a" power={3.0} strength={1.1} opacity={bubbleIn} />
        <Shell r0={R(HP_AU)} W={1.5} L={4} color="#4f8dff" power={2.6} strength={1.0} opacity={bubbleIn} grid />
        {orbits.map((g, i) => (
          <lineLoop key={i} geometry={g}>
            <lineBasicMaterial color="#f3d7a0" transparent opacity={0.28} depthWrite={false} />
          </lineLoop>
        ))}
        {planetPos.map((v, i) => (
          <React.Fragment key={i}>
            <mesh position={v}><sphereGeometry args={[i >= 4 ? 1.1 : 0.6, 24, 16]} /><meshBasicMaterial color={PLANETS[i].c} /></mesh>
            <Glow pos={v} scale={i >= 4 ? 6 : 3.5} color={PLANETS[i].c} opacity={0.8} />
          </React.Fragment>
        ))}
        <mesh><sphereGeometry args={[2.2, 32, 24]} /><meshBasicMaterial color="#fff4d6" /></mesh>
        <Glow pos={new THREE.Vector3()} scale={26} color="#ffc35a" />
        <Glow pos={new THREE.Vector3()} scale={90} color="#ff9a2e" opacity={0.3} />
        {probes.map((p) => (
          <React.Fragment key={p.n}>
            <primitive object={new THREE.Line(p.geo, new THREE.LineBasicMaterial({color: p.c, transparent: true, opacity: 0.85}))} />
            {p.grow > 0.02 && <Glow pos={p.tip} scale={22} color={p.c} />}
          </React.Fragment>
        ))}
      </ThreeCanvas>

      {/* 2D layer: labels projected from the 3D scene */}
      {labels.map((l, i) => {
        const p = proj(l.v);
        if (!p.vis || l.o <= 0.01) return null;
        return (
          <div key={i} style={{position: 'absolute', left: p.x, top: p.y, opacity: l.o, transform: p.x > width * 0.6 ? 'translate(calc(-100% - 14px),-50%)' : 'translate(14px,-50%)', pointerEvents: 'none', textAlign: p.x > width * 0.6 ? 'right' : 'left'}}>
            <div style={{position: 'absolute', [p.x > width * 0.6 ? 'right' : 'left']: -14, top: '50%', width: 10, height: 1, background: l.c ?? '#e9dcc2'}} />
            <div style={{fontFamily: MONO, fontSize: 24, fontWeight: 600, letterSpacing: 2, color: l.c ?? '#efe2c8', whiteSpace: 'nowrap',
                         textShadow: '0 0 12px rgba(0,0,0,0.9)'}}>{l.text}</div>
            {l.sub && <div style={{fontFamily: MONO, fontSize: 19, color: 'rgba(235,225,205,0.7)', whiteSpace: 'nowrap', marginTop: 2}}>{l.sub}</div>}
          </div>
        );
      })}
      {windLabel.vis && (
        <div style={{position: 'absolute', left: windLabel.x, top: windLabel.y, opacity: win(5.0, T) * 0.9, fontFamily: MONO, fontSize: 20,
                     letterSpacing: 3, color: '#d9a070', whiteSpace: 'nowrap', transform: 'translate(-50%,-50%)'}}>← INTERSTELLAR WIND</div>
      )}

      {/* HUD */}
      <div style={{position: 'absolute', top: 150, left: 0, right: 0, textAlign: 'center', opacity: titleO}}>
        <div style={{fontFamily: MONO, fontSize: 24, letterSpacing: 8, color: '#e8b45a'}}>DEEP SIGNAL</div>
        <div style={{fontFamily: SANS, fontWeight: 300, fontSize: 76, letterSpacing: 14, color: '#f1ead9', marginTop: 18}}>HELIOSPHERE</div>
        <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 28, color: 'rgba(241,234,217,0.65)', marginTop: 12}}>The Sun's bubble, and the two probes outside it</div>
      </div>
      <div style={{position: 'absolute', left: 60, bottom: 120, fontFamily: MONO, fontSize: 19, lineHeight: 1.6, color: 'rgba(230,220,200,0.55)'}}>
        <div>EPOCH 2026-12 · SUN-CENTRED FRAME</div>
        <div>DISTANCES COMPRESSED · r ∝ AU^0.6</div>
      </div>
      <div style={{position: 'absolute', right: 60, bottom: 120, textAlign: 'right', fontFamily: MONO, fontSize: 19, lineHeight: 1.6, color: 'rgba(230,220,200,0.55)'}}>
        <div>T+{t.toFixed(1)} s</div>
        <div>ORBITS SPED UP</div>
      </div>
    </AbsoluteFill>
  );
};
