# Laporan Fase 7: Sinematografi / blocking shot (28 Nov 2026)

Status: **SELESAI (blocking), berhenti di gate Fase 7.** Belum ada render final.

## Hasil singkat
- **20 scene shot** ada di `scenes/shot_SXX.blend`. Semuanya dibangun ulang oleh `scripts/build_shot_scenes.py`.
- **Struktur scene.** Setiap scene menyalin (append) hanya aset yang dibutuhkan, menambah perbaikan cahaya khusus shot itu, lalu memberi kunci animasi untuk pose karakter, kontrol FX, dan kamera `CAM_SXX` (Track-To).
- **Timing.** Mengikuti VO (shot_plan, unit 30 fps), lalu semua kunci diskalakan x2 ke **60 fps**. Total **4.712 frame = 78,53 dtk**, sama persis dengan VO.
- **Validator.** `validate_shot_diversity` dan `validate_virtual_cinematography` menghasilkan **0 error, 0 warning**. Camera brief sudah diperbarui (20 file).
- **Contact sheet.** Ada di `previews/contact_final/contact_sheet_1..4.png` (awal/tengah/akhir tiap shot). Ringkasannya di `previews/phase7_overview.png`. Iterasi v1 → v3 disimpan di `previews/contact_v1..v3/`.
- **Motion test S11** (shot paling berisiko): `previews/motion_tests/S11_motion_test_60fps.mp4`, 96 frame, 60 fps, 25% res.
- **File pendukung baru:** `render_config.json` (60 fps), `scripts/kw_look.py`, `scripts/kw_pose.py`, `scripts/render_contact_frames.py`, `scripts/render_motion_test.py`, `scripts/make_contact_sheet.py`, `scripts/render_all_contacts.ps1`.

## Perbaikan yang dilakukan di fase ini (semuanya di level shot; master aset tidak diubah)
1. **Cahaya gang datar dan merah muda.** Ditambah `SHOT_KeySun` (elevasi ~16°, dari ujung gang) dan `SHOT_SkyFill` biru. Keduanya dikendalikan `CTRL_Dusk`. Glow pintu ibu diturunkan dari 1,0 ke 0,4 (catatan Fase 2).
2. **Bug anchor kebun dari Fase 2.**
   - Masalah: z `ANCHOR_KidSit` dan `ANCHOR_KidHide` di `SET_kebun_kuburan` terkena ray cast ke **daun pisang**, sehingga anak melayang di atas daun.
   - Perbaikan: tinggi tanah dihitung ulang khusus terhadap terrain (`ground_kebun()`) di S09–S11 dan S16–S18.
   - Master aset tidak diubah. Kalau master mau dibangun ulang suatu saat, perbaiki `build_kebun_kuburan.py` dengan menyembunyikan vegetasi saat ray cast.
3. **Senter tidak menyala.** Spot light diparent ke tulang tangan sebelum matrix-nya dihitung, sehingga lampu jatuh ke titik nol. Sudah diperbaiki, dan lampu juga digeser 0,35 m ke depan lensa supaya tidak tertutup mesh senter itu sendiri.
4. **Kilatan abu-abu saat potong pupil S11.** Pupil anak memantulkan langit pagi. Pantulan pupil dimatikan khusus di S11, jadi frame potong sekarang gelap ke gelap.
5. **Exposure per shot.** Disimpan di `scene["exposure_offset"]` dan dibaca oleh `kw_look`. Dipakai untuk S15 (POV malam) supaya tetap terbaca.

## Penyimpangan dari rencana (tercatat di shot_plan.json, `phase7_deviation`)
| Shot | Rencana | Sekarang | Alasan |
|---|---|---|---|
| S03 | Simetri depan | 3/4 depan, DOF f/9 → f/2,8 | Siluet di ujung gang harus terbaca di samping wajah sebelum push ke mata. |
| S11 | Push-through | Potong tak terlihat di dalam shot, frame 43→45 (60 fps), saat pupil hitam penuh | Kamera tidak bisa menembus mesh buram. Setelah potong, shot lanjut di set mata berskala x38. |
| S12 | Top-down ortho | Perspektif 35 mm | Tinggi sel terbaca saat crane down. |
| S13 | Dolly pull | Dolly pull, lalu 10 frame terakhir pindah ke dalam mata (pupil terang dari dalam) | Menjadi titik match ke bohlam lampu S14 (multi-scale pullback). |
| S14 | Locked | Pull-back cepat dari bohlam (0,8 dtk), lalu terkunci | Portal match-cut. Perbandingan warna tetap di frame terkunci. |

## Catatan untuk render (Fase 9) dan polish
- **Bayangan panjang S05** masih halus atau samar di thumbnail. Cek di render penuh. Kalau kurang terbaca, naikkan `cast_light` atau turunkan `SHOT_KeySun` di shot itu.
- **Sorot senter S08** masih kurang terlihat di jalan. Tambah energi atau perkecil sudut spot saat polish.
- **Pose karakter** masih blocking (lengan agak kaku). Aksi utama sudah terbaca: lari, duduk memeluk lutut, menabuh, menyapu senter, memungut bola.
- **Siluet S19** saat memudar terlihat agak "transparan seperti hantu". Ini sesuai maksud reveal, tapi cek lagi di render penuh.
- **Ruang dan beban render.** Disk D: ~27 GB kosong. Scene shot totalnya ~62 MB. Render final 60 fps berarti 4.712 frame. Sesuai aturan: **satu shot per render → QA → MP4 → gate CapCut**.
