# LoRA suara pemilik (VoxCPM2)

**Jangan pakai VO lama sebagai data latih.** Semua VO ElevenLabs di `Assets/*/vo/` membawa tanda C2PA "Eleven Labs Inc." (dicek 29 Des 2026), dan [kebijakan ElevenLabs](https://elevenlabs.io/use-policy) melarang output-nya dipakai melatih model AI lain. `siapkan.py` menolaknya otomatis. Pakai hanya suara sendiri, atau suara orang yang memberi izin.

## 1. Rekam
- Baca `naskah_rekam.txt` (80 baris, ±7 menit). Baris `#` adalah petunjuk gaya, tidak dibaca. Ucapkan persis seperti tertulis.
- Ruangan sepi dan tidak bergema, kipas/AC mati, HP ±20 cm dari mulut dan sedikit menyamping. Tanpa musik, efek, atau penghilang derau.
- Diam ±1,5 detik antarbaris. Salah baca: diam sebentar, ulangi barisnya dari awal. Ulangan terakhir yang dipakai.
- Boleh dibagi beberapa file. Simpan di `Assets/suara-pemilik/vo/`.

## 2. Siapkan data (di PC, tanpa GPU)
```powershell
python tools/suara_lora/siapkan.py
```
Hasilnya `hasil/lora_suara/`. Baca `laporan.md`, dengarkan baris bertanda CEK, dan rekam baris yang belum ada (cukup tambah file baru, lalu jalankan lagi).

## 3. Latih (GPU NVIDIA 24 GB, Git Bash)
Belum pernah dijalankan di GPU. Sewa hanya setelah pemilik setuju.
```bash
bash tools/vast_render/sewa_vast.sh 1
tar -cf hasil/lora_paket.tar -C tools suara_lora -C ../hasil lora_suara
scp -P <port> hasil/lora_paket.tar root@<ip>:/workspace/
ssh -p <port> root@<ip> "cd /workspace && tar -xf lora_paket.tar && nohup bash suara_lora/latih.sh > latih.log 2>&1 &"
scp -P <port> root@<ip>:/workspace/lora_hasil.tar hasil/
vastai destroy instance <id> -y
```
`contoh/` berisi 4 kalimat uji dari model dasar dan tiap checkpoint (langkah 50-300). Pilih dengan telinga; checkpoint terakhir belum tentu terbaik karena data sedikit mudah kelebihan latihan.
