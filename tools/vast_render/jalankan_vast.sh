#!/usr/bin/env bash
# Upload bundle -> uji GPU otomatis -> render SEMUA proyek dalam SATU run -> download otomatis (dari PC, di D:\Anim).
#   bash tools/vast_render/jalankan_vast.sh <ip> <port> "<SHOTS atau kosong>" <bundle.tar> [bundle.tar ...] -- <proyek> [...]
#   SHOTS dari bagi_shot.py (format proyek/ID); kosong = semua shot semua proyek.
# Env: PARALLEL=3 CRF=14 BATAS_UJI=15 (menit menunggu uji GPU)
#
# Pelajaran 20 Des 2026 yang dicegah di sini:
#  - JANGAN merangkai run dengan "tunggu proses lain selesai" (pgrep -f run_vast.sh mencocokkan dirinya sendiri,
#    antrean tersangkut) dan JANGAN pkill -f lewat ssh (pola ikut tertulis di perintah ssh -> sesi ssh ikut mati).
#    Semua proyek masuk SATU panggilan run_vast.sh, jadi .all_done hanya muncul sekali di akhir dan pull berhenti benar.
#  - Skrip remote dikirim sebagai FILE (scp) lalu dijalankan dengan nohup setsid: tidak ada heredoc bertingkat.
#  - Uji GPU bawaan run_vast.sh (UJI=1) ditunggu dulu: kalau GAGAL, berhenti dengan kode 3 supaya instance
#    langsung di-destroy, bukan dibiarkan jalan di CPU.
set -uo pipefail
cd "$(dirname "$0")/../.."
IP="$1"; PORT="$2"; SHOTS_ARG="$3"; shift 3
BUNDLES=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do BUNDLES+=("$1"); shift; done; shift
PROJS=$(for x in "$@"; do x="${x#video/}"; echo -n "${x%/} "; done); [ -n "$PROJS" ] && [ ${#BUNDLES[@]} -gt 0 ] || { echo "usage: lihat kepala skrip"; exit 2; }
O=(-p "$PORT" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=20 -o ServerAliveInterval=30)
r() { for k in 1 2 3 4 5; do ssh -n "${O[@]}" "root@$IP" "$@" 2>/dev/null && return 0; sleep 15; done; return 1; }   # SSH host bisa putus sesaat
up() { for k in 1 2 3; do scp -q -P "$PORT" -o StrictHostKeyChecking=accept-new "$@" "root@$IP:/workspace/" && return 0; sleep 15; done; return 1; }
say() { echo "[$(date +%H:%M:%S)] $*"; }

r 'mkdir -p /workspace' || { say "SSH tidak bisa: ganti instance"; exit 1; }
for b in "${BUNDLES[@]}"; do up "$b" || { say "upload $b gagal"; exit 1; }; say "upload $(basename "$b") ok"; done
mulai=$(mktemp); cat > "$mulai" <<EOF
cd /workspace
for b in ${BUNDLES[@]##*/}; do tar -xf "\$b" || exit 1; done
SHOTS="$SHOTS_ARG" PARALLEL=${PARALLEL:-3} CRF=${CRF:-14} bash vast_render/run_vast.sh $PROJS > render.log 2>&1
EOF
up "$mulai" && r "mv /workspace/$(basename "$mulai") /workspace/mulai.sh && cd /workspace && rm -f vast_render/.uji && setsid nohup bash mulai.sh > /dev/null 2>&1 < /dev/null &" \
  || { say "gagal memulai render"; exit 1; }
rm -f "$mulai"; say "render dimulai ($PROJS); menunggu uji GPU..."

for k in $(seq 1 $(( ${BATAS_UJI:-15} * 2 ))); do
  sleep 30; u=$(r 'cat /workspace/vast_render/.uji 2>/dev/null')
  case "$u" in
    OK*) say "UJI GPU OK: $u"; break;;
    GAGAL*) say "UJI GPU GAGAL: $u -> destroy instance ini dan sewa yang lain"; exit 3;;
  esac
done
case "$u" in OK*) ;; *) say "uji GPU belum selesai setelah ${BATAS_UJI:-15} menit (cek render.log) -> anggap gagal"; exit 3;; esac
INTERVAL=90 bash tools/vast_render/pull_vast.sh "$IP" "$PORT" $PROJS
