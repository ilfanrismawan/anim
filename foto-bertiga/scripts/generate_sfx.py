"""Sintesis SFX foto-bertiga: klip per cue + satu track SFX ter-align (durasi VO) + preview mix.

Waktu cue diambil dari:
- frame flash hasil render (deteksi lonjakan kecerahan): 4,483 / 42,900 / 54,017 / 130,083 dtk
- waktu kata VO (postproduction/vo_alignment/whisper_words_raw.json)
- aksi di storyboard.md

Aturan: tanpa jumpscare (S12 wajah muncul pelan tanpa SFX), INNAMAA tanpa stinger keras.

Keluaran (postproduction/capcut_handoff/):
- sfx/sfx_XX_<nama>.mp3                 klip satuan (untuk ditaruh manual di CapCut)
- sfx/sfx_cues.csv                      daftar cue: waktu, shot, nama, gain
- sfx_track_aligned_foto_bertiga.mp3    semua SFX dalam satu track, mulai 0 dtk
- preview_vo_bgm_sfx.mp3                referensi mix VO + BGM + SFX
"""
import csv
import json
import pathlib
import subprocess
import wave

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIMING = json.loads((ROOT / "postproduction" / "vo_alignment" / "shot_timing.json").read_text(encoding="utf-8"))
VO = ROOT / "voice over foto-bertiga.mp3"
HO = ROOT / "postproduction" / "capcut_handoff"
BGM = HO / "bgm_foto_bertiga.mp3"
SFX_DIR = HO / "sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)

SR = 44100
DUR = float(TIMING["duration_s"])
RNG = np.random.default_rng(11)


# ------------------------------------------------------------------ alat dasar
def T(sec):
    return np.arange(int(sec * SR)) / SR


def noise(sec):
    return RNG.standard_normal(int(sec * SR))


def lp(x, k):
    """Low-pass kasar (moving average k sampel)."""
    return np.convolve(x, np.ones(k) / k, mode="same")


def hp(x):
    return np.diff(np.concatenate([[0.0], x]))


def bp(x, f, q=6.0):
    """Band-pass resonator 2-pole."""
    w = 2 * np.pi * f / SR
    r = 1 - w / q
    y = np.zeros_like(x)
    a1, a2 = 2 * r * np.cos(w), -r * r
    y1 = y2 = 0.0
    for i, v in enumerate(x):
        y0 = v + a1 * y1 + a2 * y2
        y[i] = y0
        y2, y1 = y1, y0
    return y * (1 - r)


def norm(x, peak=1.0):
    return x / max(1e-9, np.abs(x).max()) * peak


def env_exp(n, rate, attack=0.002):
    t = np.arange(n) / SR
    return np.exp(-t * rate) * np.minimum(1.0, t / max(attack, 1e-4))


def cat(*parts):
    return np.concatenate(parts)


def place(dst, t0, x):
    i0 = int(round(t0 * SR))
    if i0 < 0:
        x, i0 = x[-i0:], 0
    x = x[: max(0, len(dst) - i0)]
    dst[i0:i0 + len(x)] += x


# ------------------------------------------------------------------ bunyi
def click(f=3000, dur=0.012, rate=400):
    t = T(dur)
    return (np.sin(2 * np.pi * f * t) * 0.6 + hp(noise(dur)) * 0.6) * env_exp(len(t), rate, 0.0005)


def shutter():
    """Cekrek kamera HP: klik buka - jeda - klik tutup + sedikit mekanik."""
    a = click(2600, 0.03, 220)
    b = click(1700, 0.05, 140) * 0.9
    mech = lp(noise(0.06), 6) * env_exp(int(0.06 * SR), 60) * 0.35
    x = np.zeros(int(0.16 * SR))
    place(x, 0.0, a)
    place(x, 0.004, mech)
    place(x, 0.075, b)
    return norm(x, 0.95)


def flash_whine(dur=0.35):
    """Dengung tipis isi-flash yang naik (sebelum cekrek)."""
    t = T(dur)
    f = 2500 + 3500 * (t / dur) ** 1.5
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 2
    return x * 0.25


def cekrek_flash():
    w = flash_whine()
    s = shutter()
    x = np.zeros(len(w) + len(s))
    place(x, 0, w)
    place(x, len(w) / SR - 0.005, s)
    return norm(x, 0.95)


def whoosh(dur=0.35, f0=500, f1=2500, rev=False):
    """Desir: noise lewat band-pass yang menyapu + kurva naik-turun."""
    n = int(dur * SR)
    x = noise(dur)
    t = np.arange(n) / SR
    # sapuan kasar: campur 3 band menurut waktu
    lo, mid, hi = bp(x, f0, 4), bp(x, (f0 * f1) ** 0.5, 4), bp(x, f1, 4)
    p = t / dur
    y = lo * (1 - p) ** 2 + mid * 2 * p * (1 - p) + hi * p ** 2
    e = np.sin(np.pi * p) ** 1.5
    if rev:
        e = p ** 2.2 * (1 - np.clip((p - 0.95) / 0.05, 0, 1))
    return norm(y * e, 0.9)


def thump(f0=110, f1=45, dur=0.25, amp=1.0):
    t = T(dur)
    fr = f0 * (f1 / f0) ** (t / dur)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_exp(len(t), 14, 0.003)
    x += lp(noise(dur), 20) * env_exp(len(t), 40) * 0.4
    return norm(x, amp)


def pop(f=900, dur=0.09):
    t = T(dur)
    fr = f * (1 + 0.8 * np.exp(-t * 60))
    return norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_exp(len(t), 45, 0.001), 0.9)


def ding(m=84, dur=1.0, amp=0.9):
    t = T(dur)
    f = 440 * 2 ** ((m - 69) / 12)
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.0 * f * t) * np.exp(-t * 6)
         + 0.15 * np.sin(2 * np.pi * 3.0 * f * t) * np.exp(-t * 10))
    return norm(x * env_exp(len(t), 4.0, 0.002), amp)


def blip(f=1200, dur=0.08):
    t = T(dur)
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + np.sin(2 * np.pi * f * t) * 0.6
    return norm(lp(x, 3) * env_exp(len(t), 30, 0.002), 0.8)


def buzz_warn():
    """Bunyi 'salah' lembut dua kali (kotak tengah merah)."""
    t = T(0.16)
    one = (np.sin(2 * np.pi * 180 * t) + 0.5 * np.sin(2 * np.pi * 360 * t + 0.3)) * env_exp(len(t), 12, 0.004)
    gap = np.zeros(int(0.06 * SR))
    return norm(cat(one, gap, one), 0.85)


def chime_ok():
    a, b = ding(79, 0.7, 0.8), ding(86, 0.9, 0.8)
    x = np.zeros(len(b) + int(0.1 * SR))
    place(x, 0, a)
    place(x, 0.1, b)
    return norm(x, 0.9)


def meow():
    """Meong pendek: nada dasar meluncur + formant bergerak."""
    dur = 0.5
    t = T(dur)
    p = t / dur
    f0 = 520 + 220 * np.sin(np.pi * p) - 120 * p
    ph = 2 * np.pi * np.cumsum(f0) / SR
    src = sum(np.sin(k * ph) / k for k in range(1, 9))
    form = 0.0
    for fc, g in [(900 + 700 * np.sin(np.pi * p).mean(), 1.0), (2600, 0.4)]:
        form = form + bp(src, fc, 5) * g
    e = np.sin(np.pi * np.clip(p * 1.05, 0, 1)) ** 0.8
    return norm(form * e, 0.75)


def scurry(n=7, gap=0.055):
    x = np.zeros(int((n * gap + 0.1) * SR))
    for k in range(n):
        place(x, k * gap + RNG.uniform(-0.008, 0.008), click(RNG.uniform(500, 900), 0.03, 90) * RNG.uniform(0.5, 1.0))
    return norm(lp(x, 4), 0.8)


def glasses_click():
    x = np.zeros(int(0.12 * SR))
    place(x, 0, click(4200, 0.015, 500))
    place(x, 0.045, click(3600, 0.015, 500) * 0.7)
    return norm(x, 0.8)


def sparkle():
    x = np.zeros(int(0.9 * SR))
    for k, m in enumerate([93, 98, 102]):
        place(x, k * 0.06, ding(m, 0.7, 0.5))
    return norm(x, 0.8)


def switch_click():
    x = np.zeros(int(0.1 * SR))
    place(x, 0, click(1400, 0.04, 120))
    place(x, 0.012, lp(noise(0.03), 3) * env_exp(int(0.03 * SR), 150) * 0.5)
    return norm(x, 0.9)


def old_camera():
    """Kamera jadul: klak mekanik + 'puff' bubuk magnesium."""
    clack = cat(click(900, 0.05, 80), np.zeros(int(0.03 * SR)), click(600, 0.07, 60))
    puff = lp(noise(0.6), 12) * env_exp(int(0.6 * SR), 7, 0.01)
    x = np.zeros(int(0.8 * SR))
    place(x, 0, norm(clack, 0.8))
    place(x, 0.05, norm(puff, 0.7))
    return norm(x, 0.9)


def cough():
    def one():
        d = 0.18
        x = bp(noise(d), 700, 3) + bp(noise(d), 1600, 4) * 0.5
        t = T(d)
        return x * np.exp(-t * 18) * np.minimum(1, t / 0.008)
    x = np.zeros(int(0.5 * SR))
    place(x, 0, norm(one(), 0.9))
    place(x, 0.22, norm(one(), 0.6))
    return norm(lp(x, 2), 0.8)


def dust(dur=0.9):
    """Debu/pasir halus untuk foto yang memudar."""
    x = hp(noise(dur)) * 0.5 + lp(noise(dur), 8)
    t = T(dur)
    grain = (RNG.random(len(t)) > 0.985) * RNG.uniform(-1, 1, len(t))
    p = t / dur
    return norm((x * 0.4 + grain) * np.sin(np.pi * p) ** 2, 0.7)


def paper():
    d = 0.35
    x = bp(noise(d), 2800, 2) + hp(noise(d)) * 0.3
    t = T(d)
    p = t / d
    return norm(x * np.sin(np.pi * p) ** 1.2, 0.7)


def shuffle_push():
    x = np.zeros(int(0.9 * SR))
    for k, t0 in enumerate([0.0, 0.28, 0.55]):
        place(x, t0, thump(160, 80, 0.14, 0.6))
        place(x, t0 + 0.02, whoosh(0.2, 300, 1200) * 0.4)
    return norm(x, 0.85)


def focus_beep():
    x = np.zeros(int(0.25 * SR))
    place(x, 0, blip(2100, 0.05))
    place(x, 0.11, blip(2100, 0.05))
    return norm(x, 0.7)


def ui_tick():
    return norm(click(5200, 0.01, 800), 0.6)


# ------------------------------------------------------------------ cue sheet
# (waktu dtk, shot, nama, fungsi bunyi, gain)
CUES = [
    (4.483 - 0.355, "S01", "cekrek_flash", cekrek_flash, 0.80),
    (12.02, "S02", "lampu_redup", lambda: thump(70, 38, 0.7, 1.0), 0.45),
    (14.82, "S03", "snap_zoom", lambda: whoosh(0.22, 800, 3500), 0.45),
    (17.80, "S04", "kabur_swish", lambda: whoosh(0.30, 400, 2200), 0.38),
    (19.00, "S04", "aman_pop", lambda: pop(1100), 0.45),
    (23.40, "S05", "jule_kabur_swish", lambda: whoosh(0.30, 500, 2400), 0.45),
    (27.45, "S06", "dorong_dorongan", shuffle_push, 0.40),
    (29.55, "S07", "kotak1_pop", lambda: pop(700), 0.40),
    (29.75, "S07", "kotak2_pop", lambda: pop(800), 0.40),
    (29.95, "S07", "kotak3_pop", lambda: pop(900), 0.40),
    (33.86, "S07", "tengah_merah_warn", buzz_warn, 0.30),
    (36.55, "S08", "empat_kotak_pop", lambda: pop(1000), 0.40),
    (38.85, "S08", "centang_ok", chime_ok, 0.40),
    (40.90, "S08", "meong", meow, 0.20),
    (42.900 - 0.355, "S09", "cekrek_flash", cekrek_flash, 0.80),
    (43.02, "S09", "kucing_melesat", lambda: whoosh(0.28, 900, 4000), 0.50),
    (43.05, "S09", "kucing_lari", scurry, 0.45),
    (50.00, "S10", "kacamata_klik", glasses_click, 0.50),
    (52.70, "S10", "kang_guling_kilau", sparkle, 0.35),
    (54.017 - 0.355, "S11", "cekrek_flash", cekrek_flash, 0.80),
    (58.40, "S12", "zoom_tick_1", ui_tick, 0.30),
    (58.80, "S12", "zoom_tick_2", ui_tick, 0.30),
    (63.62, "S13", "hp_dilempar_whoosh", lambda: whoosh(0.32, 300, 2600), 0.50),
    (65.12, "S13", "hp_jatuh_bantal", lambda: thump(140, 60, 0.2, 0.9), 0.45),
    (65.30, "S14", "saklar_lampu", switch_click, 0.50),
    (77.20, "S15", "kilasan_sepia_kamera", old_camera, 0.45),
    (82.20, "S16", "tanda_tanya_pop", lambda: pop(650, 0.12), 0.45),
    (84.84, "S17", "label_vietnam_blip", lambda: blip(1000), 0.35),
    (86.96, "S17", "label_jepang_blip", lambda: blip(1300), 0.35),
    (91.00, "S17", "jepang_menyala", chime_ok, 0.25),
    (92.00, "S18", "masuk_foto_jadul", lambda: whoosh(0.6, 200, 1500, rev=True), 0.40),
    (93.25, "S18", "kamera_jadul", old_camera, 0.50),
    (100.30, "S19", "kakek_batuk", cough, 0.40),
    (104.18, "S20", "siapa_hit", lambda: thump(90, 40, 0.6, 1.0), 0.30),
    (110.80, "S21", "pudar_debu_1", dust, 0.30),
    (112.30, "S21", "pudar_debu_2", dust, 0.30),
    (113.80, "S21", "pudar_debu_3", dust, 0.30),
    (118.77, "S23", "kembali_ruang_tengah", lambda: whoosh(0.4, 400, 1800), 0.35),
    (119.30, "S23", "foto_di_meja", paper, 0.40),
    (126.90, "S24", "dorong_jule", shuffle_push, 0.28),
    (129.55, "S24", "fokus_beep", focus_beep, 0.35),
    (130.083 - 0.355, "S25", "cekrek_flash", cekrek_flash, 0.80),
]


def save(x, path, stereo_pan=0.0):
    st = np.stack([x * np.sqrt(0.5 * (1 - stereo_pan)), x * np.sqrt(0.5 * (1 + stereo_pan))], axis=1) * np.sqrt(2)
    st = np.clip(st, -1, 1)
    pcm = (st * 32767).astype(np.int16)
    tmp = path.with_suffix(".wav")
    with wave.open(str(tmp), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-c:a", "libmp3lame", "-b:a", "192k", str(path)], check=True)
    tmp.unlink(missing_ok=True)


def main():
    for old in SFX_DIR.glob("sfx_*.mp3"):
        old.unlink()
    track = np.zeros(int((DUR + 0.5) * SR))
    rows = []
    for k, (t0, shot, name, fn, gain) in enumerate(CUES, 1):
        x = fn()
        fname = f"sfx_{k:02d}_{shot}_{name}.mp3"
        save(norm(x, 0.9), SFX_DIR / fname)
        place(track, t0, x * gain)
        rows.append([k, f"{t0:.3f}", shot, name, fname, gain])
    with open(SFX_DIR / "sfx_cues.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["no", "mulai_dtk", "shot", "nama", "file", "gain_di_track"])
        w.writerows(rows)

    track = track[: int(DUR * SR)]
    track = np.tanh(track * 1.2) / 1.2
    out = HO / "sfx_track_aligned_foto_bertiga.mp3"
    save(track, out)

    mix = HO / "preview_vo_bgm_sfx.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(VO), "-i", str(BGM), "-i", str(out),
                    "-filter_complex",
                    "[1:a]volume=0.22[b];[2:a]volume=0.55[s];[0:a][b][s]amix=inputs=3:duration=first:normalize=0[o]",
                    "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "192k", str(mix)], check=True)
    print(f"{len(CUES)} SFX ->", SFX_DIR)
    print("TRACK :", out)
    print("MIX   :", mix)


if __name__ == "__main__":
    main()
