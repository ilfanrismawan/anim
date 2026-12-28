import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

interface HookBannerProps {
  text: string;
  endSec: number;
}

export const HookBanner: React.FC<HookBannerProps> = ({ text, endSec }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const currentSec = frame / fps;
  if (currentSec > endSec) return null;

  const pop = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 200 },
  });

  return (
    <div
      style={{
        position: 'absolute',
        top: 130,
        left: 60,
        right: 60,
        display: 'flex',
        justifyContent: 'center',
        transform: `scale(${pop})`,
      }}
    >
      <div
        style={{
          backgroundColor: '#facc15',
          color: '#09090b',
          border: '6px solid #09090b',
          borderRadius: 20,
          padding: '18px 34px',
          fontFamily: 'system-ui, -apple-system, sans-serif',
          fontWeight: 900,
          fontSize: 44,
          textAlign: 'center',
          lineHeight: 1.15,
          boxShadow: '10px 10px 0px #09090b',
          textTransform: 'uppercase',
        }}
      >
        {text}
      </div>
    </div>
  );
};
