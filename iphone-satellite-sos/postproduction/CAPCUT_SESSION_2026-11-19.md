# Sesi CapCut — 2026-11-19 (dikerjakan Claude lewat computer use, diverifikasi dari layar)

Proyek CapCut: **Satelit SOS** (`C:/Users/user/AppData/Local/CapCut/User Data/Projects/com.lveditor.draft/1119`), 30 fps.

## Sudah dikerjakan
- Impor SHOT_01–18 (`renders/shots/`, termasuk SHOT_12 v2 dan SHOT_18 v2) dan VO `voice over iphone satellite sos.mp3`.
- Klip berurutan di track utama; VO mulai 00:00 (total VO 01:12:23).
- Kecepatan per klip sesuai `edit_decisions.csv` (clip/slot, 2 desimal), SHOT_01 0,91× … SHOT_18 0,61×. Total timeline **01:13:23** (target 73,74 dtk).
- Subtitle `word_captions.srt` diimpor (163 kata); gaya untuk semua: ukuran 22, tebal, garis tepi hitam 40, posisi Y −650 (sekitar 67% tinggi layar).
- SHOT_18: animasi keluar "Pudar Keluar" 0,8 dtk.
- Cek sinkron: 21,9 dtk "bumi." di SHOT_05; 45,9 dtk "Kamu" di SHOT_12; 66 dtk SHOT_17 (Indonesia).

## Audio (ditambahkan kemudian)
- BGM: "Calm Ambient" (Ember, pustaka musik CapCut), mulai 00:00, dipotong di akhir video (01:13:23), volume −20 dB, pudar masuk 1 dtk, pudar keluar 1,5 dtk. Cek lisensi musik CapCut sebelum unggah bila videonya komersial.
- SFX (pustaka efek suara CapCut), posisi dicocokkan frame demi frame dengan gambar:
  - 00:44:09 dan 00:45:20 — "Tap sound (smartphone)", −6 dB (dua ketukan jempol SHOT_12).
  - 00:57:12 — "Follow/like notification ding", −8 dB (balon pesan muncul di monitor SHOT_15).
  - 01:09:10 — "Notification Sound 3 (Confirmation, Message Sent)", −8 dB (centang hijau SHOT_18).
- Ducking otomatis tidak dipakai; BGM sudah rendah (−20 dB). Perlu didengar langsung.

## Belum dikerjakan
- Transisi tengah (sengaja: transisi CapCut menumpuk klip dan menggeser sinkron VO). Bila ingin, tambahkan lalu cek ulang sinkron.
- Cek subtitle yang ditandai (seruan 4,3–5,9 dan 8,6–9,9 dtk tidak bersubtitle; "maneh" ×3; "iPhone" ×2). Subtitle di SHOT_12/16 menumpuk sedikit di atas layar ponsel.
- Ekspor.

Status gate (`capcut_status.json`) tetap `WAITING_FOR_CAPCUT_IMPORT` sampai pengguna mengonfirmasi hasil di CapCut.
