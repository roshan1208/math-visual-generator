import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {SANS} from './three/lib';
import {Grain, Hud, Vignette, Wash} from './fx/Overlays';
import {SceneWrap, TRANS_FRAMES} from './fx/Transition';
import {SceneCtx, applyLook} from './theme';
import type {Scene, Timeline} from './types';
import {MediaScene, Montage} from './scenes/MediaScene';
import {Kinetic} from './scenes/Kinetic';
import {Chart, Scale, Stat} from './scenes/Data';
import {Document, Quote, Timeline as TimelineScene} from './scenes/Story';
import {Compare, Diagram, List} from './scenes/Struct';
import {MapScene, Space} from './scenes/World';
import {Chapter, EndScreen, TitleCard} from './scenes/Brand';
import {Three} from './three/SolarMotion';

export const REGISTRY: Record<string, React.FC<any>> = {
  media: MediaScene, montage: Montage, kinetic: Kinetic, stat: Stat, chart: Chart, scale: Scale, document: Document, quote: Quote,
  timeline: TimelineScene, diagram: Diagram, compare: Compare, list: List, map: MapScene, space: Space, chapter: Chapter, title: TitleCard, end: EndScreen,
  three: Three,
};

const Render: React.FC<{s: Scene}> = ({s}) => {
  const Cmp = REGISTRY[s.type] ?? Kinetic;
  return <Cmp {...s.props} bgKind={s.bg} bgMedia={s.bgMedia} />;
};

/** Burned-in captions: 1-3 word groups, the spoken word lit gold (vertical cuts only; long-form keeps captions.srt). */
const Captions: React.FC<{caps: NonNullable<Timeline['captions']>}> = ({caps}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const c = caps.find((x) => f >= x.from && f < x.to);
  if (!c) return null;
  const u = width / 1080;
  return (
    <div style={{position: 'absolute', left: 60 * u, right: 60 * u, top: height * 0.74, textAlign: 'center', fontFamily: SANS, fontWeight: 700,
                 fontSize: 78 * u, lineHeight: 1.1, color: '#fff', textShadow: '0 0 18px rgba(0,0,0,0.95), 0 4px 10px rgba(0,0,0,0.9)'}}>
      {c.words.map((w, i) => {
        const on = f >= w.f && (i + 1 >= c.words.length || f < c.words[i + 1].f);
        return <span key={i} style={{color: on ? '#ffc35a' : '#fff', marginRight: 18 * u}}>{w.w}</span>;
      })}
    </div>
  );
};

const half = (t?: string) => Math.floor((TRANS_FRAMES[t ?? 'cut'] ?? 0) / 2);

export const Main: React.FC<Timeline> = (tl) => {
  applyLook(tl.look);          // before any scene reads colours/fonts; idempotent, same props in every render tab
  const scenes = tl.scenes ?? [];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {scenes.map((s, i) => {
        const lead = Math.min(half(s.transition), s.from);
        const next = scenes[i + 1];
        const tail = next ? half(next.transition) : 0;
        return (
          <Sequence key={s.id} from={s.from - lead} durationInFrames={Math.max(1, s.dur + lead + tail)} name={`${s.id} ${s.type}`}>
            <SceneCtx.Provider value={{lead, dur: s.dur, bg: s.bg}}>
              <SceneWrap lead={lead} tail={tail} dur={s.dur} tin={s.transition ?? 'cut'} tout={next?.transition ?? 'cut'}>
                <Render s={s} />
              </SceneWrap>
            </SceneCtx.Provider>
          </Sequence>
        );
      })}
      <Wash o={tl.look?.wash ?? 0} />
      <Hud counters={tl.counters ?? []} />
      {tl.captions && <Captions caps={tl.captions} />}
      <Vignette o={tl.look?.vignette ?? 1} />
      <Grain o={tl.look?.grain ?? tl.grain ?? 0.06} />
    </AbsoluteFill>
  );
};
