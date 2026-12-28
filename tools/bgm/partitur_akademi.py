"""Akademi Tengah Malam: scoring gothic orisinal (C minor, 4/4, 118 bpm) berlapis penuh.

Pakai:  python tools/bgm/waltz_orkestra.py --partitur partitur_akademi --iringan harpsi --out "Assets/bgm/Akademi Tengah Malam"
Melodi dan akor buatan sendiri; hanya suasananya (gothic jenaka) yang mengacu ke scoring serial remaja gothic.
Lapisan di luar sampel (paduan suara, gergaji musik, celesta, harpa, drum besar, detak jam) disintesis di tambahan().
"""
from types import SimpleNamespace
import numpy as np
from partitur import chord, midi, near

BPM, SR = 118, 48000
#        nama    akor per birama                                                     keras awal, akhir
BAGIAN = [("intro", "Cm Cm Abm Cm Cm Db/F F#o G7", .42, .56),
          ("A1", "Cm G/B Cm/Bb F/A Ab Fm6 Db/F G7", .52, .62),
          ("A2", "Cm G/B Cm/Bb F/A Ab Abm G7 Cm", .62, .76),
          ("B", "Fm Dbm Eb Bo Cm F#o Db G7", .60, .80),
          ("C1", "Cm Ab Db G7 Cm/Eb Fm F#o G7", .88, 1.0),
          ("X", "Cm Abm Cm Db/F F#o G7", .42, .62),
          ("C2", "Cm Ab Db G7 Cm/Eb Fm F#o G7 Ab Abm Db G7", .96, 1.12),
          ("coda", "Cm Abm Db Cm Cm", .55, .42)]
MEL_A1 = """r:.5 G3:.5 C4:1 Eb4:.5 D4:.5 C4:1 | B3:1.5 C4:.5 D4:1 G3:1 | r:.5 G3:.5 C4:1 Eb4:.5 F4:.5 G4:1 | A4:1.5 G4:.5 F4:1 C4:1 |
Ab4:1.5 G4:.5 Eb4:1 C4:1 | D4:1.5 Eb4:.5 F4:1 Ab4:1 | Ab4:1 F4:1 Db4:1.5 C4:.5 | B3:3 r:1"""
MEL_A2 = MEL_A1.split("|")[:5] + ["B4:1.5 Ab4:.5 Eb4:1 Ab4:1", "G4:1 F4:.5 D4:.5 B3:1 D4:1", "C4:3 r:1"]
MEL_C = """C5:1 G5:2 F#5:.5 G5:.5 | Ab5:1.5 G5:.5 Eb5:2 | F5:1 Ab5:1 Db6:1.5 C6:.5 | B5:2 G5:1 D5:1 | Eb5:1 C6:2 B5:.5 C6:.5 |
C6:1.5 Ab5:.5 F5:1 Ab5:1 | A5:1 C6:1 Eb6:1.5 D6:.5 | D6:1.5 C6:.5 B5:1 G5:1"""
MEL_C2 = MEL_C + "| C6:2 Eb6:1.5 D6:.5 | B5:2 Eb6:1.5 Db6:.5 | Db6:1 C6:.5 Db6:.5 F6:2 | Eb6:1 D6:1 B5:2"
# lawan melodi gergaji musik: bergerak justru ketika tema menahan nada
SAW_A2 = "r:2 G5:1 F#5:1 | G5:3 r:1 | r:2 C6:1 B5:1 | C6:3 r:1 | r:1 Eb6:2 D6:1 | Eb6:3 r:1 | D6:2 B5:2 | C6:3 r:1"
SAW_X = "r:2 G5:1.5 F#5:.5 | G5:1 Ab5:2 B5:1 | C6:2.5 B5:.5 G5:1 | Ab5:2 F5:2 | F#5:2 A5:2 | B5:2 D6:2"
SAW_C2 = "G5:4 | C6:3 B5:1 | Ab5:4 | G5:2 F5:2 | G5:4 | Ab5:4 | C6:4 | B5:4 | Eb6:4 | Eb6:4 | F6:4 | D6:4"
SAW_Z = "r:1 G5:2 F#5:1 | Ab5:4 | Ab5:2 F5:2"
# horn: lawan melodi heroik, berjalan saat tema violin menahan nada
HORN_C = """G3:2 C4:1 D4:1 | Eb4:2 C4:1 Eb4:1 | F4:2 Ab4:1 F4:1 | D4:1 F4:1 G4:2 | G4:2 Eb4:1 G4:1 | Ab4:2 F4:1 C4:1 | Eb4:1 F#4:1 A4:2 | B4:2 G4:1 F4:1"""
HORN_C2 = HORN_C + "| Eb4:1 Ab4:1 C5:2 | B4:2 Ab4:1 B4:1 | Ab4:1 Db5:1 F5:2 | D5:1 B4:1 G4:1 F4:1"
PIZZ_B = """C5:.5 r:.5 Ab4:.5 G4:.5 Ab4:.5 r:.5 F4:1 | E5:.5 r:1 Ab4:.5 Db5:1 C5:1 | Bb4:.5 r:.5 G4:.5 F#4:.5 G4:.5 r:.5 Eb5:1 | D5:.5 r:1 F5:.5 Ab5:1 r:1 |
G5:.5 r:.5 Eb5:.5 D5:.5 Eb5:.5 r:.5 C5:1 | A4:.5 C5:.5 Eb5:.5 r:.5 F#5:1 r:1 | F5:.5 r:.5 Db5:.5 C5:.5 Db5:.5 r:.5 Ab5:1 | B4:.5 D5:.5 F5:.5 Ab5:.5 G5:.5 r:1.5"""
KOTAK = """C6:.5 G5:.5 Eb6:.5 G5:.5 D6:.5 G5:.5 C6:.5 G5:.5 | C6:.5 G5:.5 Eb6:.5 G5:.5 F#6:.5 G5:.5 G6:1 | B5:.5 Ab5:.5 Eb6:.5 Ab5:.5 D6:.5 Ab5:.5 B5:.5 Ab5:.5 |
C6:.5 G5:.5 Eb6:.5 D6:.5 C6:1 r:1"""

def urai(txt, bar0, tr=0):
    """'nada:ketukan' -> [(ketukan mulai, durasi, midi)]; tiap birama wajib tepat 4 ketukan."""
    o = []
    for i, bar in enumerate(txt.split("|") if isinstance(txt, str) else txt):
        b = (bar0 + i) * 4.0
        for tok in bar.split():
            n, d = tok.split(":"); d = float(d)
            if n != "r": o.append((b, d, midi(n) + tr))
            b += d
        assert abs(b - (bar0 + i + 1) * 4) < 1e-6, f"birama {i} bukan 4 ketukan: {bar}"
    return o

def susun():
    bars, start, akhir_b = [], {}, {}
    for n, ch, a, z in BAGIAN:
        start[n] = len(bars); L = ch.split()
        bars += [(n, i, *chord(c), a + (z - a) * i / len(L)) for i, c in enumerate(L)]; akhir_b[n] = len(bars)
    N = len(bars); assert N % 3 == 0, N                                    # mesin menghitung per 3 ketukan
    keras = np.array([b[4] for b in bars] + [bars[-1][4]]); dyn = lambda b: float(np.interp(b / 4, np.arange(N + 1), keras) if int(b // 4) + 1 not in start.values() else keras[int(b // 4)])
    bl = np.full(N, 240 / BPM)
    for n in start: bl[akhir_b[n] - 1] *= 1.05
    bl[start["C2"] - 1] *= 1.22; bl[akhir_b["C2"] - 1] *= 1.16; bl[start["coda"]:] *= np.array([1, 1.03, 1.10, 1.12, 1.2])
    bt = np.r_[0, np.cumsum(bl)] + .15
    T = lambda b: float(np.interp(b / 4, np.arange(N + 1), bt) if b <= N * 4 else bt[-1] + (b - N * 4) * 60 / BPM)
    ev = {k: [] for k in ("harpsi", "pizz", "bass", "glock", "timp", "roll", "cym", "ost", "fagot", "lonceng", "gong", "derit", "celesta", "harpa", "taiko", "jam", "stab", "tbn_stac")}
    lines = {k: [] for k in ("cello", "vln1", "vln2", "vla", "vc", "organ1", "organ2", "organ3", "pedal", "trem1", "trem2", "kb", "vln8", "saw", "sop", "alt", "ten", "basv", "horn1", "horn2", "tbn1", "tbn2", "tbn3")}
    def hit(k, b, d, m, v, *x): ev[k].append((b, d, m, v * dyn(b), *x))
    def tahan(k, B, m, v, d=4, maks=8):
        L = lines[k]
        if L and L[-1][2] == m and L[-1][3] == v and abs(L[-1][0] + L[-1][1] - B) < .01 and L[-1][1] < maks: L[-1] = (L[-1][0], L[-1][1] + d, m, v)
        else: L.append((B, d, m, v))
    def suara(prev, p, pusat):
        """Gerak suara terdekat: tiap suara melangkah sesedikit mungkin, semua nada akor terisi."""
        new, rest = [], list(p)
        for q, c in zip(prev, pusat):
            m = min((near(x, int(round((q * 2 + c) / 3))) for x in rest or p), key=lambda m: abs(m - q)); new.append(m); rest = [x for x in rest if x != m % 12]
        return new
    gesek, paduan, pipa = [55, 63, 67], [55, 63, 72], [63, 67, 72]
    for b, (n, i, p, bass, _) in enumerate(bars):
        B = b * 4; big = n in ("C1", "C2"); nx = bars[min(b + 1, N - 1)][3]; lo = near(bass, 41); v3 = sorted({near(x, 63) for x in p})[-3:]
        gesek, paduan, pipa = suara(gesek, p, (55, 63, 69)), suara(paduan, p, (55, 63, 71)), suara(pipa, p, (63, 68, 73))
        henti = n == "X" and i == 5 or n == "coda" and i >= 3
        # --- cembalo: pola mengendap; klimaks mengalir 1/8 dua tangan
        if n == "intro" and i >= 4 or n in ("A1", "A2", "B") or big:
            hit("harpsi", B, 1, lo, .9)
            a, m_, c = v3; pola = {"intro": [a, None, m_, None, c, None, m_, None], "B": [None, c, c, None, None, c, None, m_]}.get(n, [None, a, c, m_, c + 1 if i % 4 == 1 else c, m_, c, a] if not big else [a, c, m_, c, a + 12, c, m_ + 12, c])
            for k, m in enumerate(pola):
                if m: hit("harpsi", B + k / 2, .5, m, .62 if k % 2 else .74)
            if n == "B" or big:
                for m in v3[:2]: hit("harpsi", B + 1.5, .4, m, .55)
            if big: hit("harpsi", B + 2, 1, lo + 12 if lo < 42 else lo, .8)
        # --- bas & petikan: A = melangkah, B = habanera 3+3+2
        r = near(bass, 35)
        if n in ("A1", "A2"):
            for o, m, v in ((0, r, 1), (2, near(p[2], 40), .75), (3.5, near(nx, r) + (1 if near(nx, r) <= r else -1), .6)): hit("bass", B + o, 1, m, v)
            for o in (1, 3):
                for m in v3[:2]: hit("pizz", B + o, .4, m, .62)
        if n == "B" or big:
            for o, v in ((0, 1), (1.5, .75), (3, .85)): hit("bass", B + o, 1, r if o != 3 else near(p[2], 38), v)
        if n == "intro" and i >= 4: hit("bass", B, 2, r, .8)
        # --- gesek: bantalan, kontrabas, ostinato spiccato
        if n in ("A2", "B") or big or n == "A1" and i >= 4:
            v = 1.0 if big else .6
            for k, m in zip(("vc", "vla", "vln2"), gesek): tahan(k, B, m, v)
            tahan("kb", B, near(bass, 31), 1.0 if big else .7)
        def ost(c, v, alat, pola16=False):
            l, m, h = sorted({near(x, c) for x in p[:3]}); q = [l, h, m, h, l, h, m, near(nx, c) - 1 if i % 4 == 3 else h]
            for k, x in enumerate(q):
                aks = 1 if k in (0, 3, 6) else .6; hit("ost", B + k / 2, .4, x, v * aks, alat)
                if pola16 and k in (1, 4, 7): hit("ost", B + k / 2 + .25, .2, x, v * .5, alat)
        if n == "A2" or n == "B" or big: ost(50, 1.0, "vc_spic", big)
        if n == "A2" and i >= 4 or n == "B" and i >= 4 or big: ost(62, .9, "vla_spic", n == "C2")
        if big and i % 4 >= 2 or n == "C2": ost(74, .75, "vln_spic")
        if n in ("A1", "B", "coda") and not henti or n == "intro" and i >= 4:
            for o, m, v in ([(0, lo, 1), (1.5, near(p[2], 48), .65), (2, near(p[1], 48), .7), (3.5, near(nx, 41) + 1, .7)] if i % 4 != 3 else [(0, lo, 1), (.5, lo + 1, .6), (1, lo, .8)]): hit("fagot", B + o, .4, m, v)
        # --- organ, tremolo, paduan suara
        if big:
            for k, m in enumerate(pipa): tahan(f"organ{k + 1}", B, m, 1.0)
        if n not in ("A1",) and not henti: tahan("pedal", B, near(bass, 38), 1.1 if big else .55)
        if n == "A2" or n == "X": tahan("trem1", B, near(p[1], 77), .55); tahan("trem2", B, near(p[2], 72), .4)
        if big: tahan("trem1", B, near(p[0], 84), .6); tahan("trem2", B, near(p[1], 79), .55)
        if n == "intro" or n == "X" or n == "A2" and i >= 4 or n == "coda" and i < 3:
            for k, m in zip(("ten", "alt", "sop"), paduan): tahan(k, B, m, .5)
            tahan("basv", B, near(bass, 43), .5)
        if big:
            for k, m in zip(("ten", "alt"), (paduan[0], paduan[1])): tahan(k, B, m, 1.0)
            tahan("basv", B, near(bass, 45), 1.1)
        if n == "B":                                                       # paduan suara menghentak "ah!" 3+3+2
            for o, d in ((0, .55), (1.5, .4), (3, .45)) if i % 2 else ((0, .55), (3, .4)):
                for m in (near(bass, 45), *paduan): hit("stab", B + o, d, m, 1.0 if o == 0 else .8)
        # --- pukul
        if big:
            t = near(bass, 45)
            for o, v in ((0, 1), (1.5, .6), (3, .75)) if i % 4 != 3 else ((0, 1), (1.5, .6), (2, .6), (2.5, .7), (3, .85), (3.5, .95)):
                hit("timp", B + o, 1, t, v); hit("taiko", B + o, 1, 0, v)
        if n == "B":
            hit("taiko", B, 1, 0, .6)
            if i >= 4: hit("timp", B, 1, near(bass, 45), .7); hit("taiko", B + 1.5, 1, 0, .4); hit("taiko", B + 3, 1, 0, .5)
        if n in ("intro", "X", "coda") and not henti or n == "A1" and i < 4:
            for k in range(4): ev["jam"].append((B + k, 1, k % 2, .9 if k % 2 == 0 else .6))
        # --- harpa & celesta
        if n == "A2" or big or n == "X":
            q = sorted({near(x, c) for x in p for c in (52, 64, 76)}); q = (q + q[-2:0:-1])
            for k in range(8 if n != "C2" else 16): hit("harpa", B + k * (.5 if n != "C2" else .25), 1.5, q[k % len(q)], .8 - .25 * (k % 2))
        if n in ("A2", "C1", "C2") and i % 2:
            for k, m in enumerate(sorted({near(x, 82) for x in p})[::-1][:3]): hit("celesta", B + 2.5 + k / 2, 1, m, .8)
    # --- melodi
    for sec, txt in (("A1", MEL_A1), ("A2", MEL_A2)): lines["cello"] += [(b, d, m, 1.0) for b, d, m in urai(txt, start[sec])]
    for sec, txt in (("C1", MEL_C), ("C2", MEL_C2)):
        M = urai(txt, start[sec]); lines["vln1"] += [(b, d, m, 1.0) for b, d, m in M]; lines["cello"] += [(b, d, m - 12, 1.1) for b, d, m in M]
        lines["sop"] += [(b, d, m - 12 if m > 81 else m, 1.0) for b, d, m in M]
        if sec == "C2": lines["vln8"] += [(b, d, m + 12 if m <= 82 else m, .8) for b, d, m in M]
        for b, d, m in M:
            if b % 4 in (0, 2): hit("glock", b, 1, m + 12 if m < 84 else m, .6)
    for sec, txt, v in (("A2", SAW_A2, .7), ("X", SAW_X, 1.0), ("C2", SAW_C2, .7), ("coda", SAW_Z, .9)): lines["saw"] += [(b, d, m, v) for b, d, m in urai(txt, start[sec])]
    for b, d, m in urai(PIZZ_B, start["B"]):
        hit("pizz", b, d, m, 1.15); hit("celesta", b, d, m + 12, .75)
        if b >= (start["B"] + 4) * 4: hit("pizz", b, d, m - 12, .85)
    for bar0, tr in ((start["intro"], 0), (start["X"], 0), (start["coda"], 0)):
        for b, d, m in urai(KOTAK, bar0):
            if bar0 == start["X"] and b >= (bar0 + 3) * 4 or bar0 == start["coda"] and b >= (bar0 + 1) * 4: continue
            hit("celesta", b, d, m, 1.0 if b % 1 == 0 else .7); hit("glock", b, d, m + 12, .5) if b % 1 == 0 else None
    for k, m in enumerate("C6 G5 Eb6 D6 C6 B5".split()): hit("celesta", (start["coda"] + 3) * 4 - .0 + k * .5 - 3, 1, midi(m), .8)
    # --- brass: hanya di klimaks, didahului gelombang horn dua birama supaya masuknya terasa
    for sec, txt, v in (("C1", HORN_C, .9), ("C2", HORN_C2, 1.0)):
        for b, d, m in urai(txt, start[sec]):
            p = bars[int(b // 4)][2]; bawah = max(x for x in range(m - 9, m - 2) if x % 12 in p)
            lines["horn1"].append((b, d, m, v)); lines["horn2"].append((b, d, bawah, v * .85))
    for k in (4, 5):
        p = bars[start["X"] + k][2]; B = (start["X"] + k) * 4
        for h, c in (("horn1", 58), ("horn2", 51)): lines[h].append((B, 4, near(p[2 if h == "horn1" else 1], c), .45 + .2 * (k - 4)))
    pos = [43, 50, 55]
    for sec in ("C1", "C2"):
        for b in range(start[sec], akhir_b[sec]):
            _, i, p, bass, _ = bars[b]; B = b * 4; pos = [near(bass, 42), *suara(pos[1:], [x for x in p if x != bass] or p, (50, 56))]
            for o, v in ((0, 1.0), (1.5, .75), (3, .85)) + (((3.5, .95),) if i % 4 == 3 else ()):
                for m in pos: hit("tbn_stac", B + o, .5, m, v)
            if sec == "C2":
                for k, m in enumerate(pos): tahan(f"tbn{k + 1}", B, m, .8, 4, 4)
    # --- tanda bagian: glissando harpa, gulungan, gong, lonceng, hening sebelum klimaks terakhir
    for sec in ("C1", "C2"):
        B = start[sec] * 4; sk = [m for m in range(43, 92) if m % 12 in (0, 2, 3, 5, 7, 8, 11)]
        for k, m in enumerate(sk): hit("harpa", B - 1.6 + 1.55 * k / len(sk), 2, m, .5 + .5 * k / len(sk))
        ev["roll"].append((B - 3, 3, 43, .8)); ev["cym"].append((B, "gulung", 0, .9)); ev["gong"].append((B, 8, "gong_f", .9)); ev["lonceng"].append((B, 6, 60, 1.0)); ev["lonceng"].append((B + 16, 6, 63, .85))
    ev["cym"].append(((start["C2"] + 8) * 4, "pukul", 0, .8)); ev["gong"].append((0, 8, "gong_mf", .5))
    for bar, v in ((0, .4), (2, .32), (4, .4), (start["X"], .35), (start["X"] + 2, .3), (start["coda"], .45)): ev["lonceng"].append((bar * 4, 6, 60, v))
    for bar, f, v in ((3, 1, .5), (start["A1"] + 7, 2, .5), (start["X"] + 3, 3, .6), (start["coda"] + 1, 2, .5)): ev["derit"].append((bar * 4 + 1, 3, f"susp_FX_scrape_{f}", v))
    # --- penutup: hening sekejap lalu satu hentakan seluruh orkestra
    B = (start["coda"] + 3) * 4 + 2
    for m in (36, 48, 55, 60, 63, 67, 72): ev["pizz"].append((B, .5, m, .5)); ev["stab"].append((B, .6, m, .9)) if 43 < m < 73 else None
    for m in (36, 43, 48, 55, 60, 63, 67, 72): ev["harpsi"].append((B, 2, m, .6))
    ev["bass"].append((B, 2, 36, 1.1)); ev["timp"].append((B, 1, 48, 1.0)); ev["taiko"].append((B, 1, 0, 1.0)); ev["gong"].append((B, 8, "gong_mf", .6)); ev["lonceng"].append((B, 6, 60, .8))
    for k, m in (("vc", 48), ("vla", 60), ("vln2", 67), ("kb", 24), ("vln1", 75)): lines[k].append((B, .7, m, 1.8))
    for m in (43, 48, 55): ev["tbn_stac"].append((B, .6, m, .9))
    for k, m in (("horn1", 67), ("horn2", 60)): lines[k].append((B, .7, m, 1.8))
    for k, m in ((1.5, 84), (2, 79), (2.5, 75), (3, 72)): ev["celesta"].append((B + k, 2, m, .4))
    for L in (*ev.values(), *lines.values()): L.sort(key=lambda x: x[0])
    NB = N * 4 // 3
    return SimpleNamespace(T=T, dyn=dyn, ev=ev, lines=lines, start={k: v * 4 / 3 for k, v in start.items()}, NB=NB, blen=[T(k * 3 + 3) - T(k * 3) for k in range(NB)], q=60 / BPM, akhir=T(N * 4),
                           hening=[start["X"] * 4 / 3], birama=4, tambahan=tambahan, gema=1.25, TARGET=TARGET, BASAH=BASAH, EQ_DB=EQ_DB)

TARGET = {"harpsi": -24.5, "ost": -22.5, "pizz": -23, "trem": -30, "cello": -19.5, "vln1": -20.5, "vc": -25, "organ": -24.5, "timp": -22, "vln8": -26, "kb": -23, "saw": -27.5, "paduan": -22.5, "stab": -23,
          "celesta": -26.5, "harpa": -27, "taiko": -20.5, "jam": -34, "gong": -33, "derit": -32, "cym": -28, "glock": -30, "horn": -21.5, "tbn": -23}
EQ_DB = [-30, -2, 4, 4, 2, -2, -2, 0, 1.5, 5, 4, 5]                        # lebih terang daripada waltz: udara di senar, celesta, harpa
BASAH = {"vln8": .45, "kb": .25, "saw": .5, "paduan": .55, "stab": .5, "celesta": .45, "harpa": .4, "taiko": .3, "jam": .35, "horn": .48, "tbn": .38}

# ------------------------------------------------------------------ lapisan sintesis
def tambahan(M):
    """M = globals() mesin: memakai taruh/seksi/fade/fftconv miliknya supaya ruang dan imbangannya sama."""
    P, taruh, fade, seksi = M["P"], M["taruh"], M["fade"], M["seksi"]; T = P.T; rng = np.random.default_rng(21)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    seksi("vln8", "vln_sec", P.lines["vln8"], -.3, True); seksi("kb", "cello_sec", P.lines["kb"], .3)
    FORMAN = {"ah": ((700, 130, 1), (1150, 140, .6), (2750, 220, .3), (3500, 300, .16)), "uh": ((340, 90, 1), (820, 120, .32), (2600, 250, .06), (3300, 300, .04))}
    meja = {}
    def tabel(m, vokal, geser):
        k = (m, vokal, geser)
        if k not in meja:
            f0 = hz(m); h = np.arange(1, int(min(9000 / f0, 90)) + 1); f = h * f0
            A = sum(a / (1 + ((f - F * geser) / w) ** 2) for F, w, a in FORMAN[vokal]) + .012; A = A * h ** -.75; ph = np.random.default_rng(m).uniform(0, 6.28, len(h)); S = np.zeros(2049, complex); S[h] = A * np.exp(1j * ph)
            x = np.fft.irfft(S, 4096); x /= np.sqrt((x ** 2).mean()); meja[k] = np.r_[x, x[0]]
        return meja[k]
    def penyanyi(nm, b, d, m, v, vokal, pan, orang, masuk, ekor, lama=None):
        """Satu suara dinyanyikan beberapa orang: selisih nada, waktu masuk, vibrato, dan ukuran tenggorokan berbeda-beda."""
        L = lama or T(b + d) - T(b); n = int((L + ekor) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
        for k in range(orang):
            tb = tabel(m, vokal, (.94, 1.0, 1.06)[k % 3]); tahap = rng.uniform(0, 6.28); laju = rng.uniform(4.7, 6.1); kocok = np.interp(t, np.arange(0, L + ekor + .3, .12), rng.normal(0, 5, int((L + ekor + .3) / .12) + 1)[:len(np.arange(0, L + ekor + .3, .12))])
            sen = rng.normal(0, 7) + rng.uniform(10, 24) * np.clip((t - .25) / .5, 0, 1) * np.sin(6.283 * laju * t + tahap) + kocok - 45 * np.exp(-t / .05)
            fs = (rng.uniform() + np.cumsum(hz(m) * 2 ** (sen / 1200)) / SR) % 1 * 4096; i = fs.astype(int); y = tb[i] + (tb[i + 1] - tb[i]) * (fs - i)
            telat = rng.uniform(0, .035); y = y * np.clip((t - telat) / (masuk * rng.uniform(.8, 1.3)), 0, 1) ** 1.3 * (1 + .1 * np.sin(6.283 * laju * t + tahap + 1)); a = np.clip(.5 + rng.normal(0, .28), .05, .95)
            out[:, 0] += y * np.cos(a * np.pi / 2); out[:, 1] += y * np.sin(a * np.pi / 2)
        w = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); w *= sum(a / (1 + ((f - F) / (w_ * 2)) ** 2) for F, w_, a in FORMAN[vokal]) * np.minimum(1, f / 500); nap = np.fft.irfft(w, n); out += (nap / nap.std() * .05 * orang ** .5)[:, None]
        taruh(nm, T(b) - masuk * .4, out / orang ** .5 * fade(n, .004, ekor) * v, pan)
    for k, pan in (("basv", .35), ("ten", .15), ("alt", -.15), ("sop", -.35)):
        for b, d, m, v in P.lines[k]: penyanyi("paduan", b, d, m, v * P.dyn(b) * (.8 if k == "sop" else 1), "ah" if v > .7 else "uh", pan, 6, .07 if d < 3 and v > .7 else .22, .28)
    for b, d, m, v in P.ev["stab"]: penyanyi("stab", b, d, m, v, "ah", (m - 58) * -.03, 5, .018, .16)
    # gergaji musik: satu nada panjang yang meluncur, nyaris sinus, vibrato lebar
    L = P.lines["saw"]; j = 0
    while j < len(L):
        k = j
        while k + 1 < len(L) and L[k + 1][0] - L[k][0] - L[k][1] < .05: k += 1
        fr = L[j:k + 1]; t0 = T(fr[0][0]); n = int((T(fr[-1][0] + fr[-1][1]) - t0 + .5) * SR); t = np.arange(n) / SR; nada = np.full(n, float(fr[0][2])); amp = np.full(n, fr[0][3] * P.dyn(fr[0][0]))
        for b, d, m, v in fr[1:]: nada[int((T(b) - t0) * SR):] = m; amp[int((T(b) - t0) * SR):] = v * P.dyn(b)
        nada = M["halus"](nada, 170); amp = M["halus"](amp, 300); vib = np.sin(6.283 * np.cumsum(5.4 + .4 * np.sin(1.7 * t)) / SR); ph = 6.283 * np.cumsum(hz(nada + .32 * np.clip(t / .7, 0, 1) * vib - 1.2 * np.exp(-t / .07))) / SR
        y = (np.sin(ph) + .16 * np.sin(2 * ph + .4) + .07 * np.sin(3 * ph) + .02 * np.sin(5 * ph)) * (1 + .14 * vib) * amp
        taruh("saw", t0, np.stack([y, y], 1) * fade(n, .16, .45), -.12); j = k + 1
    def petikan(nm, b, m, v, parsial, n, pan, ketuk):
        t = np.arange(n) / SR; f = hz(m); y = sum(a * np.sin(6.283 * f * r * t + k) * np.exp(-t / tau) for k, (r, a, tau) in enumerate(parsial) if f * r < 17000)
        y += ketuk * rng.normal(0, 1, n) * np.exp(-t / .004); taruh(nm, T(b) + rng.normal(0, .004), np.stack([y, y], 1) * fade(n, .001, .25) * v, pan)
    for b, d, m, v in P.ev["celesta"]: petikan("celesta", b, m, v, ((1, 1, .9), (1.0015, .45, 1.1), (3.0, .10, .35), (4.01, .28 * v, .28), (6.7, .05, .10), (10.2, .035 * v, .05)), int(1.9 * SR), -.3 + (m - 72) * .015, .03)
    for b, d, m, v in P.ev["harpa"]:
        tau = 1.5 * 2 ** ((60 - m) / 22); petikan("harpa", b, m, v, [(h * (1 + .00012 * h * h), abs(np.sin(np.pi * h * .31)) / h ** (1.5 - .3 * v), tau / h ** .75) for h in range(1, 13)], int(2.0 * SR), .45 - (m - 40) * .012, .012)
    for b, d, _, v in P.ev["taiko"]:                                       # gran cassa: kulit melorot + tubuh kayu + pukulan
        n = int(1.6 * SR); t = np.arange(n) / SR; ph = 6.283 * np.cumsum(46 + 38 * np.exp(-t / .035)) / SR; der = rng.normal(0, 1, n + 400); der = np.convolve(der, np.hanning(90) / 45, "same")[:n]
        y = np.sin(ph) * np.exp(-t / .38) + .35 * np.sin(ph * 1.59) * np.exp(-t / .16) + .9 * der * np.exp(-t / .05); taruh("taiko", T(b) + rng.normal(0, .004), np.stack([y, y], 1) * fade(n, .001, .4) * v, .0)
    for b, d, tok, v in P.ev["jam"]:                                       # jam bandul: tik / tok
        n = int(.12 * SR); t = np.arange(n) / SR; y = sum(a * np.sin(6.283 * f * t) * np.exp(-t / tau) for f, a, tau in (((1900, 1, .012), (3150, .6, .008), (5200, .4, .004)) if not tok else ((1420, 1, .015), (2480, .6, .009), (4300, .35, .004))))
        y += .5 * rng.normal(0, 1, n) * np.exp(-t / .0015); taruh("jam", T(b), np.stack([y, y], 1) * fade(n, .0003, .03) * v, .4 if tok else .3)
    brass(M)

def brass(M):
    """Horn & trombon asli (VSCO 2 CE, CC0): tiap suara dua pemain, lapisan pp-ff disilang menurut tenaga. Acakannya sendiri, jadi lapisan lain tidak berubah."""
    P, I, taruh, fade, ambil = M["P"], M["I"], M["taruh"], M["fade"], M["ambil"]; T = P.T; rng = np.random.default_rng(33)
    def nada(nm, g, b, d, m, f, pan, sambung, gain):
        dekat = min(abs(o["nama"] - m) for o in I[g]); L = sorted((o for o in I[g] if abs(o["nama"] - m) == dekat), key=lambda o: o["v"]); L = [o for o in L if o["nama"] == L[-1]["nama"]]
        a, e = T(b) - .02, T(b + d); q = float(np.clip((f - .25) / .6, 0, 1)) * (len(L) - 1); lap = [(L[int(q)], np.cos((q % 1) * np.pi / 2)), (L[min(int(q) + 1, len(L) - 1)], np.sin((q % 1) * np.pi / 2))]
        for k in (-1, 1):                                                  # dua pemain: beda nada, waktu, dan posisi duduk
            n = int((e - a + .16) * SR); u = np.linspace(0, 1, n); t = np.arange(n) / SR; sen = k * rng.uniform(.02, .05) - (.25 if not sambung else 0) * np.exp(-t / .025)
            for o, w in lap:
                if w < .03: continue
                i0 = o["on"] + int((.07 if sambung else 0) * o["sr"]) + int(rng.uniform(0, .02) * o["sr"]); y = ambil(o, max(0, i0 - (0 if sambung else 80)), n, m - o["st"] + sen)
                bentuk = (.45 + .75 * u) if d >= 4 and g == "horn" else (.86 + .2 * np.sin(np.pi * u))
                taruh(nm, a + max(0, rng.normal(.006, .006)), y * bentuk[:, None] * fade(n, .045 if sambung else .006, .16) * w * f * gain / o["rms"], pan + k * .09, .7)
    for h, pan in (("horn1", -.32), ("horn2", -.18)):
        uj = -9
        for b, d, m, v in P.lines[h]: nada("horn", "horn", b, d, m, v * P.dyn(b), pan, b - uj < .05, 1.0); uj = b + d
    for h, pan in (("tbn1", .42), ("tbn2", .3), ("tbn3", .2)):
        for b, d, m, v in P.lines[h]: nada("tbn", "tbn", b, d, m, v * P.dyn(b), pan, False, .5)
    gilir = {}
    for b, d, m, v in P.ev["tbn_stac"]:
        g = "tbn_stac"; dekat = min(abs(o["nama"] - m) for o in I[g]); L = [o for o in I[g] if abs(o["nama"] - m) == dekat]; vs = sorted({o["v"] for o in L}); L = [o for o in L if o["v"] == vs[-1 if v > .75 else -2]]
        gilir[m] = gilir.get(m, int(rng.integers(3))) + 1; o = L[gilir[m] % len(L)]; n = int(min(.8, (o["n"] - o["on"]) / o["sr"] - .02) * SR)
        taruh("tbn", T(b) - .008 + abs(rng.normal(0, .005)), ambil(o, max(0, o["on"] - 80), n, m - o["st"] + rng.normal(0, .03)) * fade(n, .001, .3) * v * 8.0 / o["peak"], .42 - (m - 42) * .015, .7)
