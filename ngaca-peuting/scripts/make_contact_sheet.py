"""Build QA contact sheets with FFmpeg only (no PIL): previews/contact_<ID>.png (5 frames + label) and
previews/contact_MASTER_ALL.png. Labels exist ONLY on these QA sheets, never in rendered frames.
Usage: python -I scripts/make_contact_sheet.py"""
import json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
plan = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
src, dst = ROOT / "qa" / "tmp", ROOT / "previews"
dst.mkdir(exist_ok=True)
FONT = r"C\:/Windows/Fonts/arialbd.ttf"
strips, missing = [], []
for s in plan["shots"]:
    frames = [src / f"{s['id']}_p{p:03d}.png" for p in (0, 25, 50, 75, 100)]
    if not all(f.exists() for f in frames):
        missing.append(s["id"]); continue
    out = dst / f"contact_{s['id']}.png"
    label = f"{s['id']}  {s['duration_s']:.2f}s  frames {s['start_frame']}-{s['end_frame']}  0-25-50-75-100 pct".replace(":", r"\:")
    inputs = sum((["-i", str(f)] for f in frames), [])
    fc = ("".join(f"[{i}:v]scale=270:480[v{i}];" for i in range(5)) + "".join(f"[v{i}]" for i in range(5)) +
          f"hstack=5,pad=iw:ih+40:0:40:color=0x16161a,drawtext=fontfile='{FONT}':text='{label}':x=10:y=10:fontsize=20:fontcolor=0xffd278[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[o]", str(out)], check=True)
    strips.append(out)
if strips:
    inputs = sum((["-i", str(p)] for p in strips), [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", f"vstack={len(strips)}" if len(strips) > 1 else "null",
                    str(dst / "contact_MASTER_ALL.png")], check=True)
print("strips:", len(strips), "missing:", missing)
