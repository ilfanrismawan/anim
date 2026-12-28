#!/usr/bin/env bash
# Sewa 1 GPU -> unggah -> render -> unduh + cek -> HAPUS GPU, satu perintah (dari PC, Git Bash).
#   bash tools/vast_render/sewa_render.sh <bundle.tar> <proyek> <shot> [<shot> ...]
# GPU SELALU dihapus saat skrip keluar: selesai, gagal, menganggur +-4 menit, atau lewat BATAS detik.
# MP4 masuk ke video/<proyek>/renders/baru/ (tidak menimpa renders/final). Dipakai pertama kali 24 Des 2026.
# Blender diunduh 16 jalur sekaligus (unduh_blender.sh). Jangan matikan paksa skrip ini (kill -9): GPU tidak terhapus.
# Env: BATAS=2700 PARALLEL=${PARALLEL:-3} CRF=${CRF:-14} HARGA=0.30
T="$(cd "$(dirname "$0")" && pwd)"; cd "$T/../.."; [ $# -ge 3 ] || { echo "usage: sewa_render.sh <bundle.tar> <proyek> <shot...>"; exit 2; }
TAR="$1"; P="${2#video/}"; shift 2; SH="$*"; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; ID=""; BARU=video/$P/renders/baru; mkdir -p $BARU
say(){ echo "[$(date +%T)] $*"; }
hapus(){ [ -n "$ID" ] && for k in 1 2 3 4 5; do vastai destroy instance $ID -y >/dev/null 2>&1; sleep 3; vastai show instances --raw 2>/dev/null | grep -q "\"id\": $ID" || { say "GPU $ID DIHAPUS"; ID=""; return; }; done; [ -n "$ID" ] && say "BAHAYA: GPU $ID BELUM TERHAPUS"; }
trap hapus EXIT; trap 'exit 1' INT TERM
for O in $(vastai search offers 'gpu_name in [RTX_5080,RTX_4090,RTX_4080,RTX_4080S,RTX_5070_Ti] num_gpus=1 rentable=true reliability>0.985 inet_down>600 inet_up>200 cpu_cores_effective>=12 disk_space>40 cuda_vers>=12.4 dph<'"${HARGA:-0.30}" -o dph --raw 2>/dev/null | python -c "
import sys,json
q=[o for o in json.load(sys.stdin) if (o.get('inet_down_cost') or 0)<.02 and 'CN' not in (o.get('geolocation') or '')]
q.sort(key=lambda o:(0 if '5080' in o['gpu_name'] or '4090' in o['gpu_name'] else 1,o['dph_total']))
print(*[o['id'] for o in q[:4]])"); do
  ID=$(vastai create instance $O --image nvidia/cuda:12.4.1-runtime-ubuntu22.04 --disk 30 --ssh --direct --env '-e NVIDIA_DRIVER_CAPABILITIES=all' --raw 2>/dev/null | grep -o '"new_contract": [0-9]*' | grep -o '[0-9]*$'); [ -n "$ID" ] || continue
  say "sewa $ID (penawaran $O)"; t0=$(date +%s); OK=""
  while [ $(( $(date +%s)-t0 )) -lt 360 ]; do
    read -r IP PT G D <<<"$(vastai show instances --raw 2>/dev/null | python -c "
import sys,json
for i in json.load(sys.stdin):
  if i['id']==$ID and i.get('actual_status')=='running': print(i['public_ipaddr'].strip(),((i.get('ports') or {}).get('22/tcp') or [{'HostPort':''}])[0]['HostPort'],i['gpu_name'].replace(' ','_'),round(i['dph_total'],3))")"
    [ -n "$PT" ] && ssh -n -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -p $PT root@$IP nvidia-smi >/dev/null 2>&1 && { OK=1; break; }; sleep 8
  done
  [ -n "$OK" ] && break; say "macet, ganti"; hapus
done
[ -n "$OK" ] || { say "TIDAK DAPAT GPU"; exit 1; }
say "SIAP $G \$$D/jam ssh -p $PT root@$IP"
R="ssh -n -o BatchMode=yes -o ConnectTimeout=15 -p $PT root@$IP"
for k in 1 2 3; do scp -q -P $PT "$TAR" "$T/unduh_blender.sh" root@$IP:/workspace/ && break; $R mkdir -p /workspace; done
[ "$($R sha256sum /workspace/$(basename $TAR) | cut -c1-64)" = "$(sha256sum "$TAR" | cut -c1-64)" ] || { say "UNGGAHAN RUSAK"; exit 1; }; say "terunggah"
$R "cd /workspace && tar -xf $(basename $TAR) && (apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq curl xz-utils python3) >/dev/null 2>&1; nohup bash -c 'bash unduh_blender.sh > bl.log 2>&1; BLENDER=\$(ls -d /workspace/blx/blender-*/)blender PARALLEL=${PARALLEL:-3} CRF=${CRF:-14} SHOTS=\"$SH\" bash vast_render/run_vast.sh $P > render.log 2>&1; echo KELUAR >> render.log' >/dev/null 2>&1 &"
t1=$(date +%s); lama=-1; diam=0; n=$(wc -w <<<"$SH"); jadi=""
while [ $(( $(date +%s)-t1 )) -lt ${BATAS:-2700} ]; do
  r=$($R "cd /workspace/$P/renders/final 2>/dev/null; echo \$(ls S*/f*.png 2>/dev/null | wc -l) \$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits) \$(ls S*/.verified 2>/dev/null | cut -d/ -f1 | tr '\n' ,) \$(grep -c FAIL render_log.txt) \$(tail -1 /workspace/render.log | cut -c1-70)" 2>/dev/null)
  read -r f g v e l <<<"$r"; say "png $f gpu $g% verif $v fail $e | $l"
  for i in $SH; do case " $jadi " in *" $i "*) continue;; esac; case ",$v" in *",$i,"*) read -r a b nf <<<"$($R cat /workspace/$P/renders/final/$i/.expected_frames)"
    scp -q -P $PT root@$IP:/workspace/$P/renders/final/$i.mp4 $BARU/$i.mp4 && x=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_read_packets -of csv=p=0 $BARU/$i.mp4 </dev/null | tr -d '\r') && [ "$x" = "1080,1920,60/1,$nf" ] && [ "$(stat -c%s $BARU/$i.mp4)" = "$($R stat -c%s /workspace/$P/renders/final/$i.mp4)" ] && { jadi="$jadi $i"; say "DI PC $i $x"; };; esac; done
  [ "$(wc -w <<<"$jadi")" = "$n" ] && { say "SEMUA DI PC"; exit 0; }
  if [ "$f" = "$lama" ] && [ "${g:-0}" -lt 5 ]; then diam=$((diam+1)); else diam=0; fi; lama="$f"
  [ $diam -ge 14 ] && { say "MENGANGGUR, berhenti"; $R "tail -15 /workspace/render.log /workspace/bl.log"; exit 1; }
  sleep 12
done; say "WAKTU HABIS"; exit 1
