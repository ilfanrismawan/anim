"""Analisis audio per frame untuk visualizer: spektrum, gelombang, energi, ketukan waltz 3/4. Hanya butuh numpy + ffmpeg."""
import subprocess
import numpy as np
SR, NB, NW = 48000, 48, 512

def baca(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").copy()

def lepas(x, fps, turun, naik=0.012):
    """Pengikut selubung: naik cepat, turun pelan (detik)."""
    a, b = 1 - np.exp(-1 / (fps * naik)), 1 - np.exp(-1 / (fps * turun)); y = np.empty_like(x); s = np.zeros_like(x[0])
    for i in range(len(x)):
        s = s + (x[i] - s) * np.where(x[i] > s, a, b); y[i] = s
    return y

def halus(x, n):
    n = max(3, int(n) | 1); w = np.hanning(n + 2)[1:-1]; return np.convolve(np.pad(x, n // 2, "edge"), w / w.sum(), "valid")

def ketukan(on, fps, lo=.28, hi=.75):
    """Pelacak ketukan (autokorelasi + pemrograman dinamis)."""
    o = on - halus(on, fps); o = np.maximum(o, 0); o /= o.std() + 1e-9
    lag = np.arange(int(lo * fps), int(hi * fps) + 1)
    ac = np.array([(o[:-l] * o[l:]).mean() + .5 * (o[:-3 * l] * o[3 * l:]).mean() for l in lag]) * np.exp(-.5 * (np.log2(lag / fps / .45) / .6) ** 2)
    T = lag[ac.argmax()]; D = o.copy(); P = np.full(len(o), -1); g = np.arange(int(T * .6), int(T * 1.6) + 1); biaya = -25 * np.log(g / T) ** 2
    for i in range(g[-1], len(o)):
        s = D[i - g] + biaya; k = s.argmax(); D[i] += s[k]; P[i] = i - g[k]
    i = len(o) - T + D[-T:].argmax(); b = []
    while i >= 0: b.append(i); i = P[i]
    return np.array(b[::-1]) / fps, T / fps

def analisis(p, fps):
    x = baca(p); n = int(np.ceil(len(x) / SR * fps)); N = 4096; pad = np.pad(x, (N, N)); w = np.hanning(N).astype("f4"); w2 = np.hanning(N // 2).astype("f4")
    f = np.fft.rfftfreq(N, 1 / SR); tepi = 45 * (9000 / 45) ** (np.arange(NB + 1) / NB)
    M = np.zeros((NB, len(f)), "f4")
    for k in range(NB):
        c = np.sqrt(tepi[k] * tepi[k + 1]); s = max((tepi[k + 1] - tepi[k]) / 2, 9); g = np.exp(-.5 * ((f - c) / s) ** 2); M[k] = g / g.sum()
    tengah = (np.arange(n) * SR / fps).astype(int) + N; P = np.empty((n, NB), "f4"); F = np.zeros(n); lalu = None
    for a in range(0, n, 512):
        ix = tengah[a:a + 512, None] + np.arange(-N // 2, N // 2); S = np.abs(np.fft.rfft(pad[ix] * w, axis=1)).astype("f4"); P[a:a + 512] = S ** 2 @ M.T
        S2 = np.abs(np.fft.rfft(pad[ix[:, N // 4:3 * N // 4]] * w2, axis=1)).astype("f4"); L = np.log1p(20 * S2[:, :850]); F[a:a + 512] = np.maximum(np.diff(L, axis=0, prepend=L[:1] if lalu is None else lalu), 0).mean(1); lalu = L[-1:]
    db = 10 * np.log10(P + 1e-9); atas = np.percentile(db, 97, axis=0); atas = .6 * atas + .4 * halus(atas, 9)
    spek = np.clip((db - atas + 30) / 32, 0, 1.08) ** 2.1; spek = lepas(spek, fps, .16)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, "same")[np.minimum((np.arange(n) * SR / fps).astype(int), len(x) - 1)] + 1e-12)
    keras = np.clip((20 * np.log10(rms) - 20 * np.log10(np.percentile(rms, 97)) + 26) / 26, 0, 1.05); keras = halus(keras, fps * .8)
    pita = lambda a, b: spek[:, (tepi[:-1] >= a) & (tepi[:-1] < b)].mean(1)
    on = F / (np.percentile(F, 99) + 1e-9); hentak = lepas(np.clip(on - halus(on, fps * .5) * 1.1, 0, 1), fps, .22, .004)
    b, T = ketukan(on, fps); bass = db[:, tepi[:-1] < 170].max(1); bi = np.minimum((b * fps).astype(int), n - 1); nb = np.array([bass[i:i + 6].max() for i in bi])
    # ketukan "1" waltz: bass naik + hentakan terkuat; Viterbi supaya fase boleh pindah kalau musiknya memang pindah
    z = lambda v: (v - np.convolve(np.pad(v, 7, "edge"), np.ones(15) / 15, "valid")) / (v.std() + 1e-9)
    hb = np.array([on[max(i - 2, 0):i + 4].max() for i in bi]); naik = nb - np.array([bass[max(i - 8, 0):i + 1].min() for i in bi]); sk = np.clip(z(nb) + .8 * z(hb) + .5 * z(naik), -2.5, 2.5)
    V = np.zeros(3); jejak = []
    for q in sk:
        c = V[:, None] - 9. * (np.arange(3)[None] != (np.arange(3)[:, None] + 1) % 3); jejak.append(c.argmax(0)); V = c.max(0) + np.array([q, -q / 2, -q / 2])
    pos = [int(V.argmax())]
    for j in jejak[:0:-1]: pos.append(int(j[pos[-1]]))
    pos = np.array(pos[::-1]); i1 = np.flatnonzero(pos == 0); t = np.arange(n) / fps; geser = b[np.flatnonzero((pos[1:] - pos[:-1]) % 3 != 1)]
    ket = np.interp(t, np.r_[b[i1[0]] - 60 * T, b[i1], b[i1[-1]] + 90 * T], np.r_[-60, 3 * np.arange(len(i1)), 3 * len(i1) - 3 + 90]); bobot = [sk[pos == k].mean() for k in range(3)]
    G = np.empty((n, NW), "f4"); xl = np.convolve(x, np.hanning(62)[1:-1] / 30.5, "same"); xl = np.pad(xl, (SR, SR)); step = 4
    for i in range(n):                                                                # mulai di titik silang nol supaya garisnya stabil
        c = int(i * SR / fps) + SR; q = xl[c - 700:c + 700]; z = np.flatnonzero((q[:-1] < 0) & (q[1:] >= 0)); c += (z[np.abs(z - 700).argmin()] - 700) if len(z) else 0
        G[i] = xl[c - NW * step // 2:c + NW * step // 2:step]
    G /= np.percentile(np.abs(G), 99.5)
    en = np.cumsum(.35 + .9 * keras) / fps
    print(f"{n} frame, ketukan {60 / T:.1f} bpm ({len(b)} ketukan, simpangan {np.std(np.diff(b)) * 1000:.0f} ms), tekanan per posisi waltz {np.round(bobot, 2)}, fase pindah di {np.round(geser, 1)} dtk")
    return dict(n=n, spek=spek.astype("f4"), wave=G, keras=keras, bass=pita(0, 180), mid=pita(180, 1500), tinggi=pita(1500, 9000), hentak=hentak, ket=ket, energi=en)
