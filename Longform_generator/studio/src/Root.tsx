import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import {HelioSim} from './three/HelioSim';
import {ThreePreview} from './three/SolarMotion';
import type {Timeline} from './types';

const empty: Timeline = {fps: 30, width: 1920, height: 1080, durationInFrames: 90, scenes: [
  {id: 's0', type: 'kinetic', from: 0, dur: 90, bg: 'ink', props: {style: 'stack', lines: ['Studio', 'ready']}},
]};

export const Root: React.FC = () => (
  <>
  <Composition id="HelioSim" component={HelioSim} durationInFrames={360} fps={30} width={1080} height={1920} />
  <Composition id="Three16" component={ThreePreview as any} durationInFrames={300} fps={30} width={1920} height={1080} defaultProps={{scene: 'frame_sun'} as any} />
  <Composition id="Three9" component={ThreePreview as any} durationInFrames={300} fps={30} width={1080} height={1920} defaultProps={{scene: 'frame_sun'} as any} />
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
  </>
);
