import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';

export type EditorialBgType =
  | 'bedroom-pillow-outlet'
  | 'bill-spike'
  | 'ops-room'
  | 'cozy-galaxy-room';

interface EditorialSceneBgProps {
  bgType: EditorialBgType;
  headerTitle?: string;
  subLabel?: string;
}

/**
 * Distinct Plum-Indigo & Warm Parchment Editorial Backgrounds
 * Each scene directly illustrates the spoken VO script.
 */
export const EditorialSceneBg: React.FC<EditorialSceneBgProps> = ({
  bgType,
  headerTitle,
  subLabel,
}) => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ overflow: 'hidden', backgroundColor: '#191724' }}>
      {/* SCENE 1: BEDROOM + PILLOW WITH POWER STRIP / STOP KONTAK */}
      {bgType === 'bedroom-pillow-outlet' && (
        <>
          {/* Warm Plum Wall */}
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background: 'linear-gradient(180deg, #26233a 0%, #1f1d2e 65%, #191724 100%)',
            }}
          />
          {/* Window */}
          <div
            style={{
              position: 'absolute',
              top: 250,
              left: 110,
              width: 260,
              height: 310,
              backgroundColor: '#12101c',
              border: '10px solid #403d52',
              borderRadius: 18,
            }}
          >
            <circle cx="200" cy="70" r="32" fill="#f2cc8f" />
          </div>

          {/* Bed + Giant Pillow + Sparking Stop Kontak on top */}
          <div
            style={{
              position: 'absolute',
              bottom: 0,
              left: 0,
              right: 0,
              height: 640,
              backgroundColor: '#2a273f',
              borderTop: '8px solid #191724',
            }}
          />
          {/* Mattress */}
          <div
            style={{
              position: 'absolute',
              bottom: 240,
              left: 90,
              right: 90,
              height: 220,
              backgroundColor: '#3d5a80',
              border: '8px solid #191724',
              borderRadius: 28,
            }}
          />
          {/* Pillow */}
          <div
            style={{
              position: 'absolute',
              bottom: 410,
              left: 160,
              width: 340,
              height: 120,
              backgroundColor: '#f5ebe0',
              border: '8px solid #191724',
              borderRadius: 44,
            }}
          />
          {/* Power Strip (Stop Kontak) sitting dangerously on the pillow */}
          <svg
            width="280"
            height="190"
            viewBox="0 0 280 190"
            style={{ position: 'absolute', bottom: 455, left: 210 }}
          >
            {/* Cord */}
            <path
              d="M 220 110 Q 270 120 265 180"
              fill="none"
              stroke="#191724"
              strokeWidth="12"
              strokeLinecap="round"
            />
            {/* Strip body */}
            <rect
              x="25"
              y="70"
              width="200"
              height="68"
              rx="16"
              fill="#f2cc8f"
              stroke="#191724"
              strokeWidth="7"
            />
            {/* Sockets */}
            {[65, 120, 175].map((cx) => (
              <g key={cx}>
                <circle cx={cx} cy="104" r="18" fill="#191724" />
                <circle cx={cx - 6} cy="104" r="3" fill="#f5ebe0" />
                <circle cx={cx + 6} cy="104" r="3" fill="#f5ebe0" />
              </g>
            ))}
            {/* Cartoon Electric Sparks */}
            {frame % 18 < 10 && (
              <path
                d="M 115 20 L 98 48 L 118 48 L 104 72"
                fill="none"
                stroke="#eb6f92"
                strokeWidth="7"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            )}
          </svg>
        </>
      )}

      {/* SCENE 2: RISING ELECTRICITY BILL / METER SPIKE */}
      {bgType === 'bill-spike' && (
        <AbsoluteFill
          style={{
            backgroundColor: '#191724',
            backgroundImage:
              'linear-gradient(to right, rgba(245,235,224,0.06) 2px, transparent 2px), linear-gradient(to bottom, rgba(245,235,224,0.06) 2px, transparent 2px)',
            backgroundSize: '84px 84px',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <svg width="760" height="760" viewBox="0 0 500 500">
            {/* Paper Bill Card */}
            <rect
              x="75"
              y="60"
              width="350"
              height="380"
              rx="28"
              fill="#f5ebe0"
              stroke="#191724"
              strokeWidth="10"
            />
            <rect x="75" y="60" width="350" height="72" rx="22" fill="#eb6f92" stroke="#191724" strokeWidth="10" />
            <text x="250" y="108" textAnchor="middle" fontSize="28" fontWeight="900" fill="#191724">
              TAGIHAN LISTRIK
            </text>

            {/* Animated Rising Red Bars */}
            {[
              { x: 125, h: 70, color: '#81b29a' },
              { x: 185, h: 110, color: '#f2cc8f' },
              { x: 245, h: 165, color: '#e07a5f' },
              {
                x: 305,
                h: interpolate(Math.sin(frame * 0.25), [-1, 1], [210, 245]),
                color: '#eb6f92',
              },
            ].map((bar, idx) => (
              <rect
                key={idx}
                x={bar.x}
                y={400 - bar.h}
                width="44"
                height={bar.h}
                rx="10"
                fill={bar.color}
                stroke="#191724"
                strokeWidth="6"
              />
            ))}

            {/* Lightning Icon */}
            <path
              d="M 165 170 L 140 212 L 168 212 L 148 250"
              fill="none"
              stroke="#e07a5f"
              strokeWidth="10"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </AbsoluteFill>
      )}

      {/* SCENE 3: OPERATIONS ROOM (SPIKING MONITORS) */}
      {bgType === 'ops-room' && (
        <>
          <div
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              height: 540,
              backgroundColor: '#26233a',
              padding: '185px 36px 0',
              display: 'flex',
              gap: 24,
              justifyContent: 'center',
            }}
          >
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                style={{
                  width: 310,
                  height: 290,
                  backgroundColor: '#191724',
                  border: '6px solid #403d52',
                  borderRadius: 18,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <svg width="240" height="200" viewBox="0 0 240 200">
                  <polyline
                    points={`15,170 85,${110 + Math.sin(frame * 0.14 + i) * 16} 140,${145 - Math.cos(frame * 0.14 + i) * 16} 225,28`}
                    fill="none"
                    stroke={i === 1 ? '#eb6f92' : '#f2cc8f'}
                    strokeWidth="8"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              </div>
            ))}
          </div>
          <div
            style={{
              position: 'absolute',
              top: 540,
              left: 0,
              right: 0,
              height: 750,
              backgroundColor: '#403d52',
            }}
          />
          <div
            style={{
              position: 'absolute',
              top: 1290,
              left: 0,
              right: 0,
              bottom: 0,
              backgroundColor: '#1f1d2e',
            }}
          />
        </>
      )}

      {/* SCENE 4: COZY GALAXY ROOM (AFFILIATE REVEAL) */}
      {bgType === 'cozy-galaxy-room' && (
        <>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background:
                'radial-gradient(circle at 50% 32%, #3d2c5e 0%, #26233a 55%, #191724 100%)',
            }}
          />
          {/* Projected Galaxy Stars */}
          {[
            { top: 280, left: 150, r: 10 },
            { top: 340, left: 840, r: 14 },
            { top: 470, left: 260, r: 8 },
            { top: 510, left: 760, r: 12 },
          ].map((s, idx) => (
            <div
              key={idx}
              style={{
                position: 'absolute',
                top: s.top,
                left: s.left,
                width: s.r * 2,
                height: s.r * 2,
                borderRadius: '50%',
                backgroundColor: idx % 2 === 0 ? '#f2cc8f' : '#81b29a',
                opacity: 0.55 + Math.sin(frame * 0.15 + idx) * 0.35,
              }}
            />
          ))}
          <div
            style={{
              position: 'absolute',
              top: 1290,
              left: 0,
              right: 0,
              bottom: 0,
              backgroundColor: '#26233a',
              borderTop: '8px solid #191724',
            }}
          />
        </>
      )}

      {/* HEADER PILL (Distinct Warm Amber/Plum Comic Tag) */}
      {(headerTitle || subLabel) && (
        <div
          style={{
            position: 'absolute',
            top: 68,
            left: 0,
            right: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 8,
          }}
        >
          {subLabel && (
            <div
              style={{
                fontFamily: 'system-ui, -apple-system, sans-serif',
                fontSize: 22,
                fontWeight: 800,
                color: '#f2cc8f',
                letterSpacing: 3,
              }}
            >
              {subLabel}
            </div>
          )}
          {headerTitle && (
            <div
              style={{
                backgroundColor: '#f2cc8f',
                color: '#191724',
                border: '5px solid #191724',
                padding: '14px 36px',
                borderRadius: 18,
                fontFamily: 'system-ui, -apple-system, sans-serif',
                fontSize: 38,
                fontWeight: 900,
                letterSpacing: 1,
                boxShadow: '8px 8px 0px #191724',
              }}
            >
              {headerTitle}
            </div>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};
