# Validasi TX v001

**LULUS untuk aset TX konseptual dan preview tahap ini.**

- Dibuat menggunakan Blender Python API pada Blender **5.2.3 LTS**. File hasil disimpan terpisah dan berhasil dibuka ulang.
- Collection `WC_TX`: **26 objek**, terdiri dari **17 mesh**, **3 curve**, satu root, dan lima anchor. Mesh dasar berjumlah 640 vertex / 608 polygon; angka tersebut tidak termasuk geometri tube hasil evaluasi curve dan modifier.
- Mesh dasar tertutup: tidak ditemukan edge non-manifold atau face degenerat.
- Seluruh objek TX lokal dan terhubung ke hierarchy. Pad lama tetap merupakan library link, bukan mesh lokal hasil pembuatan ulang.
- Lima anchor tersedia untuk pusat, muka kumparan, terminal A/B, dan input driver.
- Pitch radial desain 1,176 mm dan diameter kawat 0,84 mm memberikan celah radial nominal sekitar 0,336 mm. Ini pemeriksaan ukuran geometri model, bukan toleransi manufaktur atau karakteristik listrik.
- Pemeriksaan BVH pada geometri hasil evaluasi menemukan **0 perpotongan permukaan** antara backing dan spiral, inner return, maupun outer return. Sambungan terminal memang bersinggungan sebagai sambungan yang disengaja.
- Framing geometri aktual lolos untuk kamera hero, top dan context; pad tertaut juga masuk frame context. Library dependency ditemukan.
- Tiga preview **800×800** tersedia dan diperiksa secara visual: hero, atas, exploded context. Lilitan, dua terminal, backing, dan driver terbaca. Preview memakai Cycles CPU, 12 sampel dan denoising; bukan render final video.
- Hash pad sumber, prepared iPhone, serta model iPhone asli sama sebelum dan sesudah produksi. Tidak ada sumber yang diubah.
- Pemeriksa manifest skill: **0 error, 0 warning**.

## Reuse dan batas integrasi

Pad dipakai lewat collection instance dari file sebelumnya. Preview context memperbesar jarak vertikal agar TX terlihat; bukan posisi pengisian nyata. Housing pad lama masih berupa volume padat tanpa rongga. Karena itu belum ada klaim bahwa TX dapat langsung dipasang di dalam housing tertutup tanpa interseksi. Integrasi cutaway nanti perlu adapter non-destruktif, tanpa mengedit sumber pad.

Jumlah 17 lilitan, dimensi, backing, dan tata letak driver adalah pilihan visual konseptual. Bukan desain Apple, skema rangkaian produksi, atau produk bersertifikasi. Tidak ada pengukuran induktansi, watt, frekuensi, efisiensi, atau simulasi medan.

**Tahap selesai dan berhenti pada TX.** RX, rangkaian penyearah penerima, magnet, efek medan dan animasi belum dibuat.
