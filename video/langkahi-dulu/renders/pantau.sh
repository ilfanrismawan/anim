# Pemantau terpisah untuk sewa GPU langkahi-dulu. Cek tiap 60 dtk, lapor tiap 5 menit dan setiap ada masalah.
# Hanya menyentuh GPU yang ID-nya tercatat di log sewa render ini. Kalau skrip sewa mati, GPU itu dihapus.
cd /d/Anim; export PYTHONUTF8=1; L=langkahi-dulu/renders/log_sewa.txt; k=0; lama=-1; macet=0; putus=0; W=""; kosong=0
while :; do
  ID=$(grep -o '\] sewa [0-9]*' $L 2>/dev/null | tail -1 | tr -dc 0-9); u=$(( $(date +%s)-$(stat -c %Y $L 2>/dev/null || date +%s) ))
  if [ -z "$ID" ]; then kosong=$((kosong+1)); grep -q "TIDAK DAPAT GPU" $L 2>/dev/null && { echo "TIDAK DAPAT GPU, tidak ada yang disewa"; exit 1; }; [ $kosong -ge 10 ] && { echo "MASALAH: belum ada sewa setelah 10 menit"; exit 1; }; sleep 60; continue; fi
  J=$(vastai show instances --raw 2>/dev/null); f=$(grep -o "png [0-9]*" $L | tail -1 | tr -dc 0-9); m=$(grep -c "DI PC S" $L)
  if ! grep -q '^\[' <<<"$J"; then putus=$((putus+1)); [ $putus = 3 ] && echo "MASALAH: Vast.ai tidak bisa dihubungi 3 menit"; sleep 60; continue; fi; putus=0
  if ! grep -q "\"id\": $ID" <<<"$J"; then
    if grep -q "SEMUA DI PC\|WAKTU HABIS\|MENGANGGUR\|TIDAK DAPAT GPU\|UNGGAHAN RUSAK" $L || [ $u -gt 240 ]; then echo "GPU $ID SUDAH TIDAK ADA. MP4 di PC $m/43"; grep "SEMUA\|HABIS\|MENGANGGUR\|DIHAPUS\|BAHAYA\|RUSAK" $L; exit 0; fi
    sleep 60; continue; fi
  # Unggahan 358 MB bisa membuat log diam beberapa menit, jadi batas diam lebih longgar sebelum "terunggah".
  b=240; grep -q "terunggah" $L || b=900
  if [ $u -gt $b ] || grep -q "SEMUA DI PC\|WAKTU HABIS\|MENGANGGUR\|BAHAYA\|UNGGAHAN RUSAK" $L; then sleep 45
    if vastai show instances --raw 2>/dev/null | grep -q "\"id\": $ID"; then echo "MASALAH: skrip sewa berhenti (log diam $u dtk), GPU $ID masih ada, dihapus. MP4 $m/43"; vastai destroy instance $ID -y; sleep 5; fi; continue; fi
  if grep -q "terunggah" $L; then [ "$f" = "$lama" ] && macet=$((macet+1)) || macet=0; [ $macet = 5 ] && echo "MASALAH: frame tidak bertambah 5 menit ($f)"; lama=$f; fi
  grep "png" $L | tail -1 | grep -q "fail [1-9]" && [ -z "$W" ] && { W=1; echo "MASALAH: ada shot gagal"; }
  [ $((k%5)) = 0 ] && echo "$(date +%T) frame ${f:-0}/4437, MP4 di PC $m/43, kredit $(vastai show user --raw 2>/dev/null | grep -o '"credit": [0-9.]*' | cut -c11-16)"; k=$((k+1)); sleep 60
done
