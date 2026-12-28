import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { EpisodeConfig } from '../types';
import { BedroomBg } from '../components/BedroomBg';
import { MemeCharacter } from '../components/MemeCharacter';
import { MemeGhost } from '../components/MemeGhost';
import { HookBanner } from '../components/HookBanner';
import { MemeSubtitles } from '../components/MemeSubtitles';
import { ProductCard } from '../components/ProductCard';

export interface HorrorComedyAffiliateProps extends Record<string, unknown> {
  episode: EpisodeConfig;
}

export const HorrorComedyAffiliate: React.FC<HorrorComedyAffiliateProps> = ({
  episode,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  const currentBeat =
    episode.beats.find(
      (b) => currentSec >= b.startSec && currentSec < b.endSec
    ) ?? episode.beats[episode.beats.length - 1];

  const shake = currentBeat.shakeIntensity ?? 0;
  const shakeX = shake > 0 ? Math.sin(frame * 1.9) * shake : 0;
  const shakeY = shake > 0 ? Math.cos(frame * 2.3) * shake : 0;

  const productCardBeat = episode.beats.find((b) => b.showProductCard);

  return (
    <AbsoluteFill style={{ backgroundColor: '#050814' }}>
      <AbsoluteFill
        style={{
          transform: `translate(${shakeX}px, ${shakeY}px) scale(${
            shake > 0 ? 1.03 : 1
          })`,
        }}
      >
        <BedroomBg lighting={currentBeat.lighting} />
        <MemeCharacter
          mood={currentBeat.characterMood}
          showProductInHand={currentBeat.showProductInHand}
        />
        <MemeGhost mood={currentBeat.ghostMood} />
      </AbsoluteFill>

      <HookBanner text={episode.hookText} endSec={episode.hookEndSec} />

      <ProductCard
        product={episode.product}
        visible={Boolean(currentBeat.showProductCard)}
        startSec={productCardBeat?.startSec ?? 15}
      />

      <MemeSubtitles subtitles={episode.subtitles} />

      {episode.voAudioFile && (
        <Audio src={staticFile(episode.voAudioFile)} volume={1} />
      )}
      {episode.bgmAudioFile && (
        <Audio src={staticFile(episode.bgmAudioFile)} volume={0.22} loop />
      )}
      {episode.subtitles.map((cue) =>
        cue.audioFile ? (
          <Sequence
            key={`vo-${cue.id}`}
            from={Math.floor(cue.startSec * fps)}
          >
            <Audio src={staticFile(cue.audioFile)} volume={1} />
          </Sequence>
        ) : null
      )}
      {episode.sfx?.map((fx) => (
        <Sequence key={`sfx-${fx.id}`} from={Math.floor(fx.startSec * fps)}>
          <Audio src={staticFile(fx.audioFile)} volume={fx.volume ?? 0.65} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
