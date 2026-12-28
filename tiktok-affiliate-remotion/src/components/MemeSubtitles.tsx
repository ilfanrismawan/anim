import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { SubtitleCue } from '../types';

interface MemeSubtitlesProps {
  subtitles: SubtitleCue[];
}

export const MemeSubtitles: React.FC<MemeSubtitlesProps> = ({ subtitles }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  const active = subtitles.find(
    (cue) => currentSec >= cue.startSec && currentSec <= cue.endSec
  );

  if (!active) return null;

  const cueStartFrame = Math.floor(active.startSec * fps);
  const pop = spring({
    frame: Math.max(0, frame - cueStartFrame),
    fps,
    config: { damping: 14, stiffness: 240 },
  });

  const speakerBadge =
    active.speaker === 'ghost'
      ? { label: '👻 POCONG', bg: '#dc2626', color: '#ffffff' }
      : active.speaker === 'user'
      ? { label: '😱 LU', bg: '#2563eb', color: '#ffffff' }
      : null;

  const renderHighlightedText = () => {
    if (!active.highlightWord) return active.text;

    const idx = active.text
      .toLowerCase()
      .indexOf(active.highlightWord.toLowerCase());
    if (idx === -1) return active.text;

    const before = active.text.slice(0, idx);
    const match = active.text.slice(idx, idx + active.highlightWord.length);
    const after = active.text.slice(idx + active.highlightWord.length);

    return (
      <>
        {before}
        <span style={{ color: '#facc15' }}>{match}</span>
        {after}
      </>
    );
  };

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 190,
        left: 60,
        right: 60,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 12,
        transform: `scale(${0.85 + pop * 0.15})`,
      }}
    >
      {speakerBadge && (
        <div
          style={{
            backgroundColor: speakerBadge.bg,
            color: speakerBadge.color,
            border: '4px solid #09090b',
            borderRadius: 999,
            padding: '6px 22px',
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontSize: 26,
            fontWeight: 900,
            boxShadow: '4px 4px 0px #09090b',
          }}
        >
          {speakerBadge.label}
        </div>
      )}

      <div
        style={{
          fontFamily: 'system-ui, -apple-system, sans-serif',
          fontSize: 52,
          fontWeight: 900,
          color: '#ffffff',
          textAlign: 'center',
          lineHeight: 1.2,
          WebkitTextStroke: '3px #09090b',
          textShadow: '0px 8px 0px #09090b, 0px 14px 24px rgba(0,0,0,0.85)',
          padding: '0 12px',
        }}
      >
        {renderHighlightedText()}
      </div>
    </div>
  );
};
