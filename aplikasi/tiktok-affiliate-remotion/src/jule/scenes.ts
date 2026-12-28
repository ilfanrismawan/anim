// @ts-nocheck
// Satu take tanpa cut: kamera masuk/keluar lewat "portal" (layar HP, foto KTP, pusar, corong toa, awan).
import { INK, TAU, w, lineEnd, D, speaking, clamp, mix, E, pr, osc, rnd, noise, kf, at, paint, el, rr, poly, pa, ln, tx, grad, glow, rays, star, heart, flame, waves, tireSlice, wheel, melon, cat, jule, wowo, sarung, brain, kaiju, drumstick, nasiPiring } from './kit';
import { street } from './street';
const M = Math;
export const T = { lab: w('b', 0) - 0.25, kamar2: w('d', 0), perut: w('f', 0) + 1, kosmos: w('h', 0) + 0.1, jalan: w('i', 0) + 0.45, out: lineEnd('l') - 1.0 };
/** Jule-Iron Man lepas landas setelah kalimat Arab ("…wad dajaajah") */
const LIFT = w('x', 4) + 0.1;
const talk = (id, t) => (speaking(id, t) ? 0.25 + 0.75 * M.abs(noise(t * 11)) : 0);

// ---- kamera: [t, cx, cy, lebar, rot?, ease?]
const camAt = (ks, t) => {
  if (t <= ks[0][0]) return ks[0].slice(1, 5);
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) {
    const a = ks[i - 1], b = ks[i], p = (b[5] || E.io)((t - a[0]) / (b[0] - a[0])), W = M.exp(mix(M.log(a[3]), M.log(b[3]), p));
    const q = M.abs(M.log(a[3] / b[3])) > 0.5 ? (a[3] - W) / (a[3] - b[3]) : p;
    return [mix(a[1], b[1], q), mix(a[2], b[2], q), W, mix(a[4] || 0, b[4] || 0, p)];
  }
  return ks[ks.length - 1].slice(1, 5);
};
const PHONE = [470, 1065, 150], KTPF = [300, -1905, 148], NAVEL = [685, 1218, 62], HORN = [800, 610, 100], EARTH = [540, 2330, 150];
const START = [690, 1085, 800];
const CAMS = {
  kamarA: [[0, ...START], [w('a', 4), 720, 1090, 860, 0.012], [w('a', 8) - 0.05, 1010, 1130, 1400], [T.lab - 0.85, 1000, 1130, 1360], [T.lab, ...PHONE, 0, E.in]],
  kamarB: [[T.kamar2, 640, 1090, 620], [w('d', 2), 650, 1085, 900, 0, E.out], [w('d', 5), 800, 1090, 1180], [w('d', 6), 1050, 1120, 700], [w('e', 0), 1050, 1120, 640], [w('e', 3), 780, 1060, 1240], [w('e', 6), 780, 1040, 1180], [w('e', 7), 700, 330, 720], [w('e', 9) + 0.3, 700, 330, 620], [w('e', 11), 690, 1130, 760], [w('e', 17), 688, 1170, 560], [w('y', 0) + 0.12, 330, 1120, 920, 0.06, E.out], [w('y', 1), 300, 1130, 640, -0.05, E.out], [lineEnd('y') + 0.05, 320, 1150, 700, 0], [T.perut - 0.8, 686, 1200, 480], [T.perut, ...NAVEL, 0, E.in]],
  lab: [[T.lab, 540, 560, 900], [w('b', 1), 540, 500, 1080, 0, E.out], [w('b', 3) + 0.5, 540, 480, 900], [w('b', 5), 540, 1500, 1080], [w('b', 8), 540, 1480, 960], [w('b', 13), 540, 1440, 820], [w('b', 14) + 0.25, 540, 1420, 900], [w('x', 0) + 0.1, 520, 1330, 680, 0.025], [w('x', 2), 470, 1380, 600, -0.02], [w('x', 3) + 0.1, 540, 1340, 660, 0.01], [LIFT, 540, 1390, 820, 0], [w('c', 0) + 0.15, 540, -1780, 1300], [w('c', 4), 560, -1800, 1060], [w('c', 5), 640, -1850, 760], [w('c', 7), 520, -1850, 880], [T.kamar2 - 0.5, 470, -1850, 820], [T.kamar2, ...KTPF, 0, E.in]],
  perut: [[T.perut, 540, 900, 1500], [w('f', 4), 540, 960, 1080, 0, E.out], [w('f', 6), 540, 1010, 900], [w('g', 0), 540, 1010, 780], [w('g', 2), 550, 1010, 740], [w('g', 3) + 0.15, 620, 900, 1080, 0.03, E.out], [T.kosmos - 0.75, 650, 880, 1040], [T.kosmos, ...HORN, 0, E.in]],
  kosmos: [[T.kosmos, 540, 1000, 1700, -0.1], [w('h', 4), 540, 1010, 1100, 0, E.out], [w('h', 8), 540, 1000, 1000, 0.05], [w('h', 9), 540, 780, 620], [w('h', 11), 540, 680, 700], [w('h', 13), 540, 560, 1150, 0, E.out], [w('h', 15), 540, 560, 1100], [w('h', 17), 540, 1650, 3300], [lineEnd('h') + 0.05, 540, 1650, 3150], [T.jalan, ...EARTH, 0, E.in]],
  jalan: [[T.jalan, 720, 1000, 1900], [w('i', 2), 800, 1090, 1250, 0, E.out], [w('i', 4), 700, 1170, 1150], [w('i', 7), 700, 1170, 1060], [w('i', 10), 760, 1170, 1000], [w('i', 12), 960, 1500, 430, M.PI / 2], [w('i', 14), 960, 1500, 390, M.PI / 2], [w('i', 16), 960, 1330, 1060, 0], [w('i', 17) + 0.35, 1150, 1180, 1080], [w('j', 0), 2050, 1130, 1060], [w('j', 2), 2060, 1120, 960], [w('j', 3) + 0.3, 2500, 1140, 940], [w('j', 7), 2560, 1140, 980], [w('j', 9), 2900, 1140, 960], [w('j', 12), 2760, 1180, 1080], [w('j', 14), 2760, 1180, 900], [w('j', 16) - 0.1, 3420, 1130, 960], [w('j', 16) + 0.6, 3440, 1130, 900], [w('j', 17) + 0.25, 3500, 2800, 1180], [w('j', 24), 3500, 2790, 1020, 0.03], [w('j', 26), 3500, 2780, 1080, -0.03], [w('j', 28) + 0.5, 3500, 2770, 720], [w('j', 31), 3560, 2770, 760], [w('j', 32) + 0.12, 4420, 2780, 1000], [w('j', 35), 4420, 2780, 940], [w('j', 37) + 0.1, 4500, 2800, 1160], [w('k', 1), 4450, 1140, 1150], [w('k', 3) + 0.3, 4450, 1140, 1020], [w('k', 7), 5180, 1060, 1250], [w('k', 8) + 0.4, 5180, 1080, 1180], [w('k', 11), 5860, 1150, 1080], [w('k', 12), 5880, 1380, 560], [w('k', 13) - 0.1, 5880, 1380, 520], [w('k', 15), 6520, 1110, 980], [w('k', 15) + 0.65, 6520, 1110, 900], [w('k', 18), 7200, 1120, 980], [lineEnd('k'), 7200, 1120, 920], [w('l', 2), 8300, 1010, 1500], [w('l', 5), 8300, 1060, 1300], [w('l', 7), 8300, 1080, 1140], [D, 8300, 1060, 1200]],
  keluar: [[T.out, ...PHONE], [D, ...START, 0, (p) => 1 - (1 - p) ** 3]],
};
const apply = (c, v) => { c.translate(540, 960); c.scale(1080 / v[2], 1080 / v[2]); c.rotate(-(v[3] || 0)); c.translate(-v[0], -v[1]); };
const portal = (c, [cx, cy, W], clip, fn) => { c.save(); clip(c); c.clip(); c.translate(cx, cy); c.scale(W / 1080, W / 1080); c.translate(-540, -960); fn(c); c.restore(); };
const scene = (c, cam, draw, t) => { c.save(); apply(c, camAt(CAMS[cam], t)); draw(c, t); c.restore(); };

// ======================================================= KAMAR
const stum = (c, t, bites) => {
  // dinding jebol + mesin stum kuning yang ketakutan
  pa(c, 'M1230 1500L1200 1180L1260 1020L1230 860L1340 720L1480 740L1600 620L1800 690L1980 610L2140 720L2300 700L2420 860L2380 1500Z', '#141030', 10);
  for (let i = 0; i < 12; i++) star(c, 1320 + rnd(i) * 1000, 720 + rnd(i + 40) * 330, 5 + 3 * osc(t, 0.6, rnd(i)), '#ffe9a8', 0, 4, 0.35);
  const j = osc(t, 9) * 2.2; c.save(); c.translate(0, j);
  rr(c, 1660, 690, 24, 300, 6, '#4a4a5c', 8); rr(c, 2120, 690, 24, 300, 6, '#4a4a5c', 8); rr(c, 1600, 650, 600, 54, 20, '#ff9d1c', 9);
  rr(c, 1960, 900, 130, 150, 20, '#4a3a5c', 8);
  pa(c, 'M1330 1180L1370 980Q1380 950 1420 950H1700L1740 1030H2240Q2280 1030 2280 1080V1300H1330Z', '#ffbf2a', 10); pa(c, 'M1330 1240H2280V1300H1330Z', '#e08a00', 0);
  for (let i = 0; i < 9; i++) poly(c, [[1760 + i * 58, 1180], [1790 + i * 58, 1180], [1770 + i * 58, 1230], [1740 + i * 58, 1230]], INK, 0);
  tx(c, 'STUM', 2010, 1110, 78, '#fff', { ol: 16 }); rr(c, 1800, 820, 26, 160, 8, '#5b5b70', 8);
  for (let i = 0; i < 3; i++) { const p = (((t * 0.5 + i / 3) % 1) + 1) % 1; c.globalAlpha = (1 - p) * 0.6; el(c, 1813 + p * 40, 810 - p * 190, 22 + p * 44, 22 + p * 44, '#b9b3cc', 0); } c.globalAlpha = 1;
  [1455, 1575].forEach((x, i) => { el(c, x, 1050, 44, 48, '#fff', 8); el(c, x - 16 + osc(t, 3, i) * 3, 1066, 13, 15, INK, 0); }); ln(c, [[1415, 985], [1480, 975]], INK, 11); ln(c, [[1555, 975], [1620, 985]], INK, 11);
  c.beginPath(); for (let i = 0; i <= 8; i++) c.lineTo(1450 + i * 17, 1132 + (i % 2 ? 11 : -7)); c.strokeStyle = INK; c.lineWidth = 9; c.stroke();
  c.restore(); wheel(c, 2080, 1290, 230, 0.2); wheel(c, 1330, 1290, 215, -0.1, bites);
  for (let i = 0; i < 9; i++) at(c, 1190 + i * 130 + rnd(i) * 50, 1505 + rnd(i + 9) * 40, () => rr(c, -34, -18, 68, 36, 6, i % 2 ? '#c9654a' : '#a84c3a', 7), rnd(i) * 2);
};
const room = (c, t, n) => {
  c.fillStyle = grad(c, 0, -300, 0, 1500, [[0, n ? '#1d1a4a' : '#3d2a78'], [1, n ? '#37307a' : '#7a4fb8']]); c.fillRect(-1500, -1800, 5000, 3320);
  c.fillStyle = n ? 'rgba(255,255,255,.035)' : 'rgba(255,255,255,.06)'; for (let i = -10; i < 24; i++) c.fillRect(i * 130, -1800, 60, 3300);
  pa(c, 'M-1500 1500H3500V3600H-1500Z', n ? '#3a2350' : '#a3623f', 10); for (let i = 0; i < 9; i++) ln(c, [[-1500, 1530 + i * i * 18], [3500, 1530 + i * i * 18]], n ? '#2c1840' : '#8a4e30', 7);
  rr(c, -1500, 1466, 5000, 34, 0, n ? '#54407f' : '#f0d8b4', 7);
  const fr = n ? '#8a78c9' : '#f7e7c6';
  rr(c, 60, 480, 330, 400, 18, '#0f1440', 14, fr); el(c, 250, 610, 62, 62, '#fff3c0', 0); glow(c, 250, 610, 230, '255,240,180', 0.5); el(c, 228, 594, 13, 13, '#e6d493', 0); el(c, 268, 630, 9, 9, '#e6d493', 0); ln(c, [[225, 480], [225, 880]], fr, 12); ln(c, [[60, 690], [390, 690]], fr, 12);
  at(c, 985, 660, () => { rr(c, -105, -140, 210, 280, 6, '#ff6f91', 8); cat(c, 0, 128, 0.82, 1.1); tx(c, 'SABAR', 0, -104, 42, '#fff', { ol: 9 }); }, 0.05);
  const ly = (i) => 360 + M.sin((i / 2) * M.PI) * 22;
  for (let i = 0; i < 12; i++) { const x = -150 + i * 115, y = ly(i); if (i) ln(c, [[x - 115, ly(i - 1)], [x, y]], INK, 5); el(c, x, y + 14, 12, 16, ['#ffd23f', '#ff5fa8', '#5fe0ff'][i % 3], 5); glow(c, x, y + 14, 60, ['255,210,60', '255,95,168', '95,224,255'][i % 3], 0.45 + 0.25 * osc(t, 0.8, i / 3)); }
};
const clock = (c, t, h, m) => at(c, 700, 300, () => {
  const ring = pr(t, w('e', 7) + 0.35, 0.1) * (1 - pr(t, w('e', 10), 0.3)); c.rotate(osc(t, 14) * 0.05 * ring);
  [-1, 1].forEach((d) => { el(c, d * 92, -130, 46, 40, '#ff5f7e', 9, d * 0.6); ln(c, [[d * 80, 130], [d * 110, 168]], INK, 18); });
  el(c, 0, 0, 160, 160, '#ff5f7e', 10); el(c, 0, 0, 130, 130, '#fff9e8', 8);
  for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; ln(c, [[M.sin(a) * 108, -M.cos(a) * 108], [M.sin(a) * 120, -M.cos(a) * 120]], INK, i % 3 ? 5 : 11); }
  tx(c, '12', 0, -84, 34, INK); ln(c, [[0, 0], [M.sin(h * TAU) * 62, -M.cos(h * TAU) * 62]], INK, 15); ln(c, [[0, 0], [M.sin(m * TAU) * 98, -M.cos(m * TAU) * 98]], '#e8334a', 9); el(c, 0, 0, 12, 12, INK, 0);
  if (ring > 0.1) waves(c, 0, 0, t, 0, 3, 200, '#ffe14d', -2.6, -0.5, 10);
});
const bed = (c, n) => { rr(c, 70, 1120, 46, 390, 16, '#8a4a2a', 9); rr(c, 1010, 1150, 44, 360, 16, '#8a4a2a', 9); rr(c, 100, 1380, 930, 90, 12, '#a85c34', 9); rr(c, 104, 1290, 922, 110, 40, n ? '#8fb4ff' : '#9fe0ff', 9); for (let i = 0; i < 8; i++) heart(c, 170 + i * 115, 1348, 0.42, '#fff', 0); };
const feedCard = (c, i, t) => {
  c.fillStyle = ['#222', '#12c2a0', '#ff8a3c'][i]; c.fillRect(0, 0, 1080, 1920);
  if (i === 1) { rays(c, 540, 900, 1500, 12, t, 'rgba(255,255,255,.2)'); at(c, 540, 1250, () => cat(c, 0, 0, 3.2, t, { mouth: 0.5 + 0.5 * M.abs(osc(t, 3)) }), osc(t, 1.4) * 0.16); }
  if (i === 2) { rays(c, 540, 900, 1500, 12, -t, 'rgba(255,240,90,.35)'); melon(c, 540, 900, 3.6, osc(t, 1.5) * 0.3, t); }
};
const feedUI = (c) => { [0, 1, 2].forEach((i) => (i ? el(c, 985, 1000 + i * 170, 48, 44, '#fff', 0) : heart(c, 985, 1010, 1.2, '#ff3b5c', 0))); rr(c, 50, 1690, 420, 36, 18, 'rgba(255,255,255,.9)', 0); rr(c, 50, 1750, 640, 30, 15, 'rgba(255,255,255,.6)', 0); };
const phone = (c, t, out) => {
  const [cx, cy, W] = PHONE, H = (W * 16) / 9, rad = 10 * (out ? pr(t, T.out, 0.5) : 1 - pr(t, T.lab - 0.5, 0.45));
  rr(c, cx - W / 2 - 13, cy - H / 2 - 16, W + 26, H + 32, 22, '#1a1626', 8, '#ff8fc0');
  portal(c, PHONE, (c) => { c.beginPath(); c.roundRect(cx - W / 2, cy - H / 2, W, H, rad); }, (c) => {
    if (out) return scene(c, 'jalan', street, t);
    const s = pr(t, w('a', 3), 0.35, E.io) + pr(t, w('a', 4) + 0.1, 0.35, E.io) + pr(t, w('a', 6) + 0.1, 0.4, E.io);
    for (let i = 0; i < 4; i++) { const y = (i - s) * 1920; if (M.abs(y) >= 1919) continue; c.save(); c.translate(0, y); c.beginPath(); c.rect(0, 0, 1080, 1920); c.clip(); if (i === 0) scene(c, 'jalan', street, t + D); else if (i === 3) scene(c, 'lab', lab, t); else { feedCard(c, i, t); feedUI(c); } c.restore(); }
  });
};
const limbThumb = (c, x, y, s) => { const p = [[x + 78, y + 10 + s * 40], [x + 10, y]]; ln(c, p, INK, 38); ln(c, p, '#f3bd92', 24); el(c, x + 4, y, 10, 8, '#ff4d94', 4); };
const kamarA = (c, t, out) => {
  const u = t > 30 ? t - D : t; room(c, u, 0); clock(c, 0, 0.94, 0.8); stum(c, u, 1); bed(c, 0); cat(c, 190, 1292, 0.82, u, { lx: 1, ly: 0.2 });
  const cy = (((u / 1.15) % 1) + 1) % 1, bt = M.sin(cy * TAU) * 0.5 + 0.5, ch = M.max((1 - bt) ** 2 * 0.8, M.abs(osc(u, 2.6)) * 0.3);
  const sw = M.max(pr(u, w('a', 3), 0.18) - pr(u, w('a', 3) + 0.18, 0.2), pr(u, w('a', 4) + 0.1, 0.18) - pr(u, w('a', 4) + 0.28, 0.2));
  at(c, 950, 1290, () => { tireSlice(c, -34, -52, 0.6, 2.8); tireSlice(c, 36, -56, 0.62, 3.5); tireSlice(c, 0, -74, 0.6, 3.2); pa(c, 'M-100 -58H100Q92 0 46 4H-46Q-92 0 -100 -58Z', '#ff5f7e', 8); tx(c, 'BAN', 0, -26, 34, '#fff', { ol: 7 }); });
  jule(c, { x: 720, y: 1270, t: u, lx: -0.9, ly: 0.35, mouth: ch, hr: osc(u, 1.3) * 0.035, hd: M.abs(osc(u, 1.3)) * -5, lf: [-48, 190 + osc(u, 0.9) * 10], rf: [48, 190 - osc(u, 0.9) * 10], lh: [-238, -176], rh: [mix(50, 112, bt), mix(-188, -150, bt)], armFront: 1, armBack: [1, 0],
    held: [null, (c, h) => tireSlice(c, h[0] - 8, h[1] - 34, 0.86, 2.75 + bt * 0.3)] });
  for (let i = 0; i < 6; i++) { const p = (((u * 1.4 + i / 6) % 1) + 1) % 1; c.globalAlpha = 1 - p; rr(c, 745 + (rnd(i) - 0.35) * 120 * p, 1030 + p * p * 120, 10, 10, 2, '#2c2c38', 0); } c.globalAlpha = 1;
  phone(c, t, out); const lepas = out ? 1 - pr(t, T.out + 0.05, 0.6, E.io) : pr(t, T.lab - 0.7, 0.55, E.io); limbThumb(c, 476 + lepas * 125, 1130 - sw * 70, sw); glow(c, 470, 1060, 420, '150,210,255', 0.22 * (1 - lepas));
};
const PINKB = '214,122,120';
const kamarB = (c, t) => {
  room(c, t, 1); const sp = pr(t, w('e', 6), w('e', 8) - w('e', 6), E.io); clock(c, t, mix(0.86, 1, sp), mix(0.4, 3, sp)); stum(c, t, 1); bed(c, 1);
  pa(c, 'M800 1292Q790 1190 880 1196Q990 1176 1030 1216Q1050 1290 1010 1296Z', '#fff', 9);
  const f0 = w('d', 2), q = pr(t, f0 - 0.1, 0.75, E.in), fb = t > f0 + 0.65 ? M.exp(-(t - f0 - 0.65) * 6) * M.sin((t - f0 - 0.65) * 22) : 0, sl = q >= 1;
  const gl = pr(t, w('e', 12), 1.1, E.io), yawn = pr(t, T.kamar2 + 0.1, 0.4) * (1 - q);
  const X = 640, Y = mix(1310, 1218, q) - fb * 22, R = (q * M.PI) / 2;
  const wl = (px, py) => { const dx = px - X, dy = py - Y; return [dx * M.cos(R) + dy * M.sin(R), -dx * M.sin(R) + dy * M.cos(R)]; };
  const st = pr(t, w('d', 5) - 0.1, 0.45, E.back), wob = osc(t, 2.4) * 5 * (1 - pr(t, w('e', 0), 1));
  const hnd = sl ? wl(mix(780, 1118, st), mix(1060, 1118 + wob, st)) : [mix(-92, -60, yawn), mix(-190, -270, yawn)], ti = wl(1172, 1146);
  const ys = pr(t, w('y', 0) - 0.05, 0.2, E.back) * (1 - pr(t, lineEnd('y') + 0.25, 0.35)), su = pr(t, w('y', 1), 0.3, E.back) * (1 - pr(t, lineEnd('y') + 0.25, 0.35));
  if (ys > 0) { c.save(); c.globalCompositeOperation = 'screen'; rays(c, 250, 1120, 1300 * ys, 18, t * 0.4, `rgba(255,200,120,${0.32 * ys})`); c.restore(); }
  const kucing = () => cat(c, 250 + su * 40, 1292 - ys * 120 - su * 20, 0.82 * (1 + 0.14 * ys), t, { lx: 1, ly: t > w('e', 12) ? -0.2 : 0.2, mouth: ys > 0.05 ? 0.7 + 0.3 * ys : gl > 0.5 ? 0.8 : 0, shock: ys * (1 - su * 0.6), rot: su * 1.15 });
  if (ys <= 0) kucing();
  jule(c, { x: X, y: Y, rot: R, t, eyes: t < w('d', 0) + 0.1 ? 'happy' : sl ? 'sleep' : 'half', mouth: sl ? 0.18 + 0.14 * osc(t, 0.4) : yawn * 0.9, skin: '#f3bd92', lh: hnd, le: sl ? wl(960, 1010) : null, rh: sl ? [78, 22] : [130, -60], lf: [-40, 190], rf: [44, 190], sway: sl ? -20 : 0, finger: sl && st > 0.5 ? [ti, null] : null, armFront: 1 });
  if (sl) {
    if (st > 0.6) { el(c, 1172, 1146, 18, 14, '#c8ff5a', 5); for (let i = 0; i < 3; i++) ln(c, [[1172 + i * 7 - 7, 1152], [1168 + i * 9 - 7, 1180 + i * 8 + osc(t, 0.5, i / 3) * 8]], '#c8ff5a', 8); if (t < w('d', 8)) waves(c, 1172, 1146, t, w('d', 6) - 0.1, 2, 90, '#fff', -2.8, -0.6, 7); }
    pa(c, 'M110 1400Q96 1150 220 1158Q420 1120 560 1168Q596 1290 566 1400Z', '#ff8fc0', 9); for (let i = 0; i < 6; i++) star(c, 170 + i * 72, 1230 + (i % 2) * 80, 18, '#ffd0e4', 0); if (ys > 0) kucing();
    for (let i = 0; i < 3; i++) { const p = (t * 0.42 + i / 3) % 1; c.globalAlpha = M.sin(p * M.PI); tx(c, 'Z', 960 + p * 60 + osc(t, 0.6, i / 3) * 16, 1040 - p * 260, 44 + p * 50, '#fff', { ol: 12 }); } c.globalAlpha = 1;
    if (t > w('e', 3) && t < w('e', 7)) at(c, 560, 1440 - M.abs(osc(t, 1.2)) * 46, () => { el(c, 0, 0, 34, 18, '#7bd64a', 6); el(c, 26, -10, 13, 13, '#fff', 5); el(c, 29, -10, 5, 5, INK, 0); ln(c, [[-10, 8], [-34, -24], [-42, 18]], INK, 7); });
  }
  c.fillStyle = `rgba(12,8,50,${0.34 * pr(t, T.kamar2 - 1, 1)})`; c.fillRect(-1500, -1800, 5000, 5400);
  if (gl > 0) {
    const [nx, ny] = NAVEL, pu = 0.85 + 0.15 * osc(t, 2.3);
    c.save(); c.globalCompositeOperation = 'screen'; for (let i = 0; i < 9; i++) { const a = -M.PI / 2 + (i - 4) * 0.3 + osc(t, 0.2, i / 5) * 0.12, L = 1300 * gl; c.fillStyle = i % 2 ? `rgba(255,120,170,${0.34 * gl * pu})` : `rgba(170,98,62,${0.6 * gl * pu})`; c.beginPath(); c.moveTo(nx, ny); c.lineTo(nx + M.cos(a - 0.09) * L, ny + M.sin(a - 0.09) * L); c.lineTo(nx + M.cos(a + 0.09) * L, ny + M.sin(a + 0.09) * L); c.fill(); } c.restore();
    glow(c, nx, ny, 620 * gl, PINKB, 0.85 * pu); for (let i = 0; i < 16; i++) { const p = (t * 0.5 + rnd(i)) % 1; c.globalAlpha = (1 - p) * gl; el(c, nx + (rnd(i + 5) - 0.5) * 420 * p, ny - p * 560, 9, 9, i % 2 ? '#ff9fc4' : '#b5744f', 0); } c.globalAlpha = 1;
    const o = pr(t, w('e', 12), 0.8, E.el), big = 1 + pr(t, w('e', 17), 1.2, E.io) * 1.5, r = 27 * o * big;
    star(c, nx, ny, r * 1.75, '#a8623f', 7, 14, 0.82, t * 0.6); el(c, nx, ny, r * 1.32, r * 1.32, '#ff9cc0', 5); el(c, nx, ny, r, r, '#4a1230', 5);
    if (t > w('f', 0) - 0.4) portal(c, NAVEL, (c) => { c.beginPath(); c.arc(nx, ny, r * 0.95, 0, TAU); }, (c) => { scene(c, 'perut', perut, t); c.fillStyle = `rgba(60,10,40,${1 - pr(t, T.perut - 0.7, 0.6, E.sine)})`; c.fillRect(0, 0, 1080, 1920); });
    else { c.beginPath(); for (let i = 0; i < 40; i++) { const a = i * 0.36 + t * 5, R2 = (i / 40) * r * 0.85; c.lineTo(nx + M.cos(a) * R2, ny + M.sin(a) * R2); } c.strokeStyle = '#ffb3cf'; c.lineWidth = 5; c.stroke(); }
  }
};

// ======================================================= LAB + KTP
const lab = (c, t) => {
  c.fillStyle = grad(c, 0, -2600, 0, 2000, [[0, '#ffb3d1'], [0.3, '#8a6bff'], [0.5, '#12265e'], [1, '#071a40']]); c.fillRect(-2500, -4200, 6000, 7600);
  c.globalAlpha = 0.35; for (let i = -12; i < 22; i++) ln(c, [[i * 120, -700], [i * 120, 3200]], '#2f7bd6', 3); for (let i = -6; i < 27; i++) ln(c, [[-2000, i * 120], [3000, i * 120]], '#2f7bd6', 3); c.globalAlpha = 1;
  const n = kf(t, [[w('b', 1), 0], [w('b', 3), 0.35], [w('b', 3) + 0.45, 1, E.back], [99, 1]]), jit = n > 0.9 ? osc(t, 13) * 0.02 : 0;
  at(c, 540, 640, () => {
    rr(c, -390, -370, 780, 500, 50, '#e9f4ff', 12); [['#39d98a', 0, 0.34], ['#ffd23f', 0.34, 0.68], ['#ff3b5c', 0.68, 1]].forEach(([k, a, b]) => { c.beginPath(); c.arc(0, 0, 270, M.PI * (1 + a), M.PI * (1 + b)); c.arc(0, 0, 180, M.PI * (1 + b), M.PI * (1 + a), true); c.closePath(); paint(c, k, 8); });
    const a = M.PI * (1.08 + (n + jit) * 0.8); ln(c, [[0, 0], [M.cos(a) * 235, M.sin(a) * 235]], INK, 24); ln(c, [[0, 0], [M.cos(a) * 230, M.sin(a) * 230]], '#fff', 8); el(c, 0, 0, 38, 38, '#ff3b5c', 9); tx(c, 'KONDISI', 0, -320, 46, INK);
    rr(c, -200, 48, 400, 66, 16, n > 0.9 && osc(t, 4) > 0 ? '#ff3b5c' : '#4a1230', 7); tx(c, n > 0.9 ? 'TERTENTU' : 'NORMAL', 0, 82, 46, '#fff');
  });
  if (n > 0.9) glow(c, 540, 640, 700, '255,50,80', 0.25 + 0.2 * osc(t, 4));
  cat(c, 130, 1900, 1, t, { lx: 1, ly: -0.6 });
  el(c, 540, 1890, 330, 70, '#1d4fa8', 10); el(c, 540, 1868, 290, 54, '#5fe0ff', 8); c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = grad(c, 0, 1100, 0, 1870, [[0, 'rgba(80,220,255,0)'], [1, 'rgba(80,220,255,.35)']]); c.fillRect(260, 1000, 560, 870); c.restore();
  [[170, 1330, 100, 1], [910, 1480, 130, -1], [950, 1230, 70, 1]].forEach(([x, y, r, d]) => { const s = pr(t, w('b', 7) - 0.2, 0.5, E.back), a = t * 1.8 * d; at(c, x, y, () => { star(c, 0, 0, r, '#ffb51c', 9, 10, 0.78, a); el(c, 0, 0, r * 0.4, r * 0.4, '#0d2a63', 8); }, 0, s); });
  const N0 = w('b', 8) - 0.15, fp = clamp((t - LIFT) / (w('c', 0) + 0.15 - LIFT)), fly = E.io(fp) * 3100 + E.in(fp) * 1500, done = pr(t, w('b', 12), 0.2), k = (i) => pr(t, N0 + i * 0.14, 0.32, E.out), FY = 1676 - fly, shake = t > w('b', 5) && t < w('b', 12) ? osc(t, 17) * 4 * pr(t, N0, 0.5) : 0;
  if (fly < 4500) at(c, 540 + shake, FY, () => {
    const pw = [0, 1, 2, 3].map((i) => k(i) >= 1), up = pr(t, w('b', 13), 0.3, E.back);
    // kalimat Arab: "nahnu na'kulur ruzza wad dajaajah" = kami makan nasi dan ayam
    const bump = (q) => M.max(0, 1 - M.abs(t - q) / 0.28), eat = E.sine(M.max(bump(w('x', 1) + 0.12), bump(w('x', 3) + 0.08))), gigit = (t > w('x', 1) + 0.12 ? 0.55 : 0) + (t > w('x', 3) + 0.08 ? 0.45 : 0);
    const ay = pr(t, w('x', 0) - 0.2, 0.35, E.back), ns = t < LIFT ? pr(t, w('x', 0) - 0.1, 0.4, E.back) : 0, pamer = pr(t, w('x', 2) - 0.05, 0.25, E.back) * (1 - pr(t, w('x', 3) - 0.05, 0.2));
    const kunyah = t > w('x', 1) + 0.12 && t < LIFT ? 0.25 + 0.3 * M.abs(osc(t, 3.2)) : 0, makan = ay > 0;
    if (done > 0) glow(c, 0, -120, 520, '90,220,255', 0.5 * done);
    if (fly > 0) [-44, 44].forEach((x, i) => at(c, x, 200, () => flame(c, 0, 0, 330, t, i), M.PI));
    jule(c, { x: 0, y: 0, t, eyes: kunyah && !eat ? 'happy' : up > 0.5 ? 'open' : 'wide', ly: up > 0.5 ? 0 : 0.8, mouth: makan ? M.max(eat * 0.9, kunyah) : up > 0.5 ? 0 : 0.5, brow: up > 0.5 ? -0.8 : 0, suit: pw[0], top: pw[0] ? '#d9263f' : '#ffc83d', longSleeve: pw[1], sleeve: pw[1] ? '#d9263f' : undefined, hand: pw[1] ? '#ffcf3a' : undefined, pants: pw[2] ? '#d9263f' : '#7fd6ff', shoe: pw[2] ? '#ffcf3a' : '#ff8fc0', lh: [mix(mix(-130, -150, up), -170, ns) + pamer * 40, mix(mix(-60, fly > 0 ? -320 : -20, up), -40, ns) - pamer * 120], rh: makan ? [mix(mix(190, fly > 0 ? 190 : 150, ay), 60, eat), mix(mix(-190, fly > 0 ? -300 : -170, ay), -236, eat)] : [mix(130, 190, up), mix(-60, -190, up)],
      held: [ns > 0 ? (c, h) => nasiPiring(c, h[0] - 20, h[1] - 40, 0.75 * ns * (1 + pamer * 0.25)) : null, makan ? (c, h) => drumstick(c, h[0] + 8, h[1] - 60, 0.72 * ay, mix(0.5, -0.9, eat), gigit) : null],
      onHead: pw[3] ? (c) => { pa(c, 'M-122 0C-128 -90 -70 -142 0 -142C70 -142 128 -90 122 0L96 -8C90 -50 60 -62 0 -62C-60 -62 -90 -50 -96 -8Z', '#d9263f', 8); pa(c, 'M-34 -140L0 -70L34 -140Z', '#ffcf3a', 7); rr(c, -134, -24, 34, 62, 12, '#ffcf3a', 7); rr(c, 100, -24, 34, 62, 12, '#ffcf3a', 7); ln(c, [[120, -24], [140, -110]], INK, 9); el(c, 140, -116, 12, 12, osc(t, 3) > 0 ? '#ff3b5c' : '#ffd23f', 5); } : null,
      front: (c, sh) => { if (!pw[0]) return; el(c, 0, sh + 70, 38, 38, '#ffcf3a', 7); el(c, 0, sh + 70, 25, 25, done ? '#d8fbff' : '#4a6a80', 6); if (done) glow(c, 0, sh + 70, 230 + 30 * osc(t, 5), '120,235,255', 0.95); } });
    [-110, -70, 100, -320].forEach((y, i) => { const p = k(i); if (p > 0 && p < 1) [-1, 1].forEach((d) => at(c, d * mix(640, 40, p), y, () => { rr(c, -62, -62, 124, 124, 24, i % 2 ? '#ffcf3a' : '#d9263f', 9); el(c, 0, 0, 18, 18, '#fff3b0', 6); }, (1 - p) * 5 * d)); if (p >= 1 && t < N0 + i * 0.14 + 0.5) rays(c, 0, y, 190 * (1 - pr(t, N0 + i * 0.14 + 0.32, 0.18)), 8, t, 'rgba(255,255,255,.75)'); });
    if (up > 0.5 && !fly && !makan) { glow(c, 190, -190, 220, '140,240,255', 0.9); el(c, 198, -192, 16, 16, '#fff', 0); }
    if (pamer > 0) for (let i = 0; i < 6; i++) star(c, -190 + M.cos(i + t * 3) * 150 * pamer, -110 + M.sin(i * 1.7 + t * 3) * 90 * pamer, 16 * pamer, '#fff6b0', 4, 4, 0.35);
  });
  if (t >= LIFT && t < LIFT + 1.4) { const q = t - LIFT; at(c, 540 - 190 - q * 160, 1676 - 100 + q * q * 900 + q * 120, () => nasiPiring(c, 0, 0, 0.75), q * 3); }
  // ---- KTP raksasa di langit
  for (let i = 0; i < 9; i++) { const x = ((i * 431 + t * 40) % 3600) - 1300, y = -3000 + i * 260; c.globalAlpha = 0.9; [[0, 0, 110], [110, 24, 80], [-110, 26, 76]].forEach(([a, b, r]) => el(c, x + a, y + b, r, r * 0.62, '#fff', 0)); } c.globalAlpha = 1;
  const en = pr(t, w('c', 0) - 0.3, 1.2);
  at(c, 540, -1840, () => {
    c.translate(-540, 1840); [130, 950].forEach((x) => ln(c, [[x, -2130], [x, -3400]], INK, 10));
    rr(c, 60, -2150, 960, 620, 40, '#bfe6ff', 12); c.save(); c.beginPath(); c.roundRect(60, -2150, 960, 620, 40); c.clip(); for (let i = 0; i < 12; i++) { c.beginPath(); c.arc(860, -1640, 60 + i * 46, 0, TAU); c.strokeStyle = 'rgba(60,130,220,.22)'; c.lineWidth = 9; c.stroke(); } c.restore();
    tx(c, 'KARTU TANDA PENGHUNI', 540, -2096, 46, '#1d3f8a');
    const hl = pr(t, w('c', 5) - 0.05, 0.3), hn = pr(t, w('c', 7) - 0.1, 0.3); if (hl > 0) rr(c, 478, -1904, 506 * hl, 74, 12, '#ffe14d', 0); if (hn > 0) rr(c, 478, -2024, 506 * hn, 74, 12, '#ffe14d', 0);
    [['NAMA', 'JULE', -1986], ['KELAMIN', 'LAKI-LAKI', -1866], ['HOBI', 'NYEMIL BAN', -1746]].forEach(([a, b, y]) => { tx(c, a, 490, y - 26, 22, '#4a6aa8', { a: 'left' }); tx(c, b, 490, y + 8, 48, INK, { a: 'left' }); });
    const sp = pr(t, w('c', 5) + 0.25, 0.22, E.in); if (sp > 0) at(c, 800, -1640, () => { c.globalAlpha = sp; rr(c, -170, -48, 340, 96, 14, null, 10, '#e8334a'); tx(c, 'SAH KOK', 0, 2, 56, '#e8334a'); c.globalAlpha = 1; }, -0.14, mix(2.6, 1, sp));
    const [px, py] = KTPF; rr(c, px - 165, py - 130, 330, 400, 10, '#fff', 9);
    portal(c, KTPF, (c) => { c.beginPath(); c.rect(px - 152, py - 132 + 14, 304, 374); }, (c) => scene(c, 'kamarB', kamarB, t));
    if (t < T.kamar2 - 0.45 && t > w('c', 7) - 0.05) { const p = pr(t, w('c', 7) - 0.05, 0.5); star(c, 430, -2010, 46 * M.sin(p * M.PI), '#fff', 5, 4, 0.3, p * 2); }
  }, (osc(t, 0.5) * 0.02 + osc(t, 1.6) * 0.05 * (1 - en)) * (1 - pr(t, T.kamar2 - 0.5, 0.4)));
  cat(c, 860, -2148, 0.85, t, { lx: -0.8, ly: 1, tilt: 0.16 * pr(t, w('c', 5), 0.4) });
};

// ======================================================= PERUT
const perut = (c, t) => {
  c.fillStyle = grad(c, 0, -200, 0, 2000, [[0, '#7a1740'], [0.5, '#c43c62'], [1, '#e8697f']]); c.fillRect(-2000, -1500, 5200, 5200);
  for (let i = 0; i < 9; i++) { const r = 1500 - i * 130 + osc(t, 0.5, i / 9) * 18; c.beginPath(); for (let a = 0; a <= 60; a++) { const q = (a / 60) * TAU, R = r + M.sin(q * 7 + i) * 32; c.lineTo(540 + M.cos(q) * R, 860 + M.sin(q) * R * 1.1); } c.fillStyle = `rgba(${i % 2 ? '255,150,160' : '140,24,66'},.2)`; c.fill(); }
  for (let i = 0; i < 7; i++) { const x = -260 + i * 270; pa(c, `M${x} -500Q${x + 30} ${-40 + rnd(i) * 300} ${x + 10 + osc(t, 0.4, i / 7) * 10} ${180 + rnd(i) * 160}Q${x + 60} ${60 + rnd(i) * 220} ${x + 90} -500Z`, '#a82a55', 9); }
  const lq = (y, col, k) => { c.beginPath(); c.moveTo(-2000, 4000); for (let x = -2000; x <= 3200; x += 40) c.lineTo(x, y + M.sin(x * 0.012 + t * 2.4 + k) * 13); c.lineTo(3200, 4000); c.closePath(); paint(c, col, 9); };
  lq(1330, '#b6e84a', 0); [[130, 1335], [930, 1350], [-160, 1370], [1230, 1340]].forEach(([x, y], i) => tireSlice(c, x, y + osc(t, 0.6, i / 4) * 13, 1.05, 3.3 + osc(t, 0.4, i / 3) * 0.25));
  pa(c, 'M250 1400Q270 1300 540 1296Q810 1300 830 1400Z', '#f2879a', 9);
  const on = pr(t, w('f', 5) - 0.1, 0.25), tk = talk('g', t), beli = pr(t, w('g', 1), 0.25) - pr(t, w('g', 2) - 0.02, 0.2), me = pr(t, w('g', 2), 0.2) - pr(t, w('g', 3), 0.2), wish = pr(t, w('g', 3) - 0.05, 0.3, E.back);
  if (on > 0) { c.save(); c.globalCompositeOperation = 'screen'; poly(c, [[500, -700], [600, -700], [900, 1330], [180, 1330]], `rgba(255,240,170,${0.42 * on})`, 0); c.restore(); }
  rr(c, 400, 860, 280, 330, 40, '#3f8cff', 9); [0, 1, 2].forEach((i) => rr(c, 450 + i * 66, 900, 44, 200, 14, '#1f5fc4', 6)); [[430, 410], [650, 670]].forEach(([a, b]) => { ln(c, [[a, 1180], [b, 1330]], INK, 34); ln(c, [[a, 1180], [b, 1330]], '#3f8cff', 18); });
  wowo(c, { x: 540, y: 1150, s: 1.06, t, lx: wish > 0.4 ? 1 : kf(t, [[w('f', 6), 0], [w('f', 8), 0.5], [w('g', 0), 0]]), ly: wish > 0.4 ? -0.8 : 0, eyes: wish > 0.4 ? 'open' : 'half', mouth: tk, brow: wish > 0.4 ? 0 : -0.3, browY: wish * -10, hr: osc(t, 0.7) * 0.03, lf: [-56, 160], rf: [56, 160], pants: '#8c3fa0',
    front: (c) => sarung(c), lh: [mix(-150, -20, me), mix(-60, -110, me) - beli * 60], rh: [mix(120, 190, wish), mix(-80, -260, wish)], armFront: 1, held: [(c, h) => { if (me < 0.4) { rr(c, h[0] - 52, h[1] - 44, 104, 52, 6, '#7be08a', 6); el(c, h[0], h[1] - 18, 15, 15, '#d8ffd8', 5); } }, null] });
  rr(c, 210, 1200, 400, 34, 12, '#a3623f', 9); ln(c, [[250, 1234], [244, 1345]], INK, 26); ln(c, [[570, 1234], [576, 1345]], INK, 26); rr(c, 250, 1150, 62, 54, 8, '#fff', 7); for (let i = 0; i < 2; i++) ln(c, [[270 + i * 20, 1136], [266 + i * 20 + osc(t, 0.8, i / 2) * 8, 1096]], 'rgba(255,255,255,.7)', 7);
  ln(c, [[440, 1200], [470, 1080]], INK, 14); el(c, 474, 1062, 25, 31, '#4a4a5c', 7, 0.2);
  if ((t > w('f', 3) && t < w('f', 7)) || tk > 0) waves(c, 540, 930, t, w('f', 3), 4, 720, '#ffe9a8', -2.7, -0.45, 13);
  c.fillStyle = `rgba(30,2,24,${0.74 * (1 - on)})`; c.fillRect(-2000, -1500, 5200, 5200); if (on < 1) [500, 590].forEach((x) => el(c, x, 816, 20, 15, '#fff6b0', 0));
  if (t > w('g', 3) - 0.35) { // speaker masjid turun dari langit-langit lambung
    const y = mix(-900, HORN[1], pr(t, w('g', 3) - 0.3, 0.75, E.back)), bl = pr(t, w('g', 4), 0.2), [hx, , hw] = HORN, r = 178 + bl * osc(t, 6) * 5;
    ln(c, [[hx, y - 150], [hx, -900]], INK, 40); ln(c, [[hx, y - 150], [hx, -900]], '#9aa3b8', 24); glow(c, hx, y, 560, '255,230,120', 0.6 * bl); rays(c, hx, y, 480 * bl, 14, t * 0.7, 'rgba(255,240,150,.4)');
    el(c, hx, y, r, r, '#f4f7fc', 13); el(c, hx, y, r * 0.82, r * 0.82, '#c3cad9', 8); el(c, hx, y, r * 0.6, r * 0.6, '#3a3350', 8);
    if (t > T.kosmos - 0.85) portal(c, [hx, y, hw], (c) => { c.beginPath(); c.arc(hx, y, r * 0.6, 0, TAU); }, (c) => { scene(c, 'kosmos', kosmos, t); c.fillStyle = `rgba(58,51,80,${1 - pr(t, T.kosmos - 0.85, 0.4)})`; c.fillRect(-900, -900, 3000, 3800); }); else { el(c, hx, y, r * 0.3, r * 0.3, '#8b93a7', 8); el(c, hx, y, r * 0.12, r * 0.12, '#e9edf5', 5); }
    if (bl > 0.5 && t < T.kosmos - 0.5) waves(c, hx, y, t, w('g', 4), 4, 420, '#fff3b0', 0, TAU, 12);
  }
};

// ======================================================= KOSMOS
const kosmos = (c, t) => {
  c.fillStyle = grad(c, 0, -1500, 0, 3600, [[0, '#160a3a'], [0.5, '#3a1670'], [1, '#0b0a2a']]); c.fillRect(-4000, -3600, 9100, 9600);
  [[-300, 200, 900, '255,70,170'], [1500, 900, 1000, '60,160,255'], [400, -700, 1000, '150,80,255']].forEach(([x, y, r, k]) => glow(c, x, y, r, k, 0.38)); for (let i = 0; i < 260; i++) { const x = rnd(i) * 7600 - 3300, y = rnd(i + 300) * 6400 - 2400, r = 3 + rnd(i + 7) * 6; el(c, x, y, r, r, `rgba(255,255,255,${0.5 + 0.5 * osc(t, 0.7, rnd(i + 4))})`, 0); }
  at(c, 80, 420, () => { el(c, 0, 0, 92, 92, '#ffb35c', 9); ln(c, [[-84, -20], [80, -34]], '#e07a2a', 14); c.beginPath(); c.ellipse(0, 6, 165, 34, -0.2, -0.35, M.PI + 0.35); c.strokeStyle = INK; c.lineWidth = 30; c.stroke(); c.strokeStyle = '#ffe9a8'; c.lineWidth = 16; c.stroke(); }, osc(t, 0.2) * 0.1);
  el(c, 1010, 1420, 70, 70, '#6fe0c8', 9); el(c, 990, 1400, 14, 14, '#3fae98', 0); el(c, 1030, 1440, 18, 18, '#3fae98', 0);
  // bumi + 7 benua
  const pop = w('h', 17) - 0.2, ER = 1050, EX = 540, EY = 2420; glow(c, EX, EY, ER * 1.5, '90,170,255', 0.7); el(c, EX, EY, ER, ER, '#2f8dff', 16);
  const K = [[-30, 1790], [560, 1650], [1110, 1830], [-180, 2380], [540, 2880], [1260, 2420], [60, 2960]];
  c.save(); c.beginPath(); c.arc(EX, EY, ER - 8, 0, TAU); c.clip();
  K.forEach(([x, y], i) => { c.beginPath(); for (let a = 0; a < 26; a++) { const q = (a / 26) * TAU, r = 210 + 60 * M.sin(q * 3 + i * 2) + 26 * M.sin(q * 7 + i); c.lineTo(x + M.cos(q) * r * 1.15, y + 60 + M.sin(q) * r * 0.62); } c.closePath(); paint(c, i % 2 ? '#5fd06a' : '#8ddb5a', 11); });
  c.fillStyle = 'rgba(10,20,90,.25)'; c.beginPath(); c.rect(-2000, 0, 6000, 6000); c.arc(EX - 260, EY - 260, ER * 1.12, 0, TAU); c.fill('evenodd'); c.restore();
  K.forEach(([x, y], i) => { const s = pr(t, pop + i * 0.075, 0.4, E.back); if (s > 0) { kaiju(c, x, y + 70 - M.abs(osc(t, 1.7, i / 7)) * 26, 0.95 * s, t, { roar: 0.6 + 0.4 * osc(t, 3, i / 7), ph: i / 7, flip: i % 2 }); at(c, x + (i % 2 ? -190 : 190) * s, y - 120, () => { ln(c, [[0, 0], [0, 190]], INK, 16); poly(c, [[0, 0], [130, 34], [0, 76]], '#ff3b5c', 9); tx(c, String(i + 1), 42, 38, 52, '#fff'); }, osc(t, 1, i / 5) * 0.06, s); } });
  // jule menyerap energi
  const ab = pr(t, w('h', 4) - 0.1, 0.5), gone = pr(t, w('h', 9) - 0.1, 0.5), bob = osc(t, 0.45) * 16, HX = 540, HY = 1140 + bob;
  if (ab > 0) for (let s = 0; s < 10; s++) { const a0 = (s / 10) * TAU; c.beginPath(); for (let i = 0; i <= 26; i++) { const p = i / 26, r = mix(150, 1300, p * ab), a = a0 + p * 2.1 - t * 1.1; c.lineTo(HX + M.cos(a) * r, HY - 110 + M.sin(a) * r); } c.strokeStyle = ['#5fe0ff', '#ff5fd0', '#ffe14d', '#8dff7a'][s % 4]; c.globalAlpha = 0.85 * (1 - gone * 0.75); c.lineWidth = 17; c.lineCap = 'round'; c.setLineDash([70, 60]); c.lineDashOffset = t * 620; c.stroke(); } c.setLineDash([]); c.globalAlpha = 1;
  glow(c, HX, HY - 130, 520 * ab, '130,220,255', 0.75); if (ab > 0.5) rays(c, HX, HY - 130, 420, 12, t * 0.9, 'rgba(255,255,255,.14)');
  const op = pr(t, w('h', 9), 0.35, E.back), rise = pr(t, w('h', 9) + 0.1, 0.45, E.back), mo = pr(t, w('h', 11), 0.4, E.io), kb = pr(t, w('h', 13) - 0.15, 0.5, E.back), ch = ab * (1 - op);
  jule(c, { x: HX, y: HY, t, rot: osc(t, 0.3) * 0.05 * (1 - op), eyes: ab > 0.4 ? 'wide' : 'sleep', ly: op > 0.3 ? -1 : 0, mouth: op > 0.3 ? 0.4 : ab * (0.6 + 0.25 * osc(t, 7)), lh: [-190 - ab * 14, -170 + osc(t, 11) * 6 * ch], rh: [190 + ab * 14, -170 + osc(t, 12) * 6 * ch], lf: [-104, 170 + osc(t, 0.7) * 12], rf: [104, 170 - osc(t, 0.7) * 12], sway: osc(t, 0.6) * 14, onHead: op > 0.02 ? (c) => { el(c, 0, -118, 74 * op, 22 * op, '#5e1530', 8); at(c, 78 * op, -122, () => pa(c, 'M0 0C-14 -54 -130 -58 -150 0Z', '#3a1c4a', 8), op * 2.0); } : null });
  if (rise > 0 && kb < 0.05) { const by = HY - 424 - rise * 64; if (mo > 0) [-1, 1].forEach((d) => ln(c, [[HX + d * 30, by + 40], [HX + d * 36, by + 40 + 46 * mo]], '#3fb45f', 20)); at(c, HX, by, () => brain(c, 0, 0, 0.95 * rise + 0.15 * M.sin(mo * 12) * (1 - mo), t, { face: mo > 0.3 }), mo * osc(t, 5) * 0.15); }
  if (kb > 0) {
    const kz = mix(0.25, 1.35, kb); kaiju(c, HX, HY - 420, kz, t, { roar: pr(t, w('h', 13), 0.3), book: pr(t, w('h', 14) - 0.1, 0.35, E.back) * 1.25 });
    const b = pr(t, w('h', 13) + 0.1, 0.3) * (1 - pr(t, w('h', 17), 0.3)); if (b > 0) { const y = HY - 420 - 270 * kz; c.save(); c.globalCompositeOperation = 'lighter'; poly(c, [[HX, y], [HX + 900, y - 420 - osc(t, 7) * 24], [HX + 900, y - 190 + osc(t, 8) * 24]], `rgba(90,200,255,${0.75 * b})`, 0); poly(c, [[HX, y], [HX + 900, y - 340], [HX + 900, y - 270]], `rgba(255,255,255,${0.8 * b})`, 0); c.restore(); }
  }
  // awan portal ke bumi
  const q = pr(t, lineEnd('h') - 0.15, 0.5, E.io); if (q > 0) { const [x, y, W] = EARTH, r = 170 * q, ring = (R, f, lw, k) => { for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU + t * 0.4; el(c, x + M.cos(a) * r * k, y + M.sin(a) * r * k, R * q, R * 0.92 * q, f, lw); } }; ring(66, '#fff', 9, 1.1); ring(60, '#fff', 0, 1); portal(c, [x, y, W], (c) => { c.beginPath(); c.arc(x, y, r * 0.96, 0, TAU); }, (c) => scene(c, 'jalan', street, t)); }
};

// ======================================================= sutradara
export const drawFrame = (c, t) => {
  c.save(); c.fillStyle = INK; c.fillRect(0, 0, 1080, 1920); c.beginPath(); c.rect(0, 0, 1080, 1920); c.clip(); c.save();
  // goyangan operator kamera, kembali ke 0 di ujung supaya loop mulus
  const L = clamp(t / 0.5) * clamp((D - t) / 0.5); c.translate(540, 960); c.scale(1.035, 1.035); c.rotate(noise(t * 0.7 + 50) * 0.008 * L); c.translate(-540 + noise(t * 0.9) * 13 * L, -960 + noise(t * 0.8 + 20) * 13 * L);
  if (t < T.lab) scene(c, 'kamarA', kamarA, t); else if (t < T.kamar2) scene(c, 'lab', lab, t); else if (t < T.perut) scene(c, 'kamarB', kamarB, t); else if (t < T.kosmos) scene(c, 'perut', perut, t); else if (t < T.jalan) scene(c, 'kosmos', kosmos, t); else if (t < T.out) scene(c, 'jalan', street, t); else scene(c, 'keluar', (c, t) => kamarA(c, t, 1), t);
  c.restore();
  const v = c.createRadialGradient(540, 900, 620, 540, 960, 1250); v.addColorStop(0, 'rgba(20,5,40,0)'); v.addColorStop(1, 'rgba(20,5,40,.42)'); c.fillStyle = v; c.fillRect(0, 0, 1080, 1920); c.restore();
};
