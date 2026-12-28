"""Render waltz gothic (partitur.py) dengan sampel orkestra asli (sampel.py).

Pakai:  python tools/bgm/waltz_orkestra.py [--bentuk penuh|60s] [--stems] [--bpm 168] [--lufs -14]
"""
import argparse, functools, os, re, subprocess, wave
import numpy as np
from sampel import ROOT, baca, indeks
from partitur import susun, tulis_midi

ap = argparse.ArgumentParser()
ap.add_argument("--bentuk", default="penuh"); ap.add_argument("--stems", action="store_true"); ap.add_argument("--bpm", type=float)
ap.add_argument("--gaya", default="gothic", choices=["gothic", "menyelinap", "waltz"])
ap.add_argument("--partitur", help="modul partitur lain yang punya susun() sendiri, mis. partitur_crooked")
ap.add_argument("--iringan", default="pizz", choices=["pizz", "harpsi"])
ap.add_argument("--harpsi", default="flemish", choices=["flemish", "prancis"])
ap.add_argument("--lufs", type=float, default=-14); ap.add_argument("--seed", type=int, default=7); ap.add_argument("--out")
A = ap.parse_args()
OUT = os.path.abspath(A.out or os.path.join(ROOT, "..", "waltz_orkestra" + ("" if A.bentuk == "penuh" else "_" + A.bentuk)))
if not A.out:                                                          # jangan pernah menimpa hasil lama
    dasar, k = OUT, 2
    while os.path.exists(OUT + ".wav"): OUT = f"{dasar}_v{k}"; k += 1
SR = 48000; rng = np.random.default_rng(A.seed); P = __import__(A.partitur).susun() if A.partitur else susun(A.bentuk, A.bpm or (156 if A.gaya == "gothic" else 168), A.gaya); T = P.T; NS = int((P.akhir + (4.5 if A.gaya == "gothic" else 2.2)) * SR); I = indeks()
for g, L in I.items():                                                 # tuning sebenarnya: buang salah tebak oktaf
    for o in L:
        if "m" in o:
            d = o["m"] - o["nama"]; d -= 12 * round(d / 12); o["st"] = o["nama"] + (0 if g in ("organ", "organ_pedal", "lonceng") else d)
BUANG = ("ViolaEns_pizz_F3_v2_rr1", "ViolaEns_pizz_B2_v2_rr1", "ViolaEns_pizz_E2_v2_rr2")          # ada lonjakan tajam di rekamannya: jadi "klik" kalau berulang
I["vla_pizz"] = [o for o in I["vla_pizz"] if not any(x in o["p"] for x in BUANG)]
I["bass_pizz"] = [o for o in I["bass_pizz"] if "Pizz_E1_v3_rr1" not in o["p"]]                 # senar menampar papan jari
TIMP = {1: 89.7, 2: 122.0, 3: 142.7, 4: 168.9, 5: 191.5}
for o in I["timp"]: o["st"] = o["nama"] = 69 + 12 * np.log2(TIMP[int(re.search(r"Timpani(\d)_", o["p"])[1])] / 440)
for o in I["timp_roll"]: o["st"] = o["nama"] = 69 + 12 * np.log2({1: 92, 2: 128, 3: 147, 4: 170, 5: 187}[int(re.search(r"Timpani(\d)_", o["p"])[1])] / 440)

@functools.lru_cache(None)
def muat(p): return baca(os.path.join(ROOT, p))[1]
def ambil(o, i0, n, naik):
    """Resample Hermite 4 titik. naik = semitone (skalar/array) terhadap sampel asli."""
    x = muat(o["p"]); r = 2 ** (np.broadcast_to(naik, (n,)) / 12) * o["sr"] / SR
    pos = i0 + np.concatenate([[0], np.cumsum(r[:-1])]); k = pos.astype(int); ok = k < len(x) - 3; k = k[ok]; f = (pos[ok] - k)[:, None]
    a, b, c, d = x[np.maximum(k - 1, 0)], x[k], x[k + 1], x[k + 2]
    y = np.zeros((n, x.shape[1])); y[:len(k)] = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
    return np.repeat(y, 2, 1) if y.shape[1] == 1 else y[:, :2]
def fade(n, a, b):
    """Amplop masuk/keluar equal-power (detik)."""
    e = np.ones(n); i, j = min(n, int(a * SR)), min(n, int(b * SR))
    if i: e[:i] *= np.sin(np.linspace(0, np.pi / 2, i))
    if j: e[-j:] *= np.cos(np.linspace(0, np.pi / 2, j))
    return e[:, None]
stems = {}
def taruh(nm, t, y, pan=0.0, lebar=1.0):
    S = stems.setdefault(nm, np.zeros((NS, 2), np.float32)); i = max(0, int(t * SR)); y = y[:max(0, NS - i)]
    M, D = y.mean(1), (y[:, 0] - y[:, 1]) / 2 * lebar; th = (pan + 1) * np.pi / 4
    S[i:i + len(y), 0] += (M + D) * np.cos(th) * 1.414; S[i:i + len(y), 1] += (M - D) * np.sin(th) * 1.414

# ------------------------------------------------------------------ alat petik & pukul
rr = {}
def pilih(g, m, v):
    """Sampel terdekat; lapisan dinamika menurut tenaga; round-robin bergilir."""
    d = min(abs(o["nama"] - m) for o in I[g]); L = [o for o in I[g] if abs(o["nama"] - m) == d]; vs = sorted({o["v"] for o in L})
    L = [o for o in L if o["v"] == vs[min(len(vs) - 1, int(np.clip(v, 0, .999) * len(vs)))]]; k = (g, L[0]["nama"], L[0]["v"]); rr[k] = rr.get(k, -1) + 1
    return L[rr[k] % len(L)]
def petik(nm, g, b, dur, m, v, pan, rel, lebar=1.0, maks=2.5, vl=None):
    o = pilih(g, m, v if vl is None else vl); n = int((dur + rel) * SR) if dur else int(maks * SR)
    y = ambil(o, max(0, o["on"] - 40), n, m - o["st"]) * fade(n, .0008, rel) * v / o["peak"]
    taruh(nm, T(b) + rng.normal(0, .005), y, pan, lebar)
REGISTER = {"flemish": [("fl_low", 1.0), ("fl_high", .62)], "prancis": [("harpsi", 1.0)]}[A.harpsi]
def cembalo():
    """Harpsichord: register dikopel (8'+8') dengan selisih waktu & imbangan acak; ujung nada memakai rekaman lepas asli + gema ruangnya."""
    grup, akhir = {}, {}
    for b, d, m, v in P.ev["harpsi"]: grup.setdefault(round(b, 3), []).append((m, d, v))
    for b in sorted(grup, reverse=True):                                # mundur: senar yang dipetik lagi memutus dering lamanya
        t = T(b) + rng.normal(0, .010); gulung = rng.uniform(.005, .018); aksen = rng.uniform(.86, 1.08)
        for m, d, v in sorted(grup[b]):
            t += gulung * rng.uniform(.5, 1.5); L = max(.09, min((T(b + d) - T(b)) * rng.uniform(.85, 1.2), akhir.get(m, 1e9) - t - .012)); akhir[m] = t; pan = -.25 + (m - 60) * .006
            for g, w in REGISTER:
                o = min(I[g], key=lambda o: abs(o["nama"] - m) + rng.uniform(0, .01)); r = min(I[g + "_rel"], key=lambda x: abs(x["nama"] - m))
                tt = t + abs(rng.normal(0, .004)) * (g == "fl_high"); k = 5.3 * w * v ** .7 * aksen * rng.uniform(.82, 1.12)        # tanpa normalisasi: imbangan antarnada asli
                n = int((L + .13) * SR); u = np.arange(n) / SR; y = ambil(o, o["on"], n, m - o["st"]) * np.exp(-np.maximum(u - L, 0) / .028)[:, None] * fade(n, .0004, .03)
                taruh("harpsi", tt, y * k, pan, .9)
                n = int(1.0 * SR); taruh("harpsi", tt + L, ambil(r, 0, n, m - r["nama"]) * fade(n, .006, .4) * k, pan, .9)
if A.iringan == "harpsi": cembalo()
for b, d, m, v in P.ev["pizz"]:
    g = "vc_pizz" if m < 58 else "vla_pizz" if m < 69 else "vln_pizz"
    petik("pizz", g, b, 0, m, v * rng.uniform(.9, 1.06), {"vc_pizz": .3, "vla_pizz": .2, "vln_pizz": -.3}[g], .3, 1, 1.6)
@functools.lru_cache(None)
def kaya(p, on, st, sr):
    """Energi harmonik di atas nada dasar (dB). Sampel yang nyaris sinus murni terdengar seperti bas elektronik."""
    y = muat(p).mean(1)[on:on + int(.9 * sr)]; E = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 17)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / sr); f0 = 440 * 2 ** ((st - 69) / 12)
    return 10 * np.log10(E[f > 1.6 * f0].sum() / E[f > .7 * f0].sum())
def bas(g, b, m, v, gain, tau, pan, lebar):
    """Petikan keras yang kaya harmonik, meluruh alami (tidak dipotong), round-robin antar rekaman."""
    vm = max(o["v"] for o in I[g]); L = [o for o in I[g] if o["v"] == vm and kaya(o["p"], o["on"], o["st"], o["sr"]) > -9]
    d = min(abs(o["nama"] - m) for o in L); L = [o for o in L if abs(o["nama"] - m) == d]; k = (g, "bas", L[0]["nama"]); rr[k] = rr.get(k, -1) + 1; o = L[rr[k] % len(L)]
    n = int(1.9 * SR); t = np.arange(n) / SR; y = ambil(o, max(0, o["on"] - 60), n, m - o["st"]) * np.exp(-np.maximum(t - .12, 0) / tau)[:, None] * fade(n, .0008, .4)
    taruh("bass", T(b) + rng.normal(0, .006), y * gain * v / o["peak"], pan, lebar)
def iringan_pizz():
    """Pengganti harpsichord: pah-pah oleh petikan viola/cello, um oleh cello saat bas diam; berdering alami, tidak dipotong."""
    adabas = {round(b, 2) for b, *_ in P.ev["bass"]}; grup = {}
    for b, d, m, v in P.ev["harpsi"]: grup.setdefault(round(b, 3), []).append((m, v))
    for b in sorted(grup):
        aksen = rng.uniform(.84, 1.08); geser = rng.normal(0, .009)
        for m, v in sorted(grup[b]):
            if m < 53:
                if round(b, 2) not in adabas and m >= 36: bas("vc_pizz", b, m, v * aksen, .8, .6, .15, .8)
                continue
            g = "vc_pizz" if m < 58 else "vla_pizz" if m < 72 else "vln_pizz"; geser += rng.uniform(.003, .012)
            o = pilih(g, m, v * .9); n = int(1.5 * SR); y = ambil(o, max(0, o["on"] - 40), n, m - o["st"] + rng.normal(0, .02)) * fade(n, .0008, .4)
            taruh("iringan", T(b) + geser, y * v ** .8 * aksen * rng.uniform(.85, 1.1) / o["peak"] ** .8, {"vc_pizz": .22, "vla_pizz": -.12, "vln_pizz": -.35}[g], .9)
if A.iringan == "pizz": iringan_pizz()
for b, d, m, v in P.ev["bass"]:
    atas = m + 12 if m < 36 else m                                      # badan: petikan seksi cello di register aslinya
    bas("vc_pizz", b, atas, v * rng.uniform(.92, 1.06), 1.0, .55, .15, .8)
    bas("bass_pizz", b, m if m >= 28 else m + 12, v, .85, .45, .1, .4)   # kontrabas: hanya bobot di bawahnya
def pendek(nm, g, b, m, v, pan, gain=1.0):
    """Not pendek (spiccato / bassoon): bergilir antar rekaman dan nada tetangga, ekor ruangan asli dibiarkan."""
    vs = max(o["v"] for o in I[g]); lap = vs if v > .5 else min(o["v"] for o in I[g]); L = [o for o in I[g] if o["v"] == lap]; d = min(abs(o["nama"] - m) for o in L)
    L = [o for o in L if abs(o["nama"] - m) <= max(d, 2)]; k = ("pendek", g, m); rr[k] = rr.get(k, int(rng.integers(4))) + 1; o = L[rr[k] % len(L)]
    n = int(min(.95, o["n"] / o["sr"] - o["on"] / o["sr"]) * SR); y = ambil(o, max(0, o["on"] - 100), n, m - o["st"] + rng.normal(0, .02)) * fade(n, .001, .3)
    taruh(nm, T(b) - .008 + rng.normal(0, .005), y * v * gain * rng.uniform(.88, 1.1) / o["peak"] ** .85, pan, .8)
for b, d, m, v, g in P.ev["ost"]: pendek("ost", g, b, m, v, {"vc_spic": .28, "vla_spic": .12, "vln_spic": -.38}[g], {"vc_spic": 1, "vla_spic": .8, "vln_spic": .65}[g])
for b, d, m, v in P.ev["fagot"]: pendek("fagot", "fagot", b, m, v, .18)
for b, d, m, v in P.ev["glock"]: petik("glock", "glock", b, 0, m, v, -.4, 1, 1, 3.0)
for b, d, m, v in P.ev["timp"]: petik("timp", "timp", b, 0, m, v, .1, .8, .8, 2.2, vl=v * .85)
for b, d, m, v in P.ev["roll"]:
    o = min((o for o in I["timp_roll"]), key=lambda o: (abs(o["nama"] - m), -o["v"])); t = T(b + d) - T(b); n = int((t + .12) * SR)
    taruh("timp", T(b), ambil(o, o["on"] + o["sr"], n, m - o["st"]) * fade(n, .08, .12) * np.linspace(.25, 1, n)[:, None] ** 1.5 * v * .7 / o["peak"], .1)
cy = {os.path.basename(o["p"]): o for o in I["cym"]}
for b, jenis, _, v in P.ev["cym"]:
    o = cy["susp_hit_softmall_roll2_cresc.wav" if jenis == "gulung" else "susp_hit_softmall_ff.wav"]; pk = 3.81 if jenis == "gulung" else 0
    mundur = min(pk, 2.6); n = int((mundur + 4) * SR); i0 = int((pk - mundur) * o["sr"]) + (o["on"] if not pk else 0)
    taruh("cym", T(b) - mundur, ambil(o, i0, n, 0) * fade(n, 1.0 if pk else .001, 2.5) * v / o["peak"], .2)

# ------------------------------------------------------------------ alat gesek
def halus(x, ms):
    k = max(3, int(ms * SR / 1000)) | 1; w = np.hanning(k + 2)[1:-1]; return fftconv(np.pad(x, (k // 2, k), "edge"), w / w.sum())[k - 1:k - 1 + len(x)]
def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(min(len(x), 6 * len(h)) + len(h)))); L = n - len(h) + 1; H = np.fft.rfft(h, n); out = np.zeros(len(x) + n)
    for i in range(0, len(x), L): out[i:i + n] += np.fft.irfft(np.fft.rfft(x[i:i + L], n) * H, n)
    return out[:len(x)]
def pilih_cello(m):
    """Senar yang wajar: G sampai Bb3, D sampai E4, selebihnya A."""
    s = "G" if m <= 58 else "D" if m <= 64 else "A"
    return min(I["cello"], key=lambda o: (abs(o["nama"] - m), "sul" + s not in o["p"]))
def solo(notes):
    ujung, pm = -9, None
    for j, (b, d, m, v) in enumerate(notes):
        a, e = T(b) + rng.normal(0, .008), T(b + d); sambung = a - ujung < .06; nx = notes[j + 1] if j + 1 < len(notes) else None
        lanjut = nx is not None and abs(nx[0] - b - d) < .05; ekor = .075 if lanjut else .22
        n = int((e - a + ekor) * SR); t = np.arange(n) / SR; o = pilih_cello(m); L = e - a
        dalam = (17 if L > .3 else 6) * np.clip((t - .10) / .30, 0, 1) * (.8 + .3 * min(1, P.dyn(b)))                       # vibrato mekar
        laju = 5.2 + .5 * min(1, P.dyn(b)) + rng.normal(0, .12); fs = 2 * np.pi * laju * t + rng.uniform(0, 6.28)
        geser = 0
        if sambung and pm != m: geser = np.clip((pm - m) * (.55 if L > .5 else .25), -2.2, 2.2) * np.exp(-t / .028)          # portamento
        elif not sambung: geser = -.35 * np.exp(-t / .03)
        y = ambil(o, o["on"] + int((.16 if sambung else -.03) * o["sr"]), n, m - o["st"] + dalam * np.sin(fs) / 100 + geser)
        env = halus(np.sqrt(halus((y ** 2).mean(1), 60) + 1e-10), 80); y = y * (np.clip(env.max() / env, 1, 3) ** .6 / env.max())[:, None]
        u = np.clip(t / L, 0, 1); bentuk = (.80 + .28 * np.sin(np.pi * u ** .8)) if L > .5 else 1.0 - .12 * u                 # messa di voce
        am = bentuk * (1 + .05 * np.clip((t - .1) / .3, 0, 1) * np.sin(fs + .9))
        taruh("cello", a, y * am[:, None] * fade(n, .06 if sambung else .025, ekor) * v * P.dyn(b), -.03, .55); ujung, pm = e, m
def seksi(nm, g, notes, pan, melodi=False):
    ujung = -9
    for j, (b, d, m, v) in enumerate(notes):
        a = T(b) + abs(rng.normal(0, .008)) - (.03 if melodi else .05); e = T(b + d); sambung = a - ujung < .08; f = v * P.dyn(b)
        ekor = .10 if melodi and d < 1 else .16; n = int((e - a + ekor) * SR); u = np.linspace(0, 1, n)
        dekat = min(abs(o["nama"] - m) for o in I[g]); L = sorted((o for o in I[g] if abs(o["nama"] - m) == dekat), key=lambda o: o["v"])
        keras = np.clip((f - .45) / .4, 0, 1); y = 0
        for o, w in ((L[0], np.cos(keras * np.pi / 2)), (L[-1], np.sin(keras * np.pi / 2))):                                 # silang lapisan p <-> f
            if w > .02: y = y + ambil(o, o["on"] + int((.22 if sambung else .05) * o["sr"]), n, m - o["st"]) * w / o["rms"]
        am = (.82 + .25 * np.sin(np.pi * u)) if melodi else (.72 + .38 * np.sin(np.pi * u ** .9))
        taruh(nm, a, y * am[:, None] * fade(n, .05 if melodi else .11, ekor) * f, pan, .6); ujung = e
def organ(g, notes, pan, gain):
    """Pipa organ: serangan asli, nada ditahan rata, lepas panjang seperti di gereja."""
    for b, d, m, v in notes:
        o = min(I[g], key=lambda o: abs(o["nama"] - m)); n = int(min(T(b + d) - T(b) + .30, (o["n"] - o["on"]) / o["sr"] - .1) * SR)
        taruh("organ", T(b) - .04, ambil(o, max(0, o["on"] - 200), n, m - o["st"]) * fade(n, .02 if v >= 1 else .25, .32) * v * P.dyn(b) * gain / o["rms"], pan, 1.0)
for k, pan in (("organ1", -.2), ("organ2", 0), ("organ3", .2)): organ("organ", P.lines[k], pan, .6)
organ("organ_pedal", P.lines["pedal"], 0, 1.0)
for k, pan in (("trem1", -.4), ("trem2", .35)):
    if P.lines[k]: seksi("trem", "vln_trem", P.lines[k], pan)
for b, d, m, v in P.ev["lonceng"]:
    keras = v > .5; L = [o for o in I["lonceng"] if (o["v"] == 3) == keras]; o = min(L, key=lambda o: abs(o["nama"] - m)); n = int(6.5 * SR)
    taruh("lonceng", T(b), ambil(o, 0, n, m - o["st"]) * fade(n, .0005, 4) * v / o["peak"], -.15)
def berkas(g, nm): return next(o for o in I[g] if os.path.basename(o["p"]) == nm + ".wav")
for b, d, f, v in P.ev["gong"]: o = berkas("gong", f); n = int(9 * SR); taruh("gong", T(b), ambil(o, max(0, o["on"] - 400), n, -2) * fade(n, .003, 6) * v / o["peak"], .1)
for b, d, f, v in P.ev["derit"]: o = berkas("cym", f); n = int(min(4.0, o["n"] / o["sr"] - .1) * SR); taruh("derit", T(b), ambil(o, 0, n, -5) * fade(n, .4, 1.2) * v / o["peak"], rng.uniform(-.6, .6))
solo(P.lines["cello"])
seksi("vln1", "vln_sec", P.lines["vln1"], -.35, True); seksi("vln2", "vln_sec", P.lines["vln2"], -.15)
seksi("vla", "vla_sec", P.lines["vla"], .2); seksi("vc", "cello_sec", P.lines["vc"], .3)
if hasattr(P, "tambahan"): P.tambahan(globals())                       # lapisan ekstra milik partitur, mis. partitur_akademi

# ------------------------------------------------------------------ mix
def fasemin(f, db, n=8192):
    F = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1); c = np.fft.irfft(np.interp(np.log(F), np.log(f), db) * np.log(10) / 20, n); c[1:n // 2] *= 2; c[n // 2 + 1:] = 0
    return np.fft.irfft(np.exp(np.fft.rfft(c, n)), n)[:n // 2] * np.linspace(1, 0, n // 2) ** .5
def eq(x, f, db): h = fasemin(f, db); return np.stack([fftconv(x[:, c], h) for c in (0, 1)], 1)
# cello direkam ff: gelapkan saat lembut supaya warnanya ikut dinamika
C = stems["cello"]; g = np.array([min(1, P.dyn(b / 4)) for b in range(P.NB * 12)]); tb = [T(b / 4) for b in range(P.NB * 12)]
k = halus(np.interp(np.arange(NS) / SR, tb, np.clip((g - .35) / .6, 0, 1)), 300)[:, None]
stems["cello"] = C * k + eq(C, [20, 700, 1500, 3000, 6000, 24000], [0, 0, -3, -8, -13, -20]) * (1 - k)
TARGET = {"cello": -19, "harpsi": -25, "iringan": -25 if A.gaya == "waltz" else -27, "ost": -23.5, "fagot": -24.5 if A.gaya != "gothic" else -26, "organ": -22.5, "trem": -29, "lonceng": -27, "gong": -28, "derit": -28, "pizz": -24, "bass": -20, "vln1": -21.5, "vln2": -26.5, "vla": -26.5, "vc": -25, "timp": -24, "glock": -31, "cym": -34}
BASAH = {"cello": .34, "harpsi": .30, "iringan": .30, "ost": .26, "fagot": .30, "organ": .45, "trem": .5, "lonceng": .5, "gong": .4, "derit": .7, "pizz": .28, "bass": .12, "vln1": .42, "vln2": .42, "vla": .42, "vc": .38, "timp": .32, "glock": .5, "cym": .3}
TARGET.update(getattr(P, "TARGET", {})); BASAH.update(getattr(P, "BASAH", {}))
dry = np.zeros((NS, 2)); wet = np.zeros((NS, 2))
for nm, S in stems.items():
    a = np.sqrt((S ** 2).mean(1)); S = S * 10 ** (TARGET[nm] / 20) / np.sqrt((a[a > a.max() * .02] ** 2).mean())
    if nm == "harpsi": S = eq(S, [20, 90, 200, 2000, 5000, 24000], [-8, -2, 0, 0, 0, -2])
    if nm == "bass": S = eq(S, [20, 45, 80, 300, 800, 2500, 6000, 24000], [-8, -1, 0, 0, 4, 7, 4, -4])     # angkat bunyi jari & senar
    stems[nm] = S.astype(np.float32); dry += S; wet += S * BASAH[nm]
GEMA = getattr(P, "gema", 1.55 if A.gaya == "gothic" else 1.0)                               # gothic: ruang katedral
n = int(2.7 * GEMA * SR); t = np.arange(n) / SR; F = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1); ir = np.zeros((n, 2)); acak = np.random.default_rng(3); tengah = {f: acak.normal(0, 1, n) for f in (180, 450, 1100, 2700, 6000)}
for c in (0, 1):
    for f0, rt, w in ((180, 2.3, .8), (450, 2.3, 1), (1100, 2.1, 1), (2700, 1.6, .8), (6000, .9, .4)):
        z = np.fft.irfft(np.fft.rfft(.75 * tengah[f0] + .66 * acak.normal(0, 1, n)) * np.exp(-.5 * (np.log(F / f0) / .5) ** 2), n); ir[:, c] += w * z / z.std() * np.exp(-6.9 * t / (rt * GEMA))
    pre = int(.02 * SR); ir[:, c] = np.roll(ir[:, c], pre) * np.minimum(1, t / .03); ir[:pre, c] = 0; ir[:, c] /= np.sqrt((ir[:, c] ** 2).sum())
    for _ in range(9): ir[int(acak.uniform(.007, .055) * SR), c] += acak.choice([-1, 1]) * acak.uniform(.1, .25)
mix = dry + np.stack([fftconv(wet[:, c], ir[:, c]) for c in (0, 1)], 1) * (1.25 if A.gaya == "gothic" else 1)
EQ_F, EQ_DB = [20, 32, 45, 70, 110, 200, 420, 850, 1700, 3500, 7500, 24000], [-30, -3, 2.5, 4, 3, -1.5, -1.5, 0, 1, 1.5, -4, -7]
mix = eq(mix, EQ_F, getattr(P, "EQ_DB", EQ_DB))
env = np.sqrt(np.maximum(halus((mix ** 2).mean(1), 300), 1e-9)); mix *= (np.maximum(env / 10 ** (-22 / 20), 1) ** -.4)[:, None]
ek = np.ones(NS); ek[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR)) ** 2; mix *= ek[:, None]
def limiter(x, c=10 ** (-1.5 / 20)):
    B = 64; m = np.abs(x).max(1); m = np.pad(m, (0, -len(m) % B)).reshape(-1, B).max(1); p = np.pad(m, 12, "edge")
    g = np.minimum(1, c / np.maximum(np.lib.stride_tricks.sliding_window_view(p, 25).max(1), 1e-9)); w = np.hanning(15)[1:-1]
    g = np.convolve(np.pad(g, 6, "edge"), w / w.sum(), "valid"); return x * np.interp(np.arange(len(x)), np.arange(len(g)) * B + B / 2, g)[:, None], g.min()
def simpan(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 8388607).astype("<i4").reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
os.makedirs(os.path.dirname(OUT), exist_ok=True); mix *= .5 / np.abs(mix).max(); g = 1.0
for _ in range(2):
    y, red = limiter(mix * g); simpan(OUT + ".wav", y); I_ = lufs(OUT + ".wav"); g *= 10 ** ((A.lufs - I_) / 20)
y, red = limiter(mix * g); simpan(OUT + ".wav", y); tulis_midi(OUT + ".mid", P, 45 if A.iringan == "pizz" else 6)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".wav", "-b:a", "256k", OUT + ".mp3"], check=True)
if A.stems:
    for nm, S in stems.items(): simpan(f"{OUT}_stem_{nm}.wav", S)
print(f"{OUT}.wav {NS/SR:.1f} dtk, {lufs(OUT + '.wav'):.1f} LUFS, limiter maks {20*np.log10(red):.1f} dB; bagian", {k: round(float(T(v * 3)), 1) for k, v in P.start.items()}, "hening", round(float(T(P.hening[0] * 3)), 1))
