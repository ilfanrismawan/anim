# Validasi MAGNET v001

Status: **LULUS untuk aset cincin penyelaras konseptual dan preview tahap ini.**

- Dibuat dengan `bpy` pada Blender **5.2.3 LTS**. File disimpan terpisah dan berhasil dibuka ulang.
- Collection `WC_MAGNET`: **23 objek** — 17 mesh (16 segmen dan carrier), satu root, lima anchor.
- Geometri mesh dasar: **2.112 vertex / 2.080 polygon**, sebelum modifier.
- Tidak ditemukan edge non-manifold atau face degenerat pada mesh dasar.
- Pemeriksaan BVH pada seluruh pasangan segmen: **0 perpotongan permukaan antarse segmen**. Celah sudut desain 2°; bukan toleransi manufaktur produk Apple.
- Hierarchy lengkap; lima anchor tersedia untuk pusat, muka, belakang, sumbu X/Y.
- Pusat XY pad, TX dan ring sejajar dalam context. Jarak Z diperbesar untuk exploded illustration, bukan jarak operasi charging.
- Framing geometri aktual lolos pada hero, top dan context. Sumber pad dan TX tertaut juga masuk frame context.
- Tiga PNG **800×800** tersedia dan diperiksa secara visual: hero, atas, context. Segmen, bevel, carrier dan perbedaan dari kumparan tembaga terbaca. Preview Cycles CPU 12 sampel dengan denoising; bukan render video final.
- Pad dan TX digunakan melalui library link. Semua dependency ditemukan, tidak ada geometri sumber yang dibuat ulang.
- Hash SHA-256 pad, TX, RX, POWER, prepared iPhone dan baterai sama sebelum/sesudah produksi.
- Pemeriksa manifest: **0 error, 0 warning**.

## Batas validasi

Model generik, bukan CAD Apple. Jumlah segmen, dimensi dan material merupakan pilihan ilustratif. Tidak ada peta kutub, magnetisasi, pasangan polaritas, simulasi gaya, pengukuran medan, efisiensi atau sertifikasi yang diuji. Cincin ini tidak dipresentasikan sebagai sumber listrik; kumparan tetap aset tersendiri.

Housing pad sumber belum memiliki rongga. Fit internal ring, kumparan dan driver dalam housing tertutup belum divalidasi. Adapter cutaway non-destruktif tetap diperlukan pada tahap integrasi.

**Berhenti setelah MAGNET.** FX, UI_CHARGE dan animasi belum dibuat pada tahap ini.
