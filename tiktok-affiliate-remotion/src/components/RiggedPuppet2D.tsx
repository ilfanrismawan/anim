import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';

export type PuppetPose =
  | 'idle-worried'
  | 'talking-point'
  | 'shocked'
  | 'walking'
  | 'holding-product'
  | 'chill'
  | 'scrolling-phone'
  | 'ajeb-ajeb';

export interface RiggedPuppet2DProps {
  pose?: PuppetPose;
  gender?: 'male' | 'female';
  eyeMode?: 'normal' | 'turn-signal' | 'closed';
  bellyGlowColor?: string;
  ironManArmor?: boolean;
  avatarArrows?: boolean;
  hasPeci?: boolean;
  shirtColor?: string;
  pantsColor?: string;
  skinColor?: string;
  hairColor?: string;
  hasMustache?: boolean;
  hasGlasses?: boolean;
  scale?: number;
  x?: number;
  y?: number;
  flipX?: boolean;
  rotationDeg?: number;
}

/**
 * Original Comic-Editorial 2D Rigged Puppet
 * Supports male/female styling (for Jule joke), turn-signal eyes, Iron-Man armor,
 * belly glow, Avatar arrows, peci, and dynamic poses.
 */
export const RiggedPuppet2D: React.FC<RiggedPuppet2DProps> = ({
  pose = 'idle-worried',
  gender = 'male',
  eyeMode = 'normal',
  bellyGlowColor,
  ironManArmor = false,
  avatarArrows = false,
  hasPeci = false,
  shirtColor = '#e07a5f',
  pantsColor = '#2b2d42',
  skinColor = '#f4c095',
  hairColor = '#1f1d2b',
  hasMustache = false,
  hasGlasses = false,
  scale = 1,
  x = 540,
  y = 1120,
  flipX = false,
  rotationDeg = 0,
}) => {
  const frame = useCurrentFrame();

  const breath = pose === 'ajeb-ajeb' ? Math.sin(frame * 0.45) * 10 : Math.sin(frame * 0.1) * 3;
  const blink = frame % 115 > 109;
  const seinOn = frame % 28 < 14;

  // Joint angles per pose
  let leftUpperArm = 22;
  let leftForearm = -42;
  let rightUpperArm = -22;
  let rightForearm = 42;
  let leftThigh = 5;
  let leftShin = -6;
  let rightThigh = -5;
  let rightShin = 6;
  let headTilt = Math.sin(frame * 0.06) * 2;

  if (pose === 'talking-point') {
    leftUpperArm = 16 + Math.sin(frame * 0.15) * 6;
    leftForearm = -18;
    rightUpperArm = -112 + Math.sin(frame * 0.25) * 14;
    rightForearm = 60 + Math.cos(frame * 0.25) * 12;
    headTilt = Math.sin(frame * 0.2) * 4;
  } else if (pose === 'shocked') {
    leftUpperArm = 138 + Math.sin(frame * 0.8) * 10;
    leftForearm = 16;
    rightUpperArm = -138 - Math.sin(frame * 0.8) * 10;
    rightForearm = -16;
    headTilt = Math.sin(frame * 0.9) * 4;
  } else if (pose === 'walking') {
    const stride = Math.sin(frame * 0.22);
    leftThigh = stride * 24;
    leftShin = Math.max(0, -stride * 22);
    rightThigh = -stride * 24;
    rightShin = Math.max(0, stride * 22);
    leftUpperArm = -stride * 26;
    rightUpperArm = stride * 26;
  } else if (pose === 'holding-product') {
    leftUpperArm = 18;
    leftForearm = -24;
    rightUpperArm = -96;
    rightForearm = -32;
  } else if (pose === 'scrolling-phone') {
    leftUpperArm = 38;
    leftForearm = -75;
    rightUpperArm = -42;
    rightForearm = 85 + Math.sin(frame * 0.35) * 8;
    headTilt = 8;
  } else if (pose === 'ajeb-ajeb') {
    leftUpperArm = 125 + Math.sin(frame * 0.45) * 25;
    leftForearm = -45;
    rightUpperArm = -125 - Math.cos(frame * 0.45) * 25;
    rightForearm = 45;
    headTilt = Math.sin(frame * 0.45) * 10;
  } else if (pose === 'chill') {
    leftUpperArm = 14;
    leftForearm = -15;
    rightUpperArm = -14;
    rightForearm = 15;
    headTilt = Math.sin(frame * 0.08) * 3;
  }

  const isTalking = pose === 'talking-point' && frame % 14 < 7;
  const activeShirt = ironManArmor ? '#b91c1c' : shirtColor;
  const activePants = ironManArmor ? '#991b1b' : pantsColor;

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -100%) rotate(${rotationDeg}deg) scale(${
          flipX ? -scale : scale
        }, ${scale})`,
        transformOrigin: 'bottom center',
        pointerEvents: 'none',
      }}
    >
      <svg width="360" height="500" viewBox="0 0 360 500">
        {/* Floor Shadow */}
        {rotationDeg === 0 && (
          <ellipse
            cx="180"
            cy="474"
            rx="86"
            ry="15"
            fill="rgba(16, 14, 24, 0.42)"
          />
        )}

        {/* Female Back Long Hair */}
        {gender === 'female' && (
          <path
            d="M 118 96 C 98 150, 100 225, 118 258 L 242 258 C 260 225, 262 150, 242 96 Z"
            fill={hairColor}
            stroke="#191724"
            strokeWidth="5"
          />
        )}

        {/* LEFT LEG */}
        <g transform={`translate(150, 326) rotate(${leftThigh})`}>
          <rect
            x="-17"
            y="0"
            width="34"
            height="82"
            rx="14"
            fill={activePants}
            stroke="#191724"
            strokeWidth="5"
          />
          <g transform={`translate(0, 70) rotate(${leftShin})`}>
            <rect
              x="-15"
              y="0"
              width="30"
              height="76"
              rx="14"
              fill={activePants}
              stroke="#191724"
              strokeWidth="5"
            />
            <rect x="-26" y="64" width="40" height="20" rx="10" fill={ironManArmor ? '#facc15' : '#f5ebe0'} stroke="#191724" strokeWidth="4.5" />
          </g>
        </g>

        {/* RIGHT LEG */}
        <g transform={`translate(210, 326) rotate(${rightThigh})`}>
          <rect
            x="-17"
            y="0"
            width="34"
            height="82"
            rx="14"
            fill={activePants}
            stroke="#191724"
            strokeWidth="5"
          />
          <g transform={`translate(0, 70) rotate(${rightShin})`}>
            <rect
              x="-15"
              y="0"
              width="30"
              height="76"
              rx="14"
              fill={activePants}
              stroke="#191724"
              strokeWidth="5"
            />
            <rect x="-14" y="64" width="40" height="20" rx="10" fill={ironManArmor ? '#facc15' : '#f5ebe0'} stroke="#191724" strokeWidth="4.5" />
          </g>
        </g>

        {/* TORSO + UPPER BODY */}
        <g transform={`translate(0, ${breath})`}>
          <path
            d="M 126 196 C 126 174, 234 174, 234 196 L 240 332 C 240 348, 120 348, 120 332 Z"
            fill={activeShirt}
            stroke="#191724"
            strokeWidth="5"
            strokeLinejoin="round"
          />

          {/* Iron-Man Arc Reactor */}
          {ironManArmor ? (
            <g>
              <polygon points="180,256 156,216 204,216" fill="#38bdf8" stroke="#facc15" strokeWidth="5" />
              <circle cx="180" cy="232" r="14" fill="#e0f2fe" />
              <path d="M 134 268 L 226 268 L 220 322 L 140 322 Z" fill="#facc15" stroke="#191724" strokeWidth="4" />
            </g>
          ) : (
            <>
              <path
                d="M 146 286 L 214 286 L 220 322 L 140 322 Z"
                fill="rgba(0,0,0,0.12)"
                stroke="#191724"
                strokeWidth="3.5"
                strokeLinejoin="round"
              />
              <line x1="168" y1="184" x2="165" y2="230" stroke="#f5ebe0" strokeWidth="4" strokeLinecap="round" />
              <line x1="192" y1="184" x2="195" y2="230" stroke="#f5ebe0" strokeWidth="4" strokeLinecap="round" />
            </>
          )}

          {/* Belly / Pusar Glow (Pink Kecoklatan) */}
          {bellyGlowColor && (
            <g>
              <circle
                cx="180"
                cy="304"
                r={36 + Math.sin(frame * 0.25) * 8}
                fill={bellyGlowColor}
                opacity="0.65"
              />
              <circle
                cx="180"
                cy="304"
                r="14"
                fill="#f9a8d4"
                stroke="#78350f"
                strokeWidth="4"
              />
            </g>
          )}

          {/* LEFT ARM */}
          <g transform={`translate(124, 198) rotate(${leftUpperArm})`}>
            <rect
              x="-15"
              y="0"
              width="30"
              height="70"
              rx="14"
              fill={activeShirt}
              stroke="#191724"
              strokeWidth="5"
            />
            <g transform={`translate(0, 58) rotate(${leftForearm})`}>
              <rect
                x="-13"
                y="0"
                width="26"
                height="60"
                rx="13"
                fill={ironManArmor ? '#facc15' : activeShirt}
                stroke="#191724"
                strokeWidth="5"
              />
              <circle cx="0" cy="58" r="14" fill={ironManArmor ? '#b91c1c' : skinColor} stroke="#191724" strokeWidth="4" />
            </g>
          </g>

          {/* RIGHT ARM */}
          <g transform={`translate(236, 198) rotate(${rightUpperArm})`}>
            <rect
              x="-15"
              y="0"
              width="30"
              height="70"
              rx="14"
              fill={activeShirt}
              stroke="#191724"
              strokeWidth="5"
            />
            <g transform={`translate(0, 58) rotate(${rightForearm})`}>
              <rect
                x="-13"
                y="0"
                width="26"
                height="60"
                rx="13"
                fill={ironManArmor ? '#facc15' : activeShirt}
                stroke="#191724"
                strokeWidth="5"
              />
              <circle cx="0" cy="58" r="14" fill={ironManArmor ? '#b91c1c' : skinColor} stroke="#191724" strokeWidth="4" />
              {pose === 'scrolling-phone' && (
                <g transform="translate(-26, 42) rotate(12)">
                  <rect x="0" y="0" width="38" height="64" rx="8" fill="#191724" stroke="#f5ebe0" strokeWidth="3" />
                  <rect x="5" y="7" width="28" height="46" rx="4" fill="#38bdf8" />
                </g>
              )}
              {pose === 'holding-product' && (
                <g transform="translate(-24, 40) rotate(90)">
                  <circle cx="24" cy="24" r="34" fill="rgba(242, 204, 143, 0.35)" />
                  <circle cx="24" cy="24" r="22" fill="#81b29a" stroke="#191724" strokeWidth="4" />
                  <rect x="8" y="42" width="32" height="14" rx="6" fill="#2b2d42" stroke="#191724" strokeWidth="4" />
                </g>
              )}
            </g>
          </g>

          {/* NECK */}
          <rect
            x="166"
            y="148"
            width="28"
            height="34"
            rx="12"
            fill={skinColor}
            stroke="#191724"
            strokeWidth="5"
          />

          {/* HEAD */}
          <g transform={`translate(180, 108) rotate(${headTilt})`}>
            <circle cx="-54" cy="6" r="11" fill={skinColor} stroke="#191724" strokeWidth="4" />
            <circle cx="54" cy="6" r="11" fill={skinColor} stroke="#191724" strokeWidth="4" />

            <rect
              x="-52"
              y="-52"
              width="104"
              height="104"
              rx="48"
              fill={skinColor}
              stroke="#191724"
              strokeWidth="5"
            />

            {/* Hair / Avatar Bald Arrow / Peci */}
            {avatarArrows ? (
              <path
                d="M -12 -52 L 12 -52 L 12 -18 L 22 -18 L 0 2 L -22 -18 L -12 -18 Z"
                fill="#38bdf8"
                stroke="#191724"
                strokeWidth="3"
              />
            ) : gender === 'female' ? (
              <>
                <path
                  d="M -54 -6 C -56 -64, 56 -64, 54 -6 C 34 -28, 6 -34, 0 -16 C -10 -32, -36 -28, -54 -6 Z"
                  fill={hairColor}
                  stroke="#191724"
                  strokeWidth="4"
                />
                {/* Cute Hair Ribbon */}
                <circle cx="38" cy="-34" r="11" fill="#eb6f92" stroke="#191724" strokeWidth="3.5" />
                <circle cx="24" cy="-42" r="9" fill="#eb6f92" stroke="#191724" strokeWidth="3.5" />
              </>
            ) : (
              <path
                d="M -52 -12 C -54 -62, 54 -62, 52 -12 C 36 -28, 12 -34, -8 -22 C -26 -30, -40 -24, -52 -12 Z"
                fill={hairColor}
                stroke="#191724"
                strokeWidth="4"
              />
            )}

            {hasPeci && (
              <rect x="-42" y="-66" width="84" height="30" rx="8" fill="#18181b" stroke="#191724" strokeWidth="4" />
            )}

            {/* Eyebrows */}
            {pose === 'shocked' ? (
              <>
                <path d="M -32 -18 Q -20 -26 -8 -18" fill="none" stroke="#191724" strokeWidth="4.5" strokeLinecap="round" />
                <path d="M 8 -18 Q 20 -26 32 -18" fill="none" stroke="#191724" strokeWidth="4.5" strokeLinecap="round" />
              </>
            ) : (
              <>
                <line x1="-30" y1="-16" x2="-10" y2="-16" stroke="#191724" strokeWidth="4.5" strokeLinecap="round" />
                <line x1="10" y1="-16" x2="30" y2="-16" stroke="#191724" strokeWidth="4.5" strokeLinecap="round" />
              </>
            )}

            {/* Eyes */}
            {eyeMode === 'turn-signal' ? (
              /* Motorcycle Turn-Signal Blinking Eyes! */
              <>
                <circle cx="-19" cy="0" r="15" fill={seinOn ? '#f59e0b' : '#451a03'} stroke="#191724" strokeWidth="3.5" />
                <circle cx="19" cy="0" r="15" fill={seinOn ? '#f59e0b' : '#451a03'} stroke="#191724" strokeWidth="3.5" />
                <polygon points="-26,0 -13,-7 -13,7" fill={seinOn ? '#fef08a' : '#78350f'} />
                <polygon points="26,0 13,-7 13,7" fill={seinOn ? '#fef08a' : '#78350f'} />
              </>
            ) : eyeMode === 'closed' || blink ? (
              <>
                <path d="M -28 2 Q -19 9 -10 2" fill="none" stroke="#191724" strokeWidth="4.5" strokeLinecap="round" />
                <path d="M 10 2 Q 19 9 28 2" fill="none" stroke="#191724" strokeWidth="4.5" strokeLinecap="round" />
              </>
            ) : (
              <>
                <circle
                  cx="-19"
                  cy="0"
                  r={pose === 'shocked' ? 13 : 10}
                  fill="#ffffff"
                  stroke="#191724"
                  strokeWidth="3"
                />
                <circle
                  cx="19"
                  cy="0"
                  r={pose === 'shocked' ? 13 : 10}
                  fill="#ffffff"
                  stroke="#191724"
                  strokeWidth="3"
                />
                <circle cx="-18" cy="0" r="4.5" fill="#191724" />
                <circle cx="20" cy="0" r="4.5" fill="#191724" />
                {gender === 'female' && (
                  <>
                    <line x1="-30" y1="-6" x2="-36" y2="-11" stroke="#191724" strokeWidth="3.5" strokeLinecap="round" />
                    <line x1="30" y1="-6" x2="36" y2="-11" stroke="#191724" strokeWidth="3.5" strokeLinecap="round" />
                  </>
                )}
              </>
            )}

            {hasGlasses && (
              <g>
                <rect x="-34" y="-12" width="30" height="24" rx="6" fill="none" stroke="#191724" strokeWidth="3.5" />
                <rect x="4" y="-12" width="30" height="24" rx="6" fill="none" stroke="#191724" strokeWidth="3.5" />
                <line x1="-4" y1="0" x2="4" y2="0" stroke="#191724" strokeWidth="3.5" />
              </g>
            )}

            {hasMustache && (
              <path d="M -16 18 Q 0 12 16 18" fill="none" stroke={hairColor} strokeWidth="7" strokeLinecap="round" />
            )}

            {/* Mouth */}
            {pose === 'shocked' || isTalking ? (
              <ellipse
                cx="0"
                cy="29"
                rx="9"
                ry={interpolate(Math.sin(frame * 0.7), [-1, 1], [5, 10])}
                fill="#7f1d1d"
                stroke="#191724"
                strokeWidth="3.5"
              />
            ) : (
              <line
                x1="-11"
                y1="28"
                x2="11"
                y2="28"
                stroke="#191724"
                strokeWidth="4.5"
                strokeLinecap="round"
              />
            )}
          </g>
        </g>
      </svg>
    </div>
  );
};
