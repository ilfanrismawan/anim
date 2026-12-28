import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';

export type AbsurdSceneType =
  | 'bakso'
  | 'gelinding'
  | 'bebek-telur'
  | 'pak-rt-kipas'
  | 'sendal-sayur'
  | 'sendal-bulan'
  | 'ibu-mi'
  | 'kulkas-outro';

interface AbsurdSceneArtProps {
  scene: AbsurdSceneType;
}

export const AbsurdSceneArt: React.FC<AbsurdSceneArtProps> = ({ scene }) => {
  const frame = useCurrentFrame();
  const bob = Math.sin(frame * 0.12) * 10;

  return (
    <div
      style={{
        width: 780,
        height: 780,
        borderRadius: 48,
        border: '10px solid #0f172a',
        backgroundColor:
          scene === 'sendal-bulan'
            ? '#0f172a'
            : scene === 'pak-rt-kipas'
            ? '#450a0a'
            : scene === 'kulkas-outro'
            ? '#1e293b'
            : '#fef3c7',
        boxShadow: '18px 18px 0px #09090b',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        overflow: 'hidden',
        position: 'relative',
      }}
    >
      {scene === 'bakso' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Bed */}
          <rect x="50" y="310" width="400" height="120" rx="24" fill="#6366f1" stroke="#0f172a" strokeWidth="10" />
          <rect x="70" y="275" width="120" height="50" rx="20" fill="#ffffff" stroke="#0f172a" strokeWidth="8" />
          {/* Giant Bakso in bed */}
          <g transform={`translate(250, ${235 + bob * 0.5})`}>
            <circle cx="0" cy="0" r="95" fill="#92400e" stroke="#0f172a" strokeWidth="10" />
            <circle cx="-25" cy="-25" r="14" fill="#b45309" />
            <circle cx="32" cy="-15" r="10" fill="#b45309" />
            <circle cx="10" cy="35" r="12" fill="#78350f" />
            {/* Meme eyes */}
            <circle cx="-28" cy="-10" r="18" fill="#ffffff" stroke="#0f172a" strokeWidth="6" />
            <circle cx="28" cy="-10" r="18" fill="#ffffff" stroke="#0f172a" strokeWidth="6" />
            <circle cx="-26" cy="-10" r="6" fill="#0f172a" />
            <circle cx="30" cy="-10" r="6" fill="#0f172a" />
            <line x1="-20" y1="30" x2="20" y2="30" stroke="#0f172a" strokeWidth="7" strokeLinecap="round" />
          </g>
          {/* Text tag */}
          <text x="250" y="95" textAnchor="middle" fontSize="36" fontWeight="900" fill="#0f172a">
            BANGUN TIDUR = BAKSO
          </text>
        </svg>
      )}

      {scene === 'gelinding' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Smiling Sun */}
          <g transform={`translate(390, 110) rotate(${frame * 1.2})`}>
            <circle cx="0" cy="0" r="60" fill="#facc15" stroke="#0f172a" strokeWidth="8" />
            {[0, 45, 90, 135, 180, 225, 270, 315].map((deg) => (
              <line
                key={deg}
                x1="0"
                y1="-72"
                x2="0"
                y2="-92"
                stroke="#f59e0b"
                strokeWidth="10"
                strokeLinecap="round"
                transform={`rotate(${deg})`}
              />
            ))}
          </g>
          {/* Road */}
          <line x1="20" y1="390" x2="480" y2="310" stroke="#0f172a" strokeWidth="12" />
          {/* Rolling Bakso */}
          <g
            transform={`translate(${120 + ((frame * 3) % 240)}, ${310 - (((frame * 3) % 240) * 0.16)}) rotate(${frame * 8})`}
          >
            <circle cx="0" cy="0" r="64" fill="#92400e" stroke="#0f172a" strokeWidth="9" />
            <circle cx="-18" cy="-14" r="10" fill="#ffffff" stroke="#0f172a" strokeWidth="5" />
            <circle cx="18" cy="-14" r="10" fill="#ffffff" stroke="#0f172a" strokeWidth="5" />
            <circle cx="-18" cy="-14" r="4" fill="#0f172a" />
            <circle cx="18" cy="-14" r="4" fill="#0f172a" />
          </g>
        </svg>
      )}

      {scene === 'bebek-telur' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Flying Duck */}
          <g transform={`translate(220, ${190 + bob})`}>
            {/* Wing */}
            <path
              d={`M -30 -10 Q -80 ${-70 + Math.sin(frame * 0.5) * 35} -10 -40`}
              fill="#ffffff"
              stroke="#0f172a"
              strokeWidth="8"
            />
            <ellipse cx="0" cy="0" rx="85" ry="52" fill="#ffffff" stroke="#0f172a" strokeWidth="9" />
            <circle cx="75" cy="-35" r="36" fill="#ffffff" stroke="#0f172a" strokeWidth="9" />
            {/* Beak */}
            <path d="M 105 -35 L 155 -25 L 105 -12 Z" fill="#f97316" stroke="#0f172a" strokeWidth="7" />
            <circle cx="85" cy="-44" r="7" fill="#0f172a" />
            {/* Telur Dadar held by duck */}
            <g transform="translate(155, 10)">
              <path
                d="M -35 0 C -50 -35, 35 -45, 45 -5 C 60 25, -20 45, -35 0 Z"
                fill="#fef08a"
                stroke="#0f172a"
                strokeWidth="7"
              />
              <circle cx="6" cy="-5" r="16" fill="#f97316" stroke="#0f172a" strokeWidth="5" />
            </g>
          </g>
          <text x="250" y="420" textAnchor="middle" fontSize="34" fontWeight="900" fill="#0f172a">
            TELUR DADAR PAK RT
          </text>
        </svg>
      )}

      {scene === 'pak-rt-kipas' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Calendar RABU */}
          <g transform="translate(335, 55)">
            <rect x="0" y="0" width="120" height="110" rx="14" fill="#ffffff" stroke="#0f172a" strokeWidth="7" />
            <rect x="0" y="0" width="120" height="34" rx="10" fill="#ef4444" stroke="#0f172a" strokeWidth="7" />
            <text x="60" y="84" textAnchor="middle" fontSize="30" fontWeight="900" fill="#0f172a">
              RABU
            </text>
          </g>
          {/* Kipas Angin Pak RT spinning LEFT (counter-clockwise) */}
          <rect x="235" y="290" width="30" height="130" fill="#94a3b8" stroke="#0f172a" strokeWidth="8" />
          <ellipse cx="250" cy="425" rx="85" ry="22" fill="#475569" stroke="#0f172a" strokeWidth="8" />
          <circle cx="250" cy="220" r="115" fill="rgba(255,255,255,0.2)" stroke="#e2e8f0" strokeWidth="8" />
          <g transform={`translate(250, 220) rotate(${-frame * 14})`}>
            {[0, 120, 240].map((deg) => (
              <ellipse
                key={deg}
                cx="0"
                cy="-55"
                rx="26"
                ry="52"
                fill="#38bdf8"
                stroke="#0f172a"
                strokeWidth="7"
                transform={`rotate(${deg})`}
              />
            ))}
            <circle cx="0" cy="0" r="24" fill="#facc15" stroke="#0f172a" strokeWidth="7" />
          </g>
          <text x="250" y="475" textAnchor="middle" fontSize="30" fontWeight="900" fill="#fef08a">
            PAK RT MODE KIPAS (MUTER KIRI)
          </text>
        </svg>
      )}

      {scene === 'sendal-sayur' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Bowl of Sayur Asem */}
          <path d="M 80 260 Q 250 470 420 260 Z" fill="#f8fafc" stroke="#0f172a" strokeWidth="10" />
          <ellipse cx="250" cy="260" rx="170" ry="42" fill="#d97706" stroke="#0f172a" strokeWidth="9" />
          {/* Sendal Jepit sticking out */}
          <g transform={`translate(230, ${210 + bob * 0.4}) rotate(-24)`}>
            <rect x="-40" y="-90" width="80" height="170" rx="38" fill="#3b82f6" stroke="#0f172a" strokeWidth="9" />
            <path d="M -25 -20 L 0 -55 L 25 -20" fill="none" stroke="#facc15" strokeWidth="10" strokeLinecap="round" />
          </g>
          {/* Veggie chunks */}
          <circle cx="170" cy="265" r="14" fill="#22c55e" stroke="#0f172a" strokeWidth="5" />
          <rect x="305" y="252" width="28" height="22" rx="6" fill="#fde047" stroke="#0f172a" strokeWidth="5" />
          <text x="250" y="95" textAnchor="middle" fontSize="34" fontWeight="900" fill="#0f172a">
            SENDAL DI SAYUR ASEM
          </text>
        </svg>
      )}

      {scene === 'sendal-bulan' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Moon surface */}
          <ellipse cx="250" cy="440" rx="280" ry="110" fill="#cbd5e1" stroke="#0f172a" strokeWidth="9" />
          <circle cx="140" cy="400" r="24" fill="#94a3b8" />
          <circle cx="370" cy="410" r="32" fill="#94a3b8" />
          {/* Parkir Sign */}
          <rect x="380" y="180" width="12" height="170" fill="#94a3b8" />
          <rect x="345" y="120" width="82" height="82" rx="12" fill="#2563eb" stroke="#ffffff" strokeWidth="6" />
          <text x="386" y="178" textAnchor="middle" fontSize="54" fontWeight="900" fill="#ffffff">
            P
          </text>
          {/* Bicycle + Sendal riding */}
          <g transform={`translate(${150 + Math.sin(frame * 0.08) * 35}, 270)`}>
            <circle cx="-55" cy="60" r="42" fill="none" stroke="#facc15" strokeWidth="9" />
            <circle cx="65" cy="60" r="42" fill="none" stroke="#facc15" strokeWidth="9" />
            <path d="M -55 60 L 0 15 L 65 60 L 10 60 Z" fill="none" stroke="#ef4444" strokeWidth="9" />
            <rect x="-25" y="-55" width="46" height="82" rx="20" fill="#38bdf8" stroke="#ffffff" strokeWidth="6" transform="rotate(-10)" />
          </g>
        </svg>
      )}

      {scene === 'ibu-mi' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Ibu-ibu komplek */}
          <circle cx="195" cy="155" r="56" fill="#fde68a" stroke="#0f172a" strokeWidth="9" />
          <circle cx="195" cy="92" r="26" fill="#1e293b" stroke="#0f172a" strokeWidth="7" />
          <path d="M 135 370 L 155 215 L 235 215 L 255 370 Z" fill="#ec4899" stroke="#0f172a" strokeWidth="9" />
          <circle cx="178" cy="152" r="7" fill="#0f172a" />
          <circle cx="212" cy="152" r="7" fill="#0f172a" />
          {/* Broom made of Mi Instan */}
          <g transform={`translate(275, 250) rotate(${interpolate(Math.sin(frame * 0.25), [-1, 1], [-18, 18])})`}>
            <line x1="0" y1="-120" x2="0" y2="85" stroke="#92400e" strokeWidth="14" strokeLinecap="round" />
            {/* Mie wave block */}
            <rect x="-42" y="80" width="84" height="58" rx="12" fill="#facc15" stroke="#0f172a" strokeWidth="8" />
            <path d="M -30 98 Q -15 88 0 98 T 30 98" fill="none" stroke="#b45309" strokeWidth="5" />
            <path d="M -30 116 Q -15 106 0 116 T 30 116" fill="none" stroke="#b45309" strokeWidth="5" />
          </g>
          <text x="250" y="450" textAnchor="middle" fontSize="34" fontWeight="900" fill="#0f172a">
            SAPU MI INSTAN
          </text>
        </svg>
      )}

      {scene === 'kulkas-outro' && (
        <svg viewBox="0 0 500 500" width="680" height="680">
          {/* Raindrops */}
          {[90, 170, 340, 420].map((rx, idx) => (
            <line
              key={idx}
              x1={rx}
              y1={(frame * 10 + idx * 70) % 450}
              x2={rx - 10}
              y2={((frame * 10 + idx * 70) % 450) + 32}
              stroke="#38bdf8"
              strokeWidth="7"
              strokeLinecap="round"
            />
          ))}
          {/* Fridge */}
          <g transform={`translate(250, ${265 + bob * 0.4})`}>
            <rect x="-90" y="-145" width="180" height="290" rx="24" fill="#e2e8f0" stroke="#0f172a" strokeWidth="10" />
            <line x1="-90" y1="-35" x2="90" y2="-35" stroke="#0f172a" strokeWidth="8" />
            <rect x="-65" y="-105" width="14" height="45" rx="6" fill="#64748b" />
            <rect x="-65" y="-5" width="14" height="70" rx="6" fill="#64748b" />
          </g>
        </svg>
      )}
    </div>
  );
};
