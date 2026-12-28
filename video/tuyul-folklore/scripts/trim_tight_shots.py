"""Trim tiap SHOT_xx.mp4 sesuai postproduction/tight_edit/tight_cut_list.csv.

Hasilnya klip terpisah per shot (TIDAK digabung) di postproduction/tight_edit/clips/,
dinomori urut timeline supaya tinggal dijejer di CapCut. Batas dibulatkan ke frame
60 fps pada timeline global, jadi total durasi pas dengan voice_over_tight.wav.
Plus HOOK_flash.mp4: potongan uang melayang dari SHOT_02 (2,0-3,0 dtk) untuk overlay 0-1 dtk.
"""
import csv
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
TE = ROOT / "postproduction" / "tight_edit"
OUT = TE / "clips"
OUT.mkdir(exist_ok=True)
FPS = 60
TAIL_HOLD = 1.5
ENC = ["-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-an"]

rows = list(csv.DictReader((TE / "tight_cut_list.csv").open(encoding="utf-8-sig")))
for i, r in enumerate(rows, 1):
    t_in, t_out = round(float(r["timeline_in"]) * FPS), round(float(r["timeline_out"]) * FPS)
    n = t_out - t_in
    start = round(float(r["clip_in"]) * FPS)
    vf = f"trim=start_frame={start}:end_frame={start + n},setpts=PTS-STARTPTS"
    if i == len(rows):
        vf += f",tpad=stop_mode=clone:stop_duration={TAIL_HOLD}"
    dst = OUT / f"{i:02d}_{r['shot_id']}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ROOT / "renders" / f"{r['shot_id']}.mp4"),
                    "-vf", vf, "-r", str(FPS), *ENC, str(dst)], check=True)
    print(dst.name, n, "frames")

subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ROOT / "renders" / "SHOT_02.mp4"),
                "-vf", f"trim=start_frame={2 * FPS}:end_frame={3 * FPS},setpts=PTS-STARTPTS",
                "-r", str(FPS), *ENC, str(OUT / "HOOK_flash.mp4")], check=True)
print("HOOK_flash.mp4")
