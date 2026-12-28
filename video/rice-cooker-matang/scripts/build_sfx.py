"""Synthesize scene SFX, transition SFX, and ducked BGM stems for rice-cooker-matang.

Outputs (postproduction/sfx/):
  - individual cue WAVs
  - sfx_scene_stem.wav      : kitchen/simmer/hum ambience + mechanical/action SFX
  - sfx_transition_stem.wav : transition whooshes/sweeps aligned to shot cuts & CapCut transitions
  - bgm_calm_ambient.wav    : trimmed/faded BGM from CapCut's cached Calm Ambient, ducked -5 dB under VO
All stems are 69.167 s (4150 frames @60 fps) starting at 0.0 s.
"""
import json
import os
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 48000
PROJ = Path(__file__).resolve().parents[1]
OUT = PROJ / "postproduction" / "sfx"
PLAN = PROJ / "shot_plan.json"
VO = PROJ / "audio" / "voice over.mp3"
CAPCUT_BGM = Path(os.environ["LOCALAPPDATA"]) / "CapCut" / "User Data" / "Cache" / "music" / "d6601c51ba2a2e4824faa9d26a176e40.mp3"
RNG = np.random.default_rng(20261126)
TOTAL = 4150 / 60.0
N = round(TOTAL * SR)


def t_axis(d: float) -> np.ndarray:
    return np.arange(int(d * SR)) / SR


def edecay(n: int, tau: float) -> np.ndarray:
    return np.exp(-np.arange(n) / (tau * SR))


def norm(x: np.ndarray, db: float) -> np.ndarray:
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)


def fade(x: np.ndarray, a: float = 0.01, b: float = 0.05) -> np.ndarray:
    e = np.ones(len(x))
    na, nb = int(a * SR), int(b * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nb:
        e[-nb:] = np.minimum(e[-nb:], np.linspace(1, 0, nb))
    return x * e


def lowpass(x: np.ndarray, fc: float) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def bandpass(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * ((f > lo) & (f < hi)), len(x))


def pink(d: float) -> np.ndarray:
    n = int(d * SR)
    X = np.fft.rfft(RNG.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1
    return np.fft.irfft(X / np.sqrt(f), n)


def kitchen_ambience(d: float) -> np.ndarray:
    x = lowpass(pink(d), 650) + 0.12 * bandpass(pink(d), 1400, 3200)
    return fade(x, 0.5, 0.6)


def simmer_bubbles(d: float, rate_hz: float = 11.0) -> np.ndarray:
    n = int(d * SR)
    out = lowpass(pink(d), 500) * 0.35
    tt = 0.04
    while tt < d - 0.08:
        k = int(tt * SR)
        f0 = RNG.uniform(320, 780)
        dur = RNG.uniform(0.035, 0.075)
        bt = t_axis(dur)
        f_sweep = f0 * (1.0 + 0.65 * (bt / dur))
        pop = np.sin(2 * np.pi * np.cumsum(f_sweep) / SR) * edecay(len(bt), dur * 0.35)
        end = min(k + len(pop), n)
        out[k:end] += pop[: end - k] * RNG.uniform(0.35, 0.85)
        tt += RNG.exponential(1.0 / rate_hz)
    return fade(out, 0.25, 0.35)


def electrical_hum(d: float, base: float = 50.0) -> np.ndarray:
    t = t_axis(d)
    hum = 0.7 * np.sin(2 * np.pi * base * t) + 0.35 * np.sin(2 * np.pi * 2 * base * t) + 0.15 * np.sin(2 * np.pi * 3 * base * t)
    air = lowpass(pink(d), 320) * 0.25
    return fade(hum + air, 0.2, 0.25)


def mech_click(f: float = 2500, body: float = 650) -> np.ndarray:
    t = t_axis(0.11)
    n = len(t)
    hi = np.convolve(RNG.standard_normal(n) * edecay(n, 0.004), [1, -0.95], "same")
    sig = 0.55 * hi + 0.40 * np.sin(2 * np.pi * f * t) * edecay(n, 0.007) + 0.55 * np.sin(2 * np.pi * body * t) * edecay(n, 0.022)
    return fade(sig, 0.001, 0.02)


def chime_plink(f: float = 880.0) -> np.ndarray:
    t = t_axis(0.28)
    n = len(t)
    sig = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2 * t)) * edecay(n, 0.065)
    return fade(sig, 0.003, 0.04)


def soft_sweep(d: float = 0.55, f0: float = 500, f1: float = 2200) -> np.ndarray:
    n = int(d * SR)
    x = RNG.standard_normal(n)
    blk, hop = 2048, 512
    xs = np.pad(x, (0, blk))
    o = np.zeros(n + blk)
    w = np.hanning(blk)
    fr = np.fft.rfftfreq(blk, 1 / SR)
    for s in range(0, n, hop):
        fc = f0 * (f1 / f0) ** (s / max(n, 1))
        m = np.exp(-0.5 * ((fr - fc) / (fc / 3)) ** 2)
        o[s : s + blk] += np.fft.irfft(np.fft.rfft(xs[s : s + blk] * w) * m, blk) * w
    out = o[:n] * np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return fade(out, 0.02, 0.06)


def single_clap() -> np.ndarray:
    n = int(0.24 * SR)
    x = bandpass(RNG.standard_normal(n), 750, 6200)
    e = edecay(n, 0.018)
    na = int(0.002 * SR)
    e[:na] *= np.linspace(0, 1, na)
    out = np.zeros(int(0.45 * SR))
    out[:n] += x * e
    room = lowpass(RNG.standard_normal(len(out)), 2800) * edecay(len(out), 0.085) * 0.16
    return fade(out + room, 0.0005, 0.08)


def write_wav(path: Path, sig: np.ndarray) -> None:
    s = np.clip(sig, -1, 1)
    st = np.stack([s, s], 1) if s.ndim == 1 else s
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def vo_activity() -> np.ndarray:
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(VO), "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"])
    vo = np.frombuffer(pcm, dtype=np.float32)[:N]
    if len(vo) < N:
        vo = np.pad(vo, (0, N - len(vo)))
    win = int(0.05 * SR)
    rms = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, "same"))
    active = (rms > 0.02).astype(float)
    sm = int(0.25 * SR)
    return np.clip(np.convolve(active, np.ones(sm) / sm, "same"), 0, 1)


def build_bgm(active: np.ndarray) -> bool:
    if not CAPCUT_BGM.is_file():
        return False
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(CAPCUT_BGM), "-t", f"{TOTAL:.6f}", "-f", "f32le", "-ac", "2", "-ar", str(SR), "pipe:1"]
    )
    bgm = np.frombuffer(pcm, dtype=np.float32).reshape(-1, 2)[:N].copy()
    if len(bgm) < N:
        bgm = np.pad(bgm, ((0, N - len(bgm)), (0, 0)))
    # Auto-duck -5 dB under active VO and add gentle fade-in / fade-out
    duck = (10 ** (-5 * active / 20))[:, None]
    bgm *= duck
    na, nb = int(1.2 * SR), int(2.5 * SR)
    bgm[:na] *= np.linspace(0, 1, na)[:, None]
    bgm[-nb:] *= np.linspace(1, 0, nb)[:, None]
    # Normalize softly to -18 dBFS peak before CapCut track gain
    bgm = bgm / (np.max(np.abs(bgm)) + 1e-9) * 10 ** (-18 / 20)
    write_wav(OUT / "bgm_calm_ambient.wav", bgm)
    return True


def main() -> None:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    shots = {s["id"]: s for s in plan["shots"]}
    st = {k: float(v["vo_start_s"]) for k, v in shots.items()}
    en = {k: float(v["vo_end_s"]) for k, v in shots.items()}

    active = vo_activity()
    duck_bed = 10 ** (-8 * active / 20)

    bed = [
        ("bed01_kitchen_warmth", kitchen_ambience(en["SHOT_04"] + 0.3), 0.0, -32),
        ("bed05_boil_simmer", simmer_bubbles(en["SHOT_07"] - st["SHOT_05"] + 0.3, rate_hz=12.0), st["SHOT_05"], -28),
        ("bed08_absorb_simmer", simmer_bubbles(en["SHOT_09"] - st["SHOT_08"] + 0.2, rate_hz=6.0) * np.linspace(0.9, 0.2, int((en["SHOT_09"] - st["SHOT_08"] + 0.2) * SR)), st["SHOT_08"], -30),
        ("bed10_sensor_hum", electrical_hum(float(shots["SHOT_16"]["cues"]["cut_s"]) - st["SHOT_10"] + 0.15, 50.0), st["SHOT_10"], -33),
        ("bed17_kitchen_outro", kitchen_ambience(TOTAL - st["SHOT_17"]), st["SHOT_17"], -32),
    ]
    scene_spot = [
        ("sp02_lever_pop", mech_click(2600, 720), float(shots["SHOT_02"]["cues"]["trip_s"]), -19),
        ("sp04_question_plink", chime_plink(988.0), float(shots["SHOT_04"]["cues"]["question_s"]), -23),
        ("sp15_spring_release", mech_click(2900, 820), float(shots["SHOT_15"]["cues"]["release_s"]), -18),
        ("sp16_relay_cut", mech_click(1900, 520), float(shots["SHOT_16"]["cues"]["cut_s"]), -20),
        ("sp19_lever_press", mech_click(2200, 600), float(shots["SHOT_19"]["cues"]["press_s"]), -18),
        ("sp20_magnet_latch", mech_click(1450, 460), float(shots["SHOT_20"]["cues"]["press_s"]) + 0.25, -21),
        ("sp21_keprok_clap", single_clap(), 68.72, -13),
    ]
    transitions = [
        ("tr04_05_campur_whoosh", soft_sweep(0.50, 420, 1500), st["SHOT_05"] - 0.25, -24),
        ("tr05_06_tarik_zoom", soft_sweep(0.55, 450, 2300), st["SHOT_06"] - 0.27, -21),
        ("tr07_08_campur_shimmer", soft_sweep(0.45, 700, 1900), st["SHOT_08"] - 0.22, -25),
        ("tr10_11_tarik_dive", soft_sweep(0.55, 1800, 480), st["SHOT_11"] - 0.27, -21),
        ("tr16_17_campur_lift", soft_sweep(0.50, 550, 1800), st["SHOT_17"] - 0.25, -24),
        ("tr18_19_campur_focus", soft_sweep(0.45, 900, 1600), st["SHOT_19"] - 0.22, -25),
        ("tr20_21_campur_outro", soft_sweep(0.50, 600, 2100), st["SHOT_21"] - 0.25, -24),
    ]

    OUT.mkdir(parents=True, exist_ok=True)
    rows = []

    # Combined Scene SFX stem (ducked bed + crisp spot actions)
    scene_stem = np.zeros(N)
    bed_stem = np.zeros(N)
    for name, sig, at, peak in bed:
        sig = norm(sig, peak)
        write_wav(OUT / f"{name}.wav", sig)
        k = max(0, int(round(at * SR)))
        e = min(k + len(sig), N)
        if e > k:
            bed_stem[k:e] += sig[: e - k]
        rows.append(("sfx_scene_stem", name, round(at, 3), round(len(sig) / SR, 3), peak))
    scene_stem += bed_stem * duck_bed

    for name, sig, at, peak in scene_spot:
        sig = norm(sig, peak)
        write_wav(OUT / f"{name}.wav", sig)
        k = max(0, int(round(at * SR)))
        e = min(k + len(sig), N)
        if e > k:
            scene_stem[k:e] += sig[: e - k]
        rows.append(("sfx_scene_stem", name, round(at, 3), round(len(sig) / SR, 3), peak))
    write_wav(OUT / "sfx_scene_stem.wav", scene_stem)

    # Dedicated Transition SFX stem
    tr_stem = np.zeros(N)
    for name, sig, at, peak in transitions:
        sig = norm(sig, peak)
        write_wav(OUT / f"{name}.wav", sig)
        k = max(0, int(round(at * SR)))
        e = min(k + len(sig), N)
        if e > k:
            tr_stem[k:e] += sig[: e - k]
        rows.append(("sfx_transition_stem", name, round(at, 3), round(len(sig) / SR, 3), peak))
    write_wav(OUT / "sfx_transition_stem.wav", tr_stem)

    bgm_ok = build_bgm(active)
    if bgm_ok:
        rows.append(("bgm_calm_ambient", "Calm Ambient (ducked)", 0.0, round(TOTAL, 3), -18))

    (OUT / "sfx_cues.csv").write_text(
        "stem,file,start_seconds,duration_seconds,peak_dbfs\n"
        + "\n".join(",".join(map(str, r)) for r in rows)
        + "\n",
        encoding="utf-8",
    )
    print(f"SFX_READY {len(rows)} cues + scene/transition stems + bgm={bgm_ok} ({TOTAL:.3f}s) -> {OUT}")


if __name__ == "__main__":
    main()
