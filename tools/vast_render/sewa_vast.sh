#!/usr/bin/env bash
# Sewa N instance vast.ai yang BENAR-BENAR siap pakai (dari PC, Git Bash, di D:\Anim).
#   bash tools/vast_render/sewa_vast.sh <jumlah> [--harga-max 0.30]
# Output: hasil/exports/instances_<stamp>.txt  baris "<id> <ip> <port> <gpu> <$/jam> <lokasi>"
#
# Pelajaran 20 Des 2026 (rugi $0,06 + jule mundur 45 menit) yang dicegah di sini:
#  - host yang macet "loading" / gagal tarik image (SSL, registry) DIHAPUS OTOMATIS setelah BATAS_LOADING
#    menit (default 12) lalu diganti penawaran berikutnya; mesin itu tidak dicoba lagi di run ini
#  - "running" saja belum cukup: SSH harus bisa dan nvidia-smi harus melihat GPU, kalau tidak -> ganti
#  - hanya host dengan internet cepat (image ±3 GB cepat ditarik), reliabilitas >= 0,99, disk 60 GB
#    (biaya disk tetap ditagih selama loading, jadi disk jangan kebesaran)
#  - TIDAK PERNAH melebihi jumlah yang diminta + 1 cadangan; cadangan yang kalah cepat langsung dihapus
# Env: BATAS_LOADING=12 (menit), DISK=60, IMAGE=nvidia/cuda:12.4.1-runtime-ubuntu22.04, GPU="RTX_3090,RTX_4090"
set -uo pipefail
cd "$(dirname "$0")/../.."
export PYTHONIOENCODING=utf-8
N="${1:?usage: sewa_vast.sh <jumlah> [--harga-max X]}"; shift
HMAX=0.30; [ "${1:-}" = "--harga-max" ] && HMAX="$2"
BATAS="${BATAS_LOADING:-12}"; DISK="${DISK:-60}"
IMAGE="${IMAGE:-nvidia/cuda:12.4.1-runtime-ubuntu22.04}"; GPU="${GPU:-RTX_3090,RTX_4090}"
OUT="hasil/exports/instances_$(date +%Y%m%d_%H%M).txt"; LOG="${OUT%.txt}.log"; mkdir -p hasil/exports; : > "$OUT"
say() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }
BADF="${OUT%.txt}.mesin_gagal"; : > "$BADF"   # machine_id yang sudah dicoba/gagal (file: sewa() jalan di subshell)
bad() { echo " $(tr '\n' ' ' < "$BADF") "; }

offers() {   # daftar "offer_id machine_id dph lokasi", termurah dulu, tanpa mesin gagal
  vastai search offers "gpu_name in [$GPU] num_gpus=1 reliability>0.99 inet_down>800 disk_space>=$DISK cuda_vers>=12.4 rentable=true direct_port_count>=1 dph_total<=$HMAX" \
    -o dph --raw 2>/dev/null | python -c "
import sys,json
bad=set(sys.argv[1].split())
for o in json.load(sys.stdin):
  if str(o['machine_id']) in bad: continue
  print(o['id'],o['machine_id'],round(o['dph_total'],3),(o.get('geolocation') or '-').replace(' ',''))" "$(bad)"
}
info() {     # "status ip port machine_id gpu dph lokasi" untuk instance $1
  vastai show instances --raw 2>/dev/null | python -c "
import sys,json
for i in json.load(sys.stdin):
  if i['id']==int(sys.argv[1]):
    p=([x['HostPort'] for x in (i.get('ports') or {}).get('22/tcp',[])] or ['-'])[0]
    print(i.get('actual_status') or '-', i.get('public_ipaddr') or '-', p, i.get('machine_id'), (i.get('gpu_name') or '-').replace(' ','_'), round(i.get('dph_total') or 0,3), (i.get('geolocation') or '-').replace(' ',''))" "$1"
}
sewa() {     # sewa penawaran termurah yang belum dicoba; cetak id instance
  local o m
  while read -r o m _; do
    case "$(bad)" in *" $m "*) continue;; esac
    id=$(vastai create instance "$o" --image "$IMAGE" --disk "$DISK" --ssh --direct \
          --env '-e NVIDIA_DRIVER_CAPABILITIES=all' --raw 2>/dev/null | grep -o '"new_contract": [0-9]*' | grep -o '[0-9]*$')
    echo "$m" >> "$BADF"               # jangan sewa mesin yang sama dua kali
    [ -n "$id" ] && { echo "$id"; return 0; }
  done < <(offers)
  return 1
}
siap() {     # SSH bisa + GPU NVIDIA terlihat
  ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o BatchMode=yes -p "$3" "root@$2" \
    'nvidia-smi --query-gpu=name --format=csv,noheader' 2>/dev/null | grep -qi nvidia
}

declare -A T0; AKTIF=""; JADI=0
isi() {      # tambah sewaan sampai (siap + menunggu) = N + 1 cadangan, tapi siap tidak lebih dari N
  local mau=$(( N - JADI + 1 )); [ $(( N - JADI )) -le 0 ] && mau=0
  local ada; ada=$(wc -w <<<"$AKTIF")
  while [ "$ada" -lt "$mau" ]; do
    id=$(sewa) || { say "tidak ada penawaran tersisa <= \$$HMAX/jam"; return; }
    T0[$id]=$(date +%s); AKTIF="$AKTIF $id"; ada=$((ada+1)); say "sewa $id (menunggu siap, batas $BATAS menit)"
  done
}
isi
while [ "$JADI" -lt "$N" ]; do
  sleep 30
  for id in $AKTIF; do
    read -r st ip port mid gpu dph loc <<<"$(info "$id")"
    umur=$(( ($(date +%s) - ${T0[$id]}) / 60 ))
    if [ "$st" = running ] && [ "$port" != "-" ] && siap "$id" "$ip" "$port"; then
      if [ "$JADI" -lt "$N" ]; then
        JADI=$((JADI+1)); echo "$id $ip $port $gpu $dph $loc" >> "$OUT"; say "SIAP $id $gpu $loc \$$dph/jam ssh -p $port root@$ip"
      else
        vastai destroy instance "$id" -y >/dev/null 2>&1; say "hapus cadangan $id (sudah cukup $N)"
      fi
      AKTIF="${AKTIF/ $id/}"
    elif [ "$umur" -ge "$BATAS" ] || [ "$st" = exited ] || [ "$st" = "-" ]; then
      vastai destroy instance "$id" -y >/dev/null 2>&1
      say "GANTI $id: $st setelah $umur menit (mesin $mid tidak dipakai lagi)"; AKTIF="${AKTIF/ $id/}"
    fi
  done
  [ "$JADI" -lt "$N" ] && isi
  [ -z "$AKTIF" ] && [ "$JADI" -lt "$N" ] && { say "BERHENTI: penawaran habis, baru $JADI/$N siap"; break; }
done
for id in $AKTIF; do vastai destroy instance "$id" -y >/dev/null 2>&1; say "hapus cadangan $id"; done
say "SELESAI: $JADI instance siap -> $OUT"; cat "$OUT"
