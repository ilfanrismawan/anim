"""Process SHOT_10 once render completes: QA, encode MP4, verify with ffprobe, and stage shot 11."""
import sys, subprocess
from pathlib import Path

ROOT = Path("D:/Anim/video/iphone-satellite-sos")
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"

def run(cmd):
    print("RUN:", " ".join(cmd) if isinstance(cmd, list) else cmd)
    res = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True)
    if res.returncode != 0:
        print("ERROR stderr:", res.stderr[-500:])
        raise RuntimeError(f"Command failed with code {res.returncode}")
    return res.stdout

frames_dir = ROOT / "renders" / "frames" / "SHOT_10"
qa_script = ROOT / "scripts" / "qa_shot.py"
print("Running QA for SHOT_10...")
run([sys.executable, str(qa_script), str(frames_dir), "210"])

mp4_path = ROOT / "renders" / "shots" / "SHOT_10.mp4"
print(f"Encoding SHOT_10.mp4 at 60 fps -> {mp4_path}...")
enc_cmd = [
    "ffmpeg", "-y", "-framerate", "60",
    "-i", str(frames_dir / "%04d.png"),
    "-c:v", "libx264", "-crf", "16", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-an", str(mp4_path)
]
run(enc_cmd)

probe_out = run(["ffprobe", "-v", "error", "-show_entries", "stream=r_frame_rate,nb_frames,duration", "-of", "csv=p=0", str(mp4_path)])
print(f"VERIFIED SHOT_10.mp4: {probe_out.strip()}")

# Stage SHOT_11
print("Staging SHOT_11...")
run([BLENDER, "-b", "--python", str(ROOT / "scripts" / "stage_shot_11.py")])
print("SHOT_10 PROCESSING AND SHOT_11 STAGING COMPLETE!")
