"""Technical QA of one final PNG sequence: frame count, resolution, blank/black/white frames, sudden jumps.
Usage: python scripts/qa_frames.py SXX EXPECTED_FRAMES   -> prints QA_OK / QA_FAIL and writes renders/final/SXX_qa.json"""
import json
import sys
import pathlib

from PIL import Image, ImageStat

P = pathlib.Path(__file__).resolve().parents[1]
sid, expected = sys.argv[1], int(sys.argv[2])
d = P / "renders" / "final" / sid
fs = sorted(d.glob("f*.png"))
issues, means = [], []
for f in fs:
    im = Image.open(f)
    if im.size != (1080, 1920):
        issues.append(f"{f.name}: size {im.size}")
    m = ImageStat.Stat(im.convert("L").resize((54, 96))).mean[0]
    means.append(m)
    if m < 3 or m > 250:
        issues.append(f"{f.name}: blank-ish mean {m:.1f}")
jumps = [(fs[i].name, round(abs(means[i] - means[i - 1]), 1)) for i in range(1, len(means)) if abs(means[i] - means[i - 1]) > 25]
if len(fs) != expected:
    issues.append(f"frames {len(fs)} != {expected}")
rep = {"shot": sid, "frames": len(fs), "expected": expected, "issues": issues,
       "brightness_jumps_gt25": jumps, "mean_luma_min_max": [round(min(means), 1), round(max(means), 1)] if means else None}
(P / "renders" / "final" / f"{sid}_qa.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("QA_OK" if not issues else "QA_FAIL", json.dumps(rep))
