import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { GhostMood } from '../types';

interface MemeGhostProps {
  mood: GhostMood;
}

export const MemeGhost: React.FC<MemeGhostProps> = ({ mood }) => {
  const frame = useCurrentFrame();

  if (mood === 'hidden') return null;

  const floatY = Math.sin(frame * 0.11) * 14;
  const peekOffset = mood === 'peeking' ? 190 : 0;
  const scale = mood === 'peeking' ? 0.85 : 1.05;
  const tilt =
    mood === 'chill'
      ? Math.sin(frame * 0.08) * 4
      : Math.sin(frame * 0.25) * 3;

  return (
    <div
      style={{
        position: 'absolute',
        right: 70 - peekOffset,
        bottom: 270 + floatY,
        width: 340,
        height: 520,
        transform: `scale(${scale}) rotate(${tilt}deg)`,
        transformOrigin: 'center center',
        opacity: mood === 'peeking' ? 0.78 : 1,
      }}
    >
      <svg viewBox="0 0 340 520" width="340" height="520">
        {/* Top Knot (Pocong Tie) */}
        <path
          d="M 155 68 L 130 22 L 175 34 L 205 18 L 185 68 Z"
          fill="#e2e8f0"
          stroke="#0f172a"
          strokeWidth="9"
          strokeLinejoin="round"
        />

        {/* Shroud Body */}
        <path
          d="M 110 130 C 100 65, 240 65, 230 130 L 248 425 C 248 468, 92 468, 92 425 Z"
          fill="#f1f5f9"
          stroke="#0f172a"
          strokeWidth="10"
          strokeLinejoin="round"
        />

        {/* Rope Ties */}
        <path d="M 122 80 Q 170 96 218 80" fill="none" stroke="#64748b" strokeWidth="8" />
        <path d="M 102 250 Q 170 266 238 250" fill="none" stroke="#94a3b8" strokeWidth="8" />
        <path d="M 96 365 Q 170 382 244 365" fill="none" stroke="#94a3b8" strokeWidth="8" />

        {/* Face Opening */}
        <ellipse
          cx="170"
          cy="155"
          rx="48"
          ry="52"
          fill={mood === 'chill' ? '#cbd5e1' : '#334155'}
          stroke="#0f172a"
          strokeWidth="8"
        />

        {/* Eyes */}
        {mood === 'chill' ? (
          /* Cool Meme Sunglasses */
          <g>
            <rect x="122" y="132" width="44" height="24" rx="4" fill="#09090b" stroke="#ffffff" strokeWidth="3" />
            <rect x="174" y="132" width="44" height="24" rx="4" fill="#09090b" stroke="#ffffff" strokeWidth="3" />
            <line x1="166" y1="142" x2="174" y2="142" stroke="#09090b" strokeWidth="6" />
            {/* Glint */}
            <line x1="130" y1="138" x2="142" y2="150" stroke="#ffffff" strokeWidth="4" />
            <line x1="182" y1="138" x2="194" y2="150" stroke="#ffffff" strokeWidth="4" />
          </g>
        ) : (
          /* Spooky Googly Meme Eyes */
          <g>
            <circle cx="148" cy="144" r="14" fill="#ffffff" />
            <circle cx="192" cy="144" r="14" fill="#ffffff" />
            <circle
              cx={146 + interpolate(Math.sin(frame * 0.2), [-1, 1], [-3, 3])}
              cy="144"
              r="6"
              fill={mood === 'spooky' ? '#ef4444' : '#0f172a'}
            />
            <circle
              cx={190 + interpolate(Math.sin(frame * 0.2), [-1, 1], [-3, 3])}
              cy="144"
              r="6"
              fill={mood === 'spooky' ? '#ef4444' : '#0f172a'}
            />
          </g>
        )}

        {/* Mouth */}
        {mood === 'chill' ? (
          <path
            d="M 148 180 Q 170 198 194 176"
            fill="none"
            stroke="#0f172a"
            strokeWidth="7"
            strokeLinecap="round"
          />
        ) : (
          <ellipse cx="170" cy="182" rx="14" ry="12" fill="#0f172a" />
        )}
      </svg>
    </div>
  );
};
