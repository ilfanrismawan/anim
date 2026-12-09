"""QA for motion-test frames: black/near-black frames, sudden brightness jumps (camera entering geometry,
pops), duplicate frames; builds an 8-frame strip per shot and encodes a preview MP4 (preview only, not for CapCut).
Usage: python scripts/analyze_motion_test.py S05 S08 ..."""
import sys, json, pathlib, subprocess
from PIL import Image, ImageStat, ImageChops, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
MT = ROOT / "previews" / "motion"
report = {}
for sid in sys.argv[1:]:
    frames = sorted((MT / sid).glob("f*.png"))
    if not frames:
        report[sid] = {"error": "no frames"}; continue
    lum, flags, prev = [], [], None
    for p in frames:
        im = Image.open(p).convert("L")
        m = ImageStat.Stat(im).mean[0]; lum.append(round(m, 1))
        if m < 6:
            flags.append(f"{p.stem}: near-black (mean {m:.1f})")
        if prev is not None:
            diff = ImageStat.Stat(ImageChops.difference(im, prev)).mean[0]
            if diff < 0.05:
                flags.append(f"{p.stem}: duplicate of previous")
            if abs(m - lum[-2]) > 25:
                flags.append(f"{p.stem}: brightness jump {lum[-2]} -> {m:.1f}")
        prev = im
    idx = [round(i * (len(frames) - 1) / 7) for i in range(8)]
    thumbs = [Image.open(frames[i]).convert("RGB").resize((135, 240)) for i in idx]
    strip = Image.new("RGB", (135 * 8 + 7 * 3, 262), (15, 15, 18)); dr = ImageDraw.Draw(strip)
    for k, (i, t) in enumerate(zip(idx, thumbs)):
        strip.paste(t, (k * 138, 0)); dr.text((k * 138 + 3, 244), frames[i].stem, fill=(220, 220, 220))
    strip.save(MT / f"{sid}_strip.png")
    mp4 = MT / f"{sid}_motiontest.mp4"
    lst = MT / sid / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\nduration {1 / 30:.6f}\n" for p in frames), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "23", str(mp4)], check=True)
    report[sid] = {"frames": len(frames), "lum_min": min(lum), "lum_max": max(lum), "flags": flags,
                   "strip": str(MT / f"{sid}_strip.png"), "mp4": str(mp4)}
(MT / "motion_test_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
for sid, r in report.items():
    print(sid, {k: v for k, v in r.items() if k not in ("strip", "mp4")})
