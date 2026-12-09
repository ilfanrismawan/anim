"""Synthesize original SFX for the iPhone Duo Fold edit (numpy only, no third-party samples).

Outputs (audio/sfx/):
  - one WAV per sound design element (for manual tweaking in CapCut)
  - sfx_scene_stem.wav       : all scene SFX already placed on the 79.65 s timeline
  - sfx_transition_stem.wav  : all transition SFX already placed on the timeline
Both stems start at 0 s, so they drop into CapCut at 0 exactly like the VO.
Event times come from shot_plan.json cut points (60 fps) and the 6 CapCut transitions.
"""
import json
import pathlib
import wave

import numpy as np

SR = 48000
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "audio" / "sfx"
RNG = np.random.default_rng(20261117)


# ---------- primitives ----------
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.6, r=0.2):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(n - a_n - d_n - r_n, 0)
    e = np.concatenate([
        np.linspace(0, 1, a_n, endpoint=False),
        np.linspace(1, s, d_n, endpoint=False),
        np.full(s_n, s),
        np.linspace(s, 0, r_n),
    ])
    return np.pad(e, (0, max(n - len(e), 0)))[:n]


def exp_decay(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def band_noise_sweep(dur, f0, f1, q=1.5, curve=1.0):
    """White noise through a moving band-pass (block FFT overlap-add)."""
    n = int(dur * SR)
    blk, hop = 2048, 512
    noise = RNG.standard_normal(n + blk)
    out = np.zeros(n + blk)
    win = np.hanning(blk)
    freqs = np.fft.rfftfreq(blk, 1 / SR)
    for start in range(0, n, hop):
        p = (start / max(n - 1, 1)) ** curve
        fc = f0 * (f1 / f0) ** p
        bw = fc / q
        mask = np.exp(-0.5 * ((freqs - fc) / (bw / 2)) ** 2)
        seg = np.fft.irfft(np.fft.rfft(noise[start:start + blk] * win) * mask, blk)
        out[start:start + blk] += seg * win
    out = out[:n]
    return out / (np.max(np.abs(out)) + 1e-9)


def tone(dur, f, partials=((1, 1.0),), tau=None, vib=0.0):
    t = t_axis(dur)
    sig = np.zeros_like(t)
    for mult, amp in partials:
        ph = 2 * np.pi * f * mult * t + vib * np.sin(2 * np.pi * 5 * t)
        sig += amp * np.sin(ph)
    if tau:
        sig *= exp_decay(len(t), tau)
    return sig


def click(dur=0.06, f=3200, tau=0.006, body=900, body_tau=0.02):
    t = t_axis(dur)
    n = len(t)
    hi = RNG.standard_normal(n) * exp_decay(n, tau)
    hi = np.convolve(hi, [1, -0.95], mode="same")  # crude high-pass
    ring = np.sin(2 * np.pi * f * t) * exp_decay(n, tau * 2)
    low = np.sin(2 * np.pi * body * t) * exp_decay(n, body_tau)
    return 0.6 * hi + 0.4 * ring + 0.5 * low


def stereo(sig, pan=0.0):
    # constant-power pan, scaled so a centred sound keeps its mono peak level
    l = np.cos((pan + 1) * np.pi / 4) * np.sqrt(2)
    r = np.sin((pan + 1) * np.pi / 4) * np.sqrt(2)
    return np.stack([sig * l, sig * r], axis=1)


def norm(sig, peak_db):
    return sig / (np.max(np.abs(sig)) + 1e-9) * 10 ** (peak_db / 20)


def fade(sig, fin=0.005, fout=0.02):
    n = len(sig)
    e = np.ones(n)
    a, b = int(fin * SR), int(fout * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return sig * e


# ---------- sound designs ----------
def sfx_whoosh_in(dur=0.9):
    # rising air into the cut, swells to the middle then a soft low thump
    s = band_noise_sweep(dur, 300, 5000, q=1.2, curve=0.8)
    n = len(s)
    e = np.concatenate([np.linspace(0, 1, int(n * 0.55)) ** 2, np.linspace(1, 0, n - int(n * 0.55)) ** 1.5])
    thump = np.zeros(n)
    k = int(n * 0.55)
    th = tone(0.25, 70, ((1, 1), (2, 0.3)), tau=0.07)
    thump[k:k + len(th)] = th[: n - k]
    return fade(0.8 * s * e + 0.6 * thump)


def sfx_soft_swish(dur=0.6):
    s = band_noise_sweep(dur, 1800, 700, q=1.0, curve=1.0)
    n = len(s)
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    shimmer = tone(dur, 2100, ((1, 0.5), (1.5, 0.3), (2, 0.2)), tau=0.25)
    return fade(s * e + 0.15 * shimmer)


def sfx_unfold_glide(dur=4.0):
    s = band_noise_sweep(dur, 500, 1400, q=0.8, curve=1.0)
    e = env_adsr(len(s), a=0.6, d=0.5, s=0.55, r=1.2)
    return fade(s * e)


def sfx_hinge_click():
    return fade(click(0.12, f=2600, tau=0.004, body=650, body_tau=0.03))


def sfx_ping(f=1760):
    return fade(tone(1.2, f, ((1, 1.0), (2.01, 0.25), (3.02, 0.1)), tau=0.35))


def sfx_freeze():
    t = t_axis(1.0)
    gl = np.sin(2 * np.pi * (2400 - 1200 * t) * t) * exp_decay(len(t), 0.12)
    crack = band_noise_sweep(1.0, 6000, 3000, q=2.5) * exp_decay(len(t), 0.05)
    return fade(0.6 * gl + 0.5 * crack)


def sfx_metal_clunk():
    body = tone(1.2, 180, ((1, 1.0), (2.76, 0.5), (5.4, 0.25), (8.9, 0.12)), tau=0.18)
    hit = click(1.2, f=1800, tau=0.01, body=120, body_tau=0.06)
    return fade(body + 0.7 * hit)


def sfx_servo_glide(dur=2.0):
    t = t_axis(dur)
    f = 220 + 160 * t / dur
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    air = band_noise_sweep(dur, 600, 900, q=1.0)
    e = env_adsr(len(t), a=0.15, d=0.2, s=0.8, r=0.25)
    return fade((0.5 * whine + 0.4 * air) * e)


def sfx_gear_ratchet(dur=3.2):
    n = int(dur * SR)
    out = np.zeros(n)
    t, i = 0.0, 0
    while t < dur - 0.05:
        c = click(0.04, f=3500 + 400 * (i % 2), tau=0.003, body=1100, body_tau=0.008)
        k = int(t * SR)
        out[k:k + len(c)] += c[: n - k] * (0.7 + 0.3 * (i % 2))
        t += 0.16 - 0.09 * (t / dur)  # accelerating as the hinge closes
        i += 1
    return fade(out)


def sfx_magnet_hum_snap(dur=2.6):
    t = t_axis(dur)
    hum = (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 220 * t) + 0.2 * np.sin(2 * np.pi * 330 * t))
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * (4 + 10 * t / dur) * t)
    e = (t / dur) ** 1.5
    hum = hum * trem * e
    n = len(t)
    snap = click(0.3, f=2200, tau=0.006, body=160, body_tau=0.05)
    k = n - int(0.3 * SR)
    hum[k:] *= np.linspace(1, 0, n - k)
    hum[k:k + len(snap)] += 2.2 * snap[: n - k]
    return fade(hum)


def sfx_glint():
    sweep = band_noise_sweep(0.8, 4000, 9000, q=3.0) * exp_decay(int(0.8 * SR), 0.15)
    bell = tone(0.8, 2637, ((1, 1.0), (2.4, 0.4)), tau=0.2)
    return fade(0.5 * sweep + 0.5 * bell)


def sfx_electric_swell(dur=2.5):
    t = t_axis(dur)
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.3 + np.sin(2 * np.pi * 240 * t)
    sh = band_noise_sweep(dur, 2000, 6000, q=2.0)
    e = env_adsr(len(t), a=0.8, d=0.3, s=0.7, r=0.9)
    return fade((0.4 * buzz + 0.5 * sh) * e)


def sfx_goo_bloop():
    t = t_axis(0.5)
    f = 180 + 420 * np.exp(-t / 0.08)
    s = np.sin(2 * np.pi * np.cumsum(f[::-1]) / SR) * env_adsr(len(t), a=0.02, d=0.1, s=0.5, r=0.25)
    return fade(s)


def sfx_flex_creak(dur=3.4, f0=300, f1=700):
    t = t_axis(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    grain = np.sin(2 * np.pi * np.cumsum(f) / SR)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 18 * t) ** 8  # stick-slip texture
    air = band_noise_sweep(dur, f0 * 2, f1 * 2, q=1.5)
    e = env_adsr(len(t), a=0.4, d=0.3, s=0.7, r=0.6)
    return fade((0.35 * grain * am + 0.4 * air) * e)


def sfx_steps(count=4):
    out = np.zeros(int(1.6 * SR))
    for i in range(count):
        c = tone(0.25, 880 * 2 ** (i * 2 / 12), ((1, 1), (3, 0.2)), tau=0.06) + 0.5 * click(0.25, f=3000, tau=0.003, body=600, body_tau=0.01)
        k = int(i * 0.3 * SR)
        out[k:k + len(c)] += c[: len(out) - k]
    return fade(out)


def sfx_align_chime():
    rev = band_noise_sweep(1.2, 600, 3000, q=1.5) * np.linspace(0, 1, int(1.2 * SR)) ** 2
    chord = sum(tone(1.4, f, ((1, 1), (2, 0.2)), tau=0.45) for f in (1046.5, 1318.5, 1568.0))
    out = np.zeros(int(2.6 * SR))
    out[: len(rev)] += 0.5 * rev
    k = int(1.15 * SR)
    out[k:k + len(chord)] += 0.5 * chord
    return fade(out)


def sfx_close_thud():
    glide = sfx_unfold_glide(2.8) * 0.6
    thud = tone(0.5, 85, ((1, 1), (2.1, 0.3)), tau=0.09) + 0.4 * click(0.5, f=1500, tau=0.005, body=200, body_tau=0.04)
    out = np.zeros(int(3.6 * SR))
    out[: len(glide)] += glide
    k = int(3.0 * SR)
    out[k:k + len(thud)] += 1.6 * thud[: len(out) - k]
    return fade(out)


def sfx_end_sparkle():
    out = np.zeros(int(2.5 * SR))
    for i, f in enumerate((1568.0, 2093.0, 2637.0, 3136.0)):
        b = tone(1.5, f, ((1, 1), (2.01, 0.2)), tau=0.4)
        k = int(i * 0.09 * SR)
        out[k:k + len(b)] += b * (0.9 - 0.15 * i)
    return fade(out)


# ---------- timeline ----------
def main():
    plan = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
    fps = plan["fps"]
    start = {s["id"]: (s["start_frame"] - 1) / fps for s in plan["shots"]}
    total = plan["shots"][-1]["end_frame"] / fps

    # (name, generator, time_seconds, peak_dBFS, pan)
    transitions = [
        ("tr_whoosh_in_05_06", sfx_whoosh_in, start["SHOT_06"] - 0.5, -15, 0.0),
        ("tr_whoosh_in_10_11", sfx_whoosh_in, start["SHOT_11"] - 0.5, -15, 0.0),
        ("tr_swish_11_12", sfx_soft_swish, start["SHOT_12"] - 0.3, -19, 0.2),
        ("tr_swish_17_18", sfx_soft_swish, start["SHOT_18"] - 0.3, -19, -0.2),
        ("tr_swish_19_20", sfx_soft_swish, start["SHOT_20"] - 0.3, -19, 0.2),
        ("tr_swish_20_21", sfx_soft_swish, start["SHOT_21"] - 0.3, -20, 0.0),
    ]
    scene = [
        ("sc01_unfold_glide", sfx_unfold_glide, start["SHOT_01"] + 0.3, -24, 0.0),
        ("sc01_hinge_click", sfx_hinge_click, start["SHOT_02"] - 0.45, -17, 0.0),
        ("sc02_crease_ping", sfx_ping, start["SHOT_02"] + 0.3, -24, 0.0),
        ("sc03_freeze", sfx_freeze, start["SHOT_03"] + 0.05, -21, 0.0),
        ("sc06_metal_clunk", sfx_metal_clunk, start["SHOT_06"] + 0.25, -18, 0.0),
        ("sc07_servo_glide", sfx_servo_glide, start["SHOT_07"] + 0.3, -24, 0.0),
        ("sc07_lock_click", sfx_hinge_click, start["SHOT_07"] + 2.35, -19, 0.0),
        ("sc08_gear_ratchet", sfx_gear_ratchet, start["SHOT_08"] + 0.3, -21, 0.0),
        ("sc09_magnet_hum_snap", sfx_magnet_hum_snap, start["SHOT_09"] + 0.05, -18, 0.0),
        ("sc10_titanium_glint", sfx_glint, start["SHOT_10"] + 0.35, -21, 0.3),
        ("sc14_panel_glow", sfx_electric_swell, start["SHOT_14"] + 0.1, -25, 0.0),
        ("sc15_glue_bloop", sfx_goo_bloop, start["SHOT_15"] + 0.2, -20, 0.0),
        ("sc16_bend_creak", sfx_flex_creak, start["SHOT_16"] + 0.4, -23, 0.0),
        ("sc17_stair_steps", sfx_steps, start["SHOT_17"] + 0.5, -22, 0.0),
        ("sc18_align_chime", sfx_align_chime, start["SHOT_18"] + 2.2, -22, 0.0),
        ("sc19_panel_flex", lambda: sfx_flex_creak(3.2, 250, 520), start["SHOT_19"] + 0.25, -25, 0.0),
        ("sc20_close_thud", sfx_close_thud, start["SHOT_20"] + 0.2, -19, 0.0),
        ("sc21_end_sparkle", sfx_end_sparkle, start["SHOT_21"] + 0.3, -21, 0.0),
    ]

    OUT.mkdir(parents=True, exist_ok=True)
    cue_rows = []
    for stem_name, events in (("sfx_transition_stem", transitions), ("sfx_scene_stem", scene)):
        stem = np.zeros((int(np.ceil(total * SR)), 2))
        for name, gen, at, peak, pan in events:
            sig = stereo(norm(gen(), peak), pan)
            write_wav(OUT / f"{name}.wav", sig)
            k = int(round(at * SR))
            end = min(k + len(sig), len(stem))
            stem[k:end] += sig[: end - k]
            cue_rows.append((stem_name, name, round(at, 3), round(len(sig) / SR, 3), peak))
        write_wav(OUT / f"{stem_name}.wav", stem)
    with open(OUT / "sfx_cues.csv", "w", encoding="utf-8") as f:
        f.write("stem,file,start_seconds,duration_seconds,peak_dbfs\n")
        for r in cue_rows:
            f.write(",".join(map(str, r)) + "\n")
    print(f"wrote {len(cue_rows)} SFX + 2 stems ({total:.3f}s) to {OUT}")


def write_wav(path, sig):
    sig = np.clip(sig, -1, 1)
    data = (sig * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == "__main__":
    main()
