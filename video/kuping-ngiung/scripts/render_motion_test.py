"""Render 5-frame motion contact strips (0%, 25%, 50%, 75%, 100%) and a fast 60fps motion-test MP4
for representative shots (S02, S05, S10, S13, S15, S19) to verify character & camera motion.
"""
import pathlib
import subprocess
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
SCENES_DIR = ROOT / "scenes"
QA_DIR = ROOT / "qa"
TMP_DIR = QA_DIR / "tmp_motion"
TMP_DIR.mkdir(parents=True, exist_ok=True)

TEST_SHOTS = ["S02", "S05", "S10", "S13", "S15", "S19"]


def main():
    # Clean old temp PNGs
    for p in TMP_DIR.glob("*.png"):
        p.unlink()

    # 1. 5-frame contact strips (0%, 25%, 50%, 75%, 100%) for each test shot
    for sid in TEST_SHOTS:
        bpy.ops.wm.open_mainfile(filepath=str(SCENES_DIR / f"shot_{sid}.blend"))
        sc = bpy.context.scene
        sc.render.resolution_percentage = 35
        sc.eevee.taa_render_samples = 6
        sf, ef = sc.frame_start, sc.frame_end
        frames = [sf, sf + (ef - sf) // 4, (sf + ef) // 2, sf + 3 * (ef - sf) // 4, ef]
        strip_inputs = []
        for idx, f in enumerate(frames):
            sc.frame_set(f)
            out_p = TMP_DIR / f"{sid}_k{idx}.png"
            sc.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            strip_inputs.extend(["-i", str(out_p)])

        strip_out = QA_DIR / f"motion_5f_{sid}.png"
        subprocess.run(
            ["ffmpeg", "-y", *strip_inputs, "-filter_complex", "hstack=inputs=5", str(strip_out)],
            check=True,
            capture_output=True,
        )
        print(f"Saved 5-frame motion strip: {strip_out.name}")

    # 2. Fast 60fps motion test MP4 for S02 + S05 (combined 5.17s @ 60fps)
    mp4_dir = TMP_DIR / "seq"
    mp4_dir.mkdir(exist_ok=True)
    for p in mp4_dir.glob("*.png"):
        p.unlink()

    seq_idx = 1
    for sid in ["S02", "S05"]:
        bpy.ops.wm.open_mainfile(filepath=str(SCENES_DIR / f"shot_{sid}.blend"))
        sc = bpy.context.scene
        sc.render.resolution_percentage = 35
        sc.eevee.taa_render_samples = 4
        for f in range(sc.frame_start, sc.frame_end + 1, 2):  # 2-frame step -> fast preview, encoded at 30fps
            sc.frame_set(f)
            sc.render.filepath = str(mp4_dir / f"f_{seq_idx:04d}.png")
            bpy.ops.render.render(write_still=True)
            seq_idx += 1

    mp4_out = QA_DIR / "motion_test_S02_S05.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "30",
            "-i", str(mp4_dir / "f_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-movflags", "+faststart",
            str(mp4_out),
        ],
        check=True,
        capture_output=True,
    )
    print(f"Saved motion test video: {mp4_out.name} ({seq_idx - 1} frames)")


if __name__ == "__main__":
    main()
