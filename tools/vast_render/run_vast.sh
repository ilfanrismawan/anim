#!/usr/bin/env bash
# Batch-render Eevee shot scenes for one or more D:\Anim projects on a vast.ai GPU box (Linux).
#
#   bash run_vast.sh /workspace/ngaca-peuting [/workspace/<project-lain> ...]
#
# Each project folder must contain scenes/shot_<ID>.blend or shots/shot_<ID>.blend
# (self-contained: make_bundle.sh packs external textures; settings stored inside).
# Output per project:  renders/final/<ID>/f####.png  +  renders/final/<ID>.mp4  (ONE MP4 PER SHOT)
# Shots are never concatenated here: assembly, VO, subtitles, SFX happen in Editor Video only.
#
# Env options:
#   BLENDER=/path/to/blender   (default: ./blender-<ver>/blender, downloaded if missing)
#   BLENDER_VERSION=5.2.3      (same as the local PC build: Blender 5.2.3 LTS)
#   SHOTS="SHOT_01 proj/S05"   (subset; default all. "proj/ID" picks one project's shot when IDs repeat across projects)
#   UJI=1                      (default: before the batch, render 2 frames of the first job and STOP unless the
#                               GPU renderer is NVIDIA; result in vast_render/.uji = OK/GAGAL + seconds per frame)
#   SAMPLES=<n>                (default: keep the samples stored in each .blend)
#   SCALE=100
#   ENCODE=1                   (0 = PNG only)
#   KEEP_PNG=1                 (0 = delete PNGs after a verified MP4, saves disk/download)
#   CRF=18                     (x264 quality of the MP4s; lower = better)
#   PARALLEL=1                 (N Blender processes on the same GPU; 2 usually raises GPU use, test first)
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BLENDER_VERSION="${BLENDER_VERSION:-5.2.3}"
PARALLEL="${PARALLEL:-1}"; SAMPLES="${SAMPLES:-}"; SCALE="${SCALE:-100}"; ENCODE="${ENCODE:-1}"; KEEP_PNG="${KEEP_PNG:-1}"; CRF="${CRF:-18}"

if [ $# -eq 0 ]; then echo "usage: bash run_vast.sh <project_dir> [...]"; exit 2; fi

# ---- one-time setup -------------------------------------------------------
if ! command -v ffmpeg >/dev/null || ! ldconfig -p | grep -q libEGL.so.1; then
  echo "[setup] installing ffmpeg + GL/EGL runtime libs"
  apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    ffmpeg wget xz-utils libegl1 libgl1 libglu1-mesa libxi6 libxxf86vm1 libxfixes3 libxrender1 \
    libxkbcommon0 libsm6 libice6 libvulkan1 >/dev/null
fi
if [ -z "${BLENDER:-}" ]; then
  MM="${BLENDER_VERSION%.*}"
  DIR="$HERE/blender-${BLENDER_VERSION}-linux-x64"
  if [ ! -x "$DIR/blender" ]; then
    echo "[setup] downloading Blender $BLENDER_VERSION"
    wget -q "https://download.blender.org/release/Blender${MM}/blender-${BLENDER_VERSION}-linux-x64.tar.xz" -O "$HERE/blender.tar.xz" \
      || { echo "download failed: check BLENDER_VERSION on download.blender.org/release/Blender${MM}/"; exit 1; }
    tar -xf "$HERE/blender.tar.xz" -C "$HERE" && rm -f "$HERE/blender.tar.xz"
  fi
  BLENDER="$DIR/blender"
fi
echo "[setup] $("$BLENDER" --version | head -1)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null \
  || echo "[warn] nvidia-smi not found: Eevee will be very slow or fail"
# Eevee needs the NVIDIA *graphics* driver libs inside the container (EGL). If the first frame
# fails with an EGL / 'Unable to open display' error, recreate the instance with
#   -e NVIDIA_DRIVER_CAPABILITIES=all     (see README_VAST.md)

# ---- render ---------------------------------------------------------------
rm -f "$HERE/.all_done" "$HERE/.uji"   # pull_vast.sh (PC) stops once this marker appears
# Disk guard: if free space drops below MIN_FREE_GB, drop PNGs of shots whose MP4 is already verified
MIN_FREE_GB="${MIN_FREE_GB:-15}"
disk_guard() {
  local free; free=$(df -BG --output=avail "$HERE" | tail -1 | tr -dc 0-9)
  if [ "${free:-999}" -lt "$MIN_FREE_GB" ]; then
    echo "[disk] ${free}G free < ${MIN_FREE_GB}G: removing PNGs of verified shots"
    find "$(dirname "$HERE")" -path '*/renders/final/*/.verified' 2>/dev/null \
      | while read -r f; do rm -f "$(dirname "$f")"/f*.png; done
  fi
}
# ---- job list: one line per shot "<project_dir> <blend> <id> <frames|->", project order kept ----
# one-shot project: segments.txt gives "<ID> <blend> <start> <end>", frame ranges of one .blend
JOBS="$HERE/.jobs"; : > "$JOBS"
want() {   # $1 project dir, $2 id: is this job in SHOTS (or SHOTS empty)?
  [ -z "${SHOTS:-}" ] && return 0
  case " $SHOTS " in *" $2 "*|*" $(basename "$1")/$2 "*) return 0;; esac; return 1
}
for PROJ in "$@"; do
  PROJ="$(cd "$PROJ" && pwd)"
  mkdir -p "$PROJ/renders/final"
  if [ -f "$PROJ/segments.txt" ]; then
    nseg=0
    while read -r id bl a b; do
      case "$id" in ""|\#*) continue;; esac
      want "$PROJ" "$id" || continue
      echo "$PROJ $PROJ/$bl $id $a-$b" >> "$JOBS"; nseg=$((nseg+1))
    done < <(tr -d '\r' < "$PROJ/segments.txt")
    echo "=== $(basename "$PROJ"): $nseg segments (one-shot) ===" | tee -a "$PROJ/renders/final/render_log.txt"
    find "$PROJ/renders/final" -maxdepth 1 -name "*.claim" -type d -exec rm -rf {} + 2>/dev/null
    continue
  fi
  SDIR="$PROJ/scenes"; ls "$SDIR"/shot_*.blend >/dev/null 2>&1 || SDIR="$PROJ/shots"
  ids=""; for id in $(ls "$SDIR"/shot_*.blend | sed 's#.*/shot_##; s#\.blend$##'); do want "$PROJ" "$id" && ids="$ids $id"; done
  echo "=== $(basename "$PROJ"): $(echo $ids | wc -w) shots ===" | tee -a "$PROJ/renders/final/render_log.txt"
  for id in $ids; do echo "$PROJ $SDIR/shot_${id}.blend $id -" >> "$JOBS"; done
  find "$PROJ/renders/final" -maxdepth 1 -name "*.claim" -type d -exec rm -rf {} + 2>/dev/null   # stale claims from a crash
done

render_one() {   # $1 project dir, $2 blend, $3 shot id, $4 frames "a-b" or "-", $5 worker no
  local PROJ="$1" blend="$2" id="$3" fr="$4" w="$5"; [ "$fr" = "-" ] && fr=""
  local OUTROOT="$PROJ/renders/final" LOG="$PROJ/renders/final/render_log.txt"
  local out="$OUTROOT/$id" mp4="$OUTROOT/${id}.mp4" t0 rc fs fe n have
  [ -f "$blend" ] || { echo "[skip] missing $blend" | tee -a "$LOG"; return; }
  if [ -f "$mp4" ] && [ -f "$out/.verified" ]; then echo "[done] $id" | tee -a "$LOG"; return; fi
  disk_guard
  mkdir -p "$out"; find "$out" -name 'f*.png' -size 0 -delete      # stale placeholders from a crash
  t0=$(date +%s)
  "$BLENDER" -b "$blend" --python "$HERE/render_shot.py" -- "$out" ${SAMPLES:+--samples "$SAMPLES"} --scale "$SCALE" ${fr:+--frames "$fr"} \
    > "$out/blender.log" 2>&1 < /dev/null      # Blender reads stdin: never let it eat the job list
  rc=$?
  grep -E "SETTINGS|GPU_RENDERER|SHOT_DONE|Error|EGL" "$out/blender.log" | tail -4 | sed "s/^/[w$w] /"
  read -r fs fe n < "$out/.expected_frames" 2>/dev/null || n=-1
  fs="${fs//[^0-9]/}"; n="${n//[^0-9-]/}"                          # tolerate CRLF
  have=$(find "$out" -name 'f*.png' -size +0 | wc -l)
  if [ $rc -ne 0 ] || [ "$have" != "$n" ]; then
    echo "[FAIL] $(basename "$PROJ")/$id rc=$rc frames $have/$n  (see $out/blender.log; rerun to resume)" | tee -a "$LOG"; return
  fi
  echo "[ok] $(basename "$PROJ")/$id $n frames in $(( $(date +%s) - t0 ))s (worker $w)" | tee -a "$LOG"
  if [ "$ENCODE" = "1" ]; then
    ffmpeg -nostdin -v error -y -framerate 60 -start_number "$fs" -i "$out/f%04d.png" \
      -c:v libx264 -pix_fmt yuv420p -crf "$CRF" -r 60 -movflags +faststart "$mp4" \
      && touch "$out/.verified" && echo "[mp4] $mp4" | tee -a "$LOG" \
      || echo "[FAIL] encode $(basename "$PROJ")/$id" | tee -a "$LOG"
    if [ "$KEEP_PNG" = "0" ] && [ -f "$out/.verified" ]; then rm -f "$out"/f*.png; fi
  else
    touch "$out/.verified"
  fi
}

# ---- GPU preflight (UJI=1): 2 frames of the first job, abort the whole batch on a CPU/llvmpipe renderer ----
if [ "${UJI:-1}" = "1" ] && [ -s "$JOBS" ]; then
  read -r UP UB UJID UFR < "$JOBS"; rm -rf "$HERE/_uji"; mkdir -p "$HERE/_uji"
  if [ "$UFR" = "-" ]; then UA=$("$BLENDER" -b "$UB" --python-expr "import bpy;print('FS',bpy.context.scene.frame_start)" 2>/dev/null | awk '/^FS/{print $2}'); else UA="${UFR%-*}"; fi
  t0=$(date +%s)
  "$BLENDER" -b "$UB" --python "$HERE/render_shot.py" -- "$HERE/_uji" --scale "$SCALE" --frames "$UA-$((UA+1))" > "$HERE/_uji/blender.log" 2>&1 < /dev/null
  gr=$(grep -m1 GPU_RENDERER "$HERE/_uji/blender.log"); np=$(find "$HERE/_uji" -name 'f*.png' -size +0 | wc -l)
  if [ "$np" != "2" ] || ! grep -qi nvidia <<<"$gr"; then
    echo "GAGAL $gr png=$np" > "$HERE/.uji"; echo "[UJI GAGAL] $gr, png $np/2: batch dibatalkan (lihat $HERE/_uji/blender.log)"; exit 3
  fi
  echo "OK $(( ($(date +%s)-t0) / 2 )) dtk/frame (termasuk buka scene) | $gr" > "$HERE/.uji"; echo "[UJI OK] $(cat "$HERE/.uji")"
  rm -f "$HERE/_uji"/f*.png
fi

# ---- workers: PARALLEL Blender processes share the GPU; each claims the next free shot ----
# (claim = atomic mkdir, so two workers never render the same shot)
worker() {
  local w="$1" PROJ blend id fr
  while read -r PROJ blend id fr; do
    mkdir "$PROJ/renders/final/$id.claim" 2>/dev/null || continue
    render_one "$PROJ" "$blend" "$id" "$fr" "$w"
  done < "$JOBS"
}
for w in $(seq 1 "$PARALLEL"); do worker "$w" & sleep 2; done
wait
for PROJ in "$@"; do rm -rf "$(cd "$PROJ" && pwd)"/renders/final/*.claim; done

# summary for the editor handoff: duration/frames of every MP4 (never joined)
for PROJ in "$@"; do
  OUTROOT="$(cd "$PROJ" && pwd)/renders/final"
  if command -v ffprobe >/dev/null; then
    for m in "$OUTROOT"/*.mp4; do
      [ -f "$m" ] && echo "$(basename "$m") $(ffprobe -v error -select_streams v:0 -count_packets \
        -show_entries stream=nb_read_packets,r_frame_rate,width,height -of csv=p=0 "$m")"
    done > "$OUTROOT/mp4_check.txt"
    echo "[check] $OUTROOT/mp4_check.txt"
  fi
done
touch "$HERE/.all_done"
echo "ALL DONE. Download renders/final/*.mp4 (and mp4_check.txt) per project (pull_vast.sh does this automatically)."
