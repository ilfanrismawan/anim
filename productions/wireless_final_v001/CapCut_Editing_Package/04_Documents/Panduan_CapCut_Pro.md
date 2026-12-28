# Paket editing CapCut Pro — wireless charging

1. Buat proyek 1080×1920, 30 fps, SDR/Rec.709. Impor seluruh video di `01_Video_Per_Scene` menurut SC01 sampai SC09. Klip ini tanpa audio dan tanpa overlay layar.
2. Tempel klip langsung berurutan tanpa gap, overlap, auto-reframe, speed ramp atau transisi tambahan. Cut dan gerak yang disetujui sudah berada pada frame sumber. Gunakan Shot_List.csv sebagai acuan; frame global mulai 1 sedangkan timeline CapCut mulai 00:00.
3. Impor `02_Audio_VO/Voice Over wireless charger.mp3` pada 00:00:00.000. Kecepatan 1,00×, trim-in nol, tanpa time-stretch. Jangan memotong atau menggeser ad-lib. VO PCM asli berdurasi 67,317551 detik; video 67,333333 detik, dengan sisa hold akhir 15,78 ms.
4. Pertahankan volume VO asli sebagai titik awal. Jangan otomatis menambahkan musik atau fitur enhancement jika mengubah karakter narator. Master gabungan dengan VO disediakan terpisah di folder produksi `master` sebagai referensi sinkronisasi; gunakan klip scene tanpa audio agar VO tidak dobel.
5. Semua overlay 2D dihapus: header scene, kartu penjelasan, status charging dan footer ilustrasi. Jangan impor overlay preview lama. Tulisan yang merupakan bagian model 3D tetap ada sesuai model yang disetujui.
6. `03_Subtitles/Wireless_Charging_ID_opsional.srt` tersedia terpisah. Jangan aktifkan jika hasil akhir harus sepenuhnya tanpa teks layar. Jika diperlukan nanti, impor pada offset nol; timing mengikuti ASR dan teks naskah, termasuk Sunda/ad-lib. SRT tidak dibakar ke video.
7. SFX dan BGM belum dipasang. Gunakan CSV rekomendasi sebagai pilihan desain suara; mulai pelan dan prioritaskan kejelasan VO. Medan magnet dan panas tidak perlu diberi suara fisik palsu. Tidak ada file musik berlisensi pihak ketiga yang disertakan.
8. Ekspor H.264, 1080×1920, 30 fps, bitrate 15–25 Mbps, AAC 48 kHz jika ada audio. Hindari interpolasi frame dan stabilisasi otomatis. Periksa lagi awal/akhir tiap scene serta ad-lib terakhir.

Ini paket media dan panduan editing, bukan file proyek native CapCut. Model, aksi, kamera dan durasi tidak direvisi. Source Blender dan PNG lossless dipertahankan terpisah di folder produksi final.
