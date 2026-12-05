# Validasi RX v001

Status: **LULUS untuk aset penerima konseptual dan preview tahap ini.**

- Dibangun memakai `bpy` pada Blender **5.2.3 LTS**, disimpan sebagai `.blend` terpisah, lalu berhasil dibuka ulang.
- Collection `WC_RX`: **19 objek**, termasuk **8 mesh**, **3 curve**, satu label, root, dan enam anchor. Geometri mesh dasar: **568 vertex / 554 polygon**, tidak termasuk tube hasil evaluasi curve/modifier.
- Tidak ditemukan edge non-manifold atau face degenerat pada mesh dasar.
- Hierarchy lengkap. Enam anchor tersedia untuk pusat, sisi aktif, sisi ponsel, terminal AC A/B, dan input ke modul daya berikutnya.
- Nilai desain 14 putaran, pitch radial sekitar 1,143 mm, diameter kawat 0,7 mm; celah radial nominal sekitar 0,443 mm. Ini parameter visual model, bukan toleransi produk Apple atau validasi listrik.
- Pemeriksaan BVH pada geometri aktual: **0 perpotongan permukaan** antara backing dengan spiral, inner return, atau outer return. Kontak kawat ke terminal memang disengaja; pemeriksaan ini tidak mengklaim audit semua interseksi komponen.
- Dalam exploded context, pusat XY pad/TX/RX sejajar dan normal sisi aktif RX mengarah ke TX. Sisi backing berada ke arah ponsel. Offset ponsel dan jarak antarlapis diperbesar agar komponen terlihat.
- Framing aktual lolos pada hero, top, dan context. Geometri ponsel, pad, dan TX tertaut juga masuk frame context.
- Tiga PNG akhir **800×800** tersedia dan telah diperiksa secara visual. Hero dan top menampilkan lilitan, flex serta terminal; context menampilkan sisi belakang RX berlabel dan sumber lama. Cycles CPU 12 sampel dengan denoising; bukan render final video.
- Pad, TX, dan prepared iPhone dipakai melalui library link. Semua dependency library ditemukan. Tidak ada sumber yang disalin menjadi mesh lokal atau dibuat ulang.
- Hash SHA-256 pad, TX, prepared iPhone, dan sumber iPhone asli sama sebelum/sesudah produksi.
- Pemeriksa manifest: **0 error, 0 warning**.

## Batas penggunaan

Ini model edukasi generik, bukan CAD Apple. Kumparan, backing, flex dan angka dimensinya tidak merepresentasikan part iPhone tertentu yang telah diukur. Normalisasi ukuran dilakukan hanya pada instance ponsel; sumber asli dipertahankan.

Preview adalah exploded illustration. Ponsel lama masih berupa eksterior dan housing pad lama belum memiliki rongga internal. Tidak ada klaim bahwa ketiga modul siap dimasukkan ke housing tertutup tanpa interseksi. Adapter cutaway dan integrasi final dikerjakan nanti secara non-destruktif.

Terminal RX adalah keluaran AC menuju modul daya selanjutnya. Penyearah/pengatur daya, magnet, efek medan, dan animasi belum dibuat. Tidak ada simulasi elektromagnetik, efisiensi, pengujian hardware, atau sertifikasi Qi.

Pekerjaan selesai dan **berhenti pada RX**. Aset berikutnya dalam rencana: **POWER**, belum dimulai.
