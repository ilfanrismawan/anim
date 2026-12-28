"""Audio story mukbang 15,0 dtk: SFX (rekaman CC0 + sintesis), ambience desa, BGM waltz orkestra sendiri (168 BPM, 14 birama).
python buat_audio.py -> ../audio/{sfx,ambience,bgm,mix}.wav"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/post"))
from horor import rek, ruang
from kit import N, SR, T, TAU, desir, luruh, noise, pita, rangkai
K = json.loads((D / "kejadian.json").read_text())
Q, DUR = K["Q"], 15.0
n = int(DUR * SR)
OUT = D.parent / "audio"


def bus(cue):
    y = np.zeros((2, n))
    for b, x, g, pan in cue:
        i = int(round(b * Q * SR)); x = N(x)[:n - i] * g
        y[0, i:i + len(x)] += x * np.sqrt(.5 * (1 - pan)) * 1.414; y[1, i:i + len(x)] += x * np.sqrt(.5 * (1 + pan)) * 1.414
    return y


def setrum(d=.18, s=1):
    r = np.random.default_rng(s); t = T(d)
    return N(pita(r.standard_normal(len(t)) * (r.random(len(t)) > .93), 1800, 11000) * np.exp(-t * 14) + .25 * np.sign(np.sin(TAU * 100 * t)) * np.exp(-t * 18))


def gigit(p=1., s=1):      # renyah + plastik patah + percikan
    return rangkai(.6, (0, rek("keripik", 1.48, .42, .002, .12, .82 * p), 1), (0, rek("pukul", .73, .14, .002, .07, 1.5 * p), .55), (.02, rek("keripik", 2.15, .25, .003, .1, .55 * p, 60, 5000), .7), (.03, setrum(.2, s), .35))


kunyah = lambda k, p=1.: rek("keripik", (.8, 2.15, 7.95)[k % 3], .22, .008, .09, .72 * p, 90, 7500)
bip = lambda f, d=.12: np.sin(TAU * f * T(d)) * np.minimum(1, T(d) / .004) * np.exp(-T(d) * 14)
ambil = lambda: rangkai(.25, (0, rek("pukul", .73, .1, .002, .05, 1.8, 250, 9000), 1), (.02, rek("jaket", 5.9, .18, .01, .08, 1.2), .4))


def telan():
    t = T(.22); f = 210 - 120 * (t / .22) ** .6
    return rangkai(.3, (0, np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * t / .22) ** 2, 1), (.03, rek("gelembung", 4.3, .16, .004, .08, .6), .6))


def srup(d):
    t = T(d); x = pita(noise(d), 900, 3000) * (1 - t / d) + pita(noise(d), 1800, 6500) * (t / d)
    return N(x * (.55 + .45 * np.sin(TAU * (17 + 9 * t / d) * t)) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .04)) + .35 * rek("gelembung", 1.5, d, .04, .1, 1.5)


def sendawa(d=.62):
    t = T(d); f = 92 - 26 * t / d + 7 * np.sin(TAU * 11 * t)
    x = np.tanh(3 * np.sin(TAU * np.cumsum(f) / SR)) * (.6 + .4 * np.sign(np.sin(TAU * 31 * t)))
    return N((pita(x, 90, 700) + .5 * pita(x, 900, 2200) + .12 * noise(d)) * np.sin(np.pi * (t / d) ** .6) ** .7)


cue, pj = [], []
for k, b in enumerate(K["gigit"]):
    cue.append((b, gigit(1 - .05 * k, k), .95, 0))
for a, z in ((1.1, 3.1), (4.4, 5.8), (7.6, 8.5), (12.5, 14.8), (26.35, 26.9)):          # kunyahan mengikuti rahang (1,5 / ketukan)
    cue += [(a + i / 1.5, kunyah(i), .40, .15 * (-1) ** i) for i in range(int((z - a) * 1.5) + 1)]
cue += [(6.55, desir(.18, 300, 1500), .20, 0), (K["telan"], gigit(.8, 5), .9, 0), (8.85, telan(), .6, 0), (9.9, ambil(), .45, -.4)]
for a, z in K["srup"]:
    cue += [(a, srup((z - a) * Q), .34, -.1), (z, rangkai(.16, (0, rek("gelembung", 4.3, .12, .002, .07, 1.7), 1), (0, rek("koin", 7.36, .1, .001, .06, 1.5), .35)), .5, 0)]
for k, b in enumerate(K["kalap"]):
    cue += [(b - .95, ambil(), .38, (-.45, .45)[k % 2]), (b, gigit(.9 + .06 * k, 10 + k), .80 + .04 * k, 0)]
cue += [(27.0, rek("ngorok", 8.65, .8, .08, .3, .7), .32, 0)]                             # perut keroncongan
cue += [(b, rangkai(.35, (0, bip(660 * 2 ** (i * 3 / 12), .25), 1), (0, rek("saklar", .22, .08), .4)), .42, 0) for i, b in enumerate(K["led"])]
s = K["sendawa"]
cue += [(s, sendawa(), .85, 0), *((s + .1 + .17 * i, setrum(.16, 30 + i), .40, .3 * (-1) ** i) for i in range(6))]
for i, (P, b) in enumerate(K["colok"].items()):
    pn = (-.35, .35)[i]
    cue += [(b - .05, rangkai(.3, (0, rek("saklar", .78, .14, nada_=.8), 1), (.0, rek("pukul", .73, .1, .002, .05, 1.7), .6), (.03, setrum(.12, 50 + i), .4)), .75, pn * .4),
            (b + 1.3, rangkai(.55, (0, rek("koin", 10.28, .3, .001, .18, 1.2), .8), (.14, rek("koin", 10.28, .38, .001, .22, 1.6), .8)), .50, pn)]
cue += [(35.0, rek("dengung_listrik", 0, 2.2, .3, .5, .9), .16, 0)]
cue += [(b, rangkai(.25, (0, bip(f, .2), 1)), .34, 0) for b, f in zip(K["habis"], (785, 660, 523))]
cue += [(38.7 + .8 * j, rek("alarm", 1.08, .10, .004, .03, .7), .22, 0) for j in range(1, 4)]
t = T(.95); f = 330 * 2 ** (-1.6 * t / .95)                                                # Abel mati daya
cue += [(39.2, pita(np.sin(TAU * np.cumsum(f) / SR) + .4 * np.sin(2 * TAU * np.cumsum(f) / SR), 60, 3000) * np.minimum(1, t / .02) * (1 - t / .95) ** .7, .30, 0)]
SFX = bus(cue)

bersih = lambda x: x * np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.12 * SR)))
L = lambda *a, **k: rek(*a, **k)
srg = bersih(L("serangga", 0, 15, .05, .1, 1., 1500, 12000)); ang = bersih(L("angin", 40.6, 15, .05, .1, 1., 90, 4000))
AMB = np.stack([.5 * srg + .6 * ang, .5 * np.roll(srg, SR // 3) + .6 * np.roll(ang, SR // 2)])
AMB += bus([(8.2, ruang(rek("ayam_jago", 0, 2.4, .02, .4), 1.6, .5), .5, -.6), (29.6, ruang(rek("ayam_jago", 0, 1.6, .02, .4, 1.12), 1.6, .6), .3, .6)])

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(D.parents[2] / "Assets/bgm/waltz_orkestra_v7.wav"), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
w = np.frombuffer(raw, "<f4").reshape(-1, 2).T.astype(float)
bar = 3 * Q
e = [np.sqrt((w[:, int(i * bar * SR):int((i + 1) * bar * SR)] ** 2).mean()) for i in range(int(w.shape[1] / SR / bar))]
print("energi per birama:", " ".join(f"{x:.2f}" for x in e), "| panjang", round(w.shape[1] / SR, 2))
m = int(sys.argv[1]) if len(sys.argv) > 1 else 8
a = int(m * bar * SR)
BGM = w[:, a:a + n].copy()
BGM *= np.minimum(1, np.arange(n) / (.004 * SR)) * np.clip((n - np.arange(n)) / (.45 * SR), 0, 1)


def rms(x, th=.02):
    v = np.sqrt((x ** 2).mean(0)); v = v[v > th * v.max()]
    return np.sqrt((v ** 2).mean())


SFX *= .92 / np.abs(SFX).max(); BGM *= .085 / rms(BGM); AMB *= .022 / rms(AMB)
env = np.abs(SFX).max(0); h = int(.02 * SR); env = np.convolve(env, np.ones(h) / h, "same"); rl = np.exp(-1 / (.16 * SR)); v = 0.; hal = np.empty(n)
for i in range(n):
    v = max(env[i], v * rl); hal[i] = v
BGM *= 1 - .45 * np.clip(hal / .22, 0, 1)                                                 # musik turun sedikit saat gigitan
mix = SFX + BGM + AMB
mix = np.tanh(mix * 1.15) / np.tanh(1.15) if np.abs(mix).max() > .95 else mix
mix *= .79 / np.abs(mix).max()
for nm, x in (("sfx", SFX), ("ambience", AMB), ("bgm", BGM), ("mix", mix)):
    with wave.open(str(OUT / f"{nm}.wav"), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1).T * 32767).astype("<i2").tobytes())
    print(nm, "puncak", round(np.abs(x).max(), 2), "dB rms", round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), "dtk", x.shape[1] / SR)
