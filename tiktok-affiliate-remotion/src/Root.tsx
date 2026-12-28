import React from 'react';
import { Composition } from 'remotion';
import { HorrorComedyAffiliate } from './compositions/HorrorComedyAffiliate';
import { DeadpanStoryAffiliate } from './compositions/DeadpanStoryAffiliate';
import { EditorialPuppetAffiliate } from './compositions/EditorialPuppetAffiliate';
import { JuleOneShotWorld } from './compositions/JuleOneShotWorld';
import { JULE_FRAMES, JuleOneTake, JuleSheet } from './jule/Comp';
import { SAMPLE_EPISODE } from './data/sampleEpisode';
import { BAKSO_EPISODE } from './data/baksoEpisode';
import { EDITORIAL_SAMPLE_EPISODE } from './data/editorialSampleEpisode';
import { JULE_EPISODE } from './data/juleEpisode';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="HorrorComedyAffiliate"
        component={HorrorComedyAffiliate}
        durationInFrames={SAMPLE_EPISODE.durationSec * SAMPLE_EPISODE.fps}
        fps={SAMPLE_EPISODE.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: SAMPLE_EPISODE,
        }}
      />
      <Composition
        id="DeadpanBaksoAffiliate"
        component={DeadpanStoryAffiliate}
        durationInFrames={Math.round(BAKSO_EPISODE.durationSec * BAKSO_EPISODE.fps)}
        fps={BAKSO_EPISODE.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: BAKSO_EPISODE,
        }}
      />
      <Composition
        id="EditorialPuppetAffiliate"
        component={EditorialPuppetAffiliate}
        durationInFrames={Math.round(
          EDITORIAL_SAMPLE_EPISODE.durationSec * EDITORIAL_SAMPLE_EPISODE.fps
        )}
        fps={EDITORIAL_SAMPLE_EPISODE.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: EDITORIAL_SAMPLE_EPISODE,
        }}
      />
      <Composition
        id="JuleBrainrot60fps"
        component={JuleOneShotWorld}
        durationInFrames={Math.round(JULE_EPISODE.durationSec * JULE_EPISODE.fps)}
        fps={JULE_EPISODE.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: JULE_EPISODE,
        }}
      />
      <Composition id="JuleOneTake" component={JuleOneTake} durationInFrames={JULE_FRAMES} fps={60} width={1080} height={1920} />
      <Composition id="JuleSheet" component={JuleSheet} durationInFrames={1} fps={60} width={2000} height={1780} defaultProps={{ times: [0], cols: 8 }} />
    </>
  );
};
