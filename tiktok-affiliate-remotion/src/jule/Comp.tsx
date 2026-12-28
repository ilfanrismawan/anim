import React, { useCallback } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { drawFrame } from './scenes';
import { D } from './kit';

export const JULE_FRAMES = Math.round(D * 60);
const Cv: React.FC<{ t: number; k?: number }> = ({ t, k = 1 }) => {
  const ref = useCallback((el: HTMLCanvasElement | null) => {
    const c = el?.getContext('2d');
    if (!c) return;
    c.setTransform(k, 0, 0, k, 0, 0);
    drawFrame(c, t);
  }, [t, k]);
  return <canvas ref={ref} width={1080 * k} height={1920 * k} />;
};
/** Video utama: satu take tanpa cut */
export const JuleOneTake: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return <AbsoluteFill><Cv t={f / fps} /></AbsoluteFill>;
};
/** Lembar kontak untuk cek cepat: --props='{"times":[0,1,2],"cols":8}' */
export const JuleSheet: React.FC<{ times: number[]; cols: number }> = ({ times, cols }) => {
  const W = 2000 / cols;
  return (
    <AbsoluteFill style={{ background: '#fff', display: 'grid', gridTemplateColumns: `repeat(${cols},${W}px)`, alignContent: 'start' }}>
      {times.map((t) => (
        <div key={t} style={{ position: 'relative', height: (W * 16) / 9 }}>
          <Cv t={t} k={W / 1080} />
          <div style={{ position: 'absolute', left: 4, top: 4, font: 'bold 20px Arial', color: '#fff', background: '#000' }}>{t.toFixed(2)}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};
