"""Waltz gothic orisinal (D minor, 3/4) - komposisi + sintesis murni numpy, tanpa sampel.

Pakai:  python tools/bgm/waltz_gothic.py [--stems] [--seed 7] [--bpm 168]
Hasil:  Assets/bgm/waltz_gothic.wav, .mp3 (butuh ffmpeg), .mid
Ubah MEL_A / MEL_C / PIZZ_B / akor di bawah untuk mengganti lagunya.
"""
import argparse, functools, os, struct, subprocess, wave
import numpy as np
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("--stems", action="store_true")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--bpm", type=float, default=168)
ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "Assets", "bgm", "waltz_gothic"))
A = ap.parse_args()
SR = 48000
rng = np.random.default_rng(A.seed)

# ------------------------------------------------------------------ teori
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def midi(s):
    p = PC[s[0]] + s.count("#") - s[1:].count("b")
    return p + 12 * (int(s[-1]) + 1)
def hz(m): return 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
QUAL = {"m": [0, 3, 7], "": [0, 4, 7], "7": [0, 4, 7, 10], "m6": [0, 3, 7, 9], "o": [0, 3, 6, 9]}
def chord(s):
    """'Gm/F' -> (pitch class akor, pitch class bas)"""
    top, _, bass = s.partition("/")
    n = 2 if top[1:2] in ("#", "b") else 1
    root = midi(top[:n] + "0") % 12
    return [(root + i) % 12 for i in QUAL[top[n:]]], (midi(bass + "0") % 12 if bass else root)

CH_I = "Dm Dm Dm A7 Dm Eb/G A7 A7".split()
CH_A = "Dm Dm Gm6 A7 Bb Gm Eb/G A7 Dm D7/F# Gm C#o Dm/A Eb A7 Dm".split()
CH_B = "Gm Ebm Gm A7 Dm Bbm Dm E7 A7 Eb A7 Eb Bbm Gm Bo C#o".split()
CH_C = "Dm Dm/C Bb A7 Gm Dm/F Eb A7 Dm Dm/C Bb F/A Gm Dm/A A7 Dm".split()
CH_X = "Dm Eb Dm Eb/G Dm/A Bb A7 A7".split()
CH_Z = "Dm Eb/G Dm A7 Dm Gm6 Dm/A Eb A7 Dm Dm Dm".split()

MEL_A = """A3:2 D4:1 | F4:2 E4:.5 D4:.5 | E4:2 Bb3:1 | C#4:2 A3:1 | D4:2 F4:1 | Bb4:2 A4:.5 G4:.5 |
G4:1 Eb4:1 Bb3:1 | A3:1 C#4:1 E4:1 | A4:2 G4:.5 F4:.5 | F#4:1.5 G4:.5 A4:1 | Bb4:2 D4:1 | Bb4:1 G4:1 E4:1 |
F4:2 E4:.5 D4:.5 | Eb4:2 G4:1 | C#4:1.5 Bb3:.5 C#4:1 | D4:2.6 r:.4"""
MEL_C = """D5:2 A4:1 | F5:2.5 E5:.5 | D5:1 F5:1 Bb5:1 | A5:2 G5:.5 E5:.5 | G5:2 D5:1 | F5:2.5 E5:.5 | Eb5:1 G5:1 Bb5:1 |
A5:3 | A5:2 F5:1 | D6:2.5 C6:.5 | Bb5:1 A5:1 F5:1 | A5:2 C6:1 | Bb5:2 G5:1 | F5:1 A5:1 D6:1 | C#6:1.5 Bb5:.5 E5:1 | D5:2.6 r:.4"""
PIZZ_B = """D5:.5 r:.5 Bb4:.5 A4:.5 Bb4:1 | Gb4:.5 r:1 Bb4:.5 Eb5:1 | D5:.5 C#5:.5 D5:.5 r:.5 G4:1 | A4:.5 r:.5 C#5:.5 E5:.5 r:1 |
F5:.5 r:.5 D5:.5 C#5:.5 D5:1 | Db5:.5 r:1 F5:.5 Bb5:1 | A5:.5 G#5:.5 A5:.5 r:.5 D5:1 | B4:.5 r:.5 D5:.5 G#5:.5 r:1 |
A5:.5 r:.5 E5:.5 r:.5 C#5:1 | r:.5 Bb4:.5 G4:.5 r:1.5 | A4:.5 r:.5 C#5:.5 r:.5 E5:1 | r:.5 G5:.5 Eb5:.5 r:1.5 |
F5:.5 Db5:.5 Bb4:.5 r:1.5 | D5:.5 Bb4:.5 G4:.5 r:1.5 | F4:.5 G#4:.5 B4:.5 D5:.5 F5:.5 r:.5 | E5:.5 G5:.5 Bb5:.5 r:1.5"""
MEL_X = """r:1 A5:1 F5:1 | r:1 G5:1 Eb5:1 | r:1 D6:.5 C#6:.5 D6:1 | Bb5:1 G5:1 Eb5:1 | r:1 F5:1 A5:1 | r:1 D5:1 F5:1 | E5:1 C#5:1 r:1 | A4:1 r:2"""
MEL_Z = """A3:2 D4:1 | G4:2 Eb4:1 | F4:2 E4:.5 D4:.5 | C#4:3 | A3:2 F3:1 | E3:2 Bb3:1 | A3:2 F3:1 | G3:2 Bb3:1 | C#3:2 E3:1 | D3:5 r:1"""

def parse(txt, bar0, tr=0):
    """-> [(beat mulai, durasi beat, midi)]"""
    out, b = [], bar0 * 3.0
    for tok in txt.replace("|", " ").split():
        n, d = tok.split(":"); d = float(d)
        if n != "r": out.append((b, d, midi(n) + tr))
        b += d
    return out

# ------------------------------------------------------------------ bentuk lagu
SECT = [("intro", CH_I, 0), ("A1", CH_A, 0), ("A2", CH_A, 0), ("B", CH_B, 0), ("C1", CH_C, 0),
        ("X", CH_X, 0), ("A3", CH_A, 0), ("C2", CH_C[:14] + ["E", "Bb7"], 1), ("coda", CH_Z, 0)]
start, bars = {}, []
for name, chs, tr in SECT:
    start[name] = len(bars)
    for i, c in enumerate(chs):
        p, b = chord(c)
        # dua birama terakhir C2 langsung ditulis untuk kembali ke Dm: Eb lalu A7
        if name == "C2" and i >= 14: p, b = chord(["Eb", "A7"][i - 14]); t = 0
        else: t = tr
        bars.append((name, i, [(x + t) % 12 for x in p], (b + t) % 12))
NB = len(bars)
DYN = {"intro": (.42, .50), "A1": (.50, .60), "A2": (.58, .72), "B": (.50, .68), "C1": (.78, .98),
       "X": (.42, .40), "A3": (.62, .85), "C2": (.92, 1.08), "coda": (.55, .34)}
def dyn(beat):
    n, i, _, _ = bars[min(int(beat // 3), NB - 1)]
    a, b = DYN[n]; L = sum(x[0] == n for x in bars)
    return a + (b - a) * (beat / 3 - start[n]) / L

# peta waktu: rubato per birama + ayunan waltz (ketukan 2 sedikit maju)
q = 60 / A.bpm
blen = np.full(NB + 6, 3 * q)
for n, (_, chs, _) in zip(start, SECT):
    e = start[n] + len(chs) - 1
    blen[e] *= 1.10; blen[e - 1] *= 1.03; blen[start[n]] *= 1.03
blen[start["C2"] + 15] *= 1.45
for k in range(6): blen[start["coda"] + 5 + k] *= 1.05 + .07 * k
btime = np.concatenate([[0], np.cumsum(blen)]) + .4
def T(beat):
    b = int(beat // 3); f = beat - 3 * b
    return btime[b] + np.interp(f, [0, 1, 2, 3], [0, .315, .655, 1]) * blen[b]
TOTAL = T(NB * 3) + 5.5
NS = int(TOTAL * SR)

ev = {k: [] for k in ("harpsi", "pizz", "bass", "celesta", "timp")}      # petik/pukul
lines = {k: [] for k in ("cello", "vln1", "vln2", "vla", "vc")}           # gesek (monofonik)
def hit(inst, beat, dur, m, v): ev[inst].append((beat, dur, m, v * dyn(beat)))
def near(pc, c): return min(range(c - 6, c + 7), key=lambda m: ((m - pc) % 12 != 0, abs(m - c)))

prev = [57, 65, 70]
for b, (n, i, p, bass) in enumerate(bars):
    B = b * 3; last = b >= NB - 2
    big = n in ("C1", "C2"); lo = near(bass, 41)
    if n == "coda" and i >= 9:
        if i == 9: hit("harpsi", B, 2, 38, .7); hit("harpsi", B, 2, 50, .6)
        if i == 11:
            for m in (38, 50, 57, 65): hit("pizz", B, .5, m, 1.2)
            hit("bass", B, 1, 38, 1.1)
        continue
    # harpsichord: um-pah-pah stakato
    hit("harpsi", B, .55, lo, .95); 
    if big or n == "A3": hit("harpsi", B, .55, lo + 12, .7)
    v3 = sorted({near(x, 62) for x in p})[-3:]
    if n != "X" or i % 2:
        for bt in (1, 2):
            if n == "intro" and i < 2 and bt == 2: continue
            for m in v3: hit("harpsi", B + bt, .28, m, .62 if bt == 1 else .52)
    if big or (n == "A3" and i >= 8):                                       # arpeggio not 1/8
        for k, m in enumerate((v3 + [v3[0] + 12, v3[-1] + 12, v3[1] + 12])[:6]): hit("harpsi", B + k * .5, .4, m + 12, .5)
    # kontrabas petik
    if n not in ("intro", "X"): hit("bass", B, 1, near(bass, 36), 1.0 if big else .8)
    # jawaban pizzicato yang "bengkok": pendek, sinkop, tetangga kromatik
    if n in ("intro", "A1", "A2", "A3", "coda") and i % 4 in ((2, 3) if n != "A1" else (3,)):
        t = sorted({near(x, 72) for x in p}); top = t[-1]
        shape = [[(.5, top), (1, top - 1), (1.5, top), (2.5, t[0])], [(1, t[0]), (1.5, t[1]), (2, t[1] + 1)],
                 [(.5, t[1]), (1.5, top), (2, top + 1), (2.5, top)]][(i // 2 + b) % 3]
        for o, m in shape: hit("pizz", B + o, .4, m, .85)
    # bantalan gesek, tiga suara dengan voice leading terdekat
    if n in ("A2", "C1", "A3", "C2") or (n == "B" and i >= 8) or (n == "coda" and i < 9 and i % 4 > 1) or (n == "X" and i >= 4):
        rest = list(dict.fromkeys(p)); new = []
        for k, c in enumerate((57, 65, 70)):
            pool = rest or p
            m = min((near(x, int(round((prev[k] * 2 + c) / 3))) for x in pool), key=lambda m: abs(m - prev[k]))
            new.append(m); rest = [x for x in rest if x != m % 12]
        prev = new
        for part, m in zip(("vc", "vla", "vln2"), new): lines[part].append((B, 2.95, m, 1.0 if big else .62))
    # timpani
    if big or (n == "A3" and i >= 12):
        hit("timp", B, 1, near(bass, 43), .9)
        if i % 8 == 7:
            for k in range(6): hit("timp", B + 1 + k / 3, .3, near(bass, 43), .35 + .11 * k)
for m in ((38, 45)): hit("timp", start["C1"] * 3, 2, m, .8)

def add(part, notes, v=1.0): lines[part] += [(b, d, m, v) for b, d, m in notes]
s = start
add("cello", parse(MEL_A, s["A1"])); add("cello", parse(MEL_A, s["A2"])); add("cello", parse(MEL_A, s["A3"]), 1.1)
add("vln1", parse(MEL_A, s["A3"] + 0, 12)[len(parse(MEL_A, 0)) // 2:], .75)       # biola ikut di paruh kedua A3
add("vln1", parse(MEL_C, s["C1"])); add("cello", parse(MEL_C, s["C1"], -12), 1.1)
c2 = [x for x in parse(MEL_C, s["C2"], 1) if x[0] < (s["C2"] + 14) * 3]
B0 = (s["C2"] + 14) * 3
c2 += [(B0, 1, midi("Eb6")), (B0 + 1, 1, midi("Bb5")), (B0 + 2, 1, midi("G5")), (B0 + 3, 2.3, midi("C#6"))]
add("vln1", c2, 1.05); add("cello", [(b, d, m - 12) for b, d, m in c2], 1.15)
add("cello", parse(MEL_Z, s["coda"]))
for b, d, m in parse(PIZZ_B, s["B"]):
    hit("pizz", b, d, m, 1.05)
    if b >= (s["B"] + 8) * 3: hit("pizz", b, d, m - 12, .8)
for b, d, m in parse(MEL_X, s["X"]): hit("celesta", b, d, m, 1.5)
for b, d, m in parse(MEL_C, s["C2"], 13):
    if b % 3 == 0 and b < B0: hit("celesta", b, 1, m, .5)
for b, d, m in parse("D6:1 A5:1 F5:1 | D5:3", s["coda"] + 9): hit("celesta", b + 0, d, m, 1.0)
# sela cello pendek di bagian B (glissando tetangga setengah nada, efek jenaka)
for bar, n1, n2 in ((3, "E4", "C#4"), (7, "B3", "G#3"), (13, "Bb3", "D4"), (15, "G4", "E4")):
    B = (s["B"] + bar) * 3; add("cello", [(B, 1.4, midi(n1)), (B + 1.5, 1.2, midi(n2))], .8)
for k in lines: lines[k].sort()

# ------------------------------------------------------------------ DSP
def fftconv(x, h):
    """Konvolusi overlap-add per blok (jauh lebih cepat daripada satu FFT sepanjang lagu)."""
    n = 1 << int(np.ceil(np.log2(min(len(x), 6 * len(h)) + len(h)))); L = n - len(h) + 1
    H = np.fft.rfft(h, n); out = np.zeros(len(x) + n)
    for i in range(0, len(x), L): out[i:i + n] += np.fft.irfft(np.fft.rfft(x[i:i + L], n) * H, n)
    return out[:len(x)]
def minphase(db_at, n=8192):
    f = np.fft.rfftfreq(n, 1 / SR); mag = np.log(10 ** (db_at(np.maximum(f, 1)) / 20))
    c = np.fft.irfft(mag, n); c[1:n // 2] *= 2; c[n // 2 + 1:] = 0
    h = np.fft.irfft(np.exp(np.fft.rfft(c, n)), n)[:n // 2]
    return h * np.linspace(1, 0, n // 2) ** .5
@functools.lru_cache(None)
def body(scale, seed, bright):
    """Resonansi badan alat gesek: mode kayu acak + bridge hill, lalu landai."""
    r = np.random.default_rng(seed); fm = np.geomspace(95, 7000, 46) * r.uniform(.95, 1.05, 46) * scale
    g = r.uniform(-4, 6, 46); w = r.uniform(.022, .05, 46)
    pts = np.array([30, 80, 110, 220, 500, 1000, 1700, 2500, 3800, 6000, 9000, 14000, 24000])
    lv = np.array([-28, -8, 0, 2, 2, -1, -3, 1, -5, -14, -26, -42, -70.]) + np.array([0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 5, 5]) * bright
    def db(f):
        y = np.interp(np.log(f / scale ** .7), np.log(pts), lv)
        for a, b, c in zip(fm, g, w): y = y + b * np.exp(-.5 * (np.log(f / a) / c) ** 2)
        return y
    return minphase(db)
def smooth(x, ms):
    k = max(3, int(ms * SR / 1000)); w = np.hanning(k); return fftconv(np.pad(x, (0, k)), w / w.sum())[k // 2:k // 2 + len(x)]

def bowed(notes, scale, seed, vib=(5.4, 16), late=0, detune=0, solo=False):
    """Garis gesek legato: gelombang gergaji polyBLEP berfase kontinu -> filter badan."""
    r = np.random.default_rng(seed); t0 = T(notes[0][0]) - .2; t1 = min(T(notes[-1][0] + notes[-1][1]) + .8, TOTAL)
    n = int((t1 - t0) * SR); pit = np.full(n, float(notes[0][2])); amp = np.zeros(n); vd = np.zeros(n); prevend = -9
    for j, (b, d, m, v) in enumerate(notes):
        a = T(b) - t0 + late + r.normal(0, .010); e = T(b + d) - t0 + late
        i, k = max(0, int(a * SR)), min(n, int(e * SR)); L = k - i
        if L < 10: continue
        pit[i:] = m; u = np.linspace(0, 1, L); lv = v * dyn(b)
        shape = (.78 + .30 * np.sin(np.pi * u ** .8)) if d >= 1.5 else (.95 - .15 * u)
        amp[i:k] = lv * shape
        same = j and notes[j - 1][2] == m
        if a - prevend < .06 and (same or d >= 1.5 or not solo): amp[i:i + int(.022 * SR)] *= .45    # ganti arah busur
        vd[i:k] = np.clip((u * L / SR - .10) / .28, 0, 1) * (1 if d >= .9 else .35)
        prevend = e
    glide = 75 if solo else 45
    pit = smooth(np.pad(pit, (n // 50, n // 50), "edge"), glide)[n // 50:n // 50 + n]
    amp = smooth(amp, 65 if solo else 110); vd = smooth(vd, 90); tt = np.arange(n) / SR
    gt = np.arange(0, tt[-1] + 1, .23); drift = np.interp(tt, gt, r.normal(0, 1, len(gt)))
    vph = 2 * np.pi * np.cumsum(vib[0] * (1 + .05 * drift)) / SR + r.uniform(0, 6.28)
    f = hz(pit + (vib[1] * vd * np.sin(vph) + 2.0 * drift + detune) / 100)
    dt = f / SR; ph = (np.cumsum(dt) + r.uniform()) % 1
    saw = 2 * ph - 1
    x = ph / dt; m_ = ph < dt; saw[m_] -= (2 * x - x * x - 1)[m_]
    x = (ph - 1) / dt; m_ = ph > 1 - dt; saw[m_] -= (x * x + 2 * x + 1)[m_]
    amp = amp * (1 + .035 * drift + .05 * vd * np.sin(vph + .8))
    nz = r.normal(0, 1, n) * (.35 + .65 * ph ** 2)                              # desis rosin, selaras stick-slip
    src = saw + (.055 if solo else .04) * nz
    dark, bri = fftconv(src * amp, body(scale, 11, -2.5)), fftconv(src * amp, body(scale, 11, 1.2))
    mix = np.clip(amp, 0, 1.15) ** 1.3
    y = dark * (1 - .75 * mix) + bri * .75 * mix
    return int(t0 * SR), y

cache = {}
def partial(y, t, a, d, fq, ph=0.0):
    """Tambah satu parsial meluruh; berhenti saat sudah di bawah -75 dB."""
    n = min(len(t), int(8.6 / d * SR) + 1); u = t[:n]
    y[:n] += a * np.exp(-d * u) * np.sin(2 * np.pi * fq * u + ph)
def pluck(kind, m, dur, vb):
    """Dawai petik/pukul secara aditif dengan inharmonisitas dan redaman per parsial."""
    key = (kind, m, round(dur, 2), vb)
    if key in cache: return cache[key]
    r = np.random.default_rng(m * 13 + vb); f0 = hz(m); vel = (vb + 1) / 6
    if kind == "harpsi":
        ring, rel = dur * q + .5, .055; t = np.arange(int(ring * SR)) / SR; y = np.zeros(len(t))
        for mul, g, cents, p in ((1, 1, 0, .13), (1, .7, 1.8, .19), (2, .5, -1.2, .15)):
            f1 = f0 * mul * 2 ** (cents / 1200); N = min(60, int(15000 / f1)); k = np.arange(1, N + 1)
            fk = f1 * k * np.sqrt(1 + 6e-5 * k * k)
            a = g * np.abs(np.sin(np.pi * k * p)) / k ** .72 * np.exp(-fk / 6500) * r.uniform(.75, 1.2, N)
            dc = .9 * (f1 / 220) ** .45 + fk / 2600
            for ak, fq, d in zip(a, fk, dc): partial(y, t, ak, d, fq, r.uniform(-.3, .3))
        off = dur * q; y *= np.where(t < off, 1, np.exp(-(t - off) / rel))
        c = int(.004 * SR); y[:c] += r.normal(0, 1, c) * np.linspace(1, 0, c) * .8
        i = int(off * SR); c = int(.012 * SR); y[i:i + c] += r.normal(0, 1, c) * np.hanning(c) * .06   # bunyi jack jatuh
        y *= .16
    elif kind in ("pizz", "bass"):
        L = 1.0 if kind == "pizz" else 1.7; t = np.arange(int(L * SR)) / SR; y = np.zeros(len(t))
        for _ in range(4 if kind == "pizz" else 2):
            f1 = f0 * 2 ** (r.normal(0, 4) / 1200); N = min(26, int(9000 / f1)); k = np.arange(1, N + 1); o = int(abs(r.normal(0, .006)) * SR)
            a = np.abs(np.sin(np.pi * k * .21)) / k ** 1.05 * np.exp(-f1 * k / (1400 + 2200 * vel))
            dc = (5.5 if kind == "pizz" else 2.6) * (f0 / (300 if kind == "pizz" else 80)) ** .4 + f1 * k / 260
            z = np.zeros(len(t))
            for ak, kk, d in zip(a, k, dc): partial(z, t, ak, d, f1 * kk)
            y[o:] += z[:len(y) - o]
        c = int(.010 * SR); y[:c] += np.convolve(r.normal(0, 1, c), np.ones(12) / 12, "same") * np.linspace(1, 0, c) * .9
        y = fftconv(y, body(1.5 if kind == "pizz" else .62, 5, -1)) * (.42 if kind == "pizz" else .5)
    elif kind == "celesta":
        t = np.arange(int(2.6 * SR)) / SR
        y = .3 * sum(a * np.exp(-d * t) * np.sin(2 * np.pi * f0 * k * t) for k, a, d in ((1, 1, 1.9), (2.0, .16, 3.5), (3.93, .22, 6), (9.2, .05, 25)))
    else:
        t = np.arange(int(2.4 * SR)) / SR; bend = 1 + .03 * np.exp(-t * 22)
        y = sum(a * np.exp(-d * t) * np.sin(2 * np.pi * f0 * k * np.cumsum(bend) / SR) for k, a, d in ((1, 1, 2.2), (1.504, .6, 3), (1.99, .4, 4), (2.44, .25, 5), (2.9, .15, 7)))
        c = int(.03 * SR); y[:c] += np.convolve(r.normal(0, 1, c), np.ones(30) / 30, "same") * np.linspace(1, 0, c) * 1.6
        y *= .42
    c = int(.0008 * SR); y[:c] *= np.linspace(0, 1, c); c = int(.02 * SR); y[-c:] *= np.linspace(1, 0, c)
    cache[key] = y.astype(np.float32); return cache[key]

stems, send = {}, {}
def stem(name): return stems.setdefault(name, np.zeros((NS, 2), np.float32))
def put(name, i, y, pan, g):
    S = stem(name); i = max(0, i); y = y[:NS - i]; th = (pan + 1) * np.pi / 4
    S[i:i + len(y), 0] += y * g * np.cos(th); S[i:i + len(y), 1] += y * g * np.sin(th)
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
    list(ex.map(lambda a: pluck(*a), {(k, m, round(d, 2), int(np.clip(v * 5, 0, 5))) for k in ev for b, d, m, v in ev[k]}))
for k, pan in (("harpsi", -.28), ("pizz", .34), ("bass", .12), ("celesta", -.45), ("timp", .05)):
    for b, d, m, v in ev[k]:
        vb = int(np.clip(v * 5, 0, 5)); y = pluck(k, m, d, vb)
        put(k, int((T(b) + rng.normal(0, .0045) + (.004 * ((m * 7) % 3) if k == "harpsi" else 0)) * SR), y,
            pan + (m - 60) * .008, v * rng.uniform(.92, 1.06))

i, y = bowed(lines["cello"], 1.0, 21, vib=(5.3, 19), solo=True); put("cello", i, y, -.04, 1)
def split(notes):
    """Pecah garis di jeda panjang supaya tidak merender sunyi."""
    out = [[notes[0]]]
    for x in notes[1:]:
        if x[0] - (out[-1][-1][0] + out[-1][-1][1]) > 3: out.append([])
        out[-1].append(x)
    return out
jobs = []
for part, sc, pan, np_ in (("vln1", 2.1, -.5, 7), ("vln2", 2.1, -.2, 5), ("vla", 1.55, .3, 5), ("vc", 1.0, .5, 4)):
    for g, seg in enumerate(split(lines[part])):
        for p in range(np_):
            jobs.append((part, pan + .28 * (p / (np_ - 1) - .5) * 2, 1 / np.sqrt(np_), (seg, sc * (1 + .02 * (p - np_ / 2)), 100 * p + g + sum(map(ord, part)) * 7),
                         dict(vib=(5 + .22 * p, 13), late=abs(rng.normal(0, .016)), detune=rng.normal(0, 5))))
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:                       # numpy melepas GIL
    for (part, pan, g, _, _), (i, y) in zip(jobs, ex.map(lambda j: bowed(*j[3], **j[4]), jobs)): put(part, i, y, pan, g)

# simbal: gelombang masuk ke tiap klimaks
for name, L in (("C1", 2.6), ("C2", 3.4), ("C2x", 3.0)):
    at = T((start["C2"] + 14) * 3) if name == "C2x" else T(start[name] * 3)
    n = int((L + 2.2) * SR); z = rng.normal(0, 1, (n, 2)); t = np.arange(n) / SR
    e = np.where(t < L, (t / L) ** 3, np.exp(-(t - L) * 2.4)); h = minphase(lambda f: np.interp(np.log(f), np.log([30, 1500, 4000, 9000, 24000]), [-70, -30, -6, -4, -20]))
    i = int((at - L) * SR)
    for c in (0, 1): stem("cymbal")[i:i + n, c] += (fftconv(z[:, c], h) * e)[:NS - i]

# ------------------------------------------------------------------ mix
TARGET = {"cello": -19.5, "harpsi": -22.5, "pizz": -23, "bass": -17, "vln1": -21, "vln2": -26, "vla": -26, "vc": -26, "timp": -20.5, "celesta": -29, "cymbal": -37}
WET = {"cello": .30, "harpsi": .26, "pizz": .34, "bass": .16, "vln1": .55, "vln2": .55, "vla": .55, "vc": .5, "timp": .45, "celesta": .7, "cymbal": .5}
dry = np.zeros((NS, 2)); wet = np.zeros((NS, 2))
for k, S in stems.items():
    a = np.sqrt((S ** 2).mean(1)); act = a[a > a.max() * .02]                    # RMS hanya saat bunyi
    S *= 10 ** (TARGET[k] / 20) / np.sqrt((act ** 2).mean()); dry += S; wet += S * WET[k]
n = int(2.9 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2)); F = np.fft.rfftfreq(n, 1 / SR)
for c in (0, 1):                                                                 # aula batu: RT turun di frekuensi tinggi
    for lo, hi, rt in ((120, 400, 2.5), (400, 1200, 2.3), (1200, 3500, 1.8), (3500, 9000, 1.0)):
        Z = np.fft.rfft(rng.normal(0, 1, n)); Z *= np.exp(-.5 * ((np.log(np.maximum(F, 1)) - np.log(np.sqrt(lo * hi))) / (np.log(hi / lo) / 2)) ** 2)
        z = np.fft.irfft(Z, n); ir[:, c] += z / np.std(z) * np.exp(-6.9 * t / rt) * (.55 if lo > 3000 else 1)
    pre = int(.022 * SR); ir[:, c] = np.roll(ir[:, c], pre) * np.minimum(1, t / .035); ir[:pre, c] = 0
    ir[:, c] /= np.sqrt((ir[:, c] ** 2).sum())
    for _ in range(9): ir[int(rng.uniform(.009, .06) * SR), c] += rng.choice([-1, 1]) * rng.uniform(.08, .2)
master = dry + np.stack([fftconv(wet[:, c], ir[:, c]) for c in (0, 1)], 1)
hp = minphase(lambda f: np.interp(np.log(f), np.log([1, 22, 38, 60, 130, 260, 600, 1500, 3000, 24000]), [-60, -24, 0, 2, 2, -.5, -1, 0, 3.5, 4]))
master = np.stack([fftconv(master[:, c], hp) for c in (0, 1)], 1)
# kompresi bus halus + limiter tanh
env = np.sqrt(np.maximum(smooth((master ** 2).mean(1), 250), 1e-9)); th = 10 ** (-19 / 20)
master *= (np.maximum(env / th, 1) ** -.35)[:, None]
fade = np.ones(NS); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR)) ** 2
g = 10 ** (-16.3 / 20) / np.sqrt((master ** 2).mean())
master = np.tanh(master * g / .85) * .85 * fade[:, None]

def save(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        d = (np.clip(x, -1, 1) * 8388607).astype("<i4"); w.writeframes(d.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
out = os.path.abspath(A.out); os.makedirs(os.path.dirname(out), exist_ok=True)
save(out + ".wav", master)
try: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".wav", "-b:a", "256k", out + ".mp3"], check=True)
except (OSError, subprocess.CalledProcessError) as e: print("mp3 dilewati:", e)
if A.stems:
    for k, S in stems.items(): save(f"{out}_stem_{k}.wav", S)

# ------------------------------------------------------------------ MIDI (buat DAW / library orkestra asli)
def vlq(n):
    b = [n & 127]
    while n := n >> 7: b.append(n & 127 | 128)
    return bytes(b[::-1])
PROG = {"harpsi": 6, "pizz": 45, "bass": 32, "celesta": 8, "timp": 47, "cello": 42, "vln1": 48, "vln2": 48, "vla": 48, "vc": 48}
tk = [b"\x00\xff\x58\x04\x03\x02\x18\x08"]; pt = 0
for b in range(NB):
    tk.append(vlq(b * 1440 - pt) + b"\xff\x51\x03" + int(blen[b] / 3 * 1e6).to_bytes(3, "big")); pt = b * 1440
tr = [b"".join(tk)]
for ch, (k, pg) in enumerate(PROG.items()):
    ch += ch >= 9; E = []
    for b, d, m, v in ev.get(k) or [(b, d, m, v * dyn(b)) for b, d, m, v in lines[k]]:
        vv = int(np.clip(v * 100, 15, 127)); E += [(int(b * 480), 1, m, vv), (int((b + d * .97) * 480), 0, m, 0)]
    E.sort(); pt = 0; x = b"\x00\xff\x03" + vlq(len(k)) + k.encode() + bytes([0, 0xC0 | ch, pg])
    for tm, on, m, v in E: x += vlq(tm - pt) + bytes([(0x90 if on else 0x80) | ch, m, v]); pt = tm
    tr.append(x)
with open(out + ".mid", "wb") as f:
    f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tr), 480))
    for x in tr: x += b"\x00\xff\x2f\x00"; f.write(b"MTrk" + struct.pack(">I", len(x)) + x)
print(f"{out}.wav  {TOTAL:.1f} dtk, {NB} birama; bagian:", {k: round(float(btime[v]), 1) for k, v in start.items()})
