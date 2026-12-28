# Pemantau terpisah: tiap 60 dtk cek sewa. Lapor tiap 8 menit dan setiap ada masalah. Kalau skrip sewa mati, GPU 67850476 (milik render ini) dihapus.
cd /d/Anim; export PYTHONUTF8=1; ID=67850476; L=dukun-as/renders/log_sewa.txt; k=0; lama=-1; macet=0; putus=0; T0=$(date +%s)
while :; do
  J=$(vastai show instances --raw 2>/dev/null); f=$(grep -o "png [0-9]*" $L | tail -1 | tr -dc 0-9); m=$(grep -c "DI PC S" $L); u=$(( $(date +%s)-$(stat -c %Y $L) ))
  if ! grep -q '^\[' <<<"$J"; then putus=$((putus+1)); [ $putus = 3 ] && echo "MASALAH: Vast.ai tidak bisa dihubungi 3 menit"; sleep 60; continue; fi; putus=0
  if ! grep -q "\"id\": $ID" <<<"$J"; then echo "GPU SUDAH TIDAK ADA. MP4 di PC $m/42"; grep "SEMUA\|HABIS\|MENGANGGUR\|DIHAPUS\|BAHAYA" $L; exit 0; fi
  if [ $u -gt 240 ] || grep -q "SEMUA DI PC\|WAKTU HABIS\|MENGANGGUR\|BAHAYA" $L; then sleep 45
    if vastai show instances --raw 2>/dev/null | grep -q "\"id\": $ID"; then echo "MASALAH: skrip sewa berhenti (log diam $u dtk), GPU masih ada, dihapus. MP4 $m/42"; vastai destroy instance $ID -y; sleep 5; fi; continue; fi
  [ "$f" = "$lama" ] && macet=$((macet+1)) || macet=0; [ $macet = 3 ] && echo "MASALAH: frame tidak bertambah 3 menit ($f)"; lama=$f
  grep "png" $L | tail -1 | grep -q "fail [1-9]" && [ -z "$W" ] && { W=1; echo "MASALAH: ada shot gagal"; }
  [ $((k%8)) = 0 ] && echo "$(date +%T) frame $f/6536, MP4 di PC $m/42, kredit $(vastai show user --raw 2>/dev/null | grep -o '"credit": [0-9.]*' | cut -c11-16)"; k=$((k+1)); sleep 60
done
