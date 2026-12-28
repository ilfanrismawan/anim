#!/usr/bin/env bash
# Jalankan di PC (Git Bash, dari D:\Anim) SELAMA instance vast.ai merender.
# Tiap shot yang sudah selesai + terverifikasi di cloud:
#   1) MP4-nya di-download ke D:\Anim\video\<proyek>\renders\final\<ID>.mp4
#   2) dicek ulang di PC (ukuran file sama, jumlah frame = .expected_frames, 60 fps, 1080x1920)
#   3) baru setelah lolos, PNG shot itu dihapus di cloud (MP4 di cloud tetap disimpan sebagai cadangan)
# Berhenti sendiri setelah run_vast.sh selesai dan semua shot sudah turun.
#
#   bash tools/vast_render/pull_vast.sh <ip> <port> <proyek> [<proyek> ...]
# Env: INTERVAL=120 (detik antar-cek), REMOTE_DIR=/workspace, SSH_KEY=~/.ssh/id_ed25519 (opsional)
set -uo pipefail
cd "$(dirname "$0")/../.."
[ $# -ge 3 ] || { echo "usage: bash tools/vast_render/pull_vast.sh <ip> <port> <project> [...]"; exit 2; }
IP="$1"; PORT="$2"; shift 2; PROJS=$(for x in "$@"; do x="${x#video/}"; echo -n "${x%/} "; done)          # di PC: video/<proyek>; di cloud: <proyek>
INTERVAL="${INTERVAL:-120}"; RD="${REMOTE_DIR:-/workspace}"
SSH_OPTS=(-p "$PORT" -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -o ConnectTimeout=20)
[ -n "${SSH_KEY:-}" ] && SSH_OPTS+=(-i "$SSH_KEY")
rssh() { ssh "${SSH_OPTS[@]}" "root@$IP" "$@"; }
rssh_n() { ssh -n "${SSH_OPTS[@]}" "root@$IP" "$@"; }   # -n: never read the loop's stdin (it would eat the shot list)
rscp() { scp -q -P "$PORT" "${SSH_OPTS[@]:2}" "root@$IP:$1" "$2"; }
LOG="hasil/exports/pull_vast_$(date +%Y%m%d_%H%M).log"; mkdir -p hasil/exports
say() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

while :; do
  # one ssh call: list every verified shot as "proj id expected_frames mp4_bytes"
  listing=$(rssh "REMOTE_DIR='$RD' bash -s -- $PROJS" <<'EOF' 2>/dev/null
cd "${REMOTE_DIR:-/workspace}" || exit 1
for p in "$@"; do
  for v in "$p"/renders/final/*/.verified; do
    [ -e "$v" ] || continue
    d="${v%/.verified}"; id="${d##*/}"; m="$p/renders/final/$id.mp4"
    [ -f "$m" ] || continue
    read -r a b n < "$d/.expected_frames" || n=-1
    echo "$p $id $n $(stat -c%s "$m")"
  done
done
[ -f vast_render/.all_done ] && echo ALL_DONE
exit 0
EOF
)
  if [ $? -ne 0 ] && [ -z "$listing" ]; then say "ssh gagal (instance mati / port salah?), coba lagi ${INTERVAL}s"; sleep "$INTERVAL"; continue; fi
  pending=0
  while read -r p id n size; do
    [ -n "${p:-}" ] && [ "$p" != "ALL_DONE" ] || continue
    dir="video/$p/renders/final"; mkdir -p "$dir"; mp4="$dir/$id.mp4"; done_list="$dir/.pulled"
    grep -qx "$id $size" "$done_list" 2>/dev/null && continue        # already downloaded + checked
    fails=$(grep -cx "$id $size" "$dir/.pull_failed" 2>/dev/null)
    if [ "${fails:-0}" -ge 3 ]; then continue; fi                     # gave up on this version (logged once below)
    if [ -f "$mp4" ] && ! grep -q "^$id " "$done_list" 2>/dev/null; then
      say "[skip] $mp4 sudah ada di PC tapi bukan dari run ini; tidak ditimpa"; continue
    fi
    pending=$((pending+1))
    rscp "$RD/$p/renders/final/$id.mp4" "$mp4.part" < /dev/null || { say "[retry] download $p/$id gagal"; continue; }
    lsize=$(stat -c%s "$mp4.part"); info=$(ffprobe -v error -select_streams v:0 -count_packets \
      -show_entries stream=nb_read_packets,r_frame_rate,width,height -of csv=p=0 "$mp4.part" < /dev/null)
    IFS=, read -r w h fr pk <<<"$info"
    if [ "$lsize" = "$size" ] && [ "$pk" = "$n" ] && [ "$fr" = "60/1" ] && [ "$w" = "1080" ] && [ "$h" = "1920" ]; then
      mv -f "$mp4.part" "$mp4"; echo "$id $size" >> "$done_list"
      rssh_n "rm -f '$RD/$p/renders/final/$id'/f*.png" && say "[ok] $p/$id ($pk frame, $((size/1048576)) MB) -> $mp4 ; PNG di cloud dihapus" \
        || say "[ok] $p/$id turun; hapus PNG di cloud gagal (dicoba lagi tidak otomatis)"
    else
      rm -f "$mp4.part"; echo "$id $size" >> "$dir/.pull_failed"
      say "[FAIL] cek $p/$id: size $lsize/$size frames $pk/$n fps $fr res ${w}x${h} (percobaan $((${fails:-0}+1))/3; PNG di cloud TIDAK dihapus)"
    fi
  done <<<"$listing"
  for p in $PROJS; do rscp "$RD/$p/renders/final/render_log.txt" "video/$p/renders/final/render_log.txt" 2>/dev/null; done
  total=$(for p in $PROJS; do cat "video/$p/renders/final/.pulled" 2>/dev/null; done | wc -l)
  if grep -qx ALL_DONE <<<"$listing" && [ "$pending" -eq 0 ]; then
    for p in $PROJS; do rscp "$RD/$p/renders/final/mp4_check.txt" "video/$p/renders/final/mp4_check.txt" 2>/dev/null; done
    say "SELESAI: render cloud selesai, $total MP4 sudah di PC. Instance boleh di-destroy setelah dicek."; exit 0
  fi
  say "progres: $total MP4 sudah di PC; cek lagi ${INTERVAL}s"
  sleep "$INTERVAL"
done
