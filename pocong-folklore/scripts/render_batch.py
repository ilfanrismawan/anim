"""Batch render SHOT_02..SHOT_19 without CapCut gate (user-authorized batch mode).
For each shot: QA check → Eevee PNG sequence → FFmpeg MP4 → update shot_status.json.
Usage: python scripts/render_batch.py [--start SHOT_02] [--force]
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL_SCRIPTS = ROOT.parent / ".agents" / "skills" / "educational-3d-director" / "scripts"
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
PLAN = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
FPS = int(PLAN["fps"])
STATUS_FILE = ROOT / "postproduction" / "shot_status.json"
PLAN_FILE = ROOT / "shot_plan.json"

ALL_IDS = [s["id"] for s in PLAN["shots"]]


def run(cmd, label=""):
    print(f"\n{'='*60}", flush=True)
    print(f"RUN ({label}): {' '.join(str(c) for c in cmd)}", flush=True)
    print(f"{'='*60}", flush=True)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"ERROR: {label} exited with code {r.returncode}", flush=True)
        return False
    return True


def render_shot(sid, force=False):
    s = SHOTS[sid]
    n = s["end_frame"] - s["start_frame"] + 1
    blend = ROOT / "scenes" / f"shot_{sid}.blend"
    frames_dir = ROOT / "renders" / "frames" / sid
    frames_dir.mkdir(parents=True, exist_ok=True)
    mp4_out = ROOT / "renders" / "final" / f"{sid}.mp4"
    mp4_out.parent.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    print(f"\n{'#'*60}", flush=True)
    print(f"# BATCH RENDER: {sid} ({n} frames @ {FPS} fps)", flush=True)
    print(f"{'#'*60}", flush=True)

    # 1) QA check: no FONT objects → set CLEAN_RENDER_QA_PASSED=True
    qa_expr = (
        "import bpy; "
        "fonts=[o.name for o in bpy.data.objects if o.type=='FONT']; "
        "assert not fonts, f'Unexpected FONT objects: {fonts}'; "
        "bpy.context.scene['CLEAN_RENDER_QA_PASSED']=True; "
        "bpy.ops.wm.save_mainfile()"
    )
    if not run([BLENDER, "-b", str(blend), "--python-exit-code", "1", "--python-expr", qa_expr],
               f"{sid} QA check"):
        return False

    # 2) Render PNG sequence via skill render_frames.py
    rf_cmd = [
        BLENDER, "-b", str(blend), "--python-exit-code", "1",
        "-P", str(SKILL_SCRIPTS / "render_frames.py"), "--",
        "--out", str(frames_dir),
        "--start", "1",
        "--end", str(n),
        "--preset", "final",
    ]
    if force:
        rf_cmd.append("--force")
    if not run(rf_cmd, f"{sid} Eevee render"):
        return False

    # 3) Encode MP4
    if not run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(mp4_out),
    ], f"{sid} FFmpeg encode"):
        return False

    # 4) Build postproduction handoff
    run([
        sys.executable,
        str(SKILL_SCRIPTS / "build_postproduction.py"),
        "--shots", str(PLAN_FILE),
        "--word-captions", str(ROOT / "postproduction" / "vo_alignment" / "word_captions.json"),
        "--output", str(ROOT / "postproduction"),
        "--ready-shot", sid,
        "--clip", str(mp4_out),
    ], f"{sid} postproduction handoff")

    # 5) Verify MP4 and update status
    run([
        sys.executable,
        str(SKILL_SCRIPTS / "capcut_shot_gate.py"),
        "--plan", str(PLAN_FILE),
        "--status-file", str(STATUS_FILE),
        "--shot", sid,
        "--action", "clip-ready",
        "--clip", str(mp4_out),
    ], f"{sid} clip-ready gate")

    elapsed = time.time() - t0
    print(f"\nDONE {sid}: {n} frames -> {mp4_out} in {elapsed/60:.1f} min", flush=True)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", default="SHOT_02", help="First shot to render (default: SHOT_02)")
    ap.add_argument("--force", action="store_true", help="Overwrite existing frames")
    args = ap.parse_args()

    start_idx = ALL_IDS.index(args.start)
    todo = ALL_IDS[start_idx:]

    total_t0 = time.time()
    results = {}

    print(f"\n{'*'*60}", flush=True)
    print(f"* BATCH RENDER: {len(todo)} shots starting from {args.start}", flush=True)
    total_frames = sum(SHOTS[s]["end_frame"] - SHOTS[s]["start_frame"] + 1 for s in todo)
    print(f"* Total frames: {total_frames} @ {FPS} fps", flush=True)
    print(f"{'*'*60}\n", flush=True)

    for sid in todo:
        # Skip if MP4 already exists and not forcing
        mp4_path = ROOT / "renders" / "final" / f"{sid}.mp4"
        if mp4_path.exists() and not args.force:
            print(f"\nSKIP {sid}: {mp4_path} already exists (use --force to re-render)", flush=True)
            results[sid] = "SKIPPED"
            continue

        ok = render_shot(sid, force=args.force)
        results[sid] = "OK" if ok else "FAILED"
        if not ok:
            print(f"\nWARNING: {sid} failed, continuing to next shot...", flush=True)

    total_elapsed = time.time() - total_t0
    print(f"\n{'*'*60}", flush=True)
    print(f"* BATCH COMPLETE in {total_elapsed/60:.1f} min ({total_elapsed/3600:.1f} hr)", flush=True)
    print(f"* Results:", flush=True)
    for sid, status in results.items():
        print(f"*   {sid}: {status}", flush=True)
    failed = [s for s, st in results.items() if st == "FAILED"]
    if failed:
        print(f"* FAILED shots: {', '.join(failed)}", flush=True)
        sys.exit(1)
    print(f"{'*'*60}", flush=True)


if __name__ == "__main__":
    main()
