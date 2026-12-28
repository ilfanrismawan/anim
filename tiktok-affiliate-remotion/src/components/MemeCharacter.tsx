import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CharacterMood } from '../types';

interface MemeCharacterProps {
  mood: CharacterMood;
  showProductInHand?: boolean;
}

export const MemeCharacter: React.FC<MemeCharacterProps> = ({
  mood,
  showProductInHand = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const bounce = Math.sin(frame * 0.14) * 6;
  const tremble =
    mood === 'shocked' || mood === 'sweating'
      ? Math.sin(frame * 1.3) * (mood === 'shocked' ? 8 : 4)
      : 0;

  const blinkCycle = frame % 110;
  const isBlinking = blinkCycle > 104 && mood !== 'shocked';

  const productPop = spring({
    frame: showProductInHand ? frame % 300 : 0,
    fps,
    config: { damping: 12, stiffness: 180 },
  });

  const phoneGlow = mood === 'chill' ? 0.8 + Math.sin(frame * 0.2) * 0.2 : 0;

  return (
    <div
      style={{
        position: 'absolute',
        left: 90 + tremble,
        bottom: 240 + bounce,
        width: 400,
        height: 460,
        transformOrigin: 'bottom center',
      }}
    >
      <svg viewBox="0 0 400 460" width="400" height="460">
        {/* Hoodie Body */}
        <path
          d="M 85 440 C 85 300, 125 255, 200 255 C 275 255, 315 300, 315 440 Z"
          fill={mood === 'smug' ? '#4f46e5' : '#334155'}
          stroke="#0f172a"
          strokeWidth="10"
          strokeLinejoin="round"
        />

        {/* Head (Meme Round Blob) */}
        <circle
          cx="200"
          cy="170"
          r="98"
          fill="#fde68a"
          stroke="#0f172a"
          strokeWidth="10"
        />

        {/* Hair / Beanie tuft */}
        <path
          d="M 115 120 C 130 60, 270 60, 285 120 C 250 95, 150 95, 115 120 Z"
          fill="#1e293b"
          stroke="#0f172a"
          strokeWidth="8"
        />

        {/* Eyes */}
        {isBlinking ? (
          <>
            <line x1="142" y1="168" x2="176" y2="168" stroke="#0f172a" strokeWidth="8" strokeLinecap="round" />
            <line x1="224" y1="168" x2="258" y2="168" stroke="#0f172a" strokeWidth="8" strokeLinecap="round" />
          </>
        ) : mood === 'shocked' ? (
          <>
            {/* Giant googly shocked eyes */}
            <circle cx="158" cy="165" r="28" fill="#ffffff" stroke="#0f172a" strokeWidth="7" />
            <circle cx="242" cy="165" r="28" fill="#ffffff" stroke="#0f172a" strokeWidth="7" />
            <circle cx="164" cy="165" r="8" fill="#0f172a" />
            <circle cx="248" cy="165" r="8" fill="#0f172a" />
          </>
        ) : mood === 'smug' ? (
          <>
            {/* Smug half-lid eyes */}
            <circle cx="158" cy="170" r="18" fill="#ffffff" stroke="#0f172a" strokeWidth="6" />
            <circle cx="242" cy="170" r="18" fill="#ffffff" stroke="#0f172a" strokeWidth="6" />
            <circle cx="163" cy="170" r="7" fill="#0f172a" />
            <circle cx="247" cy="170" r="7" fill="#0f172a" />
            <path d="M 134 156 L 184 162" stroke="#0f172a" strokeWidth="8" strokeLinecap="round" />
            <path d="M 216 162 L 266 156" stroke="#0f172a" strokeWidth="8" strokeLinecap="round" />
          </>
        ) : (
          <>
            {/* Normal / Sweating eyes */}
            <circle cx="158" cy="168" r="20" fill="#ffffff" stroke="#0f172a" strokeWidth="6" />
            <circle cx="242" cy="168" r="20" fill="#ffffff" stroke="#0f172a" strokeWidth="6" />
            <circle cx="162" cy="168" r="8" fill="#0f172a" />
            <circle cx="246" cy="168" r="8" fill="#0f172a" />
          </>
        )}

        {/* Mouth */}
        {mood === 'shocked' ? (
          <ellipse
            cx="200"
            cy="222"
            rx="24"
            ry={24 + Math.sin(frame * 0.8) * 5}
            fill="#991b1b"
            stroke="#0f172a"
            strokeWidth="7"
          />
        ) : mood === 'smug' ? (
          <path
            d="M 172 214 Q 204 234 234 206"
            fill="none"
            stroke="#0f172a"
            strokeWidth="8"
            strokeLinecap="round"
          />
        ) : mood === 'sweating' ? (
          <path
            d="M 170 220 Q 185 208 200 220 T 230 220"
            fill="none"
            stroke="#0f172a"
            strokeWidth="7"
            strokeLinecap="round"
          />
        ) : (
          <path
            d="M 178 214 Q 200 226 222 214"
            fill="none"
            stroke="#0f172a"
            strokeWidth="7"
            strokeLinecap="round"
          />
        )}

        {/* Sweat drop */}
        {(mood === 'shocked' || mood === 'sweating') && (
          <path
            d={`M 282 ${112 + (frame % 20)} C 296 ${132 + (frame % 20)}, 296 ${
              152 + (frame % 20)
            }, 282 ${152 + (frame % 20)} C 268 ${152 + (frame % 20)}, 268 ${
              132 + (frame % 20)
            }, 282 ${112 + (frame % 20)} Z`}
            fill="#38bdf8"
            stroke="#0f172a"
            strokeWidth="4"
          />
        )}

        {/* Holding Smartphone when chill */}
        {mood === 'chill' && (
          <g transform="translate(245, 290) rotate(-12)">
            <rect
              x="0"
              y="0"
              width="58"
              height="96"
              rx="10"
              fill="#1e293b"
              stroke="#0f172a"
              strokeWidth="6"
            />
            <rect
              x="6"
              y="10"
              width="46"
              height="74"
              rx="4"
              fill={`rgba(56, 189, 248, ${phoneGlow})`}
            />
          </g>
        )}

        {/* Holding Affiliate Lamp/Product */}
        {showProductInHand && (
          <g
            transform={`translate(265, 240) scale(${interpolate(
              productPop,
              [0, 1],
              [0.85, 1.05]
            )})`}
          >
            {/* Glowing aura */}
            <circle cx="48" cy="48" r="56" fill="rgba(168, 85, 247, 0.35)" />
            {/* Mini Lamp Dome */}
            <circle
              cx="48"
              cy="46"
              r="34"
              fill="#c084fc"
              stroke="#0f172a"
              strokeWidth="6"
            />
            <circle cx="38" cy="36" r="10" fill="#fef08a" opacity="0.85" />
            {/* Lamp Base */}
            <rect
              x="22"
              y="72"
              width="52"
              height="24"
              rx="8"
              fill="#f8fafc"
              stroke="#0f172a"
              strokeWidth="6"
            />
          </g>
        )}
      </svg>
    </div>
  );
};
