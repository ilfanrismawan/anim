"""Synthesize 19 frame-accurate SFX clips + 1 aligned master SFX track (76.591s) for kuping-ngiung.

Outputs:
- postproduction/capcut_handoff/sfx/sfx_01_*.mp3 .. sfx_19_*.mp3 (individual clips)
- postproduction/capcut_handoff/sfx_track_aligned_kuping_ngiung.mp3 (full 76.591s aligned SFX track)
- postproduction/capcut_handoff/preview_full_vo_bgm_sfx.mp3 (reference mix: VO + BGM + SFX)
"""
import json
import pathlib
import subprocess
import wave
import numpy as np

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
TIMING_PATH = ROOT / "postproduction" / "vo_alignment" / "shot_timing.json"
VO_PATH = ROOT / "voice over kuping.mp3"
HANDOFF_DIR = ROOT / "postproduction" / "capcut_handoff"
BGM_PATH = HANDOFF_DIR / "bgm_kuping_ngiung.mp3"
SFX_DIR = HANDOFF_DIR / "sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)

SR = 44100
RNG = np.random.default_rng(42)


def save_mp3(stereo: np.ndarray, out_mp3: pathlib.Path, peak_norm: float = 0.88):
    peak = max(np.max(np.abs(stereo)), 1e-6)
    if peak > peak_norm:
        stereo = stereo * (peak_norm / peak)
    pcm16 = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    wav_tmp = out_mp3.with_suffix(".wav")
    with wave.open(str(wav_tmp), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_tmp), "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)],
        check=True,
    )
    wav_tmp.unlink(missing_ok=True)


def make_stereo(dur_s: float) -> np.ndarray:
    return np.zeros((int(round(dur_s * SR)), 2), dtype=np.float64)


def filtered_noise(n: int, cutoff_passes: int = 3) -> np.ndarray:
    x = RNG.standard_normal(n)
    for _ in range(cutoff_passes):
        x = np.convolve(x, [0.25, 0.5, 0.25], mode="same")
    return x / max(np.max(np.abs(x)), 1e-6)


def add_sine(buf, t0, t1, f0, f1=None, amp=0.2, pan=0.0, att=0.02, rel=0.05):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int(t1 * SR))
    if i1 <= i0:
        return
    n = i1 - i0
    t = np.arange(n) / SR
    dur = n / SR
    if f1 is None:
        phase = 2 * np.pi * f0 * t
    else:
        freqs = f0 + (f1 - f0) * (t / dur)
        phase = 2 * np.pi * np.cumsum(freqs) / SR
    env = np.ones(n)
    an = min(n // 2, max(1, int(att * SR)))
    rn = min(n // 2, max(1, int(rel * SR)))
    env[:an] = np.linspace(0, 1, an)
    env[-rn:] = np.linspace(1, 0, rn)
    sig = np.sin(phase) * env * amp
    buf[i0:i1, 0] += sig * np.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += sig * np.sqrt(0.5 * (1.0 + pan))


def add_click(buf, t0, freq=1200.0, amp=0.35, dur=0.035):
    i0 = max(0, int(t0 * SR))
    n = int(dur * SR)
    i1 = min(len(buf), i0 + n)
    if i1 <= i0:
        return
    t = np.arange(i1 - i0) / SR
    sig = (np.sin(2 * np.pi * freq * t) + 0.5 * filtered_noise(len(t), 1)) * np.exp(-t * 95.0) * amp
    buf[i0:i1, 0] += sig
    buf[i0:i1, 1] += sig


def add_whoosh(buf, t0, dur=0.5, amp=0.25, pan_start=-0.5, pan_end=0.5):
    i0 = max(0, int(t0 * SR))
    n = int(dur * SR)
    i1 = min(len(buf), i0 + n)
    if i1 <= i0:
        return
    m = i1 - i0
    env = np.sin(np.pi * np.arange(m) / m) ** 1.5
    nz = filtered_noise(m, 5) * env * amp
    pan = np.linspace(pan_start, pan_end, m)
    buf[i0:i1, 0] += nz * np.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += nz * np.sqrt(0.5 * (1.0 + pan))


def build_sfx_for_shot(sid: str, dur: float) -> np.ndarray:
    buf = make_stereo(dur)
    if sid == "S01":
        # Soft bedsheet rustle
        add_whoosh(buf, 0.3, dur=0.7, amp=0.14, pan_start=-0.2, pan_end=0.2)
    elif sid == "S02":
        # Ear ringing onset (left-biased 3.2kHz sine + soft snap)
        add_whoosh(buf, 0.1, dur=0.35, amp=0.18, pan_start=0.0, pan_end=-0.6)
        add_sine(buf, 0.25, dur - 0.1, 3250.0, 3350.0, amp=0.16, pan=-0.55, att=0.08, rel=0.3)
    elif sid == "S03":
        # Suspicious glance swish
        add_whoosh(buf, 0.2, dur=0.45, amp=0.18, pan_start=-0.4, pan_end=0.4)
    elif sid == "S04":
        # Hand cup thump + louder dual-ear ringing
        add_sine(buf, 0.2, 0.45, 110.0, 48.0, amp=0.35, att=0.01, rel=0.2)
        add_sine(buf, 0.5, dur - 0.1, 3300.0, 3550.0, amp=0.22, pan=-0.35, att=0.4, rel=0.2)
    elif sid == "S05":
        # INNAMMAA SYUDUDUU!! Shock boom + comical high sting
        add_sine(buf, 0.02, 0.65, 130.0, 34.0, amp=0.65, att=0.005, rel=0.45)
        add_click(buf, 0.02, freq=950.0, amp=0.45, dur=0.08)
    elif sid == "S06":
        # Quiet night window breeze
        add_whoosh(buf, 0.2, dur=1.6, amp=0.12, pan_start=0.5, pan_end=0.2)
    elif sid == "S07":
        # Phone record start beep
        add_sine(buf, 0.15, 0.27, 880.0, 880.0, amp=0.25, att=0.005, rel=0.02)
        add_sine(buf, 0.29, 0.43, 1320.0, 1320.0, amp=0.25, att=0.005, rel=0.03)
    elif sid == "S08":
        # Camera push-in zoom whoosh into ear
        add_whoosh(buf, 0.4, dur=1.8, amp=0.26, pan_start=0.3, pan_end=-0.4)
        add_sine(buf, 0.5, 2.2, 180.0, 420.0, amp=0.12, att=0.3, rel=0.5)
    elif sid == "S09":
        # Soft inner-ear fluid ambience
        add_whoosh(buf, 0.1, dur=dur - 0.2, amp=0.14, pan_start=-0.3, pan_end=0.3)
    elif sid == "S10":
        # Electric "korslet" zap + ascending spark chime
        for zt in [0.4, 0.75, 1.4, 2.1]:
            if zt < dur - 0.2:
                add_click(buf, zt, freq=2200.0, amp=0.32, dur=0.06)
                add_sine(buf, zt, zt + 0.18, 1600.0, 2600.0, amp=0.18, att=0.01, rel=0.12)
    elif sid == "S11":
        # Calm power-down chime
        add_sine(buf, 0.2, dur - 0.2, 880.0, 440.0, amp=0.14, att=0.05, rel=0.8)
    elif sid == "S12":
        # Siren-like ringing swell
        add_sine(buf, 0.2, dur - 0.1, 2800.0, 3450.0, amp=0.20, pan=-0.3, att=0.5, rel=0.4)
    elif sid == "S13":
        # Motorcycle pass-by (0-2s) -> Rotary knob clicks (2.6-5.8s)
        add_sine(buf, 0.1, 2.1, 125.0, 75.0, amp=0.26, pan=-0.6, att=0.4, rel=0.6)
        add_whoosh(buf, 0.15, dur=1.9, amp=0.22, pan_start=-0.7, pan_end=0.7)
        for k in range(10):
            kt = 2.6 + k * 0.30
            if kt < dur - 0.2:
                add_click(buf, kt, freq=900.0 + k * 90.0, amp=0.30, dur=0.03)
    elif sid == "S14":
        # Amplified loud ringing ping
        add_sine(buf, 0.1, dur - 0.15, 3450.0, 3450.0, amp=0.22, pan=-0.2, att=0.15, rel=0.4)
    elif sid == "S15":
        # Comedic ceramic coffee cup clink ("ting!")
        add_sine(buf, 0.12, 0.48, 2480.0, 2480.0, amp=0.28, att=0.002, rel=0.32)
        add_sine(buf, 0.12, 0.38, 3720.0, 3720.0, amp=0.14, att=0.002, rel=0.22)
    elif sid == "S16":
        # Ghostly whoosh + jaw tension pull creak
        add_whoosh(buf, 0.3, dur=1.5, amp=0.20, pan_start=0.6, pan_end=-0.3)
        add_sine(buf, 2.6, 4.4, 210.0, 340.0, amp=0.18, att=0.2, rel=0.3)
        add_sine(buf, 3.0, dur - 0.2, 3200.0, 3300.0, amp=0.15, pan=-0.4, att=0.3, rel=0.3)
    elif sid == "S17":
        # Persistent ringing hum
        add_sine(buf, 0.1, dur - 0.1, 3300.0, 3350.0, amp=0.18, pan=-0.35, att=0.1, rel=0.3)
    elif sid == "S18":
        # Relax exhale whoosh + clean medical badge ding-pop at ~6.2s
        add_whoosh(buf, 0.3, dur=1.2, amp=0.14, pan_start=0.0, pan_end=0.0)
        if dur > 6.5:
            add_click(buf, 6.2, freq=1100.0, amp=0.28, dur=0.04)
            add_sine(buf, 6.22, 6.85, 1046.5, 1046.5, amp=0.22, att=0.005, rel=0.55)
            add_sine(buf, 6.32, 6.95, 1318.5, 1318.5, amp=0.20, att=0.005, rel=0.55)
    elif sid == "S19":
        # Friendly outro pop
        add_click(buf, 0.15, freq=880.0, amp=0.25, dur=0.04)
        add_sine(buf, 0.16, 0.55, 784.0, 1046.5, amp=0.18, att=0.01, rel=0.3)
    return buf


def main():
    timing = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    total_dur = float(timing["duration_s"])
    master = make_stereo(total_dur + 0.3)

    names = {
        "S01": "bed_rustle", "S02": "ear_ring_onset", "S03": "glance_swish",
        "S04": "muffle_ring_up", "S05": "shock_boom", "S06": "night_window",
        "S07": "phone_rec_beep", "S08": "zoom_whoosh", "S09": "ear_canal",
        "S10": "electric_korslet", "S11": "calm_fade", "S12": "siren_swell",
        "S13": "motor_and_knob", "S14": "amplified_ring", "S15": "cup_clink",
        "S16": "jurig_jaw_pull", "S17": "persistent_ring", "S18": "relax_med_pop",
        "S19": "outro_pop",
    }

    for sh in timing["shots"]:
        sid = sh["shot"]
        dur = float(sh["duration_s"])
        t0 = float(sh["cut_start_s"])
        clip = build_sfx_for_shot(sid, dur)
        out_mp3 = SFX_DIR / f"sfx_{sid}_{names[sid]}.mp3"
        save_mp3(clip, out_mp3)

        i0 = int(round(t0 * SR))
        i1 = min(len(master), i0 + len(clip))
        master[i0:i1] += clip[: i1 - i0]

    master_mp3 = HANDOFF_DIR / "sfx_track_aligned_kuping_ngiung.mp3"
    save_mp3(master, master_mp3)

    # Build full reference mix: VO + BGM (-15 dB) + SFX (-10 dB)
    full_mix = HANDOFF_DIR / "preview_full_vo_bgm_sfx.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(VO_PATH), "-i", str(BGM_PATH), "-i", str(master_mp3),
            "-filter_complex", "[1:a]volume=0.18[bgm];[2:a]volume=0.35[sfx];[0:a][bgm][sfx]amix=inputs=3:duration=first:normalize=0[out]",
            "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "192k", str(full_mix),
        ],
        check=True,
    )
    print(f"Generated 19 SFX files in {SFX_DIR}")
    print(f"Aligned SFX track: {master_mp3}")
    print(f"Full reference mix: {full_mix}")


if __name__ == "__main__":
    main()
