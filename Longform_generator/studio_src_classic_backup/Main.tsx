import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {Grain, Hud, Vignette} from './fx/Overlays';
import {SceneWrap, TRANS_FRAMES} from './fx/Transition';
import {SceneCtx} from './theme';
import type {Scene, Timeline} from './types';
import {MediaScene, Montage} from './scenes/MediaScene';
import {Kinetic} from './scenes/Kinetic';
import {Chart, Scale, Stat} from './scenes/Data';
import {Document, Quote, Timeline as TimelineScene} from './scenes/Story';
import {Compare, Diagram, List} from './scenes/Struct';
import {MapScene, Space} from './scenes/World';
import {Chapter, EndScreen, TitleCard} from './scenes/Brand';

export const REGISTRY: Record<string, React.FC<any>> = {
  media: MediaScene, montage: Montage, kinetic: Kinetic, stat: Stat, chart: Chart, scale: Scale, document: Document, quote: Quote,
  timeline: TimelineScene, diagram: Diagram, compare: Compare, list: List, map: MapScene, space: Space, chapter: Chapter, title: TitleCard, end: EndScreen,
};

const Render: React.FC<{s: Scene}> = ({s}) => {
  const Cmp = REGISTRY[s.type] ?? Kinetic;
  return <Cmp {...s.props} bgKind={s.bg} bgMedia={s.bgMedia} />;
};

const half = (t?: string) => Math.floor((TRANS_FRAMES[t ?? 'cut'] ?? 0) / 2);

export const Main: React.FC<Timeline> = (tl) => {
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
      <Hud counters={tl.counters ?? []} />
      <Vignette />
      <Grain o={tl.grain ?? 0.06} />
    </AbsoluteFill>
  );
};
