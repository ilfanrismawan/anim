# Phase 3 — Mechanism components

Status: **selesai, menunggu persetujuan.** Belum ada air/beras/uap/warna panas/tracer listrik (Phase 4), kamera shot (Phase 7), render final, VO, atau CapCut.

## Aset baru: `assets/thermo_sensor.blend` (root `SENS_Root`)
Koordinat ruang rice cooker (origin sama dengan `RC_Root`), jadi langsung pas tanpa offset. Rekonstruksi bergaya dari sensor magnet + logam magnetik + pegas di paten US4234783 (embodiment ke-2) dan US4315138. Klaim C3–C5 berstatus *qualified*; layout produk nyata bisa berbeda.

| Bagian | Peran (bahasa VO) | Catatan visual |
|---|---|---|
| Tutup sensor | menempel ke dasar panci | logam, didorong ke atas oleh per tutup |
| Logam khusus | "logam khusus" | cakram gelap bertekstur, di bawah tutup |
| Magnet | "magnet" | merah/biru: **tanda magnet bergaya untuk anak**, bukan warna produk asli (dicatat di objek) |
| Batang + kaki | ikut turun bersama magnet | baja |
| Per balik | "per" yang menarik magnet turun | memendek saat lepas (skala 1,0 → 0,57) |
| Per tutup, rumah sensor | menahan tutup tetap menekan panci | rumah coklat seperti bakelit |
| Lengan tuas, batang dorong | menghubungkan sensor ke tuas depan | ujung depan naik saat magnet lepas |
| Kontak sakelar + kabel skematis | "memutus listrik untuk memasak" | kontak tembaga-perak; kabel merah/hitam ke terminal pemanas |

**Kontrol:** `attached` (1 = menempel/masak, 0 = lepas), `explode` (SHOT_12), `cutaway` (tutup/rumah/braket terbelah).
**Integrasi:** di scene shot, `RC_Root.lever_down` di-drive dari `SENS_Root.attached`.

## Perubahan aset Phase 2 (diperlukan mekanisme)
- `rice_cooker_body`: alas sekarang **berongga**. Lantai rongga setebal 3 mm dengan lubang sensor r=0,019, ruang mesin di bawahnya, dan pelat dasar. Sebelumnya badan padat, sehingga sensor, tuas, dan kontak akan tertanam di plastik dan tidak terlihat di penampang. Build dan polish dijalankan ulang; hash di manifest diperbarui.

## Uji kontrol (numerik, `reports/phase3_state_test.json`)
| Keadaan | Celah magnet–logam | Celah kontak | Skala per balik |
|---|---|---|---|
| attached=1 (masak) | 0,0 mm | 0,0 mm (tertutup) | 1,00 |
| attached=0,5 | 4,5 mm | 3,8 mm | 0,79 |
| attached=0 (lepas) | 9,0 mm | 7,6 mm (terbuka) | 0,57 |
| explode=1 | 20 mm | — | 1,00 |
- Batang dorong naik 10,5 mm saat lepas → tuas depan terangkat (sesuai C4).
- Bug ditemukan dan diperbaiki: di explode, per balik sempat tertarik 3× → dikunci ke panjang normal.

## Validasi
- Reopen headless kelima aset: semua scrub-deterministik True, 0 mesh tanpa material. Sensor: 30 objek, 12 driver.
- `validate_manifest.py --check-hashes`: 0 error, 0 warning.
- Preview Eevee (`previews/phase3/contact_phase3.png`): penampang memasak, makro sensor menempel vs lepas, lengan + kontak lepas vs masak, explode isometrik, X-ray 3/4 depan.

## Masih terbuka
- Shot 04/05 (lengan + kontak) beda keadaannya belum mencolok di framing preview. Framing final di Phase 7 (SHOT_16) harus close-up ke celah kontak.
- Di explode, kabel dan lengan perlu disembunyikan per shot (sudah dicontohkan di preview).
- Batang dorong masuk ke dinding plastik badan di dekat panel; tidak terlihat di wide, tapi perlu dicek di SHOT_16.
- Warna panas (logam khusus memanas), tracer listrik, air, beras, dan uap → Phase 4.
