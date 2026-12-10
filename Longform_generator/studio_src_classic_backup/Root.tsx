import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import type {Timeline} from './types';

const empty: Timeline = {fps: 30, width: 1920, height: 1080, durationInFrames: 90, scenes: [
  {id: 's0', type: 'kinetic', from: 0, dur: 90, bg: 'ink', props: {style: 'stack', lines: ['Studio', 'ready']}},
]};

export const Root: React.FC = () => (
  <Composition
    id="Main"
    component={Main as any}
    durationInFrames={90}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={empty as any}
    calculateMetadata={({props}) => {
      const p = props as unknown as Timeline;
      return {durationInFrames: Math.max(1, p.durationInFrames), fps: p.fps ?? 30, width: p.width ?? 1920, height: p.height ?? 1080};
    }}
  />
);
