import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { AbsurdSceneArt, AbsurdSceneType } from '../components/AbsurdSceneArt';
import { ProductCard } from '../components/ProductCard';
import { AffiliateProduct } from '../types';

export interface DeadpanCue {
  id: string;
  startSec: number;
  endSec: number;
  text: string;
  highlightWord?: string;
  scene: AbsurdSceneType;
  audioFile: string;
  showProductCard?: boolean;
}

export interface DeadpanEpisodeConfig {
  title: string;
  fps: number;
  durationSec: number;
  bgmAudioFile?: string;
  sfxPopFile?: string;
  product?: AffiliateProduct;
  cues: DeadpanCue[];
}

export interface DeadpanStoryAffiliateProps extends Record<string, unknown> {
  episode: DeadpanEpisodeConfig;
}

export const DeadpanStoryAffiliate: React.FC<DeadpanStoryAffiliateProps> = ({
  episode,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  const activeCue =
    episode.cues.find(
      (c) => currentSec >= c.startSec && currentSec < c.endSec
    ) ?? episode.cues[episode.cues.length - 1];

  const cueStartFrame = Math.floor(activeCue.startSec * fps);
  const scenePop = spring({
    frame: Math.max(0, frame - cueStartFrame),
    fps,
    config: { damping: 14, stiffness: 180 },
  });

  const progressPct = Math.min(100, (currentSec / episode.durationSec) * 100);

  const renderHighlightedText = () => {
    if (!activeCue.highlightWord) return activeCue.text;
    const idx = activeCue.text
      .toLowerCase()
      .indexOf(activeCue.highlightWord.toLowerCase());
    if (idx === -1) return activeCue.text;

    const before = activeCue.text.slice(0, idx);
    const match = activeCue.text.slice(
      idx,
      idx + activeCue.highlightWord.length
    );
    const after = activeCue.text.slice(idx + activeCue.highlightWord.length);
    return (
      <>
        {before}
        <span style={{ color: '#facc15' }}>{match}</span>
        {after}
      </>
    );
  };

  return (
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(circle at 50% 35%, #1e1b4b 0%, #090d16 70%, #030712 100%)',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      {/* Top Progress Bar */}
      <div
        style={{
          position: 'absolute',
          top: 56,
          left: 60,
          right: 60,
          height: 12,
          borderRadius: 999,
          backgroundColor: 'rgba(255,255,255,0.16)',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: '100%',
            backgroundColor: '#facc15',
          }}
        />
      </div>

      {/* Main 2D Absurd Scene Card */}
      {!activeCue.showProductCard && (
        <div
          style={{
            marginTop: -120,
            transform: `scale(${0.86 + scenePop * 0.14})`,
          }}
        >
          <AbsurdSceneArt scene={activeCue.scene} />
        </div>
      )}

      {/* Optional Affiliate Product Card on Closing Beat */}
      {episode.product && activeCue.showProductCard && (
        <ProductCard
          product={episode.product}
          visible={true}
          startSec={activeCue.startSec}
        />
      )}

      {/* Deadpan Subtitles */}
      <div
        style={{
          position: 'absolute',
          bottom: 210,
          left: 60,
          right: 60,
          display: 'flex',
          justifyContent: 'center',
          transform: `scale(${0.92 + scenePop * 0.08})`,
        }}
      >
        <div
          style={{
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontSize: 48,
            fontWeight: 900,
            color: '#ffffff',
            textAlign: 'center',
            lineHeight: 1.24,
            WebkitTextStroke: '3px #09090b',
            textShadow: '0px 8px 0px #09090b, 0px 14px 24px rgba(0,0,0,0.9)',
          }}
        >
          {renderHighlightedText()}
        </div>
      </div>

      {/* BGM */}
      {episode.bgmAudioFile && (
        <Audio src={staticFile(episode.bgmAudioFile)} volume={0.18} loop />
      )}

      {/* Per-line VO & Scene Transition SFX */}
      {episode.cues.map((cue) => (
        <React.Fragment key={cue.id}>
          <Sequence from={Math.floor(cue.startSec * fps)}>
            <Audio src={staticFile(cue.audioFile)} volume={1} />
          </Sequence>
          {episode.sfxPopFile && (
            <Sequence from={Math.floor(cue.startSec * fps)}>
              <Audio src={staticFile(episode.sfxPopFile)} volume={0.32} />
            </Sequence>
          )}
        </React.Fragment>
      ))}
    </AbsoluteFill>
  );
};
