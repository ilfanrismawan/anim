# Desain karakter: Kipas Scroll TikTok

**Satu kalimat:** kipas angin yang lebih betah scroll daripada muter, dan akhirnya masuk angin sendiri.

- **Jarinya adalah colokan listrik.** Kabelnya dipakai untuk mengusap layar, jadi ia scroll dalam keadaan tidak tercolok.
- **Isi feed menyambung cerita:** mie ayam, Sundel, sesama kipas, lalu "Pendaftaran PNS, formasi: streamer". Video terakhir memberi alasan kamera pindah ke PNS.
- Tampilan layar generik: tanpa logo aplikasi dan tanpa kata ajakan.
- **Masuk angin:** muka pucat kehijauan, hidung merah, ingus, koyo, garis kerokan di belakang motor, syal sarung.

## File dan kontrol
- Aset: `assets/kipas/CHR_Kipas.blend`, append collection `CHR_Kipas`. HP dan leher angsanya ada di sub-collection `PROP_HP_Kipas`; sembunyikan untuk adegan masuk angin.
- Pose di `KIPAS_Rig`: `POSE_Scroll` (default), `POSE_Kaget`, `POSE_Depan`, `POSE_Masuk_Angin`. Tulang `tiang1` jangan diputar karena HP dan kabel ikut tulang itu.
- Bangun ulang: `bash scripts/run_char.sh kipas`. Feed memakai render QA mie ayam, Sundel, dan PNS, jadi gambar itu harus sudah ada.
- Uji gerak: `scripts/render_char_motion_test.py -- kipas` (transisi ke PNS) dan `-- kipas_sakit`.

| Property di `KIPAS_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `kaget`, `lesu` 0..1 | Ekspresi |
| `look_x`, `look_y` -1..1 | Lirikan |
| `scroll` 0..1 | Isi feed: 0, 1/3, 2/3, 1 = video ke-1 sampai ke-4 |
| `swipe` 0..1 | Colokan mengusap layar; naikkan bersama `scroll`, lalu kembalikan ke 0 |
| `layar_nyala` 0..1 | Layar HP dan cahayanya ke wajah |
| `kabel_santai` 0..1 | Kabel turun ke lantai; pakai saat `swipe` 0 |
| `putar` 0..1 | Baling-baling, 1 = 10 putaran |
| `kabur` 0..1 | Piringan kabur saat putaran cepat |
| `grill_buka` 0..1 | Jeruji melebar jadi lubang kamera |
| `angin`, `angin_fase` 0..1 | Embusan; animasikan fasenya |
| `masuk_angin`, `ingus` 0..1 | Perubahan sakit |

## Menembus kipas tanpa cut
Lubang ada di (0,197, -0,02, 0,988), jari-jari ±0,066 m, pada `POSE_Depan`. Syaratnya: `grill_buka` = 1 dan `putar` berhenti di kelipatan 0,1 supaya sela baling-baling tepat di lubang. Kamera lewat dari belakang ke depan searah -Y. Jalur kamera yang sudah teruji ada di fungsi `kipas()` pada skrip uji gerak, dengan PNS di (0,20, -3,7, 0) diputar 180 derajat.
