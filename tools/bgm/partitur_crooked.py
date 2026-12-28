"""Lanjutan orisinal untuk "The Crooked Waltz" (A minor, 3/4, +-159,6 BPM). Dipakai: waltz_orkestra.py --partitur partitur_crooked

Birama 0 = birama terakhir rekaman asli (ketukan 1-nya masih rekaman asli), jadi alat baru masuk di ketukan 2.
"""
from types import SimpleNamespace
import numpy as np
from partitur import chord, midi, near, parse

BIRAMA = 1.128                                                            # detik per birama, diukur dari 10 birama terakhir lagu asli
CH_D = "Am F7 Am B7/F# Am F7 B7/D# E7 Am A7/C# Dm D#o Am/E F7 E7 Am".split()
CH_I = "Am D#o Am Bb/D Am/C F7 B7/D# E7 Dm G#o Am/C F7 B7 D#o E7 E7".split()
CH_K = "Am Am/G F7 E7 Dm Am/C B7/D# E7 Am Am/G F7 D#o Dm Am/E E7 E7".split()
CH_Z = "Am F7 Am D#o Am Dm Am/E F7 E7 Am Am Am".split()
MEL_S = "r:1 A4:1 G#4:1"
MEL_D = """E4:2 D#4:.5 E4:.5 | C5:1.5 B4:.5 A4:1 | E4:2 A4:1 | D#5:1.5 C5:.5 B4:1 | C5:2 E4:1 | F4:1 A4:1 D#5:1 | D#5:1 C5:.5 B4:.5 A4:1 | G#4:2 B4:1 |
A4:2 E4:1 | G4:1.5 A4:.5 C#5:1 | D5:2 F4:1 | F#4:1 A4:1 C5:1 | E5:2 D#5:.5 E5:.5 | C5:1 A4:1 F4:1 | """
MEL_D_AKHIR, MEL_R_AKHIR = "E4:1 G#4:1 B4:1 | A4:2.6 r:.4", "D5:1.5 B4:.5 G#4:1 | E4:3"
PIZZ_I = """E5:.5 r:.5 D#5:.5 E5:.5 C5:1 | r:.5 A5:.5 F#5:.5 r:.5 D#5:1 | E5:.5 C5:.5 A4:.5 r:1.5 | r:1 Bb5:.5 A5:.5 F5:1 | E5:.5 r:.5 C5:.5 B4:.5 C5:1 | D#5:.5 r:1 C5:.5 A4:1 |
B4:.5 D#5:.5 F#5:.5 r:.5 A5:1 | G#5:.5 r:.5 E5:.5 r:1.5 | F5:.5 r:.5 E5:.5 D5:.5 F5:1 | r:.5 G#5:.5 F5:.5 r:1.5 | E5:.5 r:.5 A5:.5 r:.5 E5:1 | D#5:.5 C5:.5 A4:.5 r:1.5 |
D#5:.5 r:.5 F#5:.5 r:.5 B5:1 | C6:.5 A5:.5 F#5:.5 r:1.5 | G#4:.5 B4:.5 D5:.5 E5:.5 G#5:.5 r:.5 | E5:1 r:2"""
MEL_K = """E5:2 A5:1 | C6:2.5 B5:.5 | A5:1 C6:1 D#6:1 | E6:2 D6:.5 B5:.5 | D6:2 A5:1 | C6:2.5 B5:.5 | A5:1 F#5:1 D#5:1 | E5:1 G#5:1 B5:1 |
C6:2 A5:1 | E6:2.5 D6:.5 | C6:1 A5:1 F5:1 | D#6:1.5 C6:.5 A5:1 | F5:1 A5:1 D6:1 | C6:2 A5:1 | B5:1 G#5:1 D6:1 | E6:1 D#6:.5 D6:.5 B5:1"""
MEL_Z = """A4:2 E4:1 | D#4:2 C4:1 | E4:2 D#4:.5 C4:.5 | A3:1 C4:1 D#4:1 | E4:3 | F4:1 D4:1 A3:1 | C4:2 A3:1 | D#4:1.5 C4:.5 A3:1 | B3:2 G#3:1 | A3:5 r:1"""
BAGIAN = [("S", ["Am"]), ("D", CH_D), ("I", CH_I), ("R", CH_D[:14] + ["E7", "E7"]), ("K", CH_K), ("Z", CH_Z)]
DYN = {"S": (.8, .8), "D": (.80, .72), "I": (.50, .56), "R": (.62, .92), "K": (.96, 1.08), "Z": (.62, .34)}

def susun():
    start, bars = {}, []
    for n, chs in BAGIAN:
        start[n] = len(bars)
        for i, c in enumerate(chs): bars.append((n, i, *chord(c)))
    NB = len(bars); size = {n: len(c) for n, c in BAGIAN}; hush = {start["K"] - 2, start["K"] - 1}
    for t, k in ((MEL_S, 1), (MEL_D + MEL_D_AKHIR, 16), (MEL_D + MEL_R_AKHIR, 16), (PIZZ_I, 16), (MEL_K, 16)): assert abs(sum(float(x.split(":")[1]) for x in t.replace("|", " ").split()) - 3 * k) < 1e-6
    def dyn(beat):
        b = min(int(beat // 3), NB - 1); n = bars[b][0]; a, z = DYN[n]
        return .42 if b in hush else a + (z - a) * (beat / 3 - start[n]) / size[n]
    blen = np.full(NB + 6, BIRAMA)
    for n in ("I", "R", "Z"): blen[start[n] - 1] *= 1.06
    blen[start["K"] - 2] *= 1.08; blen[start["K"] - 1] *= 1.35; blen[start["Z"] - 1] *= 1.12
    for k in range(6): blen[NB - 7 + k] *= 1.05 + .07 * k
    bt = np.concatenate([[0], np.cumsum(blen)]) + .15
    def T(beat): b = int(beat // 3); return bt[b] + np.interp(beat - 3 * b, [0, 1, 2, 3], [0, .333, .665, 1]) * blen[b]
    ev = {k: [] for k in ("harpsi", "pizz", "bass", "glock", "timp", "roll", "cym", "ost", "fagot", "lonceng", "gong", "derit")}
    lines = {k: [] for k in ("cello", "vln1", "vln2", "vla", "vc", "organ1", "organ2", "organ3", "pedal", "trem1", "trem2")}
    def hit(k, b, d, m, v): ev[k].append((b, d, m, v * dyn(b)))
    prev = [57, 64, 69]
    for b, (n, i, p, bass) in enumerate(bars):
        B = b * 3; big = n == "K"
        if b in hush:                                                     # napas sebelum klimaks: cello sendirian di atas tremolo
            lines["trem1"].append((B, 3, 76, 1.3)); lines["trem2"].append((B, 3, 75 if b == max(hush) else 74, 1.1)); continue
        if n == "Z" and i >= 9:
            if i == 11:
                for m in (45, 52, 60, 64): hit("pizz", B, .5, m, 1.5)
                hit("bass", B, 1, 33, 1.5)
            continue
        v3 = sorted({near(x, 63) for x in p})[-3:]
        for q in (1, 2):                                                  # um-pah-pah
            for m in v3: hit("harpsi", B + q, .6, m, .8 if q == 1 else .64)
        if n != "S":
            hit("harpsi", B, 1, near(bass, 41), .9)
            if n != "I" or i % 2 == 0: hit("bass", B, 1.4, near(bass, 34), 1.05 if big else .9)
            if big and i % 2: hit("bass", B + 2, .8, near(p[2], 40), .6)
        s = B + (n == "S")                                                # birama 0: masuk di ketukan 2
        if n not in ("I", "Z") or (n == "I" and i >= 8) or (n == "Z" and i < 4):
            new = []; rest = list(p)
            for k, c in enumerate((56, 64, 70)):
                m = min((near(x, int(round((prev[k] * 2 + c) / 3))) for x in rest or p), key=lambda m: abs(m - prev[k])); new.append(m); rest = [x for x in rest if x != m % 12]
            prev = new
            for part, m in zip(("vc", "vla", "vln2"), new):
                L = lines[part]; v = 1.0 if big else .72 if n in "SD" else .6
                if L and L[-1][2] == m and abs(L[-1][0] + L[-1][1] - s) < .01 and L[-1][1] < 6: L[-1] = (L[-1][0], L[-1][1] + 3, m, v)
                else: L.append((s, B + 3 - s, m, v))
            if big: lines["vc"][-1] = (B, 3, near(bass, 43), 1.05)
        if big or (n == "R" and i >= 10) or (n == "D" and i in (0, 8)):
            tm = near(bass, 47); hit("timp", B, 1, tm, 1.0 if i % 4 == 0 else .75)
            if i % 8 == 7: ev["roll"].append((B + 1, 2, tm, .9 * dyn(B)))
        def ost(c, v, alat):
            lo, mid, hi = sorted({near(x, c) for x in p[:3]}); pola = [lo, hi, mid, hi, lo, mid] if i % 2 == 0 else [lo, mid, hi, mid, hi, mid]
            if i % 4 == 3: pola[5] = near(bars[min(b + 1, NB - 1)][3], c) - 1
            for k, m in enumerate(pola):
                if n != "S" or k >= 2: ev["ost"].append((B + k * .5, .4, m, v * dyn(B) * (1.0 if k in ((0, 3) if i % 2 == 0 else (0, 2, 4)) else .62), alat))
        if n in "SDK" or (n == "R" and i >= 4): ost(50, 1.0, "vc_spic")
        if big or (n in "DR" and i >= 8): ost(62, .95, "vla_spic")
        if big and i % 8 >= 4: ost(74, .8, "vln_spic")
        if n == "I" or (n == "R" and i < 4) or n == "Z":
            r = near(bass, 41); nx = near(bars[min(b + 1, NB - 1)][3], 41); f = [(0, r, 1.0), (1.5, near(p[2], 48), .7), (2.5, nx - 1 if nx - r != 1 else nx + 1, .75)]
            if i % 4 == 3: f = [(0, r, 1.0), (.5, r + 1, .6), (1, r, .8)]
            for o, m, v in f: hit("fagot", B + o, .45, m, v)
    def mel(part, txt, n, tr=0, v=1.0, dari=0):
        for b, d, m in parse(txt, start[n], tr):
            if b >= (start[n] + dari) * 3 and not (int(b // 3) in hush and part != "cello"): lines[part].append((b, d, m, v))
    mel("cello", MEL_S, "S"); mel("cello", MEL_D + MEL_D_AKHIR, "D", 0, 1.05); mel("cello", MEL_D + MEL_R_AKHIR, "R", 0, 1.1); mel("vln1", MEL_D + MEL_R_AKHIR, "R", 12, .8, 8)
    mel("vln1", MEL_K, "K", 0, 1.05); mel("cello", MEL_K, "K", -12, 1.15); mel("cello", MEL_Z, "Z")
    for bar, a, z in ((3, "F4", "D4"), (7, "B3", "G#3"), (9, "D4", "B3"), (11, "C4", "A3"), (13, "D#4", "C4")): B = (start["I"] + bar) * 3; lines["cello"] += [(B + (bar != 3 and bar != 7), 1.0, midi(a), .85), (B + 1 + (bar != 3 and bar != 7), 1.0, midi(z), .85)]
    for b, d, m in parse(PIZZ_I, start["I"]):
        hit("pizz", b, d, m, 1.2)
        if b >= (start["I"] + 8) * 3: hit("pizz", b, d, m - 12, .85); hit("glock", b, d, m + 12, .5)
    for b, d, m in parse(MEL_K, start["K"], 12):
        if b % 3 == 0 and m <= 96: hit("glock", b, 1, m, .5)
    for i, (a, z) in {2: ("C6", "B5"), 6: ("B5", "F#5"), 10: ("F5", "A5")}.items():      # jawaban petik di sela tema
        for n in "DR": hit("pizz", (start[n] + i) * 3 + 2, .4, midi(a), .8); hit("pizz", (start[n] + i) * 3 + 2.5, .4, midi(z), .8)
    ev["cym"] = [(start["K"] * 3, "pukul", 0, 1.0), ((start["K"] + 8) * 3, "gulung", 0, .9)]
    for k in (*ev, *lines): (ev if k in ev else lines)[k].sort()
    return SimpleNamespace(T=T, dyn=dyn, ev=ev, lines=lines, start=start, NB=NB, blen=blen, q=BIRAMA / 3, akhir=T(NB * 3), hening=sorted(hush))
