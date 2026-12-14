import React from 'react';
import { Composition, Folder, useCurrentFrame } from 'remotion';
import { FontGate } from './fonts';
import { FPS, H, MAP, W, config } from './layout';
import { MapScene } from './MapScene';
import { CHAPTER_DURATION, INTRO, chapterState, introState, stillState } from './state';

const Intro: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <FontGate>
      <MapScene state={introState(frame, config.title)} />
    </FontGate>
  );
};

const Chapter: React.FC<{ station: number }> = ({ station }) => {
  const frame = useCurrentFrame();
  return (
    <FontGate>
      <MapScene state={chapterState(frame, station - 1)} />
    </FontGate>
  );
};

const MapStill: React.FC = () => (
  <FontGate>
    <MapScene state={stillState()} />
  </FontGate>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Intro" component={Intro} durationInFrames={INTRO.duration} fps={FPS} width={W} height={H} />
    <Composition id="Map" component={MapStill} durationInFrames={1} fps={FPS} width={W} height={H} />
    <Folder name="Stanice">
      {MAP.stations.map((s) => (
        <Composition
          key={s.index}
          id={`Station-${s.index + 1}`}
          component={Chapter}
          durationInFrames={CHAPTER_DURATION}
          fps={FPS}
          width={W}
          height={H}
          defaultProps={{ station: s.index + 1 }}
        />
      ))}
    </Folder>
  </>
);
