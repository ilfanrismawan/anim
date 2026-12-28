import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { RoomLighting } from '../types';

interface BedroomBgProps {
  lighting: RoomLighting;
}

export const BedroomBg: React.FC<BedroomBgProps> = ({ lighting }) => {
  const frame = useCurrentFrame();

  const pulse = Math.sin(frame * 0.25) * 0.5 + 0.5;
  const starTwinkle = Math.sin(frame * 0.12) * 0.3 + 0.7;

  const bgGradient =
    lighting === 'cozy'
      ? 'linear-gradient(180deg, #1b1145 0%, #3a1c71 50%, #24193c 100%)'
      : lighting === 'red-alert'
      ? 'linear-gradient(180deg, #21070d 0%, #3a0b15 55%, #16060b 100%)'
      : 'linear-gradient(180deg, #090b16 0%, #12172b 60%, #0b0e1a 100%)';

  return (
    <AbsoluteFill style={{ background: bgGradient, overflow: 'hidden' }}>
      {/* Cozy galaxy ambient glow */}
      {lighting === 'cozy' && (
        <>
          <div
            style={{
              position: 'absolute',
              top: 180,
              left: '50%',
              width: 900,
              height: 900,
              transform: 'translateX(-50%)',
              borderRadius: '50%',
              background:
                'radial-gradient(circle, rgba(168,85,247,0.45) 0%, rgba(56,189,248,0.22) 45%, rgba(0,0,0,0) 72%)',
              filter: 'blur(18px)',
            }}
          />
          {/* Floating stars */}
          {[
            { top: 240, left: 160, size: 14 },
            { top: 340, left: 820, size: 18 },
            { top: 520, left: 250, size: 12 },
            { top: 430, left: 700, size: 15 },
            { top: 200, left: 540, size: 10 },
          ].map((star, idx) => (
            <div
              key={idx}
              style={{
                position: 'absolute',
                top: star.top,
                left: star.left,
                width: star.size,
                height: star.size,
                borderRadius: '50%',
                backgroundColor: idx % 2 === 0 ? '#fde047' : '#67e8f9',
                opacity: starTwinkle,
                boxShadow: '0 0 18px rgba(255,255,255,0.85)',
              }}
            />
          ))}
        </>
      )}

      {/* Red alert danger vignette */}
      {lighting === 'red-alert' && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `radial-gradient(circle, transparent 35%, rgba(239, 68, 68, ${
              0.25 + pulse * 0.25
            }) 100%)`,
          }}
        />
      )}

      {/* Bedroom Window */}
      <div
        style={{
          position: 'absolute',
          top: 260,
          left: 90,
          width: 280,
          height: 360,
          backgroundColor: lighting === 'cozy' ? '#1e1b4b' : '#050814',
          border: '10px solid #1f2937',
          borderRadius: 16,
          boxShadow: '0 12px 32px rgba(0,0,0,0.6)',
          overflow: 'hidden',
        }}
      >
        {/* Moon */}
        <div
          style={{
            position: 'absolute',
            top: 42,
            right: 42,
            width: 72,
            height: 72,
            borderRadius: '50%',
            backgroundColor: '#fef08a',
            boxShadow: '0 0 36px rgba(254, 240, 138, 0.5)',
          }}
        />
        {/* Window crossbars */}
        <div
          style={{
            position: 'absolute',
            top: 0,
            bottom: 0,
            left: '50%',
            width: 8,
            transform: 'translateX(-50%)',
            backgroundColor: '#1f2937',
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: '50%',
            height: 8,
            transform: 'translateY(-50%)',
            backgroundColor: '#1f2937',
          }}
        />
      </div>

      {/* Digital Clock on Wall */}
      <div
        style={{
          position: 'absolute',
          top: 320,
          right: 100,
          padding: '16px 28px',
          backgroundColor: '#090d16',
          border: '6px solid #334155',
          borderRadius: 16,
          fontFamily: 'monospace',
          fontSize: 44,
          fontWeight: 900,
          color: lighting === 'cozy' ? '#38bdf8' : '#ef4444',
          letterSpacing: 4,
          boxShadow:
            lighting === 'cozy'
              ? '0 0 24px rgba(56,189,248,0.4)'
              : '0 0 24px rgba(239,68,68,0.4)',
        }}
      >
        02:47
      </div>

      {/* Floor & Bed */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 520,
          backgroundColor: lighting === 'cozy' ? '#2e1f4d' : '#111827',
          borderTop: '8px solid #1e293b',
        }}
      />

      {/* Bed Headboard & Mattress */}
      <div
        style={{
          position: 'absolute',
          left: 60,
          bottom: 240,
          width: 480,
          height: 220,
          backgroundColor: '#334155',
          borderRadius: '28px 28px 0 0',
          border: '8px solid #0f172a',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 40,
          bottom: 160,
          width: 560,
          height: 150,
          backgroundColor: lighting === 'cozy' ? '#6366f1' : '#3b4b63',
          borderRadius: 24,
          border: '8px solid #0f172a',
        }}
      />
      {/* Pillow */}
      <div
        style={{
          position: 'absolute',
          left: 90,
          bottom: 280,
          width: 170,
          height: 70,
          backgroundColor: '#e2e8f0',
          borderRadius: 30,
          border: '6px solid #0f172a',
          transform: `rotate(${interpolate(Math.sin(frame * 0.05), [-1, 1], [-2, 2])}deg)`,
        }}
      />
    </AbsoluteFill>
  );
};
