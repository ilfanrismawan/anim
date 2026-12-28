#!/usr/bin/env bash
# Pack one or more projects for a vast.ai render run (run locally in Git Bash from D:\Anim).
#   bash tools/vast_render/make_bundle.sh ngaca-peuting anneliese-michel hypnic-jerk ...
# -> hasil/exports/vast_bundle_<YYYYmmdd_HHMM>.tar  with  vast_render/ + <project>/<scenes|shots>/shot_*.blend
# A one-shot project has <project>/segments.txt instead (lines: <ID> <blend> <start> <end>):
# its .blend travels once and run_vast.sh renders the frame ranges as separate jobs.
# Every scene is re-saved through Blender into a staging copy with external textures packed
# (sources untouched). Only the shot scenes travel; assets/, qa/, previews/ stay home.
set -euo pipefail
cd "$(dirname "$0")/../.."
[ $# -gt 0 ] || { echo "usage: bash tools/vast_render/make_bundle.sh <project> [...]"; exit 2; }
B="${BLENDER:-$(ls -d "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" 2>/dev/null)}"
stamp=$(date +%Y%m%d_%H%M); out="hasil/exports/vast_bundle_${stamp}.tar"
stage="hasil/exports/_vast_stage_${stamp}"; mkdir -p "$stage/vast_render"
cp tools/vast_render/{render_shot.py,run_vast.sh,README_VAST.md} "$stage/vast_render/"
pairs=()
for p in "$@"; do
  p="${p#video/}"; p="${p%/}"; q="video/$p"          # di PC: video/<project>; di dalam bundle: <project>
  if [ -f "$q/segments.txt" ]; then
    mkdir -p "$stage/$p"; tr -d '\r' < "$q/segments.txt" > "$stage/$p/segments.txt"
    for f in $(awk 'NF==4 && $1!~/^#/{print $2}' "$stage/$p/segments.txt" | sort -u); do
      [ -f "$q/$f" ] || { echo "no $p/$f (segments.txt)"; exit 1; }
      pairs+=("$(pwd -W)/$q/$f" "$(pwd -W)/$stage/$p/$f")
    done
    echo "$p: $(awk 'NF==4 && $1!~/^#/' "$stage/$p/segments.txt" | wc -l) segments (one-shot)"
    continue
  fi
  sd="scenes"; ls "$q"/$sd/shot_*.blend >/dev/null 2>&1 || sd="shots"
  ls "$q"/$sd/shot_*.blend >/dev/null 2>&1 || { echo "no $p/scenes|shots/shot_*.blend"; exit 1; }
  for f in "$q"/$sd/shot_*.blend; do pairs+=("$(pwd -W)/$f" "$(pwd -W)/$stage/${f#video/}"); done
  mkdir -p "$stage/$p"; [ -f "$q/render_config.json" ] && cp "$q/render_config.json" "$stage/$p/" 2>/dev/null || true
  echo "$p: $(ls "$q"/$sd/shot_*.blend | wc -l) shots ($sd/)"
done
"$B" -b --factory-startup --python tools/vast_render/pack_scenes.py -- "${pairs[@]}" 2>&1 | grep -E "^(PACKED|COPIED|MISSING)|Error" \
  | tee "$stage/pack_report.txt"
if grep -q "^MISSING" "$stage/pack_report.txt"; then echo "STOP: missing external files (see above)"; exit 1; fi
tar -cf "$out" -C "$stage" .
rm -rf "$stage"
echo "WROTE $out ($(du -h "$out" | cut -f1))"
