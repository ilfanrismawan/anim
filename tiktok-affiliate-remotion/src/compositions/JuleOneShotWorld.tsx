import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { RiggedPuppet2D } from '../components/RiggedPuppet2D';

export interface CameraKeyframe {
  sec: number;
  x: number;
  y: number;
  zoom: number;
}

export interface JuleCue {
  id: string;
  startSec: number;
  endSec: number;
  text: string;
  audioFile: string;
}

export interface JuleEpisodeConfig extends Record<string, unknown> {
  fps: number;
  durationSec: number;
  cues: JuleCue[];
  cameraKeyframes: CameraKeyframe[];
}

/**
 * Continuous One-Shot (Adolescence-style) 2D World
 * 8 connected zones across a single 8640x1920 horizontal stage with zero hard cuts.
 */
export const JuleOneShotWorld: React.FC<{ episode: JuleEpisodeConfig }> = ({
  episode,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  // Interpolate continuous one-shot camera across all keyframes
  const kfSecs = episode.cameraKeyframes.map((k) => k.sec);
  const camX = interpolate(
    currentSec,
    kfSecs,
    episode.cameraKeyframes.map((k) => k.x),
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.inOut(Easing.cubic),
    }
  );
  const camY = interpolate(
    currentSec,
    kfSecs,
    episode.cameraKeyframes.map((k) => k.y),
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.inOut(Easing.cubic),
    }
  );
  const camZoom = interpolate(
    currentSec,
    kfSecs,
    episode.cameraKeyframes.map((k) => k.zoom),
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.inOut(Easing.cubic),
    }
  );

  const activeCue =
    episode.cues.find(
      (c) => currentSec >= c.startSec && currentSec < c.endSec
    ) ?? episode.cues[episode.cues.length - 1];

  const ajebFlash = frame % 12 < 6;
  const smongkoPulse = 0.65 + Math.sin(frame * 0.35) * 0.35;

  return (
    <AbsoluteFill style={{ backgroundColor: '#12101c', overflow: 'hidden' }}>
      {/* CONTINUOUS ONE-SHOT CAMERA VIEWPORT */}
      <div
        style={{
          position: 'absolute',
          width: 8640,
          height: 1920,
          transform: `translate(${540 - camX * camZoom}px, ${
            960 - camY * camZoom
          }px) scale(${camZoom})`,
          transformOrigin: '0 0',
        }}
      >
        {/* Continuous Floor & Wall Strip */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(90deg, #1f1d2e 0%, #26233a 25%, #181424 50%, #2a1f3d 75%, #1c192b 100%)',
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: 1320,
            bottom: 0,
            backgroundColor: '#2b273d',
            borderTop: '8px solid #12101c',
          }}
        />

        {/* ============================================================
            ZONE 1 (x: 0..1080): Scroll TikTok sambil nyemilin Ban Stum
           ============================================================ */}
        <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920 }}>
          {/* Giant Ban Stum with Bite Marks */}
          <svg width="420" height="420" viewBox="0 0 300 300" style={{ position: 'absolute', left: 560, top: 940 }}>
            <circle cx="150" cy="150" r="125" fill="#1e293b" stroke="#09090b" strokeWidth="10" />
            <circle cx="150" cy="150" r="65" fill="#64748b" stroke="#09090b" strokeWidth="8" />
            <circle cx="150" cy="150" r="24" fill="#1e293b" />
            {/* Bite mark */}
            <circle cx="48" cy="110" r="32" fill="#1f1d2e" />
            <circle cx="58" cy="146" r="26" fill="#1f1d2e" />
          </svg>
          <div
            style={{
              position: 'absolute',
              left: 635,
              top: 865,
              backgroundColor: '#f2cc8f',
              color: '#191724',
              border: '4px solid #191724',
              borderRadius: 12,
              padding: '8px 18px',
              fontFamily: 'system-ui, sans-serif',
              fontWeight: 900,
              fontSize: 28,
            }}
          >
            BAN STUM (DIGIGIT)
          </div>

          <RiggedPuppet2D
            pose="scrolling-phone"
            gender="female"
            shirtColor="#eb6f92"
            x={360}
            y={1350}
            scale={1.45}
          />
        </div>

        {/* ============================================================
            ZONE 2 (x: 1080..2160): Transformasi Perangkat Canggih Iron-Man
           ============================================================ */}
        <div style={{ position: 'absolute', left: 1080, top: 0, width: 1080, height: 1920 }}>
          {/* Holographic HUD Rings */}
          <svg width="640" height="640" viewBox="0 0 400 400" style={{ position: 'absolute', left: 220, top: 560 }}>
            <circle
              cx="200"
              cy="200"
              r="170"
              fill="none"
              stroke="#38bdf8"
              strokeWidth="4"
              strokeDasharray="24 14"
              transform={`rotate(${frame * 1.5} 200 200)`}
            />
            <circle
              cx="200"
              cy="200"
              r="130"
              fill="none"
              stroke="#facc15"
              strokeWidth="4"
              strokeDasharray="16 10"
              transform={`rotate(${-frame * 2} 200 200)`}
            />
          </svg>
          <RiggedPuppet2D
            pose="talking-point"
            gender="female"
            ironManArmor={true}
            x={540}
            y={1350}
            scale={1.5}
          />
        </div>

        {/* ============================================================
            ZONE 3 (x: 2160..3240): "Seorang lelaki bernama Jule" (Cewek!)
            + Tidur jari nempel di Ban Stum
           ============================================================ */}
        <div style={{ position: 'absolute', left: 2160, top: 0, width: 1080, height: 1920 }}>
          {/* Name Tag Joke */}
          <div
            style={{
              position: 'absolute',
              left: 160,
              top: 520,
              backgroundColor: '#f5ebe0',
              color: '#191724',
              border: '5px solid #191724',
              borderRadius: 16,
              padding: '12px 24px',
              fontFamily: 'system-ui, sans-serif',
              fontWeight: 900,
              fontSize: 30,
              boxShadow: '6px 6px 0px #191724',
            }}
          >
            NAMA: JULE (KATANYA LAKI-LAKI)
          </div>

          {/* Bed */}
          <div
            style={{
              position: 'absolute',
              left: 120,
              top: 1120,
              width: 560,
              height: 220,
              backgroundColor: '#3d5a80',
              border: '8px solid #191724',
              borderRadius: 28,
            }}
          />
          {/* Jule Sleeping (Female Puppet rotated horizontally on bed) */}
          <RiggedPuppet2D
            pose="idle-worried"
            gender="female"
            eyeMode="closed"
            shirtColor="#eb6f92"
            x={640}
            y={1170}
            scale={1.15}
            rotationDeg={-86}
          />
          {/* Ban Stum stuck to Jule's finger */}
          <svg width="260" height="260" viewBox="0 0 200 200" style={{ position: 'absolute', left: 680, top: 1040 }}>
            <circle cx="100" cy="100" r="85" fill="#1e293b" stroke="#09090b" strokeWidth="8" />
            <circle cx="100" cy="100" r="40" fill="#64748b" stroke="#09090b" strokeWidth="6" />
          </svg>
        </div>

        {/* ============================================================
            ZONE 4 (x: 3240..4320): 00:00 Pusar Pink Kecoklatan + Pak Wowo Speaker Mesjid
           ============================================================ */}
        <div style={{ position: 'absolute', left: 3240, top: 0, width: 1080, height: 1920 }}>
          {/* Midnight Clock */}
          <div
            style={{
              position: 'absolute',
              left: 140,
              top: 420,
              backgroundColor: '#09090b',
              border: '6px solid #f2cc8f',
              borderRadius: 16,
              padding: '12px 26px',
              fontFamily: 'monospace',
              fontSize: 44,
              fontWeight: 900,
              color: '#f472b6',
            }}
          >
            00:00
          </div>

          <RiggedPuppet2D
            pose="shocked"
            gender="female"
            shirtColor="#eb6f92"
            bellyGlowColor="#c06c84"
            x={420}
            y={1350}
            scale={1.55}
          />

          {/* Pak Wowo & Speaker Mesjid Bubble from Belly */}
          <div
            style={{
              position: 'absolute',
              left: 590,
              top: 720,
              width: 390,
              backgroundColor: '#f5ebe0',
              border: '6px solid #191724',
              borderRadius: 28,
              padding: 22,
              boxShadow: '10px 10px 0px #191724',
            }}
          >
            <div style={{ fontFamily: 'system-ui, sans-serif', fontWeight: 900, fontSize: 26, color: '#78350f' }}>
              📢 SUARA PAK WOWO:
            </div>
            <div style={{ fontFamily: 'system-ui, sans-serif', fontWeight: 800, fontSize: 28, color: '#191724', marginTop: 8 }}>
              &ldquo;Tolong, belikan saya speaker mesjid.&rdquo;
            </div>
            {/* Mosque Horn Speaker SVG */}
            <svg width="160" height="100" viewBox="0 0 160 100" style={{ marginTop: 10 }}>
              <polygon points="30,45 120,15 120,85 30,55" fill="#94a3b8" stroke="#191724" strokeWidth="5" />
              <ellipse cx="120" cy="50" rx="12" ry="35" fill="#475569" stroke="#191724" strokeWidth="5" />
            </svg>
          </div>
        </div>

        {/* ============================================================
            ZONE 5 (x: 4320..5400): Energi Kosmik -> Otak Jadi Godzilla Jilid 2 di 7 Benua
           ============================================================ */}
        <div style={{ position: 'absolute', left: 4320, top: 0, width: 1080, height: 1920 }}>
          {/* Cosmic Lightning Beams */}
          <svg width="1080" height="900" viewBox="0 0 1080 900" style={{ position: 'absolute', top: 0, left: 0 }}>
            <path d="M 240 0 L 380 340 L 310 340 L 460 660" fill="none" stroke="#c084fc" strokeWidth="14" strokeLinecap="round" />
            <path d="M 840 0 L 690 320 L 760 320 L 600 660" fill="none" stroke="#facc15" strokeWidth="14" strokeLinecap="round" />
          </svg>

          {/* 7-Continent Globe + Brain Godzilla Jilid 2 */}
          <svg width="620" height="620" viewBox="0 0 400 400" style={{ position: 'absolute', left: 230, top: 690 }}>
            {/* Globe */}
            <circle cx="200" cy="250" r="120" fill="#2563eb" stroke="#191724" strokeWidth="8" />
            <path d="M 130 200 Q 170 180 190 220 T 150 280 Z" fill="#22c55e" stroke="#191724" strokeWidth="4" />
            <path d="M 220 190 Q 270 195 280 245 T 230 290 Z" fill="#22c55e" stroke="#191724" strokeWidth="4" />
            {/* Godzilla Jilid 2 Silhouette stomping */}
            <path
              d="M 165 160 L 185 85 L 225 75 L 235 105 L 210 115 L 225 165 L 255 185 L 155 185 Z"
              fill="#15803d"
              stroke="#191724"
              strokeWidth="6"
            />
            {/* Dorsal spikes */}
            <polygon points="180,105 162,98 175,120" fill="#a855f7" />
            <polygon points="172,125 152,120 168,142" fill="#a855f7" />
            <text x="200" y="50" textAnchor="middle" fontSize="24" fontWeight="900" fill="#facc15">
              GODZILLA JILID 2 (7 BENUA)
            </text>
          </svg>
        </div>

        {/* ============================================================
            ZONE 6 (x: 5400..6480): Terkapar Menyala Abangku Smongko + Mata Lampu Sein Motor
           ============================================================ */}
        <div style={{ position: 'absolute', left: 5400, top: 0, width: 1080, height: 1920 }}>
          {/* Fiery Smongko Glow */}
          <div
            style={{
              position: 'absolute',
              left: 160,
              top: 820,
              width: 760,
              height: 460,
              borderRadius: '50%',
              background: `radial-gradient(circle, rgba(249,115,22,${smongkoPulse}) 0%, rgba(239,68,68,0.2) 55%, transparent 75%)`,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: 240,
              top: 660,
              backgroundColor: '#f97316',
              color: '#191724',
              border: '5px solid #191724',
              borderRadius: 16,
              padding: '10px 24px',
              fontFamily: 'system-ui, sans-serif',
              fontWeight: 900,
              fontSize: 32,
            }}
          >
            🔥 MENYALA ABANGKU SMONGKO!
          </div>

          <RiggedPuppet2D
            pose="shocked"
            gender="female"
            eyeMode="turn-signal"
            shirtColor="#fb923c"
            x={780}
            y={1210}
            scale={1.35}
            rotationDeg={-90}
          />
        </div>

        {/* ============================================================
            ZONE 7 (x: 6480..7560): Avatar Aang + Pemerintah + Markondah + Ajeb2 + Sertifikat Orowodol
           ============================================================ */}
        <div style={{ position: 'absolute', left: 6480, top: 0, width: 1080, height: 1920 }}>
          {/* Avatar Aang */}
          <RiggedPuppet2D
            pose="talking-point"
            avatarArrows={true}
            shirtColor="#f59e0b"
            pantsColor="#b45309"
            x={260}
            y={1250}
            scale={1.25}
          />
          {/* Pemerintah Setempat (Peci) */}
          <RiggedPuppet2D
            pose="shocked"
            hasPeci={true}
            hasMustache={true}
            shirtColor="#475569"
            pantsColor="#1e293b"
            x={800}
            y={1250}
            scale={1.25}
          />

          {/* Markondah Cable */}
          <div
            style={{
              position: 'absolute',
              left: 330,
              top: 1080,
              width: 420,
              height: 22,
              backgroundColor: '#eb6f92',
              border: '4px solid #191724',
              borderRadius: 12,
              textAlign: 'center',
              fontFamily: 'monospace',
              fontWeight: 900,
              fontSize: 16,
              color: '#191724',
            }}
          >
            KABEL MARKONDAH (PUTUS!)
          </div>

          {/* Underground Ajeb-Ajeb Disco Floor */}
          <div
            style={{
              position: 'absolute',
              left: 80,
              top: 1360,
              width: 920,
              height: 300,
              backgroundColor: ajebFlash ? '#4c1d95' : '#831843',
              border: '6px solid #facc15',
              borderRadius: 24,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-around',
              padding: '0 40px',
            }}
          >
            <div style={{ fontFamily: 'system-ui, sans-serif', fontWeight: 900, fontSize: 32, color: '#facc15' }}>
              🔊 ALIRAN BAWAH TANAH AJEB-AJEB
            </div>
          </div>

          {/* Sertifikat Resmi Orowodol */}
          <div
            style={{
              position: 'absolute',
              left: 290,
              top: 490,
              width: 500,
              backgroundColor: '#fef3c7',
              border: '6px solid #191724',
              borderRadius: 18,
              padding: 18,
              textAlign: 'center',
              boxShadow: '8px 8px 0px #191724',
            }}
          >
            <div style={{ fontFamily: 'system-ui, sans-serif', fontWeight: 900, fontSize: 26, color: '#991b1b' }}>
              📜 SERTIFIKAT RESMI OROWODOL
            </div>
            <div style={{ fontFamily: 'system-ui, sans-serif', fontWeight: 800, fontSize: 22, color: '#191724', marginTop: 6 }}>
              Disahkan oleh: PAK WOWO
            </div>
          </div>
        </div>

        {/* ============================================================
            ZONE 8 (x: 7560..8640): Rumah Duka, BPJS ❌, Indihome ✅
           ============================================================ */}
        <div style={{ position: 'absolute', left: 7560, top: 0, width: 1080, height: 1920 }}>
          {/* Rumah Duka Sign */}
          <div
            style={{
              position: 'absolute',
              left: 160,
              top: 520,
              backgroundColor: '#e2e8f0',
              border: '6px solid #191724',
              borderRadius: 18,
              padding: '14px 28px',
              fontFamily: 'system-ui, sans-serif',
              fontWeight: 900,
              fontSize: 32,
              color: '#191724',
            }}
          >
            🏥 RUMAH DUKA (DITOLAK)
          </div>

          {/* BPJS Crossed Out vs INDIHOME */}
          <div
            style={{
              position: 'absolute',
              left: 150,
              top: 720,
              display: 'flex',
              gap: 32,
            }}
          >
            <div
              style={{
                backgroundColor: '#fee2e2',
                border: '6px solid #dc2626',
                borderRadius: 20,
                padding: '18px 28px',
                fontFamily: 'system-ui, sans-serif',
                fontWeight: 900,
                fontSize: 32,
                color: '#991b1b',
              }}
            >
              ❌ BPJS
            </div>
            <div
              style={{
                backgroundColor: '#fef2f2',
                border: '6px solid #16a34a',
                borderRadius: 20,
                padding: '18px 28px',
                fontFamily: 'system-ui, sans-serif',
                fontWeight: 900,
                fontSize: 32,
                color: '#166534',
              }}
            >
              ✅ INDIHOME
            </div>
          </div>

          <RiggedPuppet2D
            pose="idle-worried"
            gender="female"
            shirtColor="#eb6f92"
            x={360}
            y={1350}
            scale={1.35}
          />
          <RiggedPuppet2D
            pose="talking-point"
            shirtColor="#dc2626"
            hasMustache={true}
            x={730}
            y={1350}
            scale={1.35}
          />
        </div>
      </div>

      {/* CLEAN DEADPAN SUBTITLES */}
      <div
        style={{
          position: 'absolute',
          bottom: 185,
          left: 60,
          right: 60,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontSize: 42,
            fontWeight: 900,
            color: '#f5ebe0',
            textAlign: 'center',
            lineHeight: 1.25,
            WebkitTextStroke: '3px #191724',
            textShadow: '0px 6px 14px rgba(0,0,0,0.85)',
          }}
        >
          {activeCue.text}
        </div>
      </div>

      {/* AUDIO: BGM + VO + SCRIPT-SYNCED SFX */}
      <Audio src={staticFile('audio-jule/bgm-jule.mp3')} volume={0.16} loop />
      {episode.cues.map((cue) => (
        <Sequence key={`vo-${cue.id}`} from={Math.floor(cue.startSec * fps)}>
          <Audio src={staticFile(cue.audioFile)} volume={1} />
        </Sequence>
      ))}
      <Sequence from={Math.floor(4.8 * fps)}>
        <Audio src={staticFile('audio-jule/sfx-cosmic.mp3')} volume={0.55} />
      </Sequence>
      <Sequence from={Math.floor(58.0 * fps)}>
        <Audio src={staticFile('audio-jule/sfx-sein.mp3')} volume={0.65} />
      </Sequence>
      <Sequence from={Math.floor(76.0 * fps)}>
        <Audio src={staticFile('audio-jule/sfx-ajeb.mp3')} volume={0.45} />
      </Sequence>
    </AbsoluteFill>
  );
};
