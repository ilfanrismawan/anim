"""Synthesize original SFX for "Kenapa Holder Motor Bisa Merusak Kamera iPhone" (numpy only, no samples).

Follows the scene_sfx / transition_sfx cues in shot_plan_60fps.json. Outputs (sfx/):
  - one WAV per element (for manual tweaking in CapCut)
  - sfx_bed_stem.wav  : ambience + engine/vibration beds, auto-ducked under the VO
  - sfx_spot_stem.wav : clicks, shutter, soft sweeps, single clap
Both stems are 81.5 s and start at 0, so they drop into CapCut at 0 like the VO.
Levels are deliberately low; the VO stays dominant. Audio repetition is not a frequency measurement.
"""
import json, subprocess, wave
from pathlib import Path
import numpy as np

SR = 48000
HERE = Path(__file__).parent
OUT = HERE / 'sfx'
PLAN = Path('D:/Anim/arsip/productions/holder_motor_production_v001/shot_plan_60fps.json')
VO = Path('D:/Anim/Voice Over Holder Motor Bisa Merusak Kamera iPhone.mp3')
RNG = np.random.default_rng(20261118)
TOTAL = 81.5
N = int(TOTAL * SR)


def t_axis(d): return np.arange(int(d * SR)) / SR
def edecay(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def norm(x, db): return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)


def fade(x, a=.01, b=.05):
    e = np.ones(len(x)); na, nb = int(a * SR), int(b * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] = np.minimum(e[-nb:], np.linspace(1, 0, nb))
    return x * e


def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * ((f > lo) & (f < hi)), len(x))


def pink(d):
    n = int(d * SR); X = np.fft.rfft(RNG.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    return np.fft.irfft(X / np.sqrt(f), n)


# ---------- sound designs ----------
def street_ambience(d):
    x = lowpass(pink(d), 900) + .15 * bandpass(pink(d), 1500, 4000)
    return fade(x, .8, 1.2)


def click(f=2600, body=700):
    t = t_axis(.12); n = len(t)
    hi = np.convolve(RNG.standard_normal(n) * edecay(n, .004), [1, -.95], 'same')
    return fade(.6 * hi + .4 * np.sin(2 * np.pi * f * t) * edecay(n, .008) + .5 * np.sin(2 * np.pi * body * t) * edecay(n, .025), .001, .02)


def camera_click():
    a = click(3200, 900); b = .7 * click(2400, 600)
    out = np.zeros(int(.25 * SR)); out[:len(a)] += a; k = int(.07 * SR); out[k:k + len(b)] += b
    return out


def shutter():
    s = bandpass(RNG.standard_normal(int(.18 * SR)), 1500, 7000) * edecay(int(.18 * SR), .03)
    out = np.zeros(int(.35 * SR)); out[:len(s)] += s; k = int(.09 * SR); out[k:k + len(s)] += .8 * s
    return fade(out, .001, .05)


def soft_sweep(d=.7, f0=500, f1=2500):
    n = int(d * SR); x = RNG.standard_normal(n); out = np.zeros(n); blk, hop = 2048, 512
    xs = np.pad(x, (0, blk)); o = np.zeros(n + blk); w = np.hanning(blk); fr = np.fft.rfftfreq(blk, 1 / SR)
    for s in range(0, n, hop):
        fc = f0 * (f1 / f0) ** (s / n); m = np.exp(-.5 * ((fr - fc) / (fc / 3)) ** 2)
        o[s:s + blk] += np.fft.irfft(np.fft.rfft(xs[s:s + blk] * w) * m, blk) * w
    out = o[:n] * np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return fade(out)


def friction(d=.6):
    x = bandpass(RNG.standard_normal(int(d * SR)), 800, 5000)
    return fade(x * np.sin(np.linspace(0, np.pi, len(x))) ** 2)


def vibration(d, f_am=7.5, base=48, smooth=True):
    t = t_axis(d)
    hum = np.sin(2 * np.pi * base * t) + .5 * np.sin(2 * np.pi * 2 * base * t) + .25 * np.sin(2 * np.pi * 3 * base * t)
    rumble = lowpass(RNG.standard_normal(len(t)), 160)
    am = .55 + .45 * np.sin(2 * np.pi * f_am * t)
    return fade((hum + 1.5 * rumble / (np.max(np.abs(rumble)) + 1e-9)) * am, .4, .6)


def engine_idle(d, rpm=1300, twin=False, cutoff=(500, 500)):
    """Pulse train of combustion 'thumps' (four-stroke: one firing per 2 revs per cylinder)."""
    n = int(d * SR); out = np.zeros(n)
    per = 2 * 60 / rpm
    thump = np.sin(2 * np.pi * 70 * t_axis(.09)) * edecay(int(.09 * SR), .025) + .4 * lowpass(RNG.standard_normal(int(.09 * SR)), 600) * edecay(int(.09 * SR), .02)
    times = []
    tt = 0.0
    while tt < d:
        times.append(tt)
        if twin: times.append(tt + per * .315)          # uneven V-twin lope
        tt += per * (1 + .03 * RNG.standard_normal())
    for ti in times:
        k = int(ti * SR)
        if k < n:
            g = .8 + .2 * RNG.random(); seg = thump[:n - k] * g; out[k:k + len(seg)] += seg
    # timbre change along the shot (low-pass cut-off sweeps)
    blocks = np.array_split(np.arange(n), 8); res = np.zeros(n)
    for i, b in enumerate(blocks):
        fc = cutoff[0] + (cutoff[1] - cutoff[0]) * i / 7
        lo, hi = max(b[0] - 2048, 0), min(b[-1] + 2048, n)
        res[b] = lowpass(out[lo:hi], fc)[b[0] - lo:b[0] - lo + len(b)]
    return fade(res + .2 * lowpass(pink(d), 120), .5, .8)


def clap():
    n = int(.25 * SR); x = bandpass(RNG.standard_normal(n), 700, 6000)
    e = edecay(n, .018); e[:int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR))
    burst = x * e
    out = np.zeros(int(.5 * SR)); out[:n] += burst
    room = lowpass(RNG.standard_normal(len(out)), 3000) * edecay(len(out), .09) * .15
    return fade(out + room, .0005, .08)


# ---------- timeline ----------
def main():
    shots = {s['id']: s for s in json.loads(PLAN.read_text(encoding='utf-8'))['shots']}
    st = {k: float(v['start_seconds']) for k, v in shots.items()}
    en = {k: float(v['end_seconds_exclusive']) for k, v in shots.items()}
    clap_at = (4799 - 1 + 22) / 60                     # palm contact frame in SHOT_22

    # (name, signal, start_s, peak_dB)
    bed = [
        ('bed01_street_ambience', street_ambience(st['SHOT_06'] + .6), 0.0, -30),
        ('bed05_soft_mech_vibration', vibration(st['SHOT_06'] - st['SHOT_05'] + .6), st['SHOT_05'], -30),
        ('bed12_engine_idle_pulse', engine_idle(en['SHOT_12'] - st['SHOT_12'] + .4, 1300, False, (420, 420)), st['SHOT_12'], -24),
        ('bed13_engine_path_timbre', engine_idle(en['SHOT_13'] - st['SHOT_13'] + .4, 1300, False, (420, 900)), st['SHOT_13'], -25),
        ('bed14_repeated_vibration', vibration(en['SHOT_14'] - st['SHOT_14'] + .3, 7.5, 50), st['SHOT_14'], -27),
        ('bed15_low_vibration_fading', vibration(en['SHOT_15'] - st['SHOT_15'], 7.5, 46) * np.linspace(1, .2, int((en['SHOT_15'] - st['SHOT_15']) * SR)), st['SHOT_15'], -29),
        ('bed17_big_engine_idle', engine_idle(en['SHOT_17'] - st['SHOT_17'] + .3, 1000, True, (380, 520)), st['SHOT_17'], -23),
        ('bed18_neutral_ambience', street_ambience(en['SHOT_18'] - st['SHOT_18'] + .3), st['SHOT_18'], -32),
        ('bed19_low_stable_vibration', vibration(en['SHOT_19'] - st['SHOT_19'] + .3, 7.5, 50), st['SHOT_19'], -29),
        ('bed20_ambience_dims', street_ambience(en['SHOT_20'] - st['SHOT_20']) * np.linspace(1, .15, int((en['SHOT_20'] - st['SHOT_20']) * SR)), st['SHOT_20'], -33),
        ('bed21_vibration_fades', vibration(en['SHOT_21'] - st['SHOT_21'], 7.5, 46) * np.linspace(.8, 0, int((en['SHOT_21'] - st['SHOT_21']) * SR)), st['SHOT_21'], -31),
    ]
    spot = [
        ('sp01_camera_click', camera_click(), 2.2, -24),
        ('sp03_clamp_click', click(2600, 700), st['SHOT_03'] + 1.6, -22),
        ('sp04_final_clamp_click', click(2300, 600), st['SHOT_04'] + .5, -21),
        ('sp06_macro_whoosh', soft_sweep(.8, 400, 2200), st['SHOT_06'] - .45, -25),
        ('sp07_air_sweep', soft_sweep(.6, 900, 2600), st['SHOT_07'] + .2, -32),
        ('sp09_hand_friction', friction(.7), st['SHOT_09'] + .4, -31),
        ('sp10_analogy_sweep', soft_sweep(.7, 1800, 600), st['SHOT_11'] - .4, -28),
        ('sp11_palm_friction', friction(.8), st['SHOT_11'] + .5, -31),
        ('sp16_soft_shutter', shutter(), st['SHOT_16'] + 1.6, -24),
        ('sp21_pullback_sweep', soft_sweep(.6, 2500, 700), st['SHOT_21'] + .6, -31),
        ('sp22_single_clap', clap(), clap_at - .004, -14),
    ]

    # VO envelope for ducking the beds (up to -8 dB while the VO speaks)
    pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(VO), '-f', 'f32le', '-ac', '1', '-ar', str(SR), 'pipe:1'])
    vo = np.frombuffer(pcm, dtype=np.float32)[:N]; vo = np.pad(vo, (0, N - len(vo)))
    win = int(.05 * SR); rms = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, 'same'))
    active = (rms > .02).astype(float)
    sm = int(.25 * SR); active = np.convolve(active, np.ones(sm) / sm, 'same')
    duck = 10 ** (-8 * np.clip(active, 0, 1) / 20)

    OUT.mkdir(exist_ok=True); rows = []
    for stem_name, events, ducked in (('sfx_bed_stem', bed, True), ('sfx_spot_stem', spot, False)):
        stem = np.zeros(N)
        for name, sig, at, peak in events:
            sig = norm(sig, peak); write_wav(OUT / f'{name}.wav', sig)
            k = int(round(at * SR)); e = min(k + len(sig), N); stem[k:e] += sig[:e - k]
            rows.append((stem_name, name, round(at, 3), round(len(sig) / SR, 3), peak))
        if ducked: stem *= duck
        write_wav(OUT / f'{stem_name}.wav', stem)
    (OUT / 'sfx_cues.csv').write_text('stem,file,start_seconds,duration_seconds,peak_dbfs\n' +
                                      '\n'.join(','.join(map(str, r)) for r in rows) + '\n', encoding='utf-8')
    print(f'wrote {len(rows)} SFX + 2 stems ({TOTAL}s) to {OUT}')


def write_wav(path, sig):
    s = np.clip(sig, -1, 1); st = np.stack([s, s], 1)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    main()
