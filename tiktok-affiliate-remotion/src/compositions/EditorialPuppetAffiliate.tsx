import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { EditorialBgType, EditorialSceneBg } from '../components/EditorialSceneBg';
import { RiggedPuppet2D, RiggedPuppet2DProps } from '../components/RiggedPuppet2D';
import { ProductCard } from '../components/ProductCard';
import { AffiliateProduct } from '../types';

export interface CameraShot {
  zoomStart?: number;
  zoomEnd?: number;
  panX?: number;
  panY?: number;
}

export interface EditorialBeat {
  id: string;
  startSec: number;
  endSec: number;
  bgType: EditorialBgType;
  headerTitle?: string;
  subLabel?: string;
  subtitleText: string;
  audioFile?: string;
  puppets: RiggedPuppet2DProps[];
  camera?: CameraShot;
  showProductCard?: boolean;
}

export interface EditorialEpisodeConfig {
  title: string;
  fps: number;
  durationSec: number;
  bgmAudioFile?: string;
  product?: AffiliateProduct;
  beats: EditorialBeat[];
}

export interface EditorialPuppetAffiliateProps extends Record<string, unknown> {
  episode: EditorialEpisodeConfig;
}

export const EditorialPuppetAffiliate: React.FC<EditorialPuppetAffiliateProps> = ({
  episode,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  const activeBeat =
    episode.beats.find(
      (b) => currentSec >= b.startSec && currentSec < b.endSec
    ) ?? episode.beats[episode.beats.length - 1];

  const beatStartFrame = Math.floor(activeBeat.startSec * fps);
  const beatEndFrame = Math.max(
    beatStartFrame + 1,
    Math.floor(activeBeat.endSec * fps)
  );

  const subPop = spring({
    frame: Math.max(0, frame - beatStartFrame),
    fps,
    config: { damping: 16, stiffness: 200 },
  });

  const zoom = interpolate(
    frame,
    [beatStartFrame, beatEndFrame],
    [activeBeat.camera?.zoomStart ?? 1, activeBeat.camera?.zoomEnd ?? 1.04],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const panX = activeBeat.camera?.panX ?? 0;
  const panY = activeBeat.camera?.panY ?? 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#191724', overflow: 'hidden' }}>
      {/* Camera Container (Multi-shot zoom & pan) */}
      <AbsoluteFill
        style={{
          transform: `translate(${panX}px, ${panY}px) scale(${zoom})`,
          transformOrigin: 'center center',
        }}
      >
        <EditorialSceneBg
          bgType={activeBeat.bgType}
          headerTitle={activeBeat.headerTitle}
          subLabel={activeBeat.subLabel}
        />

        {/* Puppets */}
        {activeBeat.puppets.map((puppet, idx) => (
          <RiggedPuppet2D key={`${activeBeat.id}-p-${idx}`} {...puppet} />
        ))}
      </AbsoluteFill>

      {/* Affiliate Product Card on Reveal Beat (unaffected by camera zoom) */}
      {episode.product && activeBeat.showProductCard && (
        <ProductCard
          product={episode.product}
          visible={true}
          startSec={activeBeat.startSec}
        />
      )}

      {/* Clean White Subtitle with Dark Plum-Ink Stroke */}
      <div
        style={{
          position: 'absolute',
          bottom: 200,
          left: 72,
          right: 72,
          display: 'flex',
          justifyContent: 'center',
          transform: `scale(${0.94 + subPop * 0.06})`,
        }}
      >
        <div
          style={{
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontSize: 44,
            fontWeight: 900,
            color: '#f5ebe0',
            textAlign: 'center',
            lineHeight: 1.25,
            WebkitTextStroke: '3px #191724',
            textShadow: '0px 6px 14px rgba(0,0,0,0.75)',
          }}
        >
          {activeBeat.subtitleText}
        </div>
      </div>

      {/* BGM */}
      {episode.bgmAudioFile && (
        <Audio src={staticFile(episode.bgmAudioFile)} volume={0.16} loop />
      )}

      {/* Beat VO (only triggers once per unique audioFile) */}
      {episode.beats.map((beat) =>
        beat.audioFile ? (
          <Sequence
            key={`vo-${beat.id}`}
            from={Math.floor(beat.startSec * fps)}
          >
            <Audio src={staticFile(beat.audioFile)} volume={1} />
          </Sequence>
        ) : null
      )}
    </AbsoluteFill>
  );
};
