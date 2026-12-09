#!/usr/bin/env bash
# Rakit video dari shot hasil render Blender.
#
# Pemakaian:
#   bash assemble.sh <BUILD_DIR> --vo <file_vo> [--bgm <file_musik>] [--sfx <sfx_mix.wav>]
#                    [--fonts-dir <dir>] [--clips-only]
#
# BUILD_DIR berisi shots.json, renders/<id>/####.png, out/captions.ass.
# --clips-only : HANYA buat klip MP4 per shot (out/clips/) + out/timeline.json untuk disusun di
#                CapCut (mode utama bila CapCut dipakai). Tanpa flag ini: render final.mp4 penuh
#                via ffmpeg (fallback / preview cepat).
# Butuh: ffmpeg (dengan libass), python3.
set -euo pipefail
B="${1:?BUILD_DIR}"; shift
VO=""; BGM=""; SFX=""; FONTS_DIR=""; CLIPS_ONLY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --vo) VO="$(realpath "$2")"; shift 2;;
    --bgm) BGM="$(realpath "$2")"; shift 2;;
    --sfx) SFX="$(realpath "$2")"; shift 2;;
    --fonts-dir) FONTS_DIR="$(realpath "$2")"; shift 2;;
    --clips-only) CLIPS_ONLY=1; shift;;
    *) echo "argumen tidak dikenal: $1"; exit 1;;
  esac
done
cd "$B"; mkdir -p out/clips

# 1) encode tiap shot -> out/clips/<id>.mp4 sesuai durasi di shots.json ("dur" atau "est_dur")
python3 - <<'PY'
import json, os, subprocess
shots = json.load(open("shots.json", encoding="utf-8"))
t, timeline, lst = 0.0, [], []
for s in shots:
    sid = s["id"].lower(); dur = float(s.get("dur", s.get("est_dur", 3)))
    pngs = sorted(f for f in os.listdir(f"renders/{sid}") if f.endswith(".png"))
    dst = f"out/clips/{sid}.mp4"
    subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",pngs[0].split(".")[0].lstrip("0") or "0",
        "-i",f"renders/{sid}/%04d.png",
        "-vf","scale=1080:1920:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=10",
        "-t",f"{dur:.3f}","-r","30","-c:v","libx264","-preset","veryfast","-crf","14",
        "-pix_fmt","yuv420p",dst], check=True)
    timeline.append({"id": s["id"], "file": os.path.abspath(dst), "start": round(t, 3), "dur": round(dur, 3),
                     "line": s.get("line", ""), "sfx": s.get("sfx", [])})
    lst.append(f"file '{os.path.abspath(dst)}'")
    t += dur
json.dump({"fps": 30, "width": 1080, "height": 1920, "total": round(t, 3), "clips": timeline},
          open("out/timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open("out/list.txt", "w").write("\n".join(lst) + "\n")
print(f"{len(timeline)} klip, total {t:.2f} dtk -> out/clips/, out/timeline.json")
PY
[[ $CLIPS_ONLY == 1 ]] && { echo "OK (clips-only) -> $B/out/clips + timeline.json"; exit 0; }

[[ -n "$VO" ]] || { echo "butuh --vo <file voice over>"; exit 1; }
ffmpeg -y -v error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4

# 2) audio: VO -14 LUFS, BGM di-duck oleh VO, SFX opsional
AIN=(-i "$VO"); FILTER="[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][vosc]"
MIX="[vo]"; N=1; IDX=1
if [[ -n "$BGM" ]]; then
  AIN+=(-stream_loop -1 -i "$BGM")
  FILTER+=";[${IDX}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.25[bg];[bg][vosc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[bgd]"
  MIX+="[bgd]"; N=$((N+1)); IDX=$((IDX+1))
else
  FILTER+=";[vosc]anullsink"
fi
if [[ -n "$SFX" ]]; then
  AIN+=(-i "$SFX")
  FILTER+=";[${IDX}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.8[sfx]"; MIX+="[sfx]"; N=$((N+1))
fi
FILTER+=";${MIX}amix=inputs=${N}:duration=first:normalize=0,alimiter=limit=0.95[a]"
ffmpeg -y -v error "${AIN[@]}" -filter_complex "$FILTER" -map "[a]" -ar 48000 out/audio.wav

# 3) burn caption + encode final
SUB="ass=out/captions.ass"; [[ -n "$FONTS_DIR" ]] && SUB="ass=out/captions.ass:fontsdir=$FONTS_DIR"
ffmpeg -y -v error -i out/video.mp4 -i out/audio.wav -vf "$SUB" \
  -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 18 -profile:v high -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart out/final_ffmpeg.mp4
echo "OK -> $B/out/final_ffmpeg.mp4"
