"""Sintesis BGM foto-bertiga v2: misteri-horor ringan (bukan ceria/kartun), mengikuti shot_timing.json.

Palet: pad gelap D minor, piano pelan berreverb, detak jam (tema umur/waktu), denyut sub rendah,
riser halus sebelum cut (re-hook), musik kotak jadul agak fals + desis piringan hitam untuk foto sepia.

Peta musik:
- S01-S11  : bed misteri: pad Dm-Bb-Gm-A, motif piano 4 nada, detak jam tiap ketuk (72 bpm),
             riser tipis menjelang tiap cut. S11 "Cekrek. Aman." -> akor D mayor sesaat (lega palsu).
- S12      : semua turun; tinggal detak jam yang melambat, dengung rendah + desis disonan naik pelan.
- S13      : INNAMAA kering (kosong).
- S14      : Indung ngomel: piano rendah staccato jarang (canggung, bukan kartun).
- S15      : nostalgia: arpeggio piano hangat dengan goyangan kaset (kilasan sepia).
- S16-S17  : penyelidikan: denyut 8th rendah + motif piano naik oktaf, ketegangan membangun.
- S18-S21  : musik kotak waltz A minor yang fals + desis piringan hitam; S20 dengung di bawahnya.
- S22      : kalimat Arab: hening, satu denting musik kotak setelah kalimat.
- S23-S25  : motif piano kembali, tanpa resolusi penuh, ditutup detak jam -> loop ke awal.

Keluaran:
- postproduction/capcut_handoff/bgm_foto_bertiga.mp3
- postproduction/capcut_handoff/preview_vo_plus_bgm.mp3
"""
import json
import pathlib
import subprocess
import wave

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIMING = json.loads((ROOT / "postproduction" / "vo_alignment" / "shot_timing.json").read_text(encoding="utf-8"))
VO_PATH = ROOT / "voice over foto-bertiga.mp3"
OUT_DIR = ROOT / "postproduction" / "capcut_handoff"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SR = 44100
DUR = float(TIMING["duration_s"])
CUT = {s["shot"]: (s["cut_start_s"], s["cut_end_s"]) for s in TIMING["shots"]}
SPEECH = {s["shot"]: (s["speech_start"], s["speech_end"]) for s in TIMING["shots"]}
N = int(round((DUR + 0.2) * SR))
RNG = np.random.default_rng(7)

# dua bus: "dry" (detak, sub) dan "wet" (piano, musik kotak, pad -> diberi reverb)
DRY = np.zeros((2, N))
WET = np.zeros((2, N))
BEAT = 60 / 72  # 0,833 dtk


def hz(m):
    return 440.0 * 2.0 ** ((m - 69.0) / 12.0)


def put(bus, t0, sig, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N:
        return
    if i0 < 0:
        sig, i0 = sig[-i0:], 0
    sig = sig[: N - i0]
    bus[0, i0:i0 + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    bus[1, i0:i0 + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def env_ar(n, attack, release):
    e = np.ones(n)
    a, r = min(n // 2, int(attack * SR)), min(n // 2, int(release * SR))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[n - r:] = np.linspace(1, 0, r)
    return e


def piano(t0, m, amp=0.10, dur=2.4, pan=0.0, wobble=0.0):
    """Piano lembut: beberapa harmonik dengan peluruhan berbeda + sedikit 'hammer'."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m) * (1 + wobble * 0.004 * np.sin(2 * np.pi * 0.8 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(ph) * np.exp(-t * 1.6)
            + 0.45 * np.sin(2 * ph) * np.exp(-t * 3.2)
            + 0.18 * np.sin(3 * ph) * np.exp(-t * 5.0)
            + 0.07 * np.sin(5 * ph) * np.exp(-t * 9.0))
    tone *= np.minimum(1.0, t / 0.003)
    tone[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    put(WET, t0, tone * amp, pan)


def musicbox(t0, m, amp=0.06, pan=0.0, detune=0.0):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    f = hz(m) * (2 ** (detune / 1200))
    tone = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.0)
            + 0.30 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
            + 0.10 * np.sin(2 * np.pi * f * 5.40 * t) * np.exp(-t * 12))
    tone *= np.minimum(1.0, t / 0.002)
    put(WET, t0, tone * amp, pan)


def pad(t0, t1, notes, amp=0.05, attack=1.5, release=1.5, dark=True):
    n = int((t1 - t0) * SR)
    if n <= 0:
        return
    t = np.arange(n) / SR
    e = env_ar(n, attack, release) * amp / len(notes)
    sl, sr = np.zeros(n), np.zeros(n)
    for m in notes:
        f = hz(m)
        h2 = 0.12 if dark else 0.3
        sl += np.sin(2 * np.pi * f * 0.997 * t) + h2 * np.sin(2 * np.pi * 2 * f * 0.997 * t)
        sr += np.sin(2 * np.pi * f * 1.003 * t) + h2 * np.sin(2 * np.pi * 2 * f * 1.003 * t)
    i0 = int(t0 * SR)
    i1 = min(N, i0 + n)
    WET[0, i0:i1] += (sl * e)[: i1 - i0]
    WET[1, i0:i1] += (sr * e)[: i1 - i0]


def tick(t0, amp=0.035, pan=0.15, tock=False):
    """Detak jam kayu: klik pendek bernada."""
    n = int(0.04 * SR)
    t = np.arange(n) / SR
    f = 1900 if not tock else 1450
    sig = (np.sin(2 * np.pi * f * t) + 0.5 * RNG.standard_normal(n) * 0.3) * np.exp(-t * 160)
    put(DRY, t0, sig * amp, pan)


def sub(t0, amp=0.12, f0=70, f1=42, dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fr = f0 * (f1 / f0) ** (t / dur)
    sig = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 5) * np.minimum(1, t / 0.01)
    put(DRY, t0, sig * amp)


def riser(t_end, length=0.9, amp=0.025):
    """Desis naik halus menuju cut (re-hook tanpa jumpscare)."""
    n = int(length * SR)
    t = np.arange(n) / SR
    noise = RNG.standard_normal(n)
    # high-pass kasar: selisih sampel
    noise = np.diff(np.concatenate([[0], noise]))
    e = (t / length) ** 2.5
    put(WET, t_end - length, noise * e * amp, 0.0)


def drone(t0, t1, f=49.0, a0=0.0, a1=0.06):
    n = int((t1 - t0) * SR)
    t = np.arange(n) / SR
    e = np.linspace(a0, a1, n)
    e[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))
    sig = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * (f * 1.498) * t)
           + 0.3 * np.sin(2 * np.pi * f * 2.003 * t))
    put(DRY, t0, sig * e / 1.8)


def shimmer(t0, t1, notes=(88, 89), a1=0.01):
    """Desis tinggi disonan (detik minor) yang naik pelan."""
    n = int((t1 - t0) * SR)
    t = np.arange(n) / SR
    e = np.linspace(0, a1, n) ** 1.5 / max(a1, 1e-9) ** 0.5
    e[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))
    sig = sum(np.sin(2 * np.pi * hz(m) * t) for m in notes) / len(notes)
    put(WET, t0, sig * e)


def crackle(t0, t1, amp=0.012):
    n = int((t1 - t0) * SR)
    sig = np.zeros(n)
    pops = RNG.integers(0, n, size=int((t1 - t0) * 18))
    sig[pops] = RNG.uniform(-1, 1, len(pops))
    hiss = RNG.standard_normal(n) * 0.04
    sig = np.convolve(sig, np.exp(-np.arange(40) / 6), mode="same") + hiss
    put(DRY, t0, sig * env_ar(n, 0.8, 0.8) * amp)


def reverb(bus, seconds=2.6, mix=0.45):
    """Reverb lewat konvolusi FFT dengan IR noise yang meluruh (stereo terdekorelasi)."""
    m = int(seconds * SR)
    t = np.arange(m) / SR
    out = np.zeros_like(bus)
    for ch in range(2):
        ir = np.random.default_rng(100 + ch).standard_normal(m) * np.exp(-t * 6.9 / seconds)
        ir = np.convolve(ir, np.ones(6) / 6, mode="same")  # sedikit lebih gelap
        ir /= np.sqrt((ir ** 2).sum())
        size = 1 << int(np.ceil(np.log2(N + m)))
        y = np.fft.irfft(np.fft.rfft(bus[ch], size) * np.fft.rfft(ir, size), size)[:N]
        out[ch] = (1 - mix) * bus[ch] + mix * y
    return out


# ------------------------------------------------------------------- bahan musik
PROG = [([38, 50], [53, 57, 62]), ([34, 46], [53, 58, 62]), ([31, 43], [55, 58, 62]), ([33, 45], [52, 57, 61])]  # Dm Bb Gm A
MOTIF = [62, 65, 64, 57]  # D F E A  (motif "foto bertiga", 4 nada)


def mystery_bed(t0, t1, amp=1.0, ticks=True, motif_oct=0, pulse=False, bar0=0):
    """Bed utama: 1 akor per 2 bar (4/4, 72 bpm)."""
    bar_len = 4 * BEAT
    t, bar = t0, bar0
    while t < t1 - 0.1:
        bass, chord = PROG[(bar // 2) % 4]
        if bar % 2 == 0:
            pad(t, min(t1, t + 2 * bar_len + 0.6), chord, amp=0.05 * amp, attack=1.2, release=1.2)
            piano(t, bass[0], amp=0.09 * amp, dur=3.2)
            sub(t, amp=0.06 * amp)
        # motif: dua nada di ketuk 1 & 2,5, pola berganti per bar
        k = bar % 2
        piano(t + 0 * BEAT, MOTIF[2 * k] + 12 * motif_oct, amp=0.055 * amp, dur=2.6, pan=-0.15)
        piano(t + 1.5 * BEAT, MOTIF[2 * k + 1] + 12 * motif_oct, amp=0.05 * amp, dur=2.6, pan=0.15)
        for b in range(4):
            tb = t + b * BEAT
            if tb >= t1 - 0.05:
                break
            if ticks:
                tick(tb, amp=0.03 * amp, tock=(b % 2 == 1))
            if pulse:
                piano(tb, bass[0] + 12, amp=0.035 * amp, dur=0.35)
                piano(tb + BEAT / 2, bass[1], amp=0.025 * amp, dur=0.3)
        t += bar_len
        bar += 1


def main():
    c = CUT

    # S01-S11: bed misteri, langsung dari detik 0
    s11_speech = SPEECH["S11"][0]
    mystery_bed(0.0, s11_speech + 0.45)
    for s in ["S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11"]:
        riser(c[s][0], length=0.8, amp=0.02)
    # S11 "Cekrek. Aman. Semua nyantui." -> lega palsu: D mayor sesaat
    pad(s11_speech + 0.5, c["S11"][1] + 0.4, [50, 54, 57, 62], amp=0.06, attack=0.3, release=0.9, dark=False)
    piano(s11_speech + 0.5, 66, amp=0.05, dur=2.5)

    # S12: hampir hening, detak melambat, dengung + desis disonan naik, potong di INNAMAA
    innamaa = SPEECH["S13"][0]
    t, gap = c["S12"][0] + 0.4, BEAT
    while t < innamaa - 0.3:
        tick(t, amp=0.028, tock=True)
        t += gap
        gap *= 1.12
    drone(c["S12"][0] + 0.3, innamaa - 0.04, f=46.25, a0=0.0, a1=0.045)
    shimmer(c["S12"][0] + 1.0, innamaa - 0.04, notes=(87, 88), a1=0.008)

    # S13: INNAMAA kering

    # S14: Indung ngomel -> piano rendah staccato jarang, canggung
    s0, s1 = c["S14"]
    for k, m in enumerate([38, 39, 38, 36, 38, 41, 40, 38]):
        tk = s0 + 0.2 + k * 0.62
        if tk > s1 - 0.2:
            break
        piano(tk, m, amp=0.07, dur=0.45)
        tick(tk + 0.31, amp=0.02)

    # S15: nostalgia sepia, arpeggio hangat bergoyang (kaset tua)
    s0, s1 = c["S15"]
    pad(s0, s1 + 0.3, [53, 57, 60, 64], amp=0.045, attack=0.8, release=1.0, dark=False)
    arp = [65, 69, 72, 76, 72, 69]
    t, i = s0 + 0.15, 0
    while t < s1 - 0.3:
        piano(t, arp[i % 6], amp=0.045, dur=1.8, pan=0.2 if i % 2 else -0.2, wobble=1.0)
        t += BEAT * 0.75
        i += 1
    crackle(s0, s1, amp=0.008)

    # S16-S17: penyelidikan, denyut 8th rendah, motif naik oktaf
    mystery_bed(c["S16"][0], c["S17"][1], amp=0.95, ticks=True, motif_oct=1, pulse=True, bar0=0)
    riser(c["S17"][0], length=0.8, amp=0.02)
    riser(c["S18"][0], length=1.2, amp=0.025)

    # S18-S21: musik kotak waltz A minor, agak fals, desis piringan hitam
    m0, m1 = c["S18"][0], c["S21"][1]
    WALTZ = [
        (45, [69, 72, 76]), (40, [71, 74, 76]), (45, [72, 76, 81]), (44, [71, 74, 77]),
        (41, [69, 72, 77]), (38, [69, 74, 77]), (40, [68, 71, 76]), (45, [69, 72, 76]),
    ]
    wb = 0.6
    t, k = m0 + 0.15, 0
    while t < m1 - 0.3:
        bass, mel = WALTZ[(k // 3) % 8]
        beat = k % 3
        if beat == 0:
            piano(t, bass, amp=0.05, dur=2.0)
        det = 18 * np.sin(k * 0.9)  # fals halus berubah-ubah
        musicbox(t, mel[beat] + 12, amp=0.045, pan=0.15 if beat == 1 else -0.1, detune=det)
        t += wb
        k += 1
    crackle(m0, m1, amp=0.012)
    drone(c["S20"][0], c["S21"][0] + 0.5, f=55.0, a0=0.0, a1=0.035)  # "siapa yang mati duluan?"

    # S22: kalimat Arab -> hening, satu denting setelahnya
    a1 = SPEECH["S22"][1]
    musicbox(a1 + 0.05, 81, amp=0.06, detune=-20)

    # S23-S25: motif kembali, tidak selesai penuh, ditutup detak jam (loop ke awal)
    mystery_bed(c["S23"][0], DUR - 0.9, amp=0.9, ticks=True, motif_oct=0, bar0=0)
    riser(c["S24"][0], length=0.8, amp=0.02)
    riser(c["S25"][0], length=0.8, amp=0.022)
    for k in range(3):
        tick(DUR - 0.85 + k * BEAT * 0.33, amp=0.03, tock=k % 2 == 1)

    # mix
    wet = reverb(WET, seconds=2.6, mix=0.42)
    mix = wet + DRY
    # INNAMAA benar-benar kering: bisukan sisa reverb dari sebelum kalimat sampai shot S14
    q0, q1 = int((innamaa - 0.04) * SR), int((c["S14"][0] + 0.15) * SR)
    mix[:, q0:q1] = 0.0
    fade = int(0.35 * SR)
    mix[:, -fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.4) / 1.4
    mix *= 0.89 / max(1e-6, np.abs(mix).max())
    pcm = (mix.T * 32767).astype(np.int16)

    tmp = OUT_DIR / "bgm_tmp.wav"
    with wave.open(str(tmp), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    bgm = OUT_DIR / "bgm_foto_bertiga.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-c:a", "libmp3lame", "-b:a", "192k", str(bgm)], check=True)
    tmp.unlink(missing_ok=True)

    prev = OUT_DIR / "preview_vo_plus_bgm.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(VO_PATH), "-i", str(bgm),
                    "-filter_complex", "[1:a]volume=0.22[b];[0:a][b]amix=inputs=2:duration=first:normalize=0[o]",
                    "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "192k", str(prev)], check=True)
    print("BGM :", bgm)
    print("MIX :", prev)


if __name__ == "__main__":
    main()
