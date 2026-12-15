/** foucault: the real Panthéon (footage: Zátonyi Sándor (ifj.), 1999, CC BY 4.0; floor photo: Benoît Prieur, CC0;
 * dome photo: Willem van Valkenburg, CC BY 2.0; credits.json). Clips are pre-cropped (burnt-in date and mark removed)
 * and transcoded to H.264 in three/public (fc_hook / fc_close / fc_wide.mp4).
 * mode 'hook'    (hook -> hook:Its): the bob over the hour scale; on "Watch" dissolve to the floor photo and push in to
 *                the framing foucault_globe's hook opens on (FloorPhoto k = 1).
 * mode 'history' (history:Weeks -> loop): the ring with the bob, then tilt up the dome photo, pull back to the whole
 *                column and mark the 67 m wire.
 * mode 'finale'  (finale:Foucault -> end): from the floor photo back to the bob, the floor's turn drawn on it, title card.
 */
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile} from 'remotion';
import {ShotProps, cue, useT} from '../lib';
import {clamp01, lerp, smooth, smoother} from './sunlight_age_common';
import {FloorPhoto, GRADE, Vignette} from './foucault_globe';

const SERIF = "Cambria, Georgia, serif", MONO_F = "Consolas, 'Courier New', monospace";

const Note: React.FC<{text: string; o: number; P: Record<string, string>; u: number; right?: boolean}> = ({text, o, P, u, right}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', [right ? 'right' : 'left']: 48 * u, top: 40 * u, opacity: o * 0.85, fontFamily: MONO_F,
    fontSize: 22 * u, letterSpacing: 3 * u, color: P.DIM, textTransform: 'uppercase', textShadow: `0 ${2 * u}px ${10 * u}px rgba(0,0,0,0.9)`}}>{text}</div>);

const Clip: React.FC<{src: string; o: number; zoom: number; W: number; H: number; dim?: number}> = ({src, o, zoom, W, H, dim = 1}) => o <= 0.003 ? null : (
  <AbsoluteFill style={{opacity: o}}>
    <OffthreadVideo src={staticFile(src)} muted style={{position: 'absolute', width: W, height: H, transform: `scale(${zoom})`,
      filter: `${GRADE} brightness(${dim})`}} />
    <Vignette />
  </AbsoluteFill>);

const Ring: React.FC<{t: number; t0: number; x: number; y: number; color: string; u: number}> = ({t, t0, x, y, color, u}) => {
  const k = (t - t0) / 0.8; if (k < 0 || k > 1) return null;
  return <>{[0, 0.18].map((d) => { const kk = clamp01((k - d) / (1 - d)), r = (40 + 520 * smooth(kk)) * u; return kk <= 0 ? null :
    <div key={d} style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%',
      border: `${(5 - 3 * kk) * u}px solid ${color}`, opacity: (1 - kk) * 0.9}} />; })}</>;
};

export const FoucaultReal: React.FC<ShotProps> = (p) =>
  p.mode === 'history' ? <History {...p} /> : p.mode === 'finale' ? <Finale {...p} /> : <Hook {...p} />;

const Hook: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = p.palette, W = p.width, H = p.height, u = W / 1920;
  const tW = cue(p, 'Watch', 1, 'hook');
  const floor = smooth((t - tW + 0.1) / 0.55), k = smoother((t - tW) / Math.max(0.5, p.dur - tW));
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <Clip src="fc_hook.mp4" o={1} zoom={1 + 0.07 * t / p.dur} W={W} H={H} />
      <FloorPhoto k={k} o={floor} W={W} H={H} />
      <Note text="Panthéon, Paris · real footage, 1999" o={1 - floor} P={P} u={u} />
      <Note text="Panthéon floor · photo, 2023" o={floor} P={P} u={u} />
    </AbsoluteFill>
  );
};

// fc_dome.jpg is 1830 x 2880 (portrait): the bob near (1440, 2184), the dome's centre near (864, 288).
const DW = 1830, DH = 2880, BOB = [1440, 2184], APEX = [864, 300];
const History: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = p.palette, W = p.width, H = p.height, u = W / 1920;
  const c = (w: string) => cue(p, w, 1, 'history');
  const tFrom = c('from'), tDome = c('dome'), tWire = c('wire'), t67 = c('sixty-seven');
  const dome = smooth((t - tFrom + 0.3) / 0.5);
  // camera on the photo: focus point (photo px) and scale; tilt bottom -> top, then pull back to the whole column
  const zc = W / DW * 1.08, zf = H / DH * 0.94;
  const tilt = smoother((t - tFrom + 0.2) / Math.max(1, tDome - tFrom + 0.8));
  const back = smoother((t - tWire + 0.3) / 1.0);
  const z = lerp(zc, zf, back);
  const fy = lerp(lerp(DH - H / 2 / zc, H / 2 / zc, tilt), DH / 2, back), fx = DW / 2;
  const L = W / 2 - fx * z, T = H / 2 - fy * z;
  const bob = {x: L + BOB[0] * z, y: T + BOB[1] * z}, apex = {x: L + APEX[0] * z, y: T + APEX[1] * z};
  const line = smoother((t - t67 + 0.5) / 0.8), lab = smooth((t - t67) / 0.35);
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <Clip src="fc_wide.mp4" o={1} zoom={1.04 + 0.05 * t / Math.max(1, tFrom)} W={W} H={H} />
      {dome > 0.003 && <AbsoluteFill style={{opacity: dome}}>
        <Img src={staticFile('fc_dome.jpg')} style={{position: 'absolute', left: -W * 0.1, top: -H * 0.6, width: W * 1.2, height: W * 1.2 * DH / DW,
          filter: `${GRADE} blur(${36 * u}px) brightness(0.45)`, opacity: back}} />
        <Img src={staticFile('fc_dome.jpg')} style={{position: 'absolute', left: L, top: T, width: DW * z, height: DH * z, filter: GRADE,
          boxShadow: `0 0 ${60 * u}px rgba(0,0,0,${0.8 * back})`}} />
        <Vignette o={1 - back * 0.5} />
      </AbsoluteFill>}
      {line > 0.003 && <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <line x1={bob.x} y1={bob.y} x2={lerp(bob.x, apex.x, line)} y2={lerp(bob.y, apex.y, line)} stroke={P.ICE} strokeWidth={7 * u}
          strokeDasharray={`${18 * u} ${12 * u}`} />
        <circle cx={bob.x} cy={bob.y} r={16 * u} fill="none" stroke={P.ICE} strokeWidth={3 * u} />
      </svg>}
      {lab > 0.01 && <div style={{position: 'absolute', left: (bob.x + apex.x) / 2 + 150 * u, top: (bob.y + apex.y) / 2, opacity: lab,
        transform: `translate(0,-50%) translateY(${(1 - lab) * 12 * u}px)`, fontFamily: SERIF, fontWeight: 700, color: P.ICE, whiteSpace: 'nowrap'}}>
        <div style={{fontSize: 96 * u, textShadow: `0 ${3 * u}px ${18 * u}px rgba(0,0,0,0.9)`}}>67 m</div>
        <div style={{fontFamily: MONO_F, fontWeight: 400, fontSize: 24 * u, letterSpacing: 3 * u, color: P.INK, opacity: 0.8}}>OF WIRE</div>
      </div>}
      <Note text="Panthéon, Paris · real footage, 1999" o={1 - dome} P={P} u={u} />
      <Note text="Panthéon · photo, 2016" o={dome} P={P} u={u} />
      <Note text="Today's bob is a replica" o={smooth((t - 0.6) / 0.5) * (1 - dome)} P={P} u={u} right />
    </AbsoluteFill>
  );
};

const Finale: React.FC<ShotProps> = (p) => {
  const t = useT(p), P = p.palette, W = p.width, H = p.height, u = W / 1920;
  const tBall = cue(p, 'ball', 1, 'finale'), tHim = cue(p, 'him', 1, 'finale');
  const card = smooth((t - tHim - 0.7) / 0.9);
  const arrow = smoother((t - tBall) / 1.4) * (1 - 0.5 * card);
  // the floor turns counterclockwise seen from above, so its near edge moves right: an arc along the near floor
  const cx = W / 2, cy = H * 0.6, rx = W * 0.4, ry = H * 0.06, a0 = Math.PI * 0.82, a1 = lerp(a0, Math.PI * 0.18, arrow);
  const ptA = (a: number) => [cx + rx * Math.cos(a), cy + ry * Math.sin(a)];
  const arc = Array.from({length: 40}, (_, i) => ptA(lerp(a0, a1, i / 39)));
  const tip = ptA(a1), pre = ptA(a1 + 0.04);
  const ang = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]) * 180 / Math.PI;
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <Clip src="fc_close.mp4" o={1} zoom={1.02 + 0.04 * t / p.dur} W={W} H={H} dim={1 - 0.45 * card} />
      <FloorPhoto k={1} o={1 - smooth(t / 0.55)} W={W} H={H} />
      {arrow > 0.01 && <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 0.9}}>
        <polyline points={arc.map((q) => q.join(',')).join(' ')} fill="none" stroke={P.LIME} strokeWidth={9 * u} strokeLinecap="round" />
        <polygon points={`0,${-20 * u} ${42 * u},0 0,${20 * u}`} fill={P.LIME} transform={`translate(${tip[0]},${tip[1]}) rotate(${ang})`} />
      </svg>}
      {arrow > 0.01 && <div style={{position: 'absolute', left: tip[0], top: tip[1] - 46 * u, opacity: arrow * (1 - card), transform: 'translate(-100%,-50%)',
        fontFamily: MONO_F, fontSize: 34 * u, letterSpacing: 4 * u, color: P.LIME, whiteSpace: 'nowrap', textShadow: `0 ${2 * u}px ${10 * u}px rgba(0,0,0,0.9)`}}>
        FLOOR</div>}
      {card > 0.01 && <div style={{position: 'absolute', left: W / 2, top: H * 0.42, opacity: card, transform: `translate(-50%,-50%) translateY(${(1 - card) * 16 * u}px)`,
        fontFamily: SERIF, fontWeight: 700, fontSize: 104 * u, letterSpacing: 6 * u, color: P.INK, whiteSpace: 'nowrap',
        textShadow: `0 ${4 * u}px ${30 * u}px rgba(0,0,0,0.95)`}}>THE FLOOR IS <span style={{color: P.AMBER}}>TURNING</span></div>}
      <Ring t={t} t0={0} x={W / 2} y={H / 2} color={P.AMBER} u={u} />
      <Note text="Panthéon, Paris · real footage, 1999" o={smooth((t - 0.3) / 0.5) * (1 - card)} P={P} u={u} />
    </AbsoluteFill>
  );
};
