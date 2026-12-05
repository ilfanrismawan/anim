# Validasi POWER v001

Status: **LULUS untuk diagram fungsi 3D dan preview tahap ini.**

- Dibuat menggunakan `bpy` pada Blender **5.2.3 LTS**. File disimpan terpisah dan berhasil dibuka ulang.
- Collection `WC_POWER` memiliki **43 objek**: **9 mesh**, **14 curve**, **9 label**, empat root dan tujuh anchor.
- Geometri mesh dasar: **72 vertex / 54 polygon**, sebelum modifier. Tube diagram dan label tidak termasuk hitungan tersebut.
- Tidak ditemukan edge non-manifold atau face degenerat pada mesh dasar.
- Semua objek diagram terhubung ke hierarchy. Setiap blok fungsi mempunyai root sendiri yang membawa label dan glyph.
- Tujuh anchor tersedia: dua input AC, keluaran penyearah, keluaran filter, BAT positif/negatif, dan pusat modul.
- Framing geometri aktual dan label lolos untuk hero, top dan context. RX dan baterai tertaut masuk frame context.
- Tiga PNG **900×900** tersedia dan diperiksa secara visual. Label fungsi, grafik statis, serta urutan RX → POWER → baterai terbaca. Preview memakai Cycles CPU 12 sampel dengan denoising; bukan render video final.
- RX dan baterai dipakai melalui library link. Collection baterai hanya komponen editable; studio, kamera, lampu dan Cube ekstra dikecualikan. Semua library dependency ditemukan.
- Hash SHA-256 RX, baterai, TX, pad dan prepared iPhone sama sebelum/sesudah produksi.
- Pemeriksa manifest: **0 error, 0 warning**.

## Validasi makna visual

Penyearah digambarkan menghasilkan sinyal unipolar berdenyut. Filter ditunjukkan mengurangi ripple, kemudian blok pengatur melambangkan pengendalian keluaran menuju baterai. Grafik ternormalisasi, tanpa satuan, nilai listrik, atau waktu aktual. Garis rata terakhir bukan klaim arus/tegangan pengisian selalu konstan.

Tiga blok merupakan pemisahan fungsi untuk mengajar. Tidak menyatakan iPhone memiliki tiga chip atau PCB sebesar panel ini. Tidak ada netlist, simulasi, verifikasi hardware, efisiensi, atau kesesuaian Qi yang diuji. Ukuran panel adalah ukuran ilustrasi dan tidak divalidasi untuk fit ke dalam housing ponsel.

Panah preview adalah alur fungsi. Tidak dibuat kabel ke terminal baterai nyata yang polaritas/pinout-nya belum diverifikasi. Bentuk dan material sumber lama dipertahankan.

**Berhenti setelah POWER.** Magnet penyelaras, efek medan dinamis dan animasi belum dimulai pada tahap ini. Aset berikutnya sesuai rencana adalah **MAGNET**.
