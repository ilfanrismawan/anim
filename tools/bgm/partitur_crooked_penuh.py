"""The Crooked Waltz utuh, dimainkan ulang: birama 0-52 = transkripsi rekaman asli milik pengguna, sesudahnya partitur_crooked.

MEL: 6 kolom = setengah ketukan; "-" tahan, "." diam. KETUK = waktu tiap ketukan (detik) hasil ukur, RMS = keras per birama (dB).
"""
from types import SimpleNamespace
import numpy as np
from partitur import chord, midi, near
import partitur_crooked as lanjut

KETUK = [0.151, 0.601, 1.061, 1.431, 1.811, 2.191, 2.571, 2.951, 3.331, 3.711, 4.111, 4.491, 4.881, 5.251, 5.641, 5.961, 6.411, 6.801, 7.191, 7.571, 7.971, 8.351, 8.741, 9.121, 9.511, 9.891, 10.281, 10.651, 11.041, 11.421, 11.801, 12.171, 12.551, 12.961, 13.341, 13.721, 14.101, 14.481, 14.851, 15.241, 15.631, 16.001, 16.391, 16.761, 17.151, 17.531, 17.931, 18.321, 18.691, 19.091, 19.481, 19.871, 20.261, 20.651, 21.031, 21.421, 21.801, 22.191, 22.571, 22.951, 23.331, 23.711, 24.091, 24.451, 24.841, 25.221, 25.601, 25.971, 26.361, 26.731, 27.121, 27.491, 27.871, 28.251, 28.641, 29.021, 29.401, 29.781, 30.171, 30.551, 30.931, 31.311, 31.691, 32.081, 32.461, 32.841, 33.231, 33.611, 33.991, 34.371, 34.751, 35.131, 35.511, 35.891, 36.291, 36.661, 37.051, 37.441, 37.821, 38.191, 38.571, 38.951, 39.321, 39.711, 40.081, 40.461, 40.841, 41.221, 41.601, 41.991, 42.371, 42.741, 43.131, 43.511, 43.881, 44.271, 44.641, 45.021, 45.411, 45.791, 46.161, 46.561, 46.951, 47.331, 47.721, 48.101, 48.491, 48.871, 49.241, 49.611, 49.991, 50.371, 50.741, 51.121, 51.491, 51.861, 52.241, 52.621, 52.991, 53.381, 53.751, 54.141, 54.511, 54.911, 55.281, 55.651, 56.011, 56.381, 56.761, 57.131, 57.521, 57.911, 58.291, 58.641, 59.011, 59.401, 59.751]
RMS = [-25.8, -22.5, -21.6, -21.8, -23.6, -23.2, -20.0, -14.1, -17.5, -22.2, -19.7, -17.8, -17.8, -19.8, -19.6, -15.8, -14.3, -15.2, -16.6, -16.0, -17.7, -19.6, -19.4, -16.5, -17.0, -16.7, -16.5, -15.4, -18.1, -17.7, -19.4, -15.6, -17.4, -20.1, -19.7, -20.0, -18.9, -16.9, -17.4, -21.2, -18.4, -17.6, -18.0, -18.3, -19.8, -16.3, -18.6, -17.8, -17.7, -16.3, -16.1, -15.7, -14.8]
# kuat hentakan terukur di tiap setengah ketukan (3 = lemah, 9 = keras)
PUKUL = [[9,1,3,1,6,3],[6,1,2,1,6,7],[7,1,5,1,8,2],[7,5,5,2,5,5],[11,6,10,1,6,1],[7,6,6,1,6,4],[7,1,5,1,3,2],[2,1,2,1,2,1],[3,1,4,2,3,3],[6,1,4,1,5,1],[6,1,4,2,2,2],[2,2,1,1,2,2],[5,1,3,2,3,2],[3,2,3,2,3,2],[6,2,4,2,3,2],[4,2,2,1,2,2],[7,1,7,2,5,2],[5,2,3,2,4,2],[3,2,4,1,5,2],[3,2,3,1,5,1],[4,1,5,2,7,1],[4,1,7,1,6,1],[6,1,6,2,6,2],[7,2,7,2,5,2],[7,1,4,1,3,2],[3,2,3,1,5,2],[5,2,3,1,3,1],[4,1,3,2,4,1],[4,1,3,1,5,1],[5,1,5,1,6,2],[4,1,3,1,4,1],[5,1,5,2,4,1],[8,3,3,1,2,1],[7,3,6,2,4,2],[9,4,3,2,2,1],[9,3,7,2,5,2],[9,2,3,1,3,1],[8,1,5,1,4,1],[8,4,4,4,5,6],[5,4,6,4,5,5],[7,1,1,1,1,1],[2,1,1,1,1,1],[11,1,4,3,4,1],[5,1,6,3,4,1],[4,1,5,3,4,1],[5,3,5,3,3,3],[7,1,2,2,2,2],[2,2,2,2,2,2],[5,2,2,1,2,1],[2,1,2,1,2,2],[7,2,3,2,3,2],[11,1,6,2,3,1]]
CH = """Am D#o Am D#o Am Abm Am D#o Am B/D# Am F#o F7 F7 E7 E7 Am E7 Am E7 Am E7 Am E7 Am E7 D#o/A E7 Am E7 Am D#o Am E7 Am F#o Am Co E7 E7
E7 F7 Am F7 Am F7 Am F7 E7 B7/E Am E7 Am""".split()
BAS = {15: "E2 . . . C3 .", 23: "E2 . F#2 . E2 .", 30: "A1 . . . A2 .", 40: "E2 . G#2 B2 D3 E3", 41: "F2 . . . . .", 45: "F2 . F#2 . E2 .", 48: "E2 . F#2 . E2 .", 49: "E2 . F#2 . B2 ."}
MEL = """. . . . . .|. . . . . .|. . . . . .|. . . . . .|. . . . . .|. . . . . .|C5 E4 - - - -|D#4 - - - - -|E4 - C5 - E5 -|D#5 - B4 - F#4 -
A4 - C5 - - E5|D#5 C5 - B4 C5 B4|C4 - - B3 C4 A3|D#4 - C4 - D#4 -|E4 B3 - E4 - -|F4 G#4 - G#4 C5 B4|B4 - E4 - - -|F4 - E4 - D#4 E4|E4 - - - A3 -|C4 - B3 - F3 -
E3 - - - - .|. . . . . .|. . . . . .|E5 - D#5 C5 B4 -|E4 - - - - -|A4 - - E4 C4 -|D#4 - - - C4 -|C4 B3 - - C4 -|A3 - - - E3 -|E3 - - . C5 E5
E5 D#5 - . . .|C5 - - B4 - -|A4 - E4 B4 - C5|D#5 C5 - B4 C5 D#5|C5 - E5 D#5 - E5|D#5 C5 D#5 C5 D#5 F5|E5 - C5 A4 - E4|D#4 - - - E4 -|E4 - B3 - G#3 -|F#5 - - - G#5 -
E5 - . . . .|F3 - - - - -|E5 - E5 - C5 A4|C5 - D#5 D5 D#5 -|E5 - C5 B4 C5 -|D#5 C5 B4 C5 B4 G#4|A4 - - B4 C5 -|D#5 - - - F4 -|E5 - - - - .|. . . . B3 -
E4 - C5 - A4 -|G#4 - B4 - - E5|E5 - . . . .""".replace("\n", "|").split("|")
PETIK = {0: "A3 . C5 . D#5+F#5 .", 1: "D#4+F#5 . F#4 . D#5 F#4", 2: "E5 . C4 . D#5+F#5 .", 3: "D#5 C6 . A5 B5 D#5", 4: "C6 B5 A5 . E5 B4", 5: "B4 C5 D#5 . B4 .",
         10: "C6 . . . . .", 21: ". . D#5 . E5 .", 22: "E5 . D#5 . E5 .", 29: ". . F5 E5 . .", 32: ". . . . G#5 E5", 36: "E5 . C5 . . .", 39: ". . F#5 . G#5 C6"}

def baris(txt):
    """-> [(setengah ketukan mulai, panjang, [midi])]"""
    o = []
    for k, s in enumerate(txt.split()):
        if s == "-" and o: o[-1][1] += 1
        elif s not in "-.": o.append([k, 1, [midi(x) for x in s.split("+")]])
    return o

def susun():
    Q = lanjut.susun(); N0 = 52; G = N0 * 3; ketuk = np.array(KETUK); assert len(MEL) == len(CH) == len(RMS) == 53, (len(MEL), len(CH), len(RMS))
    geser = ketuk[G] - float(Q.T(0)); NB = N0 + Q.NB
    T = lambda b: np.interp(b, np.arange(G + 1), ketuk[:G + 1]) if b < G else Q.T(b - G) + geser
    keras = np.interp(np.convolve(np.pad(RMS, 1, "edge"), [.2, .6, .2], "valid"), [-23, -14], [.42, .95])
    dyn = lambda b: float(np.interp(b / 3, np.arange(53) + .4, keras)) if b < G else Q.dyn(b - G)
    ev = {k: [] for k in Q.ev}; lines = {k: [] for k in Q.lines}
    def hit(k, b, d, m, v): ev[k].append((b, d, m, v * dyn(b)))
    prev = [57, 64, 69]
    for b in range(53):
        B = b * 3; p, bass = chord(CH[b]); r = near(bass, 41); akhir = b == 52
        for k, L, ms in baris(BAS.get(b, "x . . . . .").replace("x", "A1")) if b in BAS else [(0, 6, [near(bass, 34)])]:
            hit("bass", B + k / 2, 1.4, ms[0] if ms[0] < 46 else ms[0] - 12, 1.0 if k == 0 else .85); hit("harpsi", B + k / 2, 1, near(ms[0] % 12, 43), .8)
        v3 = [51, 63] if b == 31 else sorted({near(x, 61) for x in p})[-3:]               # birama 31: hampir hanya D#
        for q, k in enumerate(PUKUL[b] if not akhir else []):             # petikan mengikuti hentakan rekaman asli
            if k < (3 if q % 2 == 0 else 4) or b in (0, 40, 41, 49): continue
            v = float(np.interp(k, [3, 5, 8, 11], [.5, .8, 1.15, 1.35])) * (.7 if q % 2 else 1)
            for m in v3: hit("harpsi", B + q / 2, .5, m, v)
            for m in v3[1:]: hit("harpsi", B + q / 2, .5, m + 12, v * .6)  # oktaf atas: kilau pengganti harpsichord
        if b >= 7 and not akhir and b not in (21, 22, 31, 49):                # bantalan gesek
            new = []; rest = list(p)
            for k, c in enumerate((55, 62, 68)):
                m = min((near(x, int(round((prev[k] * 2 + c) / 3))) for x in rest or p), key=lambda m: abs(m - prev[k])); new.append(m); rest = [x for x in rest if x != m % 12]
            prev = new
            for part, m in zip(("vc", "vla", "vln2"), [near(bass, 43), *new[1:]]):
                L = lines[part]
                if L and L[-1][2] == m and abs(L[-1][0] + L[-1][1] - B) < .01 and L[-1][1] < 6: L[-1] = (L[-1][0], L[-1][1] + 3, m, L[-1][3])
                else: L.append((B, 3, m, .62 if part == "vc" else .3))
        if b in (7, 41): lines["vc"][-1] = (B, 3, 51 if b == 7 else 53, 1.1)
        if b in (8, 16, 30, 42, 51): hit("timp", B, 1, near(bass, 47), .9)
        if b in (7, 15, 41): ev["roll"].append((B + 1, 2, near(chord(CH[b + 1])[1], 47), .7 * dyn(B)))
        if b in (38, 39) or 42 <= b < 52 and b != 49:                     # rekaman asli bergerak per setengah ketukan di sini
            lo, mid, hi = sorted({near(x, 50) for x in p[:3]})
            for k, m in enumerate([lo, hi, mid, hi, lo, mid] if b % 2 == 0 else [lo, mid, hi, mid, hi, mid]): ev["ost"].append((B + k / 2, .4, m, (.9 if b < 48 else 1.0) * dyn(B) * (1 if k in (0, 3) else .62), "vc_spic"))
        for k, L, ms in baris(MEL[b]):
            m = ms[0]; lines["cello" if m <= 76 else "vln1"].append((B + k / 2, L / 2, m, 1.05))
        for k, L, ms in baris(PETIK.get(b, ". . . . . .")):
            for m in ms: hit("pizz", B + k / 2, .4, m, 1.1 if b < 6 else .75)
    for k, L in Q.ev.items(): ev[k] += [(x[0] + G, *x[1:]) for x in L]
    a, z = Q.start["I"] * 3, Q.start["R"] * 3                             # kilau yang sama di lanjutan, kecuali sela sepi dan penutup
    ev["harpsi"] += [(b + G, d, m + 12, v * .5) for b, d, m, v in Q.ev["harpsi"] if m >= 60 and (b < a or z <= b < Q.start["Z"] * 3)]
    for k, L in Q.lines.items(): lines[k] += [(x[0] + G, *x[1:]) for x in L]
    for k in (*ev, *lines): (ev if k in ev else lines)[k].sort(key=lambda x: x[0])
    blen = np.r_[[float(T(b * 3 + 3) - T(b * 3)) for b in range(N0)], Q.blen]
    return SimpleNamespace(T=T, dyn=dyn, ev=ev, lines=lines, start={"asli": 0, **{k: v + N0 for k, v in Q.start.items()}}, NB=NB, blen=blen, q=Q.q, akhir=float(T(NB * 3)), hening=[h + N0 for h in Q.hening])
