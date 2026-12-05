# Validasi FX v001

Status: **LULUS untuk rig FX ilustratif dan tes gerak aset**. Bukan animasi film final atau simulasi elektromagnetik/termal.

## Hasil data dan perilaku

- Dibuat melalui `bpy` pada Blender **5.2.3 LTS**; file hasil berhasil dibuka ulang dengan auto-execution script nonaktif. Driver tidak memerlukan handler atau custom Python namespace.
- Collection `WC_FX`: **97 objek**, termasuk **26 mesh**, **12 curve**, legenda, anchor dan hierarchy kontrol. Mesh dasar tidak memiliki edge non-manifold.
- Delapan kontrol aktual pada `FX_Master`: powered, phase, receiver_visual_gain, heat_level, dan empat toggle layer.
- Delapan kontur medan mempunyai titik awal/akhir yang sama; disajikan sebagai loop tertutup, bukan berkas laser atau arcing.
- Semua driver valid. Sampel frame 1, 7, 13, 25, 37, 49, 59 menghasilkan data identik setelah scrub acak/mundur.
- Daya off pada frame 49: alpha medan nol dan skala marker medan/DC nol. Pada frame 13 saat daya aktif, medan dan marker tampil kembali.
- Gain visual penerima nol menyembunyikan marker keluaran DC.
- Pasangan marker AC pergi/kembali memiliki arah berlawanan pada kedua polaritas yang diuji. Marker AC bergerak bolak-balik, sedangkan DC maju pada jalur positif dan kembali pada jalur return.
- Preset field, flow dan heat terpisah: layer yang dimatikan tidak menampilkan marker/overlay terkait.
- Heat_level tetap positif setelah daya dimatikan lalu menurun dari frame 49 ke 59. Ini kurva visual, bukan pengukuran pendinginan perangkat.
- Framing geometri FX dan legenda lolos. TX, RX dan POWER dipakai sebagai library reference tanpa geometri/material sumber diubah.
- Hash SHA-256 ketujuh sumber yang diperiksa sama sebelum/sesudah: TX, RX, POWER, PAD, MAGNET, prepared iPhone, baterai.
- Semua library dependency ditemukan. Pemeriksa manifest: **0 error, 0 warning**.

## Preview yang benar-benar diperiksa

Empat PNG akhir **800×800**: field, flow, heat, overview. Legenda diposisikan di sisi POWER agar tidak tertutup kontur medan. Overlay panas tampak sebagai zona amber, bukan api, asap, termografi, atau angka temperatur.

Tes gerak memakai timeline sumber 60 frame/30 fps, disampling menjadi **30 gambar pada 15 fps**. Frame demo 0, 6, 12, 24, 29 diperiksa: kondisi awal off, kondisi aktif, pembalikan arah, serta daya off dengan panas tersisa yang memudar. Frame tervalidasi berada di **`previews/motion_frames_v002`**; gunakan folder tersebut untuk membuat ulang demo.

`previews/fx_motion_demo.mp4` berhasil dikodekan dan didekode penuh dengan FFmpeg:

- H.264, yuv420p, **360×360**, **15 fps**, 30 frame.
- Durasi **2,00 detik**, tanpa audio.
- Tidak ditemukan error pada proses decode. Review visual menggunakan frame representatif dan empat still, dilengkapi tes driver; tidak mengklaim inspeksi visual setiap frame satu per satu.

Resolusi rendah dan denoising demo dapat mengaburkan label kecil; gunakan PNG 800×800 untuk membaca legenda. Demo adalah pemeriksaan gerak, bukan kualitas render final 1080×1920.

## Batas ilmiah dan integrasi

Warna/ketebalan garis, bentuk kontur, fase yang diperlambat, marker arus, gain dan zona panas adalah ilustrasi. Tidak ada simulasi medan, gaya, temperatur, frekuensi, efisiensi atau rangkaian Apple. Marker adalah arah arus konvensional; bukan elektron yang menyeberangi celah. Rute arus RX–POWER berada pada sisi rangkaian penerima; jalur DC berhenti pada anchor menuju baterai konseptual.

Fase RX/TX dan bentuk gelombang disederhanakan untuk mengajar, bukan hasil analisis impedansi. Grafik statis POWER tetap ada sebagai gambar fungsi walau FX dimatikan; bukan readout perangkat.

Layout berupa exploded illustration. Retarget ke scene baru membutuhkan penyesuaian anchor dan rute secara konsisten; bukan rig universal yang menghitung kopling dari jarak/offset. Cutaway housing dan assembly final sekitar 67,3 detik belum dikerjakan.

**Berhenti setelah FX. UI_CHARGE belum dimulai.**
