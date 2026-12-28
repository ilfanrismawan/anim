"""Baca & indeks sampel orkestra (VSCO 2 CE, VCSL, Iowa): nada asli diukur, bukan dipercaya dari nama file."""
import json, os, re, struct
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Assets", "bgm", "samples"))
O, V, F, H = "VCSL/", "VSCO-2-CE/", "VCSL/Chordophones/Zithers/Harpsichord, Flemish/", "VCSL/Chordophones/Zithers/Harpsichord, French/"
GRUP = {"cello_sec": V + "Strings/Cello Section/susvib", "vla_sec": V + "Strings/Viola Section/susvib", "vln_sec": V + "Strings/Violin Section/susVib",
        "vln_pizz": V + "Strings/Violin Section/Pizz", "vla_pizz": V + "Strings/Viola Section/pizz", "vc_pizz": V + "Strings/Cello Section/pizzT",
        "bass_pizz": V + "Strings/Solo Contrabass/Pizz", "timp": V + "Percussion/Timpani", "timp_roll": V + "Percussion/Timpani/Rolls",
        "cym": V + "VSCO 1 Percussion/varMetal/Cymbals/susp", "glock": V + "Percussion/Glock", "harpsi": H + "Sustains", "harpsi_rel": H + "Releases", "cello": "Iowa",
        "organ": O + "Aerophones/Edge-blown Aerophones/Pipe Organ/Loud", "organ_pedal": O + "Aerophones/Edge-blown Aerophones/Pipe Organ/Loud Pedal",
        "lonceng": O + "Idiophones/Struck Idiophones/Tubular Bells 1", "gong": O + "Idiophones/Struck Idiophones/Gong 1", "vln_trem": V + "Strings/Violin Section/Trem",
        "vc_spic": V + "Strings/Cello Section/spic", "vla_spic": V + "Strings/Viola Section/spic", "vln_spic": V + "Strings/Violin Section/Spic", "fagot": V + "Woodwinds/Bassoon/stac",
        "horn": V + "Brass/F Horn/sus", "horn_stac": V + "Brass/F Horn/stac", "tbn": V + "Brass/Tenor Trombone/sus", "tbn_stac": V + "Brass/Tenor Trombone/stac",
        "fl_low": F + "Sustains/Low", "fl_high": F + "Sustains/High", "fl_low_rel": F + "Releases/Low", "fl_high_rel": F + "Releases/High"}
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)

def pcm(b, bits, ch, order, flt=False):
    n = bits // 8; b = b[:len(b) // (n * ch) * n * ch]
    if flt: x = np.frombuffer(b, order + "f4").astype(np.float32)
    elif bits == 24:
        a = np.frombuffer(b, np.uint8).reshape(-1, 3); a = a if order == "<" else a[:, ::-1]
        x = ((a[:, 0].astype(np.int32) << 8 | a[:, 1].astype(np.int32) << 16 | a[:, 2].astype(np.int32) << 24) >> 8).astype(np.float32) / 8388608
    else: x = np.frombuffer(b, f"{order}i{n}").astype(np.float32) / 2 ** (bits - 1)
    return x.reshape(-1, ch)
def baca(path):
    """-> (sample rate, array [n, kanal] float32) untuk WAV dan AIFF."""
    d = open(path, "rb").read(); be = d[:4] == b"FORM"; i = 12; f = None; data = None
    while i + 8 <= len(d):
        k = d[i:i + 4]; n = struct.unpack(">I" if be else "<I", d[i + 4:i + 8])[0]; c = i + 8
        if k == b"fmt ":
            t, ch, sr, _, _, bits = struct.unpack("<HHIIHH", d[c:c + 16])
            if t == 0xFFFE: t = struct.unpack("<H", d[c + 24:c + 26])[0]
            f = (sr, bits, ch, "<", t == 3)
        elif k == b"COMM":
            ch, _, bits = struct.unpack(">hIh", d[c:c + 8]); e, m = struct.unpack(">HQ", d[c + 8:c + 18])
            f = (int(m / 2 ** (63 - ((e & 0x7FFF) - 16383))), bits, ch, "<" if d[c + 18:c + 22] == b"sowt" else ">", False)
        elif k == b"data": data = d[c:c + n]
        elif k == b"SSND": data = d[c + 8:c + n]
        i = c + n + (n & 1)
    return f[0], pcm(data, f[1], f[2], f[3], f[4])

def nada(x, sr, tebak):
    """f0 (midi) lewat penjumlahan harmonik; cari di +-1 oktaf dari tebakan nama file."""
    n = 1 << 18; S = np.abs(np.fft.rfft(x * np.hanning(len(x)), n)); S = np.log1p(S / S.max() * 300); fs = sr / n
    c = np.arange(tebak - 13, tebak + 13.01, .02); f = 440 * 2 ** ((c - 69) / 12); s = np.zeros(len(c))
    for h in range(1, 9):
        j = np.minimum((f * h / fs).round().astype(int), len(S) - 1); s += S[j] / h ** .4
        if h > 1: s -= .5 * S[np.minimum((f * (h - .5) / fs).round().astype(int), len(S) - 1)] / h ** .4
    return float(c[s.argmax()])
def ukur(a):
    g, p = a; sr, x = baca(os.path.join(ROOT, p)); m = x.mean(1); w = int(.005 * sr)
    e = np.sqrt((m[:len(m) // w * w].reshape(-1, w) ** 2).mean(1)); on = int(np.argmax(e > e.max() * (.10 if "sec" in g or g == "cello" else .06))) * w
    r = re.search(r"[_.]([A-G])([#b]?)(-?\d)[_.]", os.path.basename(p)); v = re.search(r"_v(\d)", p) or re.search(r"_(?:(?=pp?_)|(?=m[pf]_)|(?=ff?_))(\w+?)_", p)
    o = dict(p=p, sr=sr, on=on, n=len(m), ch=x.shape[1], v={"pp": 1, "p": 1, "mp": 2, "mf": 2, "f": 3, "ff": 3}.get(v[1]) or int(v[1]) if v else 1, peak=float(np.abs(x).max()))
    seg = m[on + int(.05 * sr):on + int(1.6 * sr)]; o["rms"] = float(np.sqrt((seg ** 2).mean()))
    if r:
        t = PC[r[1]] + (r[2] == "#") - (r[2] == "b") + 12 * (int(r[3]) + (1 if g == "cello" else 2)); o["nama"] = t; o["m"] = nada(seg, sr, t)
    return g, o
def indeks():
    f = os.path.join(ROOT, "index.json")
    I = json.load(open(f)) if os.path.exists(f) else {}
    baru = {g: d for g, d in GRUP.items() if g not in I and os.path.isdir(os.path.join(ROOT, d))}
    if not baru: return I
    J = [(g, d + "/" + n) for g, d in baru.items() for n in sorted(os.listdir(os.path.join(ROOT, d))) if n.lower().endswith((".wav", ".aif", ".aiff"))]
    I.update({g: [] for g in baru})
    with ThreadPoolExecutor(4) as ex:
        for g, o in ex.map(ukur, J): I[g].append(o)
    json.dump(I, open(f, "w")); return I
if __name__ == "__main__":
    for g, L in indeks().items():
        P = [o for o in L if "m" in o]
        print(f"{g}: {len(L)} file, sr {sorted({o['sr'] for o in L})}, ch {sorted({o['ch'] for o in L})}, durasi {min(o['n']/o['sr'] for o in L):.1f}-{max(o['n']/o['sr'] for o in L):.1f}s, onset maks {max(o['on']/o['sr'] for o in L):.2f}s")
        if P:
            d = np.array([o["m"] - o["nama"] for o in P]); print("   rentang", min(o["nama"] for o in P), max(o["nama"] for o in P), "| selisih median %.2f" % np.median(d), "| janggal:", [(os.path.basename(o["p"]), round(o["m"] - o["nama"], 2)) for o in P if abs(o["m"] - o["nama"]) > .35][:14])
