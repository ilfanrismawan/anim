"""Ambience + SFX Pasukan Gajah (40 dtk) dari rekaman asli. Tanpa musik, tanpa bunyi modern, tanpa suara manusia.
Waktu bunyi diambil dari rumus animasi di shots.py. Jalankan: python scripts/suara.py
Hasil: postproduction/capcut_handoff/sfx/*.mp3 + sfx_cues.csv, dan audio/campuran_uji.wav (untuk didengar sekali jalan)."""
import csv, math, os, subprocess
import numpy as np
AK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SUM = os.path.join(AK, "audio", "sumber"); CC0 = os.path.join(os.path.dirname(AK), "tools", "post", "sfx_cc0")
HO = os.path.join(AK, "postproduction", "capcut_handoff", "sfx"); SR = 48000; DUR = 40.0
S = dict(S01=0., S02=5., S03=11., S04=16., S05=23., S06A=28., S06B=31.5, S07=35.)
rng = np.random.default_rng(570)
_c = {}
def muat(n):
    if n not in _c:
        f = next(p for p in (os.path.join(SUM, n + e) for e in (".mp3", ".wav")) if os.path.exists(p)) if os.path.exists(os.path.join(SUM, n + ".mp3")) or os.path.exists(os.path.join(SUM, n + ".wav")) else os.path.join(CC0, n + ".mp3")
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        _c[n] = np.frombuffer(r, "<f4").reshape(-1, 2).astype(np.float32)
    return _c[n]
def pita(x, lo=0, hi=0, o=2):
    """saring lembut (Butterworth di ranah frekuensi)"""
    n = len(x); m = 1 << (n + 4096 - 1).bit_length(); f = np.fft.rfftfreq(m, 1 / SR); H = np.ones(len(f))
    if lo: H /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * o))
    if hi: H /= np.sqrt(1 + (f / hi) ** (2 * o))
    return np.fft.irfft(np.fft.rfft(x, m, axis=0) * H[:, None], m, axis=0)[:n].astype(np.float32)
def db(v): return 10 ** (v / 20)
def pudar(x, a=.01, z=.05):
    n = len(x); t = np.arange(n) / SR; return x * (np.sin(np.clip(t / max(a, 1e-4), 0, 1) * np.pi / 2) * np.sin(np.clip((n / SR - t) / max(z, 1e-4), 0, 1) * np.pi / 2))[:, None]
def seg(n, a, d, laju=1., lo=0, hi=0, masuk=.01, keluar=.08, ukur="rms", mono=False):
    """potongan rekaman a..a+d (hasil sepanjang d); laju<1 lebih rendah; dinormalkan ke RMS -20 dB atau puncak 0 dB"""
    x = muat(n); i = a * SR + np.arange(int(d * SR)) * laju; i = np.where(i > len(x) - 2, np.abs(2 * (len(x) - 2) - i), i); k = i.astype(int); f = (i - k)[:, None]
    y = x[k] * (1 - f) + x[k + 1] * f
    if mono: y = np.repeat(y.mean(1, keepdims=True), 2, 1)
    y = pita(y, lo, hi) if lo or hi else y; y = pudar(y, masuk, keluar); r = np.sqrt((y ** 2).mean()) * 10 if ukur == "rms" else np.abs(y).max(); return y / max(r, 1e-6)
def awalan(n, ambang=.25, jeda=.35, mundur=.012):
    """detik mulai tiap hentakan pada rekaman"""
    x = np.abs(muat(n)).max(1); h = 240; e = x[:len(x) // h * h].reshape(-1, h).max(1); out = []; T = ambang * np.quantile(e, .995)
    for i in range(1, len(e)):
        if e[i] > T and (not out or i * h / SR - out[-1] > jeda): out.append(i * h / SR)
    return [max(0, o - mundur) for o in out]
def pan(x, p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return x * np.array([math.cos(a), math.sin(a)], np.float32) * 1.414
def env(d, *titik):
    """selubung volume: (detik, dB)"""
    t = np.arange(int(d * SR)) / SR; return db(np.interp(t, [p[0] for p in titik], [p[1] for p in titik]))[:, None].astype(np.float32)
def gema(x, d=1.6, campur=.25, lo=150, hi=3500, tunda=.0, sd=1):
    r = np.random.default_rng(sd); n = int(d * SR); ir = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = pita(ir.astype(np.float32), lo, hi); ir /= np.sqrt((ir ** 2).sum(0)); k = int(tunda * SR); L = len(x) + n + k; m = 1 << (L - 1).bit_length()
    w = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[:len(x) + n]; y = np.zeros((L, 2), np.float32); y[:len(x)] = x; y[k:k + len(w)] += w * campur; return y
class Trek:
    def __init__(s, nama, t0, d, ket): s.nama, s.t0, s.ket = nama, t0, ket; s.x = np.zeros((int(d * SR), 2), np.float32); TR.append(s)
    def taruh(s, t, x, g=0.):
        i = int(t * SR); a = max(0, -i); x = x[a:]; i = max(i, 0); n = min(len(x), len(s.x) - i)
        if n > 0: s.x[i:i + n] += x[:n] * db(g)
        return s
TR = []
BATU, LANGKAH, SEKOP = awalan("1022", .12, .5), awalan("3023", .30, .40), awalan("1635", .35, 1.0)
print("batu", len(BATU), "langkah", len(LANGKAH), "sekop", len(SEKOP))

def hentak(k=1.):
    """kaki gajah: badan berat (langkah barisan diturunkan + guntur pendek) dan pasir tergencet"""
    d = 1.1; a = LANGKAH[rng.integers(len(LANGKAH) - 1)]; y = seg("3023", a, d, .33, 24, 150, .004, .8, "puncak", True) * 1.0
    y = y + seg("3114", rng.uniform(1, 5), d, .8, 22, 85, .02, .95, "puncak", True) * np.exp(-np.arange(int(d * SR)) / SR * 5)[:, None] * .8
    p = seg("3216", rng.uniform(1, 20), .5, .62, 250, 5200, .02, .4, "puncak"); y[:len(p)] += p * .30; b = seg("3023", LANGKAH[rng.integers(len(LANGKAH) - 1)], .45, .55, 170, 750, .003, .36, "puncak", True); y[:len(b)] += b * .55; return y * k
def rombongan(d, n, laju=(.85, 1.1), hi=2600, sumber="3216", lebar=.8):
    """banyak orang berjalan: salinan rekaman langkah yang tidak serempak"""
    y = np.zeros((int(d * SR), 2), np.float32); L = len(muat(sumber)) / SR
    for i in range(n): r = rng.uniform(*laju); y += pan(seg(sumber, rng.uniform(0, max(.1, L - d * r - .5)), d, r, 120, hi, .05, .05, "rms", True), rng.uniform(-lebar, lebar))
    return y / math.sqrt(n)
SAYAP = [("2891", .33, 1.35), ("2892", .25, 1.05), ("2893", .23, 1.0), ("2894", .24, 1.15)]
def sayap(d, rapat, hi, laju=(.72, 1.25), lebar=1.):
    """kawanan: ratusan kepak asli bertumpuk; rapat(t) = kepak per detik, hi(t) = makin dekat makin terang"""
    y = np.zeros((int(d * SR) + 3 * SR, 2), np.float32); bank = []
    for n, a, l in SAYAP:
        for r in np.linspace(laju[0], laju[1], 5): bank.append([seg(n, a, l / r, r, 90, h, .06, .35, "rms", True) for h in (900, 2200, 6500)])
    t = 0.
    while t < d:
        q = max(rapat(t), .3); t += rng.exponential(1 / q); h = hi(t); k = 0 if h < 1200 else 1 if h < 3500 else 2; g = bank[rng.integers(len(bank))][k]; i = int(t * SR); m = min(len(g), len(y) - i)
        if m > 0: y[i:i + m] += pan(g[:m], rng.uniform(-lebar, lebar)) * db(rng.uniform(-9, 0))
    return y[:int(d * SR)] / math.sqrt(8)

# ================================================================ S01: barisan datang, satu kaki menghantam tanah
d = 5.6
Trek("S01 angin padang dan debu", 0, d, "angin padang").taruh(0, seg("0908", 6, d, 1, 60, 5000, .05, .7) * env(d, (0, -19), (5.0, -16), (d, -22)))
Trek("S01 pasukan berjalan", 0, d, "barisan pasukan").taruh(0, rombongan(d, 9, hi=1900) * env(d, (0, -21), (1.2, -17), (5, -14), (d, -40))).taruh(0, seg("3114", 1.0, d, .7, 25, 90, .3, .6) * env(d, (0, -24), (5, -18), (d, -40)))
k = Trek("S01 langkah gajah", 0, 6.4, "langkah gajah")
k.taruh(.244, hentak(), -17).taruh(.72, gema(hentak(), 1.8, .22), -1.5)
for i, t in enumerate((1.094, 1.57, 1.944, 2.42, 2.794, 3.27, 3.644, 4.12, 4.494, 4.90)): k.taruh(t, gema(hentak(), 1.2, .15), (-11, -8)[i % 2] - .35 * i)
for j in range(9): k.taruh(1.0 + .17 * j + rng.uniform(-.1, .1), pan(hentak(), rng.uniform(-.8, .8)), -25)         # gajah lain di debu
k = Trek("S01 kerikil terlempar", .72, 1.8, "kerikil melompat")
for j in range(7): b = BATU[rng.integers(len(BATU))]; k.taruh(.10 + .10 * j + rng.uniform(0, .08), pan(seg("1022", b, .5, rng.uniform(1.7, 2.6), 700, 9000, .002, .35, "puncak", True), rng.uniform(-.7, .7)), -21 - 1.7 * j)
k.taruh(.0, seg("1635", SEKOP[3] + .1, 1.0, 1.25, 400, 6500, .03, .8, "puncak"), -21)
Trek("S01 tali dan tombak", .2, 5.0, "tali kulit dan tombak").taruh(0, seg("jaket", .4, 4.8, .55, 120, 2400, .4, .6) * env(4.8, (0, -30), (2.5, -25), (4.8, -32))).taruh(1.3, pan(seg("0359", .9, 1.2, .8, 300, 5000, .02, .6, "puncak"), .3), -31).taruh(3.1, pan(seg("0359", 1.5, 1.0, .75, 300, 5000, .02, .6, "puncak"), -.4), -33)
Trek("S01 terompet gajah jauh", 3.05, 3.4, "gajah di kejauhan").taruh(0, gema(pan(seg("gajah", 8.0, 2.0, .92, 260, 1900, .08, .5, "rms", True), -.55), 2.0, .9, 200, 1700, .06), -29)

# ================================================================ S02: lembah Makkah kosong, orang-orang pergi tanpa kata
d = 6.7
Trek("S02 angin lembah", 4.75, d, "angin lembah").taruh(0, seg("0908", 34, d, .9, 90, 4200, .5, .7) * env(d, (0, -30), (.6, -22), (d - .7, -23), (d, -30))).taruh(0, seg("0147", 50, d, .8, 300, 2600, 1.2, 1.) * env(d, (0, -40), (2.6, -29), (4.6, -33), (d, -42)))
Trek("S02 iringan pengungsi", 4.95, 6.2, "langkah di pasir").taruh(0, rombongan(6.2, 5, (.8, 1.0), 3800) * env(6.2, (0, -36), (1, -28), (5.8, -24), (6.2, -50))).taruh(.8, seg("jaket", 3.0, 4.6, .8, 200, 3500, .8, 1.) * env(4.6, (0, -40), (3, -33), (4.6, -44)))
k = Trek("S02 gemuruh pasukan jauh", 6.4, 5.0, "pasukan di kejauhan")
for t in np.arange(.1, 4.2, .85): k.taruh(t, gema(hentak(), 1.6, .7, 40, 400), -30 + 1.1 * t)

# ================================================================ S03: tangan melepas cincin pintu
d = 5.5
Trek("S03 hening dekat dinding batu", 10.8, d, "angin tipis").taruh(0, seg("0147", 12, d, .72, 180, 1500, .5, .6) * env(d, (0, -34), (.5, -29), (4.9, -28), (d, -40)))
cin = lambda a, l, r: gema(seg("0355", a, l, r, 250, 7000, .003, .25, "puncak", True), .7, .22, 300, 4000)
k = Trek("S03 cincin besi pintu", 11.0, 5.4, "cincin pintu")
for t, g in ((.45, -37), (.95, -34), (1.6, -35), (2.05, -32)): k.taruh(t, cin(.99, .3, .46), g)                                  # tangan gemetar
k.taruh(2.52, cin(1.12, 1.1, .36), -9).taruh(2.53, seg("pukul", .73, .22, .8, 180, 2600, .002, .18, "puncak", True), -15)                                                                                       # dilepas: cincin jatuh ke pelat
for j in range(6): k.taruh(2.52 + .37 * (j + 1) * (1 - .02 * j), cin((.99, 1.12)[j % 2], .45, .42 - .008 * j), -17 - 3.4 * j)       # berayun lalu diam
Trek("S03 kain dan langkah pergi", 11.0, 5.4, "kain, langkah pergi").taruh(2.35, seg("jaket", 5.2, 2.0, .7, 150, 3000, .25, .9) * env(2.0, (0, -26), (.7, -20), (2, -34))).taruh(3.5, seg("3216", 6.0, 1.6, .85, 120, 3000, .05, .4), -27).taruh(.2, seg("0286", .15, 1.6, .33, 120, 1100, .5, .7, "rms", True), -37)

# ================================================================ S04: gajah menolak dan berlutut
d = 7.4
Trek("S04 angin dan pasukan diam", 15.8, d, "angin padang").taruh(0, seg("0908", 14, d, 1, 60, 4500, .3, .5) * env(d, (0, -24), (.4, -20), (3.8, -21), (6.0, -31), (d, -24))).taruh(0, rombongan(d, 5, hi=1500) * env(d, (0, -30), (.5, -23), (1.8, -27), (3.4, -48), (d, -60)))
Trek("S04 tali ditarik", 16.0, 5.0, "tali menegang").taruh(.1, seg("jaket", 1.2, 4.2, .42, 90, 1800, .2, 1.4) * env(4.2, (0, -25), (1.0, -19), (2.2, -21), (4.2, -40)) * (1 + .5 * np.sin(np.arange(int(4.2 * SR)) / SR * 3.1 * 1)[:, None]))
k = Trek("S04 gajah berlutut", 16.0, 6.4, "gajah berlutut")
k.taruh(1.2, seg("3216", 3, 1.1, .5, 80, 2500, .3, .5), -23).taruh(2.2, gema(hentak(), 1.6, .25), -4).taruh(2.24, seg("1635", SEKOP[5] + .1, 1.1, .7, 120, 3500, .03, .9, "puncak"), -17).taruh(2.45, hentak(), -11)
k.taruh(3.4, gema(hentak(), 1.8, .28), -3).taruh(3.42, seg("1635", SEKOP[8] + .1, 1.4, .6, 100, 3000, .04, 1.2, "puncak"), -16).taruh(3.62, hentak(), -12)
Trek("S04 gumam dan napas gajah", 16.0, 7.6, "napas gajah").taruh(.7, seg("gajah", 45.6, 3.2, .62, 28, 260, .7, 1.4, "rms", True), -13).taruh(3.9, gema(seg("0286", .12, 1.55, .36, 60, 1500, .15, .8, "rms", True), .6, .15), -17).taruh(5.55, gema(seg("0285", .08, 1.5, .30, 50, 1100, .35, .7, "rms", True), .6, .15), -20).taruh(4.6, seg("gajah", 30.5, 2.6, .5, 26, 170, .8, 1.3, "rms", True), -20)

# ================================================================ S05: angin berhenti, lalu langit penuh sayap
Trek("S05 angin berhenti", 22.8, 1.9, "angin mendadak berhenti").taruh(0, seg("0908", 60, 1.9, 1, 60, 5000, .3, .3) * env(1.9, (0, -26), (.3, -16), (.85, -17), (1.25, -46), (1.9, -70))).taruh(0, seg("1633", 3.0, 1.9, .9, 60, 1200, .3, .3) * env(1.9, (0, -40), (.3, -27), (.9, -28), (1.2, -60), (1.9, -80)))
d = 5.3; naik = lambda t: 3 * math.exp(t * .82)
y = sayap(d, naik, lambda t: 700 + 260 * t ** 1.9); Trek("S05 kepak kawanan mendekat", 23.8, d, "kawanan burung datang").taruh(0, y * env(d, (0, -34), (.8, -27), (2.2, -20), (3.4, -17), (4.3, -16), (d - .5, -16), (d, -30)))
Trek("S05 suara kawanan", 24.4, 4.8, "kicau jauh").taruh(0, gema(seg("1905", 6, 4.8, .62, 500, 3000, 1.2, .4), 1.2, .5), -0) .x[:] *= env(4.8, (0, -50), (1.5, -35), (3.6, -26), (4.3, -26), (4.8, -44))
Trek("S05 udara bergetar", 25.0, 4.0, "gemuruh ribuan sayap").taruh(0, seg("3114", 1.2, 4.0, .55, 24, 120, 1.4, .8) * env(4, (0, -40), (3.0, -14), (4, -30)))

# ================================================================ S06A: di dalam kawanan, batu dilepas
d = 4.0
Trek("S06A di tengah kawanan", 27.85, d, "ribuan sayap").taruh(0, sayap(d, lambda t: 120, lambda t: 5000) * env(d, (0, -30), (.2, -11), (3.4, -11), (d, -36))).taruh(0, seg("1905", 24, d, .72, 600, 4200, .2, .5) * env(d, (0, -40), (.3, -27), (3.4, -27), (d, -45)))
k = Trek("S06A burung melintas", 28.0, 3.7, "sayap dekat kamera")
for j, t in enumerate(np.arange(.05, 3.0, .42)): n, a, l = SAYAP[j % 4]; q = seg(n, a, l / .7, .7, 70, 5500, .1, .5, "rms", True); p = np.linspace(-.8, .8, len(q))[:, None] * (-1) ** j; k.taruh(t, q * np.concatenate([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)], 1) * 1.41, -16)
Trek("S06A angin terbang", 27.9, 3.9, "angin di ketinggian").taruh(0, seg("angin", 20, 3.9, 1, 80, 3500, .2, .5), -23)
def hujan_batu(tr, n, a, z, dekat, gdb, hi):
    for t in np.sort(a + (z - a) * rng.random(n) ** .75):
        b = BATU[rng.integers(len(BATU))]; r = rng.uniform(.75, 1.5); q = seg("1022", b, .55, r, 60 if dekat else 90, hi, .002, .42, "puncak", True); tr.taruh(t, pan(q, rng.uniform(-.9, .9)), gdb + rng.uniform(-9, 0))
        if dekat and rng.random() < .55: tr.taruh(t + .004, pan(seg("3023", LANGKAH[rng.integers(len(LANGKAH) - 1)], .5, .6, 40, 420, .003, .4, "puncak", True), rng.uniform(-.6, .6)), gdb - 1 + rng.uniform(-6, 0))
k = Trek("S06A batu menghantam di bawah", 28.0, 4.2, "batu berjatuhan"); hujan_batu(k, 55, 1.1, 3.5, False, -17, 1700); k.x[:] = gema(k.x, 1.4, .35)[:len(k.x)] * env(4.2, (0, 0), (3.5, 0), (4.2, -40))

# ================================================================ S06B: di tanah, hujan batu, panji rebah
k = Trek("S06B hujan batu", 31.4, 4.7, "batu menghantam tanah"); hujan_batu(k, 85, .08, 3.3, True, -9, 7500); k.x[:] = gema(k.x, 1.5, .18)[:len(k.x)] * env(4.7, (0, -3), (2.6, 0), (3.5, -8), (4.7, -50))
Trek("S06B gemuruh debu", 31.3, 5.0, "debu meledak").taruh(0, seg("3114", .8, 5.0, .75, 26, 260, .25, 1.6) * env(5, (0, -30), (.4, -9), (2.8, -7), (3.8, -16), (5, -45))).taruh(0, seg("1635", 4, 5.0, .8, 200, 3000, .3, 1.5) * env(5, (0, -34), (.6, -23), (2.9, -21), (5, -48)))
Trek("S06B pasukan kocar-kacir", 31.4, 3.9, "lari di pasir").taruh(0, rombongan(3.9, 8, (1.35, 1.8), 3200) * env(3.9, (0, -24), (.3, -17), (1.8, -18), (3.1, -34), (3.9, -60)))
Trek("S06B sayap di atas", 31.3, 4.5, "kawanan di atas").taruh(0, sayap(4.5, lambda t: 45 * math.exp(-t * .5), lambda t: 2000) * env(4.5, (0, -30), (.2, -15), (2.5, -20), (4.5, -44)))
k = Trek("S06B tombak dan panji rebah", 31.5, 4.6, "tombak rebah, panji jatuh")
for t, p, g in ((1.40, -.6, -11), (1.85, .5, -12), (2.35, .1, -9), (2.75, -.7, -13)): k.taruh(t, pan(gema(seg("pukul", .73, .3, .62, 90, 3200, .002, .24, "puncak", True), .8, .2), p), g).taruh(t + .13, pan(seg("pukul", .73, .22, .75, 150, 3500, .002, .18, "puncak", True), p), g - 8)
k.taruh(.0, seg("1633", 22, 2.6, 1.05, 70, 2600, .1, .3) * env(2.6, (0, -22), (1.2, -19), (2.45, -13), (2.6, -40))).taruh(2.6, gema(hentak(), 1.6, .3), -8).taruh(2.6, seg("pukul", .73, .35, .42, 60, 2200, .002, .3, "puncak", True), -9).taruh(2.66, seg("jaket", 2, 1.0, .5, 80, 2000, .02, .8), -20)

# ================================================================ S07: sunyi, daun remuk
d = 5.2
Trek("S07 angin setelahnya", 34.8, d, "angin sepi").taruh(0, seg("0908", 44, d, .85, 70, 3600, .8, 1.1) * env(d, (0, -44), (.9, -31), (2.2, -25), (3.4, -23), (4.2, -28), (d, -50))).taruh(0, seg("0147", 70, d, .7, 260, 1800, 1.5, 1.3) * env(d, (0, -50), (2.4, -33), (3.6, -30), (d, -52)))
k = Trek("S07 daun kering remuk", 35.0, 4.6, "daun remuk"); m = muat("0137").shape[0] / SR
for t in np.sort(np.concatenate([1.12 + 2.3 * rng.beta(1.6, 1.8, 42), rng.uniform(1.1, 1.35, 4)])): e = math.exp(-max(0, t - 2.4) * 1.1); k.taruh(t, pan(seg("0137" if rng.random() < .6 else "keripik", rng.uniform(.5, 40) if rng.random() < 0 else rng.uniform(.6, 15), rng.uniform(.05, .16), rng.uniform(.9, 1.5), 900, 9000, .003, .05, "puncak", True), -.3 + .5 * (t - 1.1) + rng.uniform(-.2, .2)), -19 + 20 * math.log10(e) + rng.uniform(-8, 0))
k.taruh(.35, seg("0137", 3, .5, .8, 1500, 7000, .1, .3), -40)

# ================================================================ tulis
NAIK = {'S01 kerikil': 5, 'S01 terompet': 3, 'S01 tali': 4, 'S01 pasukan': 2, 'S02 angin': 9, 'S02 iringan': 10, 'S02 gemuruh': 3, 'S03 hening': 12, 'S03 cincin': 4, 'S03 kain': 8, 'S04 angin': 7, 'S04 tali': 4, 'S04 gumam': 6, 'S05 angin': 5, 'S05 kepak': 7, 'S05 suara': 6, 'S05 udara': 3, 'S06B': 0, 'S07 angin': 11, 'S07 daun': 7}      # imbangan akhir untuk didengar di HP (dB)
for q in TR: q.x *= db(next((v for k_, v in NAIK.items() if q.nama.startswith(k_)), 0))
os.makedirs(HO, exist_ok=True); [os.remove(os.path.join(HO, f)) for f in os.listdir(HO) if f.startswith("sfx_")]; N = int(DUR * SR); M = np.zeros((N, 2), np.float32)
for q in TR:
    n = min(len(q.x), N - int(q.t0 * SR)); q.x = pudar(q.x[:n], .004, .04); M[int(q.t0 * SR):int(q.t0 * SR) + n] += q.x
env_p = np.abs(M).max(); G = db(-1.5) / env_p if env_p > db(-1.5) else 1.; print("puncak campuran", round(20 * math.log10(env_p), 1), "dB")
KERAS = float(os.environ.get("KERAS", "2"))                                                                                  # penguatan bersama (dB) sebelum pembatas puncak
rows = []
def tulis(f, x, *a): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", *a, f], input=x.astype("<f4").tobytes(), check=True)
B = M * db(KERAS); w = int(.004 * SR); pk = np.abs(B).max(1); lim = db(-1.5)                                                         # pembatas puncak: penguatan sama dipakai semua trek
g = np.minimum(1, lim / np.maximum(pk, 1e-9)); pad = np.pad(g, (w, w), mode="edge"); g = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1).min(1)
h = np.hanning(2 * w + 1); h /= h.sum(); L = 1 << (N + 4 * w).bit_length(); g2 = np.pad(g, (w, w), mode="edge"); g = np.fft.irfft(np.fft.rfft(g2, L) * np.fft.rfft(h, L), L)[2 * w:2 * w + N]; g = np.minimum(g, 1)[:, None] * db(KERAS)
print("pembatas paling dalam", round(20 * math.log10(g.min() / db(KERAS)), 1), "dB")
TR.sort(key=lambda q: q.t0)
from concurrent.futures import ThreadPoolExecutor
ex = ThreadPoolExecutor(4); jj = []
for i, q in enumerate(TR, 1):
    a = int(q.t0 * SR); f = f"sfx_{i:02d}_{q.nama.replace(' ', '_')}.mp3"; jj.append(ex.submit(tulis, os.path.join(HO, f), q.x * g[a:a + len(q.x)], "-c:a", "libmp3lame", "-b:a", "256k")); rows.append([i, f"{q.t0:.3f}", q.ket, q.nama, f, "", 1])
with open(os.path.join(HO, "sfx_cues.csv"), "w", newline="", encoding="utf-8") as h_: csv.writer(h_).writerows([["no", "mulai_dtk", "kata_vo", "nama", "file", "dB_terhadap_vo", "gain"], *rows])
[j_.result() for j_ in jj]; tulis(os.path.join(AK, "audio", "campuran_uji.wav"), M * g, "-c:a", "pcm_s24le"); print("trek", len(TR))
