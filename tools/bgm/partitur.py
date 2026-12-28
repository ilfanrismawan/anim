"""Partitur waltz gothic orisinal (D minor, 3/4) untuk mesin sampler waltz_orkestra.py.

Ganti lagunya di sini: CH_* = akor per birama, MEL_*/PIZZ_B = melodi ("nada:ketukan"), BENTUK = susunan bagian.
"""
from types import SimpleNamespace
import numpy as np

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


# (bagian, akor, transposisi, birama awal, birama akhir)
BENTUK = {
    "penuh": [("intro", CH_I, 0, 0, 8), ("A1", CH_A, 0, 0, 16), ("A2", CH_A, 0, 0, 16), ("B", CH_B, 0, 0, 16), ("C1", CH_C, 0, 0, 16),
              ("X", CH_X, 0, 0, 8), ("A3", CH_A, 0, 0, 16), ("C2", CH_C[:14] + ["Eb", "A7"], 1, 0, 16), ("coda", CH_Z, 0, 0, 12)],
    "60s": [("intro", CH_I, 0, 0, 2), ("A2", CH_A, 0, 0, 16), ("B", CH_B, 0, 8, 16), ("C1", CH_C, 0, 0, 16), ("coda", CH_Z, 0, 8, 12)],
}
HENING = {"penuh": "A3", "60s": "B"}        # dua birama terakhir bagian ini nyaris hening sebelum klimaks
DYN = {"intro": (.62, .58), "A1": (.50, .60), "A2": (.58, .74), "B": (.52, .68), "C1": (.80, .98),
       "X": (.42, .40), "A3": (.62, .88), "C2": (.94, 1.08), "coda": (.55, .34)}

def near(pc, c): return min(range(c - 6, c + 7), key=lambda m: ((m - pc) % 12 != 0, abs(m - c)))

def susun(bentuk="penuh", bpm=168, gaya="gothic"):
    """-> T(ketukan)=detik, ev{alat: [(ketukan, durasi, midi, tenaga)]}, lines{alat gesek: sama, monofonik}, start, NB"""
    S = BENTUK[bentuk]; start, off, bars, hush = {}, {}, [], set()
    for name, chs, tr, i0, i1 in S:
        start[name] = len(bars); off[name] = len(bars) - i0
        for i in range(i0, i1):
            p, b = chord(chs[i]); t = 0 if name == "C2" and i >= 14 else tr
            bars.append((name, i, [(x + t) % 12 for x in p], (b + t) % 12))
        if HENING[bentuk] == name: hush = {len(bars) - 2, len(bars) - 1}
    NB = len(bars); size = {n: i1 - i0 for n, _, _, i0, i1 in S}; end = {n: start[n] + size[n] for n in start}
    def dyn(beat):
        b = min(int(beat // 3), NB - 1); n = bars[b][0]; a, z = DYN[n]
        return .40 if b in hush else a + (z - a) * (beat / 3 - start[n]) / size[n]
    q = 60 / bpm; blen = np.full(NB + 6, 3 * q)
    for n in start:
        e = end[n] - 1; blen[e] *= 1.10; blen[e - 1] *= 1.03; blen[start[n]] *= 1.03
    if "C2" in start: blen[end["C2"] - 1] *= 1.45
    blen[max(hush)] *= 1.45
    for k in range(6): blen[NB - 7 + k if bentuk == "penuh" else NB - 4 + k] *= 1.05 + .07 * k
    bt = np.concatenate([[0], np.cumsum(blen)]) + .15
    def T(beat):
        b = int(beat // 3); f = beat - 3 * b
        return bt[b] + np.interp(f, [0, 1, 2, 3], [0, .315, .655, 1] if gaya == "waltz" else [0, .327, .661, 1]) * blen[b]      # ketukan 2 sedikit maju, ala Wina

    ev = {k: [] for k in ("harpsi", "pizz", "bass", "glock", "timp", "roll", "cym", "ost", "fagot", "lonceng", "gong", "derit")}
    lines = {k: [] for k in ("cello", "vln1", "vln2", "vla", "vc", "organ1", "organ2", "organ3", "pedal", "trem1", "trem2")}
    def hit(k, beat, dur, m, v): ev[k].append((beat, dur, m, v * dyn(beat)))
    prev = [57, 65, 70]
    for b, (n, i, p, bass) in enumerate(bars):
        B = b * 3; big = n in ("C1", "C2"); lo = near(bass, 41)
        if b in hush:
            if b == max(hush) and gaya != "gothic": hit("pizz", B + 1, .5, near(p[-1], 72), 1.0)
            continue
        if n == "coda" and i >= 9:
            if i == 9: hit("harpsi", B, 2, 38, .8); hit("harpsi", B, 2, 50, .7)
            if i == 11:
                for m in () if gaya == "gothic" else (50, 57, 65): hit("pizz", B, .5, m, 1.3)
                hit("bass", B, 1, 38, 1.3)
            continue
        hit("harpsi", B, 1.0, lo, .95)
        if big or n == "A3": hit("harpsi", B, 1.0, lo - 12 if lo > 40 else lo + 12, .7)
        v3 = sorted({near(x, 62) for x in p})[-3:]
        if n != "X" or i % 2:
            for bt_ in (1, 2):
                if n == "intro" and i < 2 and bt_ == 2: continue
                for m in v3: hit("harpsi", B + bt_, .6, m, .66 if bt_ == 1 else .54)
        if gaya == "waltz" and (big and i % 2 == 0) or gaya == "waltz" and (n == "A3" and i >= 8 and i % 4 == 0):      # arpeggio berselang, supaya tidak seperti sequencer
            for k, m in enumerate((v3 + [v3[0] + 12, v3[-1] + 12, v3[1] + 12])[:6]): hit("harpsi", B + k * .5, .95, m + 12 if m < 73 else m, .42)
        if n not in ("intro", "X"):
            m = near(bass, 34); hit("bass", B, 1.4, m, 1.05 if big else .9)
            if big and i % 2: hit("bass", B + 2, .8, near(p[2], 40), .6)
        if n in ("intro", "A1", "A2", "A3", "coda") and i % 4 in ((2, 3) if n != "A1" else (3,)):
            t = sorted({near(x, 72) for x in p}); top = t[-1]
            shape = [[(.5, top), (1, top - 1), (1.5, top), (2.5, t[0])], [(1, t[0]), (1.5, t[1]), (2, t[1] + 1)],
                     [(.5, t[1]), (1.5, top), (2, top + 1), (2.5, top)]][(i // 2 + b) % 3]
            for o, m in shape: hit("pizz", B + o, .4, m, .9)
        if n in ("A2", "C1", "A3", "C2") or (n == "B" and i >= 8) or (n == "coda" and i < 9 and i % 4 > 1) or (n == "X" and i >= 4):
            rest = list(dict.fromkeys(p)); new = []
            for k, c in enumerate((55, 64, 70)):
                m = min((near(x, int(round((prev[k] * 2 + c) / 3))) for x in rest or p), key=lambda m: abs(m - prev[k]))
                new.append(m); rest = [x for x in rest if x != m % 12]
            prev = new
            for part, m in zip(("vc", "vla", "vln2"), new):
                L = lines[part]; v = 1.0 if big else .62
                if L and L[-1][2] == m and abs(L[-1][0] + L[-1][1] - B) < .01 and L[-1][1] < 6 and i: L[-1] = (*L[-1][:1], L[-1][1] + 3, *L[-1][2:])   # nada sama: tahan
                else: L.append((B, 3, m, v))
            if big: lines["vc"][-1] = (B, 3, near(bass, 43), 1.05)                                                    # seksi cello menebalkan bas
        if big or (n == "A3" and i >= 10):
            tm = near(bass, 47); hit("timp", B, 1, tm, 1.0 if i % 4 == 0 else .75)
            if i % 8 == 7: ev["roll"].append((B + 1, 2, tm, .9 * dyn(B)))
    if gaya in ("menyelinap", "gothic"):                                             # misteri jenaka: ostinato senar pendek + bassoon mengendap
        def ost(b, c, v, alat):
            """Enam not 1/8 per birama; aksen bergantian 3+3 dan 2+2+2, dengan tetangga kromatik di ujung frasa."""
            n, i, p, _ = bars[b]; lo, mid, hi = sorted({near(x, c) for x in p[:3]}); pola = [lo, hi, mid, hi, lo, mid] if i % 2 == 0 else [lo, mid, hi, mid, hi, mid]
            if i % 4 == 3: pola[5] = near(bars[min(b + 1, NB - 1)][3], c) - 1
            for k, m in enumerate(pola): ev["ost"].append((b * 3 + k * .5, .4, m, v * dyn(b * 3 + k * .5) * (1.0 if k in ((0, 3) if i % 2 == 0 else (0, 2, 4)) else .62), alat))
        for b, (n, i, p, bass) in enumerate(bars):
            if b in hush: continue
            big = n in ("C1", "C2")
            if n == "A2" or big or (n == "A3" and i >= 4): ost(b, 50, 1.0 if big else 1.15, "vc_spic")
            if big or (n == "B" and i >= 8) or (n == "A3" and i >= 8) or (n == "A2" and i >= 8): ost(b, 62, .95 if big else 1.0, "vla_spic")
            if big and i % 8 >= 4: ost(b, 74, .8, "vln_spic")
            if gaya == "gothic" and (n == "X" or (n == "intro" and i < 4)): continue             # beri ruang untuk lonceng & organ
            if n in ("intro", "A1", "B", "X") or (n == "A3" and i < 4) or (n == "coda" and i < 9):
                r = near(bass, 41); nx = near(bars[min(b + 1, NB - 1)][3], 41); f = [(0, r, 1.0), (1.5, near(p[2], 48), .7), (2.5, nx - 1 if nx - r != 1 else nx + 1, .75)]
                if i % 4 == 1: f = [(0, r, 1.0), (1, r + 12, .7), (2, near(p[1], 48), .7)]
                if i % 4 == 3: f = [(0, r, 1.0), (.5, r + 1, .6), (1, r, .8)]                                       # berhenti mendadak: "ketahuan"
                for o, m, v in f: hit("fagot", b * 3 + o, .45, m, v)
    def mel(part, txt, n, tr=0, v=1.0, keep=lambda i: True):
        if n not in start: return
        for b, d, m in parse(txt, off[n], tr):
            k = int(b // 3)
            if start[n] <= k < end[n] and keep(k - off[n]) and not (k in hush and part != "cello"): lines[part].append((b, d, m, v))
    for n, v in (("A1", 1), ("A2", 1), ("A3", 1.1)): mel("cello", MEL_A, n, 0, v)
    mel("vln1", MEL_A, "A3", 12, .75, lambda i: i >= 8)
    mel("vln1", MEL_C, "C1"); mel("cello", MEL_C, "C1", -12, 1.1); mel("cello", MEL_Z, "coda")
    if "C2" in start:
        mel("vln1", MEL_C, "C2", 1, 1.05, lambda i: i < 14); mel("cello", MEL_C, "C2", -11, 1.15, lambda i: i < 14)
        for b, d, m in parse("Eb6:1 Bb5:1 G5:1 | C#6:2.3", off["C2"] + 14):
            lines["vln1"].append((b, d, m, 1.05)); lines["cello"].append((b, d, m - 12, 1.15))
    for bar, n1, n2 in ((3, "E4", "C#4"), (7, "B3", "G#3"), (13, "Bb3", "D4"), (15, "G4", "E4")):                    # sela cello di bagian B
        k = off["B"] + bar
        if start["B"] <= k < end["B"]: lines["cello"] += [(k * 3, 1.4, midi(n1), .8), (k * 3 + 1.5, 1.2, midi(n2), .8)]
    for b, d, m in parse(PIZZ_B, off["B"]):
        if b >= start["B"] * 3:
            hit("pizz", b, d, m, 1.1)
            if b >= (off["B"] + 8) * 3 and int(b // 3) not in hush: hit("pizz", b, d, m - 12, .85)
    if "X" in start:
        for b, d, m in parse(MEL_X, off["X"]): hit("glock", b, d, m + 12, 1.4)
    for n, tr in (("C1", 12), ("C2", 13)):
        if n in start and (n == "C2" or bentuk == "60s"):
            for b, d, m in parse(MEL_C, off[n], tr):
                if b % 3 == 0 and b < (off[n] + 14) * 3: hit("glock", b, 1, m, .5)
    if gaya == "gothic":                                                  # organ gereja, lonceng, gong, tremolo, derit logam
        def tahan(k, B, m, v, d=3):
            """Nada panjang: birama berikutnya dengan nada & tenaga sama disambung, tidak ditekan ulang."""
            L = lines[k]
            if L and L[-1][2] == m and L[-1][3] == v and abs(L[-1][0] + L[-1][1] - B) < .01 and L[-1][1] < 15: L[-1] = (L[-1][0], L[-1][1] + d, m, v)
            else: L.append((B, d, m, v))
        og = [62, 67, 72]
        for b, (n, i, p, bass) in enumerate(bars):
            B = b * 3; big = n in ("C1", "C2")
            if b in hush:                                                 # hampir hening: tremolo setengah nada menegang + satu dentang
                u = b - min(hush); tahan("trem1", B, 74 if u else 69, 1.6 if u else .9); tahan("trem2", B, 75 if u else 70, 1.5 if u else .8)
                if u: ev["lonceng"].append((B, 6, 62, .55))
                continue
            if big:
                new = []; rest = list(dict.fromkeys(p))
                for k, c in enumerate((62, 67, 73)):
                    m = min((near(x, int(round((og[k] + c) / 2))) for x in rest or p), key=lambda m: abs(m - og[k])); new.append(m); rest = [x for x in rest if x != m % 12]
                og = new
                for k, m in enumerate(new): tahan(f"organ{k + 1}", B, m, 1.0)
                tahan("pedal", B, near(bass, 41), 1.1)
                if i in (0, 8): ev["lonceng"].append((B, 6, near(p[0], 66), .9 * dyn(B)))
            elif n in ("intro", "X", "coda", "A2", "A3") or (n == "A1" and i >= 8): tahan("pedal", B, near(bass, 41), .8 if n in ("intro", "X", "coda") else .48)
            if n == "intro" and i % 2 == 0: ev["lonceng"].append((B, 6, 62, (.42, .3, .36, .3)[i // 2]))
            if n == "X" and i in (0, 4): ev["lonceng"].append((B, 6, 62 if i == 0 else near(p[0], 66), .28))
            if (n == "A1" and i >= 8) or n in ("A2", "A3", "X"): tahan("trem1", B, near(p[1], 77), .5 if n == "X" else .62)
            if n == "B" and i % 4 in (1, 3): tahan("trem1", B, near(p[0], 77), .7); tahan("trem2", B, near(p[0], 77) + 1, .55)     # gesekan setengah nada
            if n == "coda" and i >= 9: tahan("trem1", B, 75, .75); tahan("trem2", B, 80, .6)                                       # Eb + Ab di atas D: tidak pernah selesai
            if n == "coda" and i == 11: ev["lonceng"].append((B, 6, 62, .4))
        for n, i, v, f in (("intro", 0, .6, "gong_mf"), ("C1", 0, .9, "gong_f"), ("X", 0, .4, "gong_p"), ("C2", 0, 1.0, "gong_f"), ("coda", 10, .5, "gong_mf")):
            if n in start: ev["gong"].append(((off[n] + i) * 3, 9, f, v))
        for n, i, v, f in (("intro", 5, .5, 1), ("A1", 7, .5, 2), ("A1", 14, .6, 3), ("A2", 6, .5, 1), ("B", 11, .7, 2), ("X", 6, .6, 3), ("A3", 6, .5, 1), ("coda", 8, .6, 2)):
            if n in start and start[n] <= off[n] + i < end[n]: ev["derit"].append(((off[n] + i) * 3 + 1, 3, f"susp_FX_scrape_{f}", v))
    for b, d, m in [] if gaya == "gothic" else parse("D6:1 A5:1 F5:1 | D5:3", off["coda"] + 9): hit("glock", b, d, m + 12, 1.0)
    # simbal: gulungan memuncak di awal klimaks; sesudah hening, langsung pukulan
    if "C1" in start and bentuk == "penuh": ev["cym"].append((start["C1"] * 3, "gulung", 0, .8))
    big1 = "C2" if "C2" in start else "C1"
    ev["cym"].append((start[big1] * 3, "pukul", 0, 1.0)); ev["cym"].append(((off[big1] + (14 if big1 == "C2" else 8)) * 3, "gulung", 0, .9))
    for k in lines: lines[k].sort()
    for k in ev: ev[k].sort()
    return SimpleNamespace(T=T, dyn=dyn, ev=ev, lines=lines, start=start, NB=NB, blen=blen, q=q, akhir=T(NB * 3), hening=sorted(hush))

def tulis_midi(path, P, iringan=6):
    """MIDI multi-trek, untuk dibuka di DAW dengan library lain."""
    import struct
    def vlq(n):
        b = [n & 127]
        while n := n >> 7: b.append(n & 127 | 128)
        return bytes(b[::-1])
    PROG = {"organ1": 19, "pedal": 19, "lonceng": 14, "ost": 48, "fagot": 70, "harpsi": iringan, "pizz": 45, "bass": 32, "glock": 9, "timp": 47, "cello": 42, "vln1": 48, "vln2": 48, "vla": 48, "vc": 48}
    x = b"\x00\xff\x58\x04" + bytes([getattr(P, "birama", 3)]) + b"\x02\x18\x08"
    for b in range(P.NB): x += vlq(1440 if b else 0) + b"\xff\x51\x03" + int(P.blen[b] / 3 * 1e6).to_bytes(3, "big")
    tr = [x]
    for ch, (k, pg) in enumerate(PROG.items()):
        ch += ch >= 9; E = []
        for b, d, m, v, *_ in P.ev.get(k) or [(b, d, m, v * P.dyn(b)) for b, d, m, v in P.lines.get(k, [])]:
            E += [(int(b * 480), 1, m, int(np.clip(v * 100, 15, 127))), (int((b + d * .97) * 480), 0, m, 0)]
        E.sort(); pt = 0; x = b"\x00\xff\x03" + vlq(len(k)) + k.encode() + bytes([0, 0xC0 | ch, pg])
        for tm, on, m, v in E: x += vlq(tm - pt) + bytes([(0x90 if on else 0x80) | ch, m, v]); pt = tm
        tr.append(x)
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tr), 480))
        for x in tr: x += b"\x00\xff\x2f\x00"; f.write(b"MTrk" + struct.pack(">I", len(x)) + x)
