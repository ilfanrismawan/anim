// @ts-nocheck
// Alat gambar 2D (canvas) + rig karakter. Semua fungsi murni dari waktu, jadi aman untuk render paralel.
import WORDS from './words.json';
import DUR from './durasi.json';
export const INK = '#20122b', TAU = Math.PI * 2;
const M = Math;
const LINE = Object.fromEntries(WORDS.map((l) => [l.id, l]));
/** waktu mulai kata ke-i pada baris id */
export const w = (id, i = 0) => LINE[id].words[i][1];
export const lineEnd = (id) => LINE[id].end;
export const D = DUR.D; // = panjang rekaman VO asli
export const speaking = (id, t) => LINE[id].words.some(([, a, b]) => t >= a && t <= b);

export const clamp = (x, a = 0, b = 1) => M.min(b, M.max(a, x));
export const mix = (a, b, p) => a + (b - a) * p;
export const E = {
  lin: (p) => p, io: (p) => (p < 0.5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2), out: (p) => 1 - (1 - p) ** 3, in: (p) => p ** 3,
  sine: (p) => 0.5 - M.cos(p * M.PI) / 2,
  back: (p) => 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2,
  el: (p) => (p <= 0 ? 0 : p >= 1 ? 1 : 2 ** (-9 * p) * M.sin((p * 9 - 0.75) * 2.094) + 1),
};
/** 0→1 mulai t0 selama d */
export const pr = (t, t0, d = 0.4, e = E.out) => e(clamp((t - t0) / d));
export const osc = (t, f = 1, ph = 0) => M.sin(TAU * (f * t + ph));
export const rnd = (i) => { const x = M.sin(i * 127.1 + 311.7) * 43758.5453; return x - M.floor(x); };
export const noise = (t) => { const i = M.floor(t), f = t - i, u = f * f * (3 - 2 * f); return mix(rnd(i), rnd(i + 1), u) * 2 - 1; };
export const kf = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) return mix(ks[i - 1][1], ks[i][1], (ks[i][2] || E.io)((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0]))); return ks[ks.length - 1][1]; };

// ---------- bentuk
export const at = (c, x, y, f, rot = 0, sx = 1, sy = sx) => { if (M.abs(sx) < 1e-3 || M.abs(sy) < 1e-3) return; c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx, sy); f(c); c.restore(); };
export const paint = (c, fill, lw = 8, ink = INK) => { if (fill) { c.fillStyle = fill; c.fill(); } if (lw) { c.lineWidth = lw; c.strokeStyle = ink; c.lineJoin = c.lineCap = 'round'; c.stroke(); } };
export const el = (c, x, y, rx, ry, fill, lw = 8, rot = 0, ink = INK) => { c.beginPath(); c.ellipse(x, y, M.max(0, rx), M.max(0, ry), rot, 0, TAU); paint(c, fill, lw, ink); };
export const rr = (c, x, y, W, H, r, fill, lw = 8, ink = INK) => { c.beginPath(); c.roundRect(x, y, W, H, r); paint(c, fill, lw, ink); };
export const poly = (c, p, fill, lw = 8, close = true, ink = INK) => { c.beginPath(); p.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); if (close) c.closePath(); paint(c, fill, lw, ink); };
/** path SVG */
export const pa = (c, d, fill, lw = 8, ink = INK) => { const p = new Path2D(d); if (fill) { c.fillStyle = fill; c.fill(p); } if (lw) { c.lineWidth = lw; c.strokeStyle = ink; c.lineJoin = c.lineCap = 'round'; c.stroke(p); } };
export const ln = (c, pts, col, lw) => { c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = c.lineJoin = 'round'; c.stroke(); };
export const tx = (c, s, x, y, size, fill = '#fff', o = {}) => { c.font = `${o.w || 900} ${size}px ${o.f || "'Arial Black',Arial"}`; c.textAlign = o.a || 'center'; c.textBaseline = 'middle'; if (o.ol) { c.lineJoin = 'round'; c.strokeStyle = o.ink || INK; c.lineWidth = o.ol; c.strokeText(s, x, y); } c.fillStyle = fill; c.fillText(s, x, y); };
export const grad = (c, x0, y0, x1, y1, st) => { const g = c.createLinearGradient(x0, y0, x1, y1); st.forEach(([o, k]) => g.addColorStop(o, k)); return g; };
export const glow = (c, x, y, r, rgb, a = 1, op = 'lighter') => { if (r <= 0 || a <= 0) return; c.save(); c.globalCompositeOperation = op; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(0.4, `rgba(${rgb},${a * 0.4})`); g.addColorStop(1, `rgba(${rgb},0)`); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore(); };
export const rays = (c, x, y, r, n, rot, fill) => { c.fillStyle = fill; for (let i = 0; i < n; i++) { const a = rot + (i / n) * TAU; c.beginPath(); c.moveTo(x, y); c.lineTo(x + M.cos(a) * r, y + M.sin(a) * r); c.lineTo(x + M.cos(a + M.PI / n) * r, y + M.sin(a + M.PI / n) * r); c.fill(); } };
export const star = (c, x, y, r, fill, lw = 6, n = 5, k = 0.45, rot = -M.PI / 2) => poly(c, Array.from({ length: n * 2 }, (_, i) => { const R = i % 2 ? r * k : r, a = rot + (i * M.PI) / n; return [x + M.cos(a) * R, y + M.sin(a) * R]; }), fill, lw);
export const heart = (c, x, y, s, fill = '#ff4d8d', lw = 6) => at(c, x, y, () => pa(c, 'M0 30C-60 -10 -40 -50 -12 -42C-4 -40 0 -30 0 -26C0 -30 4 -40 12 -42C40 -50 60 -10 0 30Z', fill, lw / s), 0, s);
export const flame = (c, x, y, h, t, seed = 0) => { const wv = (k) => noise(t * 7 + seed * 9 + k) * h * 0.13; [['#ff5a1f', 1], ['#ffb01f', 0.66], ['#fff1a0', 0.34]].forEach(([col, k], i) => { const H = h * k * (0.9 + 0.16 * noise(t * 9 + seed * 5)), W = h * 0.3 * k; c.beginPath(); c.moveTo(x - W, y); c.bezierCurveTo(x - W * 1.5, y - H * 0.45, x - W * 0.2 + wv(1), y - H * 0.5, x + wv(2) * 1.3, y - H); c.bezierCurveTo(x + W * 0.5 + wv(3), y - H * 0.6, x + W * 1.6, y - H * 0.4, x + W, y); c.quadraticCurveTo(x, y + W * 0.6, x - W, y); paint(c, col, i ? 0 : 7); }); };
export const toa = (c, x, y, s, rot = 0) => at(c, x, y, () => { rr(c, -95, -34, 70, 68, 16, '#8b93a7', 8); pa(c, 'M-40 -30L70 -92V92L-40 30Z', '#e9edf5', 8); el(c, 72, 0, 26, 94, '#c3cad9', 8); el(c, 76, 0, 12, 60, '#4b4560', 6); }, rot, s);
export const waves = (c, x, y, t, t0, n, r, col, a0 = -0.7, a1 = 0.7, lw = 12) => { for (let i = 0; i < n; i++) { const p = ((t - t0) * 1.6 + i / n) % 1; if (t < t0) return; c.globalAlpha = 1 - p; c.beginPath(); c.arc(x, y, 40 + p * r, a0, a1); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.stroke(); } c.globalAlpha = 1; };

// ---------- benda
/** potongan ban seperti potongan semangka, gigit 0..1 */
export const tireSlice = (c, x, y, s, rot = 0, bite = 0) => at(c, x, y, () => {
  c.beginPath(); c.moveTo(-70, 0); c.arc(0, 0, 70, M.PI, 0, true); c.lineTo(32, 0); c.arc(0, 0, 32, 0, M.PI); c.closePath(); paint(c, '#3a3a4a', 8);
  for (let i = 0; i < 6; i++) { const a = ((i + 0.5) / 6) * M.PI; ln(c, [[M.cos(a) * 58, M.sin(a) * 58], [M.cos(a) * 70, M.sin(a) * 70]], '#0f0f18', 8); }
  c.beginPath(); c.arc(0, 0, 46, 0.2, M.PI - 0.2); c.strokeStyle = '#6a6a82'; c.lineWidth = 6; c.stroke();
}, rot, s);
export const wheel = (c, x, y, r, rot, bites = 0) => at(c, x, y, () => {
  const b0 = 2.75, b1 = 3.85; // celah gigitan di kiri
  c.beginPath();
  if (bites) { c.arc(0, 0, r, b1, b0 + TAU); const n = 4; for (let i = 0; i < n; i++) { const a = mix(b0, b1, (i + 0.5) / n); c.arc(M.cos(a) * r * 0.86, M.sin(a) * r * 0.86, r * 0.16, a - 1.4, a + 1.4 - TAU, true); } c.closePath(); } else c.arc(0, 0, r, 0, TAU);
  paint(c, '#33333f', 10);
  for (let i = 0; i < 26; i++) { const a = (i / 26) * TAU + rot; const n = ((a % TAU) + TAU) % TAU; if (bites && n > b0 - 0.1 && n < b1 + 0.1) continue; ln(c, [[M.cos(a) * r * 0.86, M.sin(a) * r * 0.86], [M.cos(a + 0.07) * r * 0.98, M.sin(a + 0.07) * r * 0.98]], '#14141d', 13); }
  el(c, 0, 0, r * 0.66, r * 0.66, '#4a4a5c', 6); el(c, 0, 0, r * 0.5, r * 0.5, '#ffb51c', 9); el(c, 0, 0, r * 0.36, r * 0.36, '#e08a00', 5);
  for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU + rot; el(c, M.cos(a) * r * 0.25, M.sin(a) * r * 0.25, r * 0.045, r * 0.045, '#ffe08a', 4); }
  el(c, 0, 0, r * 0.12, r * 0.12, '#ffd45c', 6);
}, 0, 1);
export const melon = (c, x, y, s, rot, t, shades = true) => at(c, x, y, () => {
  el(c, 0, 0, 100, 88, '#2fa84f', 8); c.save(); c.beginPath(); c.ellipse(0, 0, 96, 84, 0, 0, TAU); c.clip(); for (let i = -3; i <= 3; i++) { c.beginPath(); c.ellipse(0, 0, M.abs(i) * 30 + 4, 92, 0, i < 0 ? M.PI / 2 : -M.PI / 2, i < 0 ? 1.5 * M.PI : M.PI / 2); c.strokeStyle = '#166b32'; c.lineWidth = 12; c.stroke(); } c.restore();
  if (shades) { rr(c, -70, -36, 62, 40, 12, '#15101f', 6); rr(c, 8, -36, 62, 40, 12, '#15101f', 6); ln(c, [[-10, -24], [10, -24]], INK, 8); ln(c, [[-58, -26], [-40, -10]], '#fff', 5); ln(c, [[20, -26], [38, -10]], '#fff', 5); pa(c, 'M-30 30Q0 62 34 24Q4 40 -30 30Z', '#fff', 6); }
}, rot, s);
/** paha ayam goreng; bite 0..1 */
export const drumstick = (c, x, y, s, rot = 0, bite = 0) => at(c, x, y, () => {
  rr(c, -12, 30, 24, 76, 10, '#fff4e0', 7); el(c, -14, 110, 17, 15, '#fff4e0', 7); el(c, 14, 110, 17, 15, '#fff4e0', 7); rr(c, -10, 30, 20, 70, 8, '#fff4e0', 0);
  c.beginPath(); c.ellipse(0, -20, 62, 74, 0, 0, TAU); if (bite > 0) for (let i = 0; i < 3; i++) { const a = -0.9 + i * 0.35; c.moveTo(M.cos(a) * 62 + 26 * bite, -20 + M.sin(a) * 74); c.arc(M.cos(a) * 62, -20 + M.sin(a) * 74, 26 * bite, 0, TAU); }
  c.fillStyle = '#c8742c'; c.fill('evenodd'); c.lineWidth = 7; c.strokeStyle = INK; c.stroke();
  for (let i = 0; i < 9; i++) el(c, (rnd(i) - 0.5) * 80, -60 + rnd(i + 3) * 90, 9, 6, '#e8a14a', 0, rnd(i) * 3);
}, rot, s);
export const nasiPiring = (c, x, y, s) => at(c, x, y, () => {
  el(c, 0, 16, 150, 46, '#e9f4ff', 8); el(c, 0, 8, 118, 32, '#fff', 0);
  pa(c, 'M-96 10C-96 -60 -50 -96 -6 -96C44 -96 86 -60 86 10Z', '#fffdf6', 7); for (let i = 0; i < 22; i++) el(c, -76 + rnd(i) * 150, -70 + rnd(i + 5) * 70, 8, 4, '#efe6d2', 0, rnd(i + 2) * 3);
  drumstick(c, 92, -22, 0.62, 0.7); el(c, -112, 6, 26, 14, '#e8334a', 5); el(c, 40, 16, 26, 10, '#7be08a', 5);
}, 0, s);
export const cat = (c, x, y, s, t, o = {}) => at(c, x, y, () => {
  const sk = o.shock || 0; if (o.rot) c.rotate(o.rot); if (sk > 0) for (let i = 0; i < 14; i++) { const a = -M.PI * 0.95 + (i / 13) * M.PI * 0.9, r0 = 120, r1 = 120 + sk * (60 + 30 * rnd(i)); poly(c, [[M.cos(a - 0.12) * r0, -150 + M.sin(a - 0.12) * r0 * 0.9], [M.cos(a) * r1, -150 + M.sin(a) * r1 * 0.9], [M.cos(a + 0.12) * r0, -150 + M.sin(a + 0.12) * r0 * 0.9]], '#ff9a3c', 6); }
  const bl = (t * 0.41 + 50.3) % 1 < 0.03, tail = osc(t, 0.5) * 24;
  c.beginPath(); c.moveTo(60, -20); c.bezierCurveTo(150, 0, 150 + tail, -90, 110 + tail, -140); c.strokeStyle = INK; c.lineWidth = 42; c.lineCap = 'round'; c.stroke(); c.strokeStyle = '#ff9a3c'; c.lineWidth = 27; c.stroke();
  pa(c, 'M-76 0C-96 -110 -50 -150 0 -150C50 -150 96 -110 76 0Z', '#ff9a3c', 8); pa(c, 'M-36 0C-46 -70 -20 -90 0 -90C20 -90 46 -70 36 0Z', '#fff0d8', 0);
  el(c, -32, -4, 24, 14, '#fff0d8', 6); el(c, 32, -4, 24, 14, '#fff0d8', 6);
  c.translate(osc(t, 0.23) * 4, -178 + osc(t, 0.6) * 3); c.rotate(o.tilt || osc(t, 0.17) * 0.06);
  pa(c, 'M-78 -20L-74 -92L-26 -60Z', '#ff9a3c', 8); pa(c, 'M78 -20L74 -92L26 -60Z', '#ff9a3c', 8); pa(c, 'M-62 -44L-62 -72L-42 -58Z', '#ff7d8e', 0); pa(c, 'M62 -44L62 -72L42 -58Z', '#ff7d8e', 0);
  el(c, 0, 0, 92, 70, '#ff9a3c', 8); el(c, 0, 26, 46, 32, '#fff0d8', 0);
  [-1, 0, 1].forEach((i) => ln(c, [[i * 18, -62], [i * 14, -40]], '#d96a12', 8));
  [-1, 1].forEach((d) => { if (sk > 0.3) { el(c, d * 40, -8, 23 + sk * 13, 23 + sk * 15, '#fff', 5); el(c, d * 40, -8, 5, 6, INK, 0); ln(c, [[d * 60, 18], [d * 104, 10]], INK, 4); ln(c, [[d * 60, 28], [d * 102, 32]], INK, 4); return; } if (bl) ln(c, [[d * 40 - 18, -8], [d * 40 + 18, -8]], INK, 7); else { el(c, d * 40, -8, 23, 23, '#fff', 5); el(c, d * 40 + (o.lx || 0) * 9, -8 + (o.ly || 0) * 9, 8, 10, INK, 0); } ln(c, [[d * 60, 18], [d * 104, 10]], INK, 4); ln(c, [[d * 60, 28], [d * 102, 32]], INK, 4); });
  pa(c, 'M-9 12H9L0 22Z', '#ff6b81', 4); o.mouth ? el(c, 0, 38, 12, 14 * o.mouth, '#7a1f3a', 5) : ln(c, [[-16, 38], [0, 32], [16, 38]], INK, 5);
}, 0, s);

// ---------- rig manusia; asal = pinggul, tinggi ±620
const limb = (c, a, b, d, wd, col) => { c.beginPath(); c.moveTo(...a); c.quadraticCurveTo(...b, ...d); c.lineCap = 'round'; c.strokeStyle = INK; c.lineWidth = wd + 15; c.stroke(); c.strokeStyle = col; c.lineWidth = wd; c.stroke(); };
const bend = (a, d, L, dir) => { const dx = d[0] - a[0], dy = d[1] - a[1], q = M.hypot(dx, dy) || 1, h = M.sqrt(M.max(0, L * L - q * q)) * 0.8; return [(a[0] + d[0]) / 2 + (-dy / q) * h * dir, (a[1] + d[1]) / 2 + (dx / q) * h * dir]; };
const eye = (c, x, y, o, d) => {
  const e = o.eyes || 'open', lash = o.lash;
  if (e === 'sein') { const on = o.sein === 'both' ? o.blinkOn : o.blinkOn === (d < 0); rr(c, x - 40, y - 32, 80, 62, 22, '#2b2b38', 7); rr(c, x - 30, y - 23, 60, 44, 15, on ? '#ffb300' : '#8a4b06', 5); [-12, 4].forEach((k) => ln(c, [[x - 24, y + k], [x + 24, y + k]], on ? '#fff3b0' : '#b56a14', 4)); if (on) { glow(c, x, y, 125, '255,150,20', 0.6); el(c, x, y, 13, 11, '#fffbe0', 0); } return; }
  if (e === 'sleep' || o.blink) { c.beginPath(); c.arc(x, y - 8, 27, 0.25, M.PI - 0.25); c.strokeStyle = INK; c.lineWidth = 8; c.lineCap = 'round'; c.stroke(); if (lash) [0.5, 1.05, 1.6].forEach((a) => { const q = d < 0 ? M.PI - a : a; ln(c, [[x + M.cos(q) * 27, y - 8 + M.sin(q) * 27], [x + M.cos(q) * 42, y - 8 + M.sin(q) * 42]], INK, 6); }); return; }
  if (e === 'happy') { c.beginPath(); c.arc(x, y + 12, 28, M.PI + 0.3, -0.3); c.strokeStyle = INK; c.lineWidth = 10; c.lineCap = 'round'; c.stroke(); return; }
  const W = e === 'wide', ry = W ? 46 : e === 'half' ? 34 : 39, rx = W ? 38 : 33; el(c, x, y, rx, ry, '#fff', 7);
  const lx = x + (o.lx || 0) * 13, ly = y + (o.ly || 0) * 14; if (W) el(c, lx, ly, 11, 12, INK, 0); else { el(c, lx, ly, 20, 23, o.iris || '#6b3a1e', 0); el(c, lx, ly, 11, 13, INK, 0); el(c, lx - 7, ly - 9, 7, 8, '#fff', 0); el(c, lx + 8, ly + 8, 3.5, 4, '#fff', 0); }
  if (e === 'half') { c.save(); c.beginPath(); c.ellipse(x, y, rx + 1, ry + 1, 0, 0, TAU); c.clip(); c.fillStyle = o.skin; c.fillRect(x - 50, y - 60, 100, 48); ln(c, [[x - 50, y - 12], [x + 50, y - 12]], INK, 7); c.restore(); }
  if (lash) [[-0.15, 20], [-0.6, 18], [-1.0, 14]].forEach(([a, L]) => { const q = d < 0 ? M.PI - a : a; ln(c, [[x + M.cos(q) * rx, y + M.sin(q) * ry], [x + M.cos(q) * (rx + L), y + M.sin(q) * (ry + L)]], INK, 6); });
};
const mouth = (c, o) => {
  const k = o.mouth ?? 0, lip = o.lip || '#a83246';
  if (o.m === 'flat') return ln(c, [[-22, 0], [22, 0]], INK, 8);
  if (o.m === 'grin') { pa(c, 'M-42 -12Q0 6 42 -12Q36 40 0 40Q-36 40 -42 -12Z', '#fff', 8); ln(c, [[-36, 12], [36, 12]], INK, 4); return; }
  if (o.m === 'sad') { c.beginPath(); c.arc(0, 26, 24, M.PI + 0.5, -0.5); c.strokeStyle = INK; c.lineWidth = 8; c.stroke(); return; }
  if (k < 0.08) { pa(c, 'M-24 -4Q-12 -12 0 -5Q12 -12 24 -4Q0 20 -24 -4Z', lip, 5); ln(c, [[-24, -4], [0, 1], [24, -4]], INK, 4); return; }
  el(c, 0, 4, 17 + k * 13, 8 + k * 26, '#5e1530', 8, 0, o.lash ? lip : INK); c.save(); c.beginPath(); c.ellipse(0, 4, 13 + k * 13, 4 + k * 26, 0, 0, TAU); c.clip(); el(c, 0, 16 + k * 18, 20, 12 + k * 6, '#ff7d93', 0); c.restore();
};
export const person = (c, o) => at(c, o.x, o.y, () => {
  const skin = o.skin || '#f3bd92', hd = o.hd || 0, tw = o.tw || 62, belly = o.belly || 0, top = o.top || '#ffc83d', pants = o.pants || '#ff7fb0';
  const br = osc(o.t || 0, 0.45) * 3, sh = -178 + br;
  const LF = o.lf || [-44, 190], RF = o.rf || [44, 190], LH = o.lh || [-105, -20], RH = o.rh || [105, -20], S1 = [-tw + 10, sh + 24], S2 = [tw - 10, sh + 24];
  const le = o.le || bend(S1, LH, 108, 1), re = o.re || bend(S2, RH, 108, -1);
  const lk = o.lk || bend([-30, -10], LF, 100, 1), rk = o.rk || bend([30, -10], RF, 100, -1);
  const hx = o.hx || 0, hy = sh - 128 + hd, armW = o.armW || 27, sleeve = o.sleeve || top, hand = o.hand || skin;
  const head = (f) => at(c, hx, hy + 80, () => { c.translate(0, -80); f(); }, o.hr || 0, o.hs || 1);
  o.behind && o.behind(c);
  head(() => o.hairB && o.hairB(c, o));
  if (o.skirt) { limb(c, [-26, 40], lk, LF, 25, skin); limb(c, [26, 40], rk, RF, 25, skin); }
  else { limb(c, [-28, -8], lk, LF, o.legW || 38, pants); limb(c, [28, -8], rk, RF, o.legW || 38, pants); }
  if (!o.nofeet) [[LF, -1], [RF, 1]].forEach(([p, d]) => at(c, p[0], p[1], () => { pa(c, 'M-20 -14H20L42 8Q44 20 30 20H-20Z', o.shoe || '#fff', 7); }, 0, d, 1));
  const armB = o.armBack ? [0, 1].filter((i) => o.armBack[i]) : [];
  const arm = (i) => { const [s, e, h] = i ? [S2, re, RH] : [S1, le, LH]; limb(c, s, e, h, armW, o.longSleeve ? sleeve : skin); if (!o.longSleeve) { const m = [mix(s[0], e[0], 0.55), mix(s[1], e[1], 0.55)]; limb(c, s, [(s[0] + m[0]) / 2, (s[1] + m[1]) / 2], m, armW + 10, sleeve); } (o.held && o.held[i]) && o.held[i](c, h); el(c, h[0], h[1], 21, 20, hand, 7); o.finger && o.finger[i] && limb(c, h, [(h[0] + o.finger[i][0]) / 2, (h[1] + o.finger[i][1]) / 2], o.finger[i], 11, hand); };
  armB.forEach(arm);
  rr(c, -15, sh - 34, 30, 54, 8, skin, 7);
  const bot = o.skirt ? 70 : 14, bw = o.skirt ? tw + 34 : tw - 2 + belly;
  c.beginPath(); c.moveTo(-tw + 18, sh); c.quadraticCurveTo(0, sh + 14, tw - 18, sh); c.quadraticCurveTo(tw + 4, sh + 6, tw + 2 + belly * 0.6, sh + 60); c.quadraticCurveTo(tw + belly * 1.3, -40, bw, bot); c.quadraticCurveTo(0, bot + 18, -bw, bot); c.quadraticCurveTo(-tw - belly * 1.3, -40, -tw - 2 - belly * 0.6, sh + 60); c.quadraticCurveTo(-tw - 4, sh + 6, -tw + 18, sh); c.closePath(); paint(c, top, 0);
  c.save(); c.clip(); o.print && o.print(c, sh); c.fillStyle = 'rgba(40,10,60,.16)'; c.fillRect(tw - 22 + belly * 0.5, sh - 10, 200, 300); c.restore(); paint(c, null, 8);
  o.front && o.front(c, sh);
  [0, 1].filter((i) => !armB.includes(i) && !o.armFront).forEach(arm);
  head(() => {
    const L = (o.lx || 0) * 8, V = (o.ly || 0) * 6;
    [-1, 1].forEach((d) => { el(c, d * 108, 8, 20, 25, skin, 7); o.earring && el(c, d * 110, 42, 9, 13, '#ffd23f', 5); });
    pa(c, 'M-110 -10C-112 -96 -60 -118 0 -118C60 -118 112 -96 110 -10C110 60 62 98 0 98C-62 98 -110 60 -110 -10Z', skin, 8);
    o.blush !== false && [-1, 1].forEach((d) => el(c, d * 70 + L, 40 + V, 22, 13, o.blushC || 'rgba(255,80,110,.38)', 0));
    o.wr && [-1, 1].forEach((d) => { ln(c, [[d * 84, 24], [d * 66, 32]], 'rgba(60,20,30,.5)', 5); ln(c, [[d * 50, 60], [d * 38, 76]], 'rgba(60,20,30,.5)', 5); });
    at(c, L, V, () => { eye(c, -43, 4, o, -1); eye(c, 43, 4, o, 1);
      const bz = o.brow || 0; [-1, 1].forEach((d) => ln(c, [[d * 70, -54 - bz * -8 + (o.browY || 0)], [d * 26, -56 + bz * 14 + (o.browY || 0)]], o.browC || INK, o.lash ? 8 : 13));
      o.glasses && [-1, 1].forEach((d) => el(c, d * 43, 6, 43, 42, 'rgba(190,230,255,.25)', 7));
      pa(c, 'M-7 30Q0 40 8 30', null, 6); at(c, 0, 62 + (o.mus ? 8 : 0), () => mouth(c, o)); o.mus && pa(c, 'M0 44C-20 34 -52 44 -58 62C-34 58 -14 62 0 56C14 62 34 58 58 62C52 44 20 34 0 44Z', '#2b1b1b', 5); });
    o.hairF && o.hairF(c, o); o.onHead && o.onHead(c, o);
  });
  o.armFront && [0, 1].filter((i) => !armB.includes(i)).forEach(arm);
}, o.rot || 0, (o.s || 1) * (o.flip ? -1 : 1), o.s || 1);

// ---------- JULE (perempuan, VO bilang "lelaki")
const HAIR = '#3a1c4a';
export const jule = (c, o) => { const sw = osc(o.t, 0.5) * 8 + (o.sway || 0); person(c, {
  lash: 1, earring: 1, lip: '#e0366f', pants: '#7fd6ff', shoe: '#ff8fc0', blink: !o.eyes && (o.t * 0.37 + 50.5) % 1 < 0.035,
  print: (c, sh) => { if (o.suit) { c.fillStyle = '#ffcf3a'; c.fillRect(-80, -30, 160, 60); poly(c, [[-60, sh + 20], [60, sh + 20], [30, sh + 110], [-30, sh + 110]], '#a3142a', 6); return; } for (let i = 0; i < 14; i++) star(c, rnd(i + 2) * 130 - 65, sh + 14 + (i / 14) * 190, 9, '#fff3c4', 0); at(c, 0, sh + 82, () => { el(c, 0, 0, 27, 21, '#fff', 5); el(c, 24, -8, 10, 6, '#ff8a2a', 4); el(c, 8, -5, 3.5, 4, INK, 0); }); },
  hairB: (c) => { pa(c, `M-112 -30C-150 40 ${-150 + sw} 150 ${-120 + sw} 226C-70 250 70 250 ${120 + sw} 226C${150 + sw} 150 150 40 112 -30Z`, HAIR, 8); pa(c, `M${-139 + sw} 184Q${-134 + sw} 210 ${-120 + sw} 226C-70 250 70 250 ${120 + sw} 226Q${134 + sw} 210 ${139 + sw} 184Q${126 + sw} 200 ${112 + sw} 182Q${96 + sw} 204 ${80 + sw} 186Q0 214 ${-80 + sw} 186Q${-96 + sw} 204 ${-112 + sw} 182Q${-126 + sw} 200 ${-139 + sw} 184Z`, '#ff5fa8', 0); },
  hairF: (c) => { pa(c, 'M-116 14C-130 -70 -90 -136 0 -138C90 -136 130 -70 116 14C104 -10 98 -34 92 -52C60 -50 22 -62 4 -86C-20 -56 -60 -46 -92 -50C-98 -34 -104 -10 -116 14Z', HAIR, 8); pa(c, 'M-70 -98Q-30 -124 20 -120', null, 9, '#7a4a94'); at(c, 78, -108, () => { pa(c, 'M0 0C-20 -44 -64 -40 -56 -4C-52 24 -18 20 0 0Z', '#ff4d94', 7); pa(c, 'M0 0C20 -44 64 -40 56 -4C52 24 18 20 0 0Z', '#ff4d94', 7); el(c, 0, 0, 14, 14, '#ffd23f', 6); }, 0.35 + osc(o.t, 0.9) * 0.05); },
  ...o }); };

// ---------- PAK WOWO (tokoh fiksi: bapak kumis, peci, sarung)
export const wowo = (c, o) => person(c, { tw: 76, belly: 34, skin: '#d99a6c', top: '#2f9c8f', pants: '#7b3f8c', sleeve: '#2f9c8f', mus: 1, wr: 1, eyes: 'half', shoe: '#8a5a2b', blush: false, armW: 30, iris: '#2b1b1b',
  print: (c, sh) => { for (let i = 0; i < 40; i++) { const x = ((i % 6) - 2.5) * 42 + (M.floor(i / 6) % 2) * 20, y = sh + 20 + M.floor(i / 6) * 34; el(c, x, y, 12, 7, '#f7d774', 0, 0.7); el(c, x, y, 5, 3, '#8a3f1d', 0, 0.7); } ln(c, [[0, sh], [0, 40]], '#1c6b62', 5); },
  hairF: (c) => { pa(c, 'M-108 -52L-88 -150Q0 -176 88 -150L108 -52Q0 -84 -108 -52Z', '#1d1726', 8); pa(c, 'M-84 -136Q0 -160 84 -136', null, 6, '#51456a'); }, ...o });
export const sarung = (c) => { c.beginPath(); c.moveTo(-84, -16); c.quadraticCurveTo(0, 10, 84, -16); c.lineTo(92, 150); c.quadraticCurveTo(0, 176, -92, 150); c.closePath(); paint(c, '#8c3fa0', 0); c.save(); c.clip(); for (let i = -3; i < 4; i++) { c.fillStyle = 'rgba(255,220,90,.55)'; c.fillRect(i * 34, -30, 9, 220); c.fillRect(-110, 20 + i * 38, 220, 8); } c.restore(); paint(c, null, 8); };

// ---------- GODZILLA OTAK
export const brain = (c, x, y, s, t, o = {}) => at(c, x, y, () => { const q = 1 + osc(t, 2.2) * 0.03; c.scale(q, 2 - q); pa(c, 'M-92 22C-120 -10 -96 -62 -58 -60C-46 -92 6 -96 18 -76C56 -96 98 -58 88 -30C118 -6 98 44 62 40C40 66 -44 66 -60 42C-78 48 -90 38 -92 22Z', '#ff9db8', 8); ['M0 -78Q-12 -30 4 0Q12 30 0 56', 'M-58 -58Q-30 -44 -40 -18Q-70 -10 -56 14', 'M-84 4Q-66 -2 -56 14Q-34 20 -30 44', 'M18 -74Q44 -56 34 -30Q62 -34 88 -30', 'M34 -30Q22 0 48 8Q74 8 62 40'].forEach((d) => pa(c, d, null, 6, '#d95b84')); o.face && [-1, 1].forEach((d) => { el(c, d * 30, 2, 18, 22, '#fff', 6); el(c, d * 30, 4, 7, 9, INK, 0); }); }, 0, s);
export const kaiju = (c, x, y, s, t, o = {}) => at(c, x, y, () => {
  const G = '#3fb45f', st = osc(t, 1.6, o.ph || 0), tl = osc(t, 1.1, o.ph || 0) * 20;
  pa(c, `M60 -60C150 -20 210 -40 ${250 + tl} -120C${240 + tl} -10 160 40 50 10Z`, G, 8);
  [[-58, -330, 30], [104, -250, 44], [122, -180, 52], [128, -100, 46]].slice(1).forEach(([a, b, q], i) => poly(c, [[a - 26, b + q * 0.6], [a + q, b - q * 0.5], [a + 4, b + q]], '#a86bff', 7));
  el(c, -44, -10 + M.max(0, st) * -22, 44, 30, G, 8); el(c, 44, -10 + M.max(0, -st) * -22, 44, 30, G, 8);
  pa(c, 'M-96 -40C-110 -170 -80 -290 0 -290C80 -290 130 -170 100 -40C70 0 -70 0 -96 -40Z', G, 8); pa(c, 'M-62 -40C-74 -130 -50 -190 0 -190C46 -190 66 -130 56 -40C40 -16 -44 -16 -62 -40Z', '#c9f0a8', 0); [0, 1, 2].forEach((i) => ln(c, [[-52, -70 - i * 34], [48, -70 - i * 34]], '#8fce7a', 6));
  at(c, 0, -300, () => { const mo = o.roar || 0; el(c, 0, 0, 104, 78, G, 8); el(c, 0, 26, 78, 36 + mo * 26, '#6b1232', 8); poly(c, [[-60, 8], [-46, 30], [-32, 8], [-16, 32], [0, 8], [16, 32], [32, 8], [46, 30], [60, 8]], '#fff', 5); [-1, 1].forEach((d) => { el(c, d * 46, -26, 24, 24, '#fff', 6); el(c, d * 42, -24, 8, 10, INK, 0); ln(c, [[d * 74, -62], [d * 22, -44]], INK, 11); }); brain(c, 0, -84, 0.82, t); }, st * 0.05);
  [-1, 1].forEach((d) => limb(c, [d * 78, -200], [d * 130, -180], [d * 112, -140 + st * 10], 24, G));
  o.book && at(c, -120, -150 + st * 10, () => { rr(c, -70, -52, 140, 104, 8, '#e8334a', 8); rr(c, -60, -42, 22, 84, 4, '#fff', 5); tx(c, 'JILID', 14, -20, 30, '#ffe14d'); tx(c, '2', 14, 20, 50, '#fff'); }, -0.12, o.book);
}, 0, s * (o.flip ? -1 : 1), s);
