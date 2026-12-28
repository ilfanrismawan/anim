"""Rapikan suara karakter di "voice over.mp3" supaya setara narator (volume, warna/EQ, bulat), tanpa menggeser waktu.

- Narator tidak disentuh. Potongan karakter diambil dari waktu kata Whisper (batas di tengah jeda antar kata).
- Per kelompok tokoh: denoise (afftdn) -> EQ pencocok spektrum ke narator (dibatasi ±7 dB) -> kompresor ->
  gain sampai RMS sama dengan narator -> limiter. Disambung balik dengan crossfade 25 ms.
- Hasil: postproduction/capcut_handoff/voice_over_rapi.wav (48 kHz) + laporan sebelum/sesudah di layar.
Pakai: python scripts/rapikan_vo.py
"""
import json
import pathlib
import subprocess
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "voice over.mp3"
OUT = ROOT / "postproduction" / "capcut_handoff" / "voice_over_rapi.wav"
SR = 48000
BANDS = [(60, 150), (150, 300), (300, 600), (600, 1200), (1200, 2500), (2500, 5000), (5000, 10000)]
CENTER = [100, 210, 420, 850, 1750, 3500, 7000]
# (kelompok, detik awal kasar, detik akhir kasar) — dari naskah_final.md
LINES = [("WOWO", 14.4, 19.3), ("JULE", 22.5, 26.7), ("ASEP", 28.6, 31.7), ("ABEL", 62.9, 65.6), ("ASEP", 78.6, 90.3),
         ("WOWO", 103.3, 109.0), ("PAKRT", 113.9, 116.2), ("ASEP", 124.9, 131.4), ("WOWO_VN", 139.0, 147.1),
         ("ASEP", 158.6, 168.0), ("ABEL", 179.1, 181.1), ("JULE", 194.0, 196.0)]
NOISY = {"WOWO", "PAKRT", "WOWO_VN"}       # rekaman pelan -> desis ikut terangkat


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def stats(x):
    fr = x[: len(x) // 2048 * 2048].reshape(-1, 2048)
    rms = np.sqrt((fr ** 2).mean(1))
    v = fr[rms > 0.02 * max(1e-6, rms.max() / 0.3)] if rms.max() > 0 else fr
    v = fr[rms > np.percentile(rms, 40)]
    sp = (np.abs(np.fft.rfft(v * np.hanning(2048), axis=1)) ** 2).mean(0)
    f = np.fft.rfftfreq(2048, 1 / SR)
    tot = sp[(f > 60) & (f < 10000)].sum()
    rel = [10 * np.log10(sp[(f >= lo) & (f < hi)].sum() / tot) for lo, hi in BANDS]
    return float(20 * np.log10(np.sqrt((v ** 2).mean()))), rel


def ffilter(x, chain):
    with tempfile.TemporaryDirectory() as td:
        i, o = pathlib.Path(td) / "i.f32", pathlib.Path(td) / "o.f32"
        x.astype(np.float32).tofile(i)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(i),
                        "-af", chain, "-f", "f32le", "-ar", str(SR), "-ac", "1", str(o)], check=True)
        y = np.fromfile(o, np.float32)
    return np.pad(y, (0, max(0, len(x) - len(y))))[: len(x)]


def main():
    a = load(SRC)
    words = json.loads((ROOT / "postproduction" / "vo_alignment" / "whisper_words_raw.json").read_text(encoding="utf-8"))["words"]
    segs = []
    for g, ta, tb in LINES:
        idx = [k for k, w in enumerate(words) if ta - 0.25 <= w["start"] < tb - 0.05]
        k0, k1 = idx[0], idx[-1]
        s0 = (words[k0 - 1]["end"] + words[k0]["start"]) / 2 if k0 else 0.0
        s1 = (words[k1]["end"] + words[k1 + 1]["start"]) / 2 if k1 + 1 < len(words) else len(a) / SR
        s0, s1 = max(s0, words[k0]["start"] - 0.25), min(s1, words[k1]["end"] + 0.35)
        segs.append((g, int(s0 * SR), int(s1 * SR)))
    mask = np.zeros(len(a), bool)
    for _, i0, i1 in segs:
        mask[i0:i1] = True
    nar_rms, nar_bands = stats(a[~mask])
    print(f"narator: rms {nar_rms:.1f} dB")
    groups = {}
    for g, i0, i1 in segs:
        groups.setdefault(g, []).append((i0, i1))
    out = a.copy()
    fade = int(0.025 * SR)
    for g, spans in groups.items():
        cat = np.concatenate([a[i0:i1] for i0, i1 in spans])
        rms0, bands0 = stats(cat)
        eq = []
        for c, b, n in zip(CENTER, bands0, nar_bands):
            gain = float(np.clip(n - b, -7, 7))
            if c == 100 and g not in NOISY and b - n < -3:
                gain = max(gain, 6.0)                 # badan suara (bulat) untuk suara yang tipis
            if c == 7000 and g in NOISY:
                gain = min(gain, -3.0)                 # desis
            if abs(gain) > 0.5:
                eq.append(f"equalizer=f={c}:t=o:w=1.2:g={gain:.1f}")
        chain = ["highpass=f=75"] + (["afftdn=nr=14:nf=-42"] if g in NOISY else []) + eq + \
                ["acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=1"]
        proc = [ffilter(a[i0:i1], ",".join(chain)) for i0, i1 in spans]
        rms1, _ = stats(np.concatenate(proc))
        gain_db = nar_rms - rms1
        for (i0, i1), y in zip(spans, proc):
            y = y * 10 ** (gain_db / 20)
            k = np.abs(y) > 0.8                        # soft-limit puncak (tanpa pecah)
            y[k] = np.sign(y[k]) * (0.8 + 0.15 * np.tanh((np.abs(y[k]) - 0.8) / 0.15))
            r = np.ones(len(y), np.float32)
            r[:fade] = np.linspace(0, 1, fade)
            r[-fade:] = np.linspace(1, 0, fade)
            out[i0:i1] = out[i0:i1] * (1 - r) + y * r
        rms2, bands2 = stats(np.concatenate([out[i0:i1] for i0, i1 in spans]))
        print(f"{g:8s} rms {rms0:6.1f} -> {rms2:6.1f} dB | beda band vs narator sebelum "
              f"{[round(b - n, 1) for b, n in zip(bands0, nar_bands)]} sesudah {[round(b - n, 1) for b, n in zip(bands2, nar_bands)]}")
    peak = np.abs(out).max()
    if peak > 0.97:
        out = ffilter(out, "alimiter=limit=0.95:attack=3:release=50")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        f = pathlib.Path(td) / "o.f32"
        out.astype(np.float32).tofile(f)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(f),
                        "-c:a", "pcm_s24le", str(OUT)], check=True)
    print(f"tulis {OUT} ({len(out) / SR:.2f} dtk, puncak {np.abs(out).max():.2f})")


if __name__ == "__main__":
    main()
