"""Batch re-render shots 01-06 to native 60 fps, perform QA, and encode MP4."""
import sys, os, subprocess, shutil, json
from pathlib import Path

ROOT = Path("D:/Anim/video/iphone-satellite-sos")
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
SHOTS = [
    ("SHOT_01", 150, "shot_01.blend"),
    ("SHOT_02", 210, "shot_02.blend"),
    ("SHOT_03", 210, "shot_03.blend"),
    ("SHOT_04", 210, "shot_04.blend"),
    ("SHOT_05", 180, "shot_05.blend"),
    ("SHOT_06", 150, "shot_06.blend"),
]

def run(cmd):
    print("RUN:", " ".join(cmd) if isinstance(cmd, list) else cmd)
    res = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True)
    if res.returncode != 0:
        print("ERROR stderr:", res.stderr[-500:])
        raise RuntimeError(f"Command failed with code {res.returncode}")
    return res.stdout

for shot_id, frames, blend in SHOTS:
    print(f"\n==========================================")
    print(f" PROCESSING {shot_id} (60 fps, {frames} frames) ")
    print(f"==========================================")
    
    out_dir = ROOT / "renders" / "frames" / shot_id
    # Clean previous 30fps frames if count doesn't match
    existing_pngs = list(out_dir.glob("*.png"))
    if len(existing_pngs) != frames:
        print(f"Removing old frames ({len(existing_pngs)} found, need {frames})...")
        shutil.rmtree(out_dir, ignore_errors=True)
        out_dir.mkdir(parents=True, exist_ok=True)
        
    blend_path = ROOT / "scenes" / blend
    render_script = ROOT / "scripts" / "render_shot.py"
    log_file = ROOT / "renders" / "frames" / f"{shot_id.lower()}_render.log"
    
    print(f"Rendering {shot_id}...")
    render_cmd = [
        BLENDER, "-b", str(blend_path),
        "--python", str(render_script), "--",
        str(out_dir), "pct=100", "samples=32", "pool=256",
        f"range=1-{frames}", "skip_existing=1"
    ]
    with open(log_file, "w") as lf:
        proc = subprocess.Popen(render_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            lf.write(line)
            if "FRAME" in line or "Saved:" in line:
                print(line.strip())
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError(f"Blender render failed for {shot_id}")
            
    print(f"Running QA for {shot_id}...")
    qa_script = ROOT / "scripts" / "qa_shot.py"
    run([sys.executable, str(qa_script), str(out_dir), str(frames)])
    
    mp4_path = ROOT / "renders" / "shots" / f"{shot_id}.mp4"
    print(f"Encoding MP4 at 60 fps -> {mp4_path}...")
    enc_cmd = [
        "ffmpeg", "-y", "-framerate", "60",
        "-i", str(out_dir / "%04d.png"),
        "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-an", str(mp4_path)
    ]
    run(enc_cmd)
    
    # ffprobe check
    probe_out = run(["ffprobe", "-v", "error", "-show_entries", "stream=r_frame_rate,nb_frames,duration", "-of", "csv=p=0", str(mp4_path)])
    print(f"VERIFIED {shot_id}.mp4: {probe_out.strip()}")

print("\nALL SHOTS (01-06) SUCCESSFULLY RE-RENDERED TO NATIVE 60 FPS!")
