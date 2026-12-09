"""Render ONE verified Eevee shot to PNG sequence + single-shot 60fps MP4 + FFprobe QA,
then prepare CapCut handoff via build_postproduction.py and STOP at the per-shot CapCut gate.
Usage: python render_shot.py SHOT_01 [--samples 32] [--res-pct 100]
"""
import argparse
import json
import pathlib
import subprocess
import sys

PROJ = pathlib.Path(__file__).resolve().parents[1]
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
SKILL_SCRIPTS = pathlib.Path(r"d:\Anim\.agents\skills\educational-3d-director\scripts")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot_id")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--res-pct", type=int, default=100)
    args = ap.parse_args()

    sid = args.shot_id
    blend = PROJ / "scenes" / "shots" / f"{sid}.blend"
    if not blend.is_file():
        raise SystemExit(f"Missing shot scene: {blend}")

    frames_dir = PROJ / "renders" / "frames" / sid
    frames_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = PROJ / "renders" / f"{sid}.mp4"

    expr = (
        "import bpy, sys; "
        "sc=bpy.context.scene; "
        f"sc.eevee.taa_render_samples={args.samples}; "
        f"sc.render.resolution_percentage={args.res_pct}; "
        "sc.render.filepath=sys.argv[-1]; "
        "bpy.ops.render.render(animation=True)"
    )
    pattern = str(frames_dir / f"{sid}_####.png")
    print(f"Rendering {sid} ({blend.name}) -> {frames_dir}")
    r = subprocess.run([BLENDER, "-b", "-y", str(blend), "--python-expr", expr, "--", pattern], check=False)
    if r.returncode != 0:
        raise SystemExit(f"Blender render failed for {sid}")

    pngs = sorted(frames_dir.glob(f"{sid}_*.png"))
    if not pngs:
        raise SystemExit("No rendered PNG frames found")

    ff_cmd = [
        "ffmpeg", "-y", "-framerate", "60", "-start_number", "1",
        "-i", str(frames_dir / f"{sid}_%04d.png"),
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-r", "60", str(out_mp4),
    ]
    subprocess.run(ff_cmd, check=True)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
         "-show_entries", "format=duration,size", "-of", "json", str(out_mp4)],
        capture_output=True, text=True, check=True,
    )
    print("FFPROBE", probe.stdout.strip())

    subprocess.run([
        sys.executable, str(SKILL_SCRIPTS / "build_postproduction.py"),
        "--shots", str(PROJ / "shot_plan.json"),
        "--word-captions", str(PROJ / "postproduction" / "vo_alignment" / "word_captions.json"),
        "--output", str(PROJ / "postproduction"),
        "--ready-shot", sid,
        "--clip", str(out_mp4),
    ], check=True)


if __name__ == "__main__":
    main()
