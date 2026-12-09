"""Render ONE verified shot at 1080x1920 60fps Eevee (32 samples), encode single-shot MP4 via FFmpeg,
and update the CapCut handoff gate. Never concatenates shots.
Usage: python scripts/render_shot.py SHOT_01 [--force]
"""
import argparse
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL_SCRIPTS = ROOT.parent / ".agents" / "skills" / "educational-3d-director" / "scripts"
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
PLAN = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}


def run(cmd):
    print("RUN:", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(r.returncode)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("shot_id", choices=list(SHOTS.keys()))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    sid = args.shot_id
    s = SHOTS[sid]
    n = s["end_frame"] - s["start_frame"] + 1
    fps = int(PLAN["fps"])

    status_file = ROOT / "postproduction" / "shot_status.json"
    plan_file = ROOT / "shot_plan.json"

    # 1) Enforce CapCut gate before rendering next shot
    run([
        sys.executable,
        str(SKILL_SCRIPTS / "capcut_shot_gate.py"),
        "--plan", str(plan_file),
        "--status-file", str(status_file),
        "--shot", sid,
        "--action", "can-render-next",
    ])

    blend = ROOT / "scenes" / f"shot_{sid}.blend"
    frames_dir = ROOT / "renders" / "frames" / sid
    frames_dir.mkdir(parents=True, exist_ok=True)
    mp4_out = ROOT / "renders" / "final" / f"{sid}.mp4"
    mp4_out.parent.mkdir(parents=True, exist_ok=True)

    # 2) Mark CLEAN_RENDER_QA_PASSED=True only if zero FONT/text overlays exist, then render with skill render_frames.py
    qa_expr = (
        "import bpy; "
        "fonts=[o.name for o in bpy.data.objects if o.type=='FONT']; "
        "assert not fonts, f'Unexpected FONT objects: {fonts}'; "
        "bpy.context.scene['CLEAN_RENDER_QA_PASSED']=True; "
        "bpy.ops.wm.save_mainfile()"
    )
    run([BLENDER, "-b", str(blend), "--python-exit-code", "1", "--python-expr", qa_expr])

    rf_cmd = [
        BLENDER, "-b", str(blend), "--python-exit-code", "1",
        "-P", str(SKILL_SCRIPTS / "render_frames.py"), "--",
        "--out", str(frames_dir),
        "--start", "1",
        "--end", str(n),
        "--preset", "final",
    ]
    if args.force:
        rf_cmd.append("--force")
    run(rf_cmd)

    # 3) Encode this single shot MP4 at 60 fps
    run([
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-r", str(fps),
        str(mp4_out),
    ])

    # 4) Refresh CapCut handoff CSV/MD with clip path & word captions
    run([
        sys.executable,
        str(SKILL_SCRIPTS / "build_postproduction.py"),
        "--shots", str(plan_file),
        "--word-captions", str(ROOT / "postproduction" / "vo_alignment" / "word_captions.json"),
        "--output", str(ROOT / "postproduction"),
        "--ready-shot", sid,
        "--clip", str(mp4_out),
    ])

    # 5) Verify MP4 dimensions & FPS and register WAITING_FOR_CAPCUT_IMPORT (keep final status)
    run([
        sys.executable,
        str(SKILL_SCRIPTS / "capcut_shot_gate.py"),
        "--plan", str(plan_file),
        "--status-file", str(status_file),
        "--shot", sid,
        "--action", "clip-ready",
        "--clip", str(mp4_out),
    ])
    print(f"DONE {sid}: {n} frames -> {mp4_out} (WAITING_FOR_CAPCUT_IMPORT)")


if __name__ == "__main__":
    main()
