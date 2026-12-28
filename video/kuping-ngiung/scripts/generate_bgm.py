"""Synthesize narrative-synced stereo BGM for kuping-ngiung (76.591s) aligned to shot_timing.json.

Musical arc matched to the VO:
- 00.00-02.53s (S01): Quiet midnight bedroom ambient pad (Dm)
- 02.53-13.18s (S02-S04): Subtle tinnitus shimmer + rising plucked tension pulse
- 13.18-15.00s (S05): Sub-drop & clean gap for INNAMMAA SYUDUDUU!!
- 15.00-37.82s (S06-S11): Curious explanatory marimba/pluck groove (Howcome vibe) + sparkle at S10
- 37.82-52.33s (S12-S14): Rising tension & volume-up filter swell
- 52.33-54.92s (S15): Comedic cafe/lounge chord break for Arabic coffee cut
- 54.92-64.57s (S16-S17): Suspenseful minor pulse (panik jurig / rahang kaku)
- 64.57-76.59s (S18-S19): Warm, reassuring resolution (Fmaj7 -> Dm9) + clean outro fade

Outputs:
- postproduction/capcut_handoff/bgm_kuping_ngiung.mp3 (pure BGM)
- postproduction/capcut_handoff/preview_vo_plus_bgm.mp3 (reference mix with VO)
"""
import json
import pathlib
import subprocess
import wave
import numpy as np

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
TIMING_PATH = ROOT / "postproduction" / "vo_alignment" / "shot_timing.json"
VO_PATH = ROOT / "voice over kuping.mp3"
OUT_DIR = ROOT / "postproduction" / "capcut_handoff"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SR = 44100


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def add_pad_chord(buf_l, buf_r, t0, t1, notes, amp=0.14, attack=0.8, release=1.0):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf_l), int(t1 * SR))
    if i1 <= i0:
        return
    n = i1 - i0
    t = np.arange(n) / SR
    env = np.ones(n, dtype=np.float64)
    att_n = min(n // 2, int(attack * SR))
    rel_n = min(n // 2, int(release * SR))
    if att_n > 0:
        env[:att_n] = np.linspace(0.0, 1.0, att_n)
    if rel_n > 0:
        env[-rel_n:] = np.linspace(1.0, 0.0, rel_n)

    sig_l = np.zeros(n)
    sig_r = np.zeros(n)
    for idx, m in enumerate(notes):
        f = midi_to_hz(m)
        # Warm detuned dual-sine + soft 2nd harmonic
        w1 = np.sin(2 * np.pi * (f * 0.9985) * t) + 0.25 * np.sin(2 * np.pi * (2 * f) * t)
        w2 = np.sin(2 * np.pi * (f * 1.0015) * t) + 0.25 * np.sin(2 * np.pi * (2 * f) * t)
        pan = 0.35 + 0.3 * ((idx % 2) * 2 - 1) * 0.5
        sig_l += w1 * (1.0 - pan * 0.3)
        sig_r += w2 * (0.7 + pan * 0.3)

    norm = max(1.0, len(notes))
    buf_l[i0:i1] += (sig_l / norm) * env * amp
    buf_r[i0:i1] += (sig_r / norm) * env * amp


def add_pluck(buf_l, buf_r, t0, midi_note, dur=0.38, amp=0.16, pan=0.0, bright=1.0):
    i0 = max(0, int(t0 * SR))
    n = int(dur * SR)
    i1 = min(len(buf_l), i0 + n)
    if i1 <= i0:
        return
    m_len = i1 - i0
    t = np.arange(m_len) / SR
    f = midi_to_hz(midi_note)
    env = np.exp(-t * (7.5 / max(0.2, dur))) * np.minimum(1.0, t / 0.006)
    tone = (
        np.sin(2 * np.pi * f * t)
        + 0.35 * bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 14.0)
        + 0.12 * bright * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 22.0)
    )
    gl = np.sqrt(0.5 * (1.0 - pan))
    gr = np.sqrt(0.5 * (1.0 + pan))
    buf_l[i0:i1] += tone * env * amp * gl
    buf_r[i0:i1] += tone * env * amp * gr


def add_sub_hit(buf_l, buf_r, t0, f_start=95.0, f_end=38.0, dur=0.55, amp=0.28):
    i0 = max(0, int(t0 * SR))
    n = int(dur * SR)
    i1 = min(len(buf_l), i0 + n)
    if i1 <= i0:
        return
    t = np.arange(i1 - i0) / SR
    freqs = f_start * ((f_end / f_start) ** (t / dur))
    phase = 2 * np.pi * np.cumsum(freqs) / SR
    env = np.exp(-t * 6.0) * np.minimum(1.0, t / 0.005)
    hit = np.sin(phase) * env * amp
    buf_l[i0:i1] += hit
    buf_r[i0:i1] += hit


def add_soft_ring_shimmer(buf_l, buf_r, t0, t1, freq=3150.0, amp=0.018):
    """Very gentle, non-fatiguing ear-ringing shimmer cue (kept subtle)."""
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf_l), int(t1 * SR))
    if i1 <= i0:
        return
    n = i1 - i0
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.arange(n) / n) ** 1.4
    ring = np.sin(2 * np.pi * freq * t) * env * amp
    # Slightly stronger in left channel (kuping kiri!)
    buf_l[i0:i1] += ring * 1.15
    buf_r[i0:i1] += ring * 0.65


def main():
    timing = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    dur = float(timing["duration_s"])
    total_samples = int(round((dur + 0.3) * SR))
    buf_l = np.zeros(total_samples, dtype=np.float64)
    buf_r = np.zeros(total_samples, dtype=np.float64)

    # 1. S01 (0.00 - 2.53s): Quiet midnight bedroom Dm9 pad
    add_pad_chord(buf_l, buf_r, 0.0, 2.8, [50, 57, 60, 64], amp=0.14, attack=0.4, release=0.8)

    # 2. S02-S04 (2.53 - 13.18s): Subtle ear-ring shimmer + tense rising bass & plucks
    add_soft_ring_shimmer(buf_l, buf_r, 2.6, 13.0, freq=2950.0, amp=0.016)
    add_pad_chord(buf_l, buf_r, 2.5, 13.1, [50, 56, 60, 63], amp=0.15, attack=0.6, release=0.4)
    step = 0.50
    t = 2.6
    pat = [38, 38, 41, 40]
    idx = 0
    while t < 13.0:
        add_pluck(buf_l, buf_r, t, pat[idx % 4], dur=0.42, amp=0.15, pan=-0.15, bright=0.7)
        if idx % 2 == 1:
            add_pluck(buf_l, buf_r, t + 0.25, 62 + (idx % 3) * 2, dur=0.25, amp=0.07, pan=0.25, bright=1.1)
        t += step
        idx += 1

    # 3. S05 (13.18 - 15.00s): INNAMMAA SYUDUDUU!! -> Sub impact + clean vocal space
    add_sub_hit(buf_l, buf_r, 13.18, f_start=110.0, f_end=36.0, dur=0.65, amp=0.30)

    # 4. S06-S11 (15.00 - 37.82s): Curious investigative Howcome-style marimba/pluck groove
    chords_mid = [
        (15.0, 21.65, [50, 57, 60, 64]),   # Dm9
        (21.65, 29.93, [48, 55, 59, 62]),  # Cmaj9
        (29.93, 37.82, [46, 53, 57, 60]),  # Bbmaj7
    ]
    for c0, c1, notes in chords_mid:
        add_pad_chord(buf_l, buf_r, c0, c1, notes, amp=0.13, attack=0.5, release=0.6)

    arp_notes = [62, 65, 69, 67, 62, 65, 72, 69]
    t = 15.10
    i = 0
    while t < 37.6:
        # Bass on downbeats
        if i % 4 == 0:
            bass = 38 if t < 21.65 else (36 if t < 29.93 else 34)
            add_pluck(buf_l, buf_r, t, bass, dur=0.55, amp=0.16, pan=0.0, bright=0.4)
        # Curious marimba arp
        pan = 0.25 if (i % 2 == 0) else -0.25
        add_pluck(buf_l, buf_r, t, arp_notes[i % len(arp_notes)], dur=0.30, amp=0.10, pan=pan, bright=0.9)
        # Electric "korslet" sparkle chimes during S10 (29.93 - 34.55s)
        if 30.0 <= t <= 34.2 and i % 3 == 0:
            add_pluck(buf_l, buf_r, t + 0.12, 81 + (i % 4), dur=0.22, amp=0.07, pan=-0.35, bright=1.6)
        t += 0.28
        i += 1

    # 5. S12-S14 (37.82 - 52.33s): Tension & "volume mentok" rising pulse
    add_pad_chord(buf_l, buf_r, 37.82, 46.0, [45, 52, 55, 60], amp=0.16, attack=0.6, release=0.5)
    add_pad_chord(buf_l, buf_r, 46.0, 52.30, [45, 53, 57, 64], amp=0.20, attack=0.5, release=0.3)
    add_soft_ring_shimmer(buf_l, buf_r, 47.0, 52.2, freq=3350.0, amp=0.018)
    t = 37.9
    i = 0
    while t < 52.2:
        amp_scale = 0.12 + 0.08 * min(1.0, (t - 37.9) / 14.0)
        add_pluck(buf_l, buf_r, t, 33 if i % 2 == 0 else 45, dur=0.32, amp=amp_scale, pan=0.0, bright=0.8)
        if t > 44.5:
            add_pluck(buf_l, buf_r, t + 0.14, 69 + (i % 3) * 3, dur=0.20, amp=0.07, pan=0.3, bright=1.2)
        t += 0.28
        i += 1

    # 6. S15 (52.33 - 54.92s): Arabic coffee comedic break (warm cafe E-piano chord)
    add_pad_chord(buf_l, buf_r, 52.35, 54.85, [53, 57, 60, 64], amp=0.18, attack=0.06, release=0.5)
    add_pluck(buf_l, buf_r, 52.40, 72, dur=0.6, amp=0.11, pan=-0.2, bright=0.8)
    add_pluck(buf_l, buf_r, 52.55, 76, dur=0.6, amp=0.11, pan=0.2, bright=0.8)

    # 7. S16-S17 (54.92 - 64.57s): Panik jurig & rahang kaku suspense
    add_pad_chord(buf_l, buf_r, 54.92, 64.50, [50, 56, 61, 64], amp=0.17, attack=0.4, release=0.5)
    add_soft_ring_shimmer(buf_l, buf_r, 56.0, 64.4, freq=3050.0, amp=0.015)
    t = 55.1
    i = 0
    while t < 64.4:
        add_sub_hit(buf_l, buf_r, t, f_start=72.0, f_end=40.0, dur=0.25, amp=0.12)
        add_pluck(buf_l, buf_r, t + 0.22, 62 if i % 2 == 0 else 68, dur=0.28, amp=0.08, pan=0.2, bright=0.9)
        t += 0.48
        i += 1

    # 8. S18-S19 (64.57 - 76.59s): Warm comforting resolution & outro
    add_pad_chord(buf_l, buf_r, 64.57, 71.0, [53, 57, 60, 64], amp=0.16, attack=0.6, release=0.8)  # Fmaj7
    add_pad_chord(buf_l, buf_r, 70.5, dur + 0.2, [50, 57, 60, 64], amp=0.15, attack=0.6, release=1.8)  # Dm9
    t = 64.8
    outro_notes = [65, 69, 72, 76, 72, 69]
    i = 0
    while t < dur - 0.8:
        add_pluck(buf_l, buf_r, t, outro_notes[i % len(outro_notes)], dur=0.45, amp=0.09, pan=0.2 if i % 2 == 0 else -0.2, bright=0.75)
        if i % 2 == 0:
            add_pluck(buf_l, buf_r, t, 41 if t < 70.5 else 38, dur=0.6, amp=0.13, pan=0.0, bright=0.4)
        t += 0.42
        i += 1

    # Gentle master soft-clip + 1.2s end fade
    fade_n = int(1.2 * SR)
    buf_l[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    buf_r[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)

    peak = max(np.max(np.abs(buf_l)), np.max(np.abs(buf_r)), 1e-6)
    scale = min(1.0, 0.85 / peak)
    stereo = np.stack([buf_l * scale, buf_r * scale], axis=1)
    pcm16 = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)

    wav_tmp = OUT_DIR / "bgm_tmp.wav"
    with wave.open(str(wav_tmp), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    bgm_mp3 = OUT_DIR / "bgm_kuping_ngiung.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_tmp), "-c:a", "libmp3lame", "-b:a", "192k", str(bgm_mp3)],
        check=True,
    )
    wav_tmp.unlink(missing_ok=True)

    # Also build reference mix (VO + ducked BGM at -15 dB)
    mix_mp3 = OUT_DIR / "preview_vo_plus_bgm.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(VO_PATH), "-i", str(bgm_mp3),
            "-filter_complex", "[1:a]volume=0.18[bgm];[0:a][bgm]amix=inputs=2:duration=first:normalize=0[out]",
            "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "192k", str(mix_mp3),
        ],
        check=True,
    )
    print(f"Generated BGM: {bgm_mp3}")
    print(f"Generated Reference Mix: {mix_mp3}")


if __name__ == "__main__":
    main()
