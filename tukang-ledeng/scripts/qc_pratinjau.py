"""Kedipan (frame beda dari kedua tetangga yang mirip), loncatan, gambar diam, gelap, dan sambungan S37->S01 dari qa/pratinjau."""
import glob, json, numpy as np
from PIL import Image
T = json.load(open("shot_timing.json", encoding="utf8")); A = {}
for s in T:
    n = s["shot"]; f = sorted(glob.glob(f"qa/pratinjau/{n}[0-9]*.jpg")); N = s["frame_end"] - s["frame_start"] + 1; assert len(f) == len(range(1, N + 1, 5)), n
    a = np.stack([np.asarray(Image.open(p).convert("L").resize((90, 160), 4), np.float32) for p in f]); A[n] = (a, f); d = np.abs(np.diff(a, axis=0)).mean((1, 2)); e = np.abs(a[2:] - a[:-2]).mean((1, 2)); k = np.minimum(d[:-1], d[1:]) - e; i = int(k.argmax())
    tanda = [t for t, y in (("KEDIP", k[i] > .4), ("LONCAT", d.max() > 3 * np.median(d) + 4), ("DIAM", (d < .05).mean() > .5), ("GELAP", a.mean() < 20)) if y]
    print(n, f"kedip {k[i]:.2f}@f{(i+1)*5+1} beda-maks {d.max():.1f}@f{(int(d.argmax())+1)*5+1} median {np.median(d):.2f} terang {a.mean():.0f}", *tanda)
x, y = (np.asarray(Image.open(p).convert("RGB"), np.float32) for p in (A["S37"][1][-1], A["S01"][1][0])); print("SAMBUNGAN S37 akhir vs S01 awal:", round(float(np.abs(x - y).mean()), 2), "| pembanding S01 f1 vs f6:", round(float(np.abs(np.asarray(Image.open(A["S01"][1][1]).convert("RGB"), np.float32) - y).mean()), 2))
