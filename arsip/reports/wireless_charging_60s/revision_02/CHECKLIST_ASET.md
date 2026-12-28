# Checklist aset wireless charging — revisi aktif

**7 dari 7 kelompok aset baru selesai dan divalidasi.** Selesai di sini berarti aset terpisah beserta preview diterima, bukan seluruh video atau integrasi internal sudah selesai.

- [x] **PAD** — housing pad, material, kabel, konektor dan anchor.
- [x] **TX** — kumparan pemancar, backing, terminal dan representasi driver.
- [x] **RX** — kumparan penerima, backing, flex dan terminal AC.
- [x] **POWER** — diagram fungsi penyearah, filter dan pengatur pengisian; grafik statis.
- [x] **MAGNET** — cincin penyelaras konseptual, carrier, anchor dan preview bersama pad/TX.
- [x] **FX** — kontur medan berubah, marker AC/DC dinamis, legenda, zona panas, delapan kontrol dan demo diagnostik 2 detik. Bukan solver fisika atau animasi film final.
- [x] **UI_CHARGE** — ikon idle/charging, status “Mengisi daya”, sembilan label scene, 12 PNG transparan dan file Blender. Timing serta penempatan per shot belum dikunci.

## Aset lama yang dipakai ulang

Model iPhone, baterai, tangan, serta lingkungan/lighting/kamera sudah tersedia. Tidak perlu dibuat ulang. Sumber dipertahankan; kesesuaian framing, skala dan penggunaan setiap aset diperiksa saat integrasi.

## Pekerjaan produksi yang belum selesai

- [ ] Adapter cutaway non-destruktif dan pemeriksaan ruang antarkomponen.
- [x] Rig dan tes kontrol FX untuk demo aset; scrub deterministik dan power-off diuji.
- [ ] Integrasi kontrol semua aset dan mekanisme ke animasi film final.
- [ ] Penyelarasan batas scene dengan VO utuh sekitar 67,3 detik.
- [ ] Kamera/lighting per scene, preview bergerak dan QA video.
- [ ] Render final serta handoff CapCut Pro; subtitle hanya setelah timing VO diverifikasi.

## File tahap terbaru

- [UI_CHARGE .blend](D:/Anim/Assets/WirelessChargingUI/wireless_charging_ui_v001.blend)
- [Paket overlay CapCut ZIP](D:/Anim/Assets/WirelessChargingUI/ui_overlays_capcut.zip)
- [Preview sembilan label](D:/Anim/Assets/WirelessChargingUI/previews/ui_labels_contact_sheet.png)
- [Mockup vertikal](D:/Anim/Assets/WirelessChargingUI/previews/ui_vertical_mockup.png)
- [Validasi UI_CHARGE](D:/Anim/Assets/WirelessChargingUI/VALIDASI.md)

Tahap pembuatan aset terpisah selesai dan berhenti pada UI_CHARGE. **Berikutnya adalah integrasi/cutaway dan pengikatan kontrol, disertai sinkronisasi terhadap VO**, bukan membuat ulang aset. Demo FX 2 detik tidak menggantikan timeline film yang mengikuti VO utuh sekitar 67,3 detik. Data status aktif berada di `production_status.json`; daftar berstatus planned pada rencana awal merupakan riwayat sebelum produksi.

## Integrasi storytelling v001 — pembaruan terbaru

Integrasi, timeline VO, kamera/lighting dan preview lengkap kini tersedia di `D:/Anim/arsip/productions/wireless_story_v001`. Lihat `VALIDASI.md` di folder tersebut untuk checklist produksi terbaru; butir integrasi pada bagian lama di atas adalah status sebelum pembaruan ini. Validasi teknis lulus, tetapi staging tangan pada shot pembuka masih menjadi catatan review. Render final belum dijalankan.

## Final render dan paket CapCut Pro — pembaruan terbaru

- [x] Preview diterima pengguna; model dan animasi dipertahankan.
- [x] Semua overlay 2D dihapus.
- [x] 9 shot, 2020 frame, 1080×1920, 30 fps; PNG lossless dan MP4 per scene selesai.
- [x] Validasi geometri, gerak, lighting, decode video, frame count, warna encode dan arsip ZIP.
- [x] VO asli, shot list, SRT opsional, panduan VO dan daftar SFX/BGM disertakan.
- [ ] Editing kreatif di CapCut Pro oleh pengguna.

Paket final: `D:/Anim/arsip/productions/wireless_final_v001/CapCut_Editing_Package.zip`. Semua status integrasi/render yang belum selesai pada bagian terdahulu adalah riwayat sebelum pembaruan final ini.
