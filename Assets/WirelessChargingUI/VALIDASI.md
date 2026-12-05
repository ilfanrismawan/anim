# Validasi UI_CHARGE v001

Status: **LULUS untuk paket aset UI dan overlay**, bukan validasi film final.

- Dibuat melalui `bpy` pada Blender **5.2.3 LTS**. File hasil berhasil dibuka ulang.
- Collection `UI_CHARGE` berisi **67 objek** dalam hierarchy ikon, status, sembilan label, root dan anchor. Koordinat memakai pixel-space, bukan meter. Face 2D terbuka merupakan desain yang disengaja; tidak diklaim sebagai mesh solid/manifold untuk manufaktur.
- Lima kontrol bekerja: show_icon, show_status, show_label, charging_active, scene_index.
- Pengujian charging 0→1→0→1: bolt dan status tepat tersembunyi/terlihat sesuai active; tidak ada keyframe/timing charging final yang dibuat.
- Pengujian indeks 1–9: hanya root label yang dipilih tampil. Sembilan panel, title, subtitle dan tag konsep berada dalam batas desain x=110…890, y=50…270.
- **12 PNG RGBA** berhasil didekode penuh menggunakan Pillow. Semua memiliki alpha minimum 0, maksimum 255, dan keempat sudut transparan. Nilai pinggir antialias dapat meluas sekitar satu pixel dari batas desain, tetap di dalam margin layar yang dipakai.
- Ikon idle dan charging benar-benar berbeda pada pixel RGB. Tidak ada persentase atau level isi baterai yang dikarang.
- Dimensi: 9 label **1080×320**, 2 ikon **512×512**, 1 status **1440×360**.
- Preview board, kontak sembilan label, dan mockup vertikal **1080×1920** diperiksa secara visual. Teks dan tag konsep terbaca, tidak memotong batas panel. Mockup adalah contoh penempatan, bukan jaminan aman untuk semua shot atau setiap overlay aplikasi.
- Segoe UI regular/semibold benar-benar packed pada file `.blend`. Background FX adalah image packed yang berasal dari preview sebelumnya; tidak membuat ulang aset FX atau ponsel.
- Hash SHA-256 seluruh sembilan sumber yang diperiksa sama sebelum/sesudah: prepared iPhone, UI touchscreen existing, PAD, TX, RX, POWER, MAGNET, FX, dan PNG FX.
- Pemeriksa manifest: **0 error, 0 warning**.
- Paket `ui_overlays_capcut.zip` berisi PNG, daftar teks dan panduan; bukan native project CapCut.

## Scope yang belum selesai

Tidak ada SRT, transkripsi kata-ke-audio, penentuan batas scene, atau klaim timing VO final. Label edukasi bukan transkrip kata per kata dari VO Indonesia–Sunda. Ikon generik ini bukan rekonstruksi UI Apple tertentu.

UI memakai ruang koordinat pixel untuk overlay. Jika dipakai di permukaan layar ponsel, PNG perlu dipasang pada surface/decal existing saat integrasi; bukan meng-append geometri pixel langsung sebagai komponen berskala meter.

Ketujuh kelompok aset terpisah kini selesai. Adapter cutaway, assembly, pengikatan kontrol lintas-aset, sinkronisasi VO sekitar 67,3 detik, QA animasi serta rendering video final tetap belum selesai.
