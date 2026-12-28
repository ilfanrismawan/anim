# Aset 3D: “Mie Ayam Multiverse”

Library aset reusable untuk naskah absurd yang diberikan. Model mengikuti konvensi proyek D:\Anim: Blender 5.2+, skala meter, clay/stylized matte, satu collection per aset, root bernama `*_Root`, penamaan berprefix, dan sisi wajah/hero mengarah ke `-Y`.

> **Arah terbaru (17 Des 2026):** video ini dibuat **True One-Shot**, baca `docs/ONE_SHOT_BIBLE.md`. VO sudah ada (54,75 dtk, timing di `audio/vo_words.json`). Karakter Sundel dipakai dari `assets/sundel_baddie/`, baca `docs/SUNDEL_BADDIE_DESIGN.md`; versi `CHR_Sundel_Bogo_Helmet` menjadi arsip. Tokoh utama dipakai dari `assets/mie_ayam_tokoh/`, baca `docs/MIE_AYAM_DESIGN.md`; `CHR_MieAyam_Transformed` menjadi arsip. Pak Wowo dipakai dari `assets/pak_wowo/`, baca `docs/PAK_WOWO_DESIGN.md`. PNS streamer dan set mejanya dipakai dari `assets/pns_streamer/`, baca `docs/PNS_STREAMER_DESIGN.md`. Kipas (scroll dan masuk angin) dipakai dari `assets/kipas/`, baca `docs/KIPAS_DESIGN.md`; `PROP_Kipas_Scroll_Phone` menjadi arsip. Risoles isi skuter yang berubah jadi bubur lemu dipakai dari `assets/risoles/`, baca `docs/RISOLES_DESIGN.md`; `PROP_Risoles_Vario_160_Hybrid` menjadi arsip. Ramen matcha isi KTP dipakai dari `assets/ramen/`, baca `docs/RAMEN_DESIGN.md`; `PROP_Ramen_Matcha_KTP` menjadi arsip. Guling pembersih WC dipakai dari `assets/guling/`, baca `docs/GULING_DESIGN.md`; `PROP_Bolster_Ngambek_WC` menjadi arsip. Badai cicilan dipakai dari `assets/badai/`, baca `docs/BADAI_DESIGN.md`; `PROP_Cicilan_Storm_Fan` menjadi arsip. Semua karakter baru memakai helper `scripts/char_lib.py`.

## File

- `assets/absurd_assets.blend` — library gabungan, berisi collection aset dan scene lineup QA.
- `assets/<nama_collection>.blend` — satu file appendable per collection.
- `assets/polished/absurd_assets_polished.blend` — revisi polish; file awal tetap tersedia.
- `assets/polished/<nama_collection>_polished.blend` — revisi terpisah per aset.
- `scripts/build_assets.py` — generator lengkap dan deterministik.
- `scripts/polish_assets.py` — pass polish non-destruktif yang membuka library awal dan menulis ke `assets/polished/`.
- `scripts/verify_assets.py` dan `scripts/verify_combined.py` — pemeriksaan struktur file hasil builder.
- `qa/assets_lineup.png` — render lineup untuk pemeriksaan bentuk dan keterbacaan.
- `qa/polished_assets_lineup.png` — preview versi polish.
- `project_brief.json`, `storyboard.md`, `shot_plan.json`, `camera_briefs/` — rencana visual tahap berikutnya dari VO yang diberikan.
- `source_vo.md` — salinan VO sumber; timing storyboard masih estimasi sampai audio direkam dan disejajarkan.
- `scenes/blocking/S01_blocking.blend`–`S13_blocking.blend` — 13 scene Blender terpisah untuk blocking; aset tetap tertaut dan beberapa set kamar/kitchen dipakai ulang.
- `renders/blocking/S01/`–`S13/` — lima sampel frame per shot, 35% dari resolusi target 1080×1920.
- `previews/blocking/contact_MASTER_ALL.png` dan `Sxx_contact.png` — contact sheet untuk QA komposisi dan gerak kamera.
- `scripts/build_blocking_scenes.py` dan `scripts/make_blocking_contacts.py` — builder blocking dan pembuat contact sheet.
- `reports/blocking_build.json` — ringkasan jumlah scene, frame preview, dan status timing.

## Isi library

| Collection | Kegunaan dalam naskah |
|---|---|
| `CHR_MieAyam_Transformed` | Tokoh yang berubah jadi mie ayam, dengan mangkuk mie sebagai detail utama. |
| `CHR_Sundel_Bogo_Helmet` | Sundel bergaya clay dengan helm biru generik tanpa merek dan torso yang tersambung. |
| `PROP_Risoles_Vario_160_Hybrid` | Risoles goreng yang menyatu dengan skuter generik, ditambah spoke roda dan lampu depan. |
| `CHR_PakWowo_to_SpeakerMasjid` | Pak Wowo dan kabinet speaker masjid dalam satu aset transformasi, kini lengkap dengan kaki dan sepatu. |
| `PROP_Ramen_Matcha_KTP` | Ramen matcha hangat dengan kartu identitas generik tanpa data pribadi. |
| `PROP_Kipas_Scroll_Phone` | Kipas meja dengan ponsel dan feed generik tanpa logo platform. |
| `CHR_PNS_StreamCreator` | Karakter streamer pegawai negeri generik dengan ring light, ponsel, mikrofon, dan kartu identitas. |
| `PROP_Bolster_Ngambek_WC` | Guling berekspresi ngambek bersama sikat dan bentuk WC yang jelas. |
| `PROP_Cicilan_Storm_Fan` | Kipas meja dikelilingi koin sebagai visual badai cicilan. |
| `PROP_Tiang_TTD_BuburLemu` | Tiang lampu dan kertas tanda tangan berdampingan dengan mangkuk bubur lemu. |

## Pakai

Di Blender, gunakan **File → Append**, pilih salah satu file di `assets/`, buka `Collection`, lalu append collection yang namanya sama dengan file. Instansikan collection dari root untuk menjaga proporsinya dan memakai ulang aset pada beberapa shot. Scene lineup hanya untuk QA; labelnya bukan bagian dari model aset.

Jalankan ulang builder dari root repo:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b -t 8 -P '.\ketika-maneh-jadi-mie-ayam\scripts\build_assets.py'
```

Scene blocking berisi gerak kamera dan beberapa gerak objek sederhana untuk mengecek framing; ini belum render final atau integrasi audio. Semua timing tetap provisional sampai VO direkam dan disejajarkan. Bentuk dibuat sebagai interpretasi komedi dari VO, bukan klaim atau rekonstruksi objek nyata.

## Versi polish

Polish menambahkan transisi bahu Sundel, spoke dan lampu skuter, kaki Pak Wowo, WC lengkap, uap ramen, hembusan kipas, alis ekspresif, garnish mie, dan bump material yang lebih halus. Versi ini menargetkan prop readability di preview vertikal dan tetap berupa model master statis.

## Scene one-shot

Versi yang dipakai untuk video ini adalah `scenes/ONESHOT.blend`: 3.285 frame, 60 fps, satu kamera tanpa potongan. Environment tiap babak ada di `assets/env_oneshot/ENV_OneShot.blend`. Cara build, peta kamera, dan tabel sambungan ada di `docs/ONE_SHOT_BIBLE.md`. Animatic ber-VO: `qa/oneshot/oneshot_animatic.mp4` (432×768, untuk menilai alur, bukan kualitas akhir).

Render final selesai 17 Des 2026 (`renders/mie_ayam_FINAL.mp4`). Urutan: `segments.txt` -> Vast.ai -> `scripts/gabung_final.py` -> `scripts/buat_audio_sub.py renders/oneshot_final_vo.mp4 renders/mie_ayam_FINAL.mp4`.

Audio & teks: ukuran/posisi teks di `postproduction/pengaturan_teks.json`, lalu `python scripts/buat_audio_sub.py cek` (gambar contoh) dan `teks` (pasang). SFX/BGM diubah di skrip itu, lalu `audio`. Palet suara: `tools/post/horor.py`.
