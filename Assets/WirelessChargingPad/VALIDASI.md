# Hasil validasi Wireless Charging Pad v001

Status: **LULUS untuk aset eksternal dan preview tahap ini**.

- Dibuat dengan `bpy` pada Blender **5.2.3 LTS**, disimpan terpisah dan dibuka ulang berhasil.
- Collection aset `WC_Pad`: **21 objek**, termasuk **12 mesh**, satu cable curve, root, dan anchor. Total geometri mesh dasar: **4.392 vertex / 3.752 polygon**, sebelum modifier.
- Tidak ditemukan edge non-manifold atau face degenerat pada mesh dasar.
- Hierarchy lengkap; semua bagian terhubung ke root. Lid dan konektor mempunyai root terpisah untuk penempatan berikutnya.
- Lima anchor tersedia: permukaan pad, pusat calon TX, cable exit, bawah pad, dan ujung konektor.
- Material prosedural; tidak ditemukan image eksternal hilang.
- Tiga PNG **900×900** tersedia: hero, top, underside. Ketiganya diperiksa secara visual. Framing permukaan geometri hasil modifier lolos margin 2,5% pada ketiga kamera.
- Lighting awal terlalu terang, kemudian diperbaiki sebelum preview akhir. Hero dan top memperlihatkan silikon graphite, trim aluminium, kabel dan konektor. Underside memperlihatkan inset serta kaki antiselip. Preview Cycles CPU 16 sampel dengan denoising; tepi reflektif underside masih dapat menampilkan noise tipis yang wajar untuk preview, bukan render final video.
- Tidak ada animasi, model iPhone, TX/RX coil, magnet, atau rangkaian daya dalam aset baru ini.
- Hash SHA-256 kedua file sumber iPhone yang diperiksa sama sebelum/sesudah. Tidak dibuat ulang dan tidak diubah.

## Ruang lingkup

Desain generik diameter 86 mm, bukan spesifikasi produk Apple. Lingkaran permukaan bersifat kosmetik. Indikator adalah elemen desain statis, bukan pembuktian bahwa rangkaian charging telah diimplementasikan. Kabel memiliki bentuk statis; belum diuji deformasi/dinamika.

Tidak ada simulasi elektromagnetik, pengujian kelistrikan atau sertifikasi hardware. Belum dilakukan integrasi dengan ponsel atau shot produksi; normalisasi ukuran sumber ponsel dilakukan nanti melalui instance/root. Source `.blend` tidak perlu diubah.

Append atau link collection **`WC_Pad`** saja. Studio, kamera dan lighting berada pada **`PREVIEW_Studio`** terpisah.

Pekerjaan berhenti pada aset PAD. Tidak melanjutkan ke aset berikutnya.
