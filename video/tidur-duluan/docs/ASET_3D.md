# Aset 3D: "Yang Tidur Duluan, Mukanya Dicoret" (`tidur-duluan`)

Konvensi: Blender 5.2, satuan meter, Z ke atas, wajah/kamera di sisi -Y, Clay/Stylized, Eevee 60 fps. Semua aset fiktif dan tanpa logo merek. Teks hanya ada di layar HP (tanpa tulisan), sesuai aturan tanpa teks hook.

Toolkit clay dipakai ulang dari `video/foto-bertiga/scripts/` (`fb_clay.py`, `build_characters.py`) lewat `scripts/td_common.py`, yang mengarahkan output ke folder ini. File sumber proyek lain tidak diubah.

## Daftar aset (19 Des 2026)

| Aset | File / collection | Dipakai di shot | Kontrol | QA |
|---|---|---|---|---|
| Maneh, Abel Gehu, Asep Stum, Jule | `assets/characters_tidur.blend` → `CHR_maneh`, `CHR_abel`, `CHR_asep`, `CHR_jule` | semua | Rig pivot foto bertiga. Ekspresi `neutral, kaget, ketawa, marah` + baru **`tidur`** (mata merem, mulut ngorok) dan **`kosong`** (tatapan kosong Abel, S14). Jule hanya untuk layar video call | `qa/character_lineup.png`, `character_faces.png` |
| Coretan spidol di muka | di dalam tiap karakter (`obj["fx"]`) | S01, S06, S22, S29–S31 | `set_doodles(P, [...])`: `coret_kumis` (kumis lele), `coret_kacamata` (kacamata bulat), `coret_alis` (alis nyambung), `coret_pipi` (pusaran), `coret_jenggot` (titik-titik, Asep) | `character_faces.png` |
| Pose tambahan | `scripts/build_characters_td.py` → `BC.POSES` | – | `hug_pillow` (S07), `hold_marker` (S01/S28), `sit_floor` (S14/S27), `slump` (S18), `satpam` (S10), `whisper_l` (S16), `run` (S09), `lean_mirror` (S23). Tiduran: `set_lying(P, True, z_top)` | `qa/character_poses.png` |
| Spidol | `assets/props_tidur.blend` → `PROP_Spidol` | S01, S03, S10, S28 | `["tutup"]` 1 = tertutup, 0 = tutup dilepas | `qa/props_contact.png` |
| Helm full-face (tanpa merek) | `PROP_Helm` | S11–S13, S28–S29, S15 | `["visor"]` 0 = kaca tertutup, **0,18 = "kabuka saeutik"**, 1 = terbuka penuh. Origin = pivot kepala karakter: parent ke `{P}_Head` tanpa offset, sembunyikan rambut `{P}_Quiff*` / `{P}_Spike_*` | `props_contact.png` |
| Dua galon kopi | `PROP_Galon_A` (penuh), `PROP_Galon_B` (kosong, rebah) | S08 | `["isi"]` 0..1 tinggi kopi. Ukuran asli galon 19 L; untuk "sebesar badannya" skala di shot | `props_contact.png` |
| HP video call | `PROP_HP` | S01 (cahaya HP), S04 | Layar UI panggilan generik tanpa logo/teks. Muka Jule ditaruh sebagai 3D di depan layar saat shot | `props_contact.png` |
| Arwah lucu + peta terbalik | `PROP_Arwah` (+ `PROP_PetaTerbalik`) | S05, S25 | `["pudar"]` 0..1. Pastel, mata manik, tidak seram. Kompas peta menunjuk ke bawah | `props_contact.png` |
| Gelembung mimpi ikan + helm mini | `PROP_GelembungMimpi` | S15 (igauan Arab) | – | `props_contact.png` |
| Selimut otak, puzzle | `PROP_SelimutOtak`, `PROP_Puzzle` | S26, S27 | Otak tetap dari `video/ngaca-peuting/assets/ASSET_neuro.blend` | `props_contact.png` |
| Sireum gajah (semut berbelalai + kuping gajah) | `PROP_SireumGajah` | S19 ("seberat sireum gajah") | Parent ke `{P}_Head`, muncul dengan scale pop | `props_contact.png` |
| Rumah kardus | `PROP_RumahKardus` | S22B, S24B | Kardus terbuka depan, atap lipat, kain alas. Di shot diskalakan 1,4 | `props_contact.png` |
| Dompet kosong + ngengat | `PROP_Dompet` (ngengat = `PROP_Dompet_Ngengat`) | S23B ("masih miskin") | Ngengat dianimasikan terbang keluar | `props_contact.png` |
| Plang GARUT | `PROP_PlangGarut` | S26B ("jalan ke Garut") | Plang jalan hijau generik, teks "GARUT" + panah | `props_contact.png` |
| Meja lipat + gorengan | `PROP_Meja` | S30B ("mejanya aku makan") | Ada bekas gigitan di sudut dan remahan | `props_contact.png` |
| Lampu tidur, camilan, bantal | `PROP_LampuTidur`, `PROP_Camilan`, `PROP_Bantal` | dressing, S07 | Lampu tidur punya point light sendiri (preset `lampu_tidur`) | `props_contact.png` |
| Kamar Asep Stum | `assets/SET_tidur.blend` → `SET_kamar_gamer` (dirombak dari set begadang) | S01–S18, S24, S27–S28, S31–S32 | Kasur tunggal dibuang; **3 kasur lantai** (`KASUR_MANEH/ABEL/ASEP`), dinding hangat, jam 21.00, karpet besar. Anchor `ANCHOR_Kasur_*`, `ANCHOR_Bantal_*` | `qa/set_contact.png` |
| WC + cermin | collection `SET_wc` (x ±0,8 di sekitar x = 8) | S19–S23, S29–S30 | Keramik, wastafel + **cermin** (`ANCHOR_Cermin`, planar probe), kloset, bak mandi + gayung, bohlam + saklar | `set_contact.png` |
| Lorong | collection `SET_wc` (`LORONG_*`, y −4..0) | S09–S10, S19 | Wainscot kayu, pintu kamar, lampu. `ANCHOR_Lorong_Satpam` untuk Asep di S10 | `set_contact.png` |

Preset lampu (`build_set_td.apply_light_preset`): `malam`, `lampu_kamar`, `pagi` (S31–S32), `wc_gelap` (S20 sebelum saklar), `wc_nyala`. Cermin butuh `scene.eevee.use_raytracing = True` (sudah aktif di file set; shot builder harus ikut menyalakannya).

## Build ulang

```powershell
$B = (Get-ChildItem 'C:\Program Files\Blender Foundation\Blender*\blender.exe' | Select-Object -Last 1).FullName
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_characters_td.py
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_props_td.py
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_set_td.py
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/render_qa_td.py -- chars
```

Urutan penting: set memakai lampu tidur dan camilan dari `props_tidur.blend`. QA: ganti `chars` dengan `props` atau `set`. PNG lama di `qa/tmp/` dibersihkan otomatis per mode; contact sheet disusun dengan FFmpeg.

## Scene per shot (19 Des 2026, timing dari rekaman VO)

Timing sudah dikunci: `scripts/whisper_vo.py` (Whisper) → `scripts/lock_timing.py` → `postproduction/shot_timing.json` (36 shot, frame 1–11995, `"estimasi": false`, plus frame `cuts` untuk shot A/B/C) dan `postproduction/capcut_handoff/subtitle_id_chunks.srt`. Shot baru dari sisipan meme: S22B, S23B, S23C, S30B; S24 diganti.

`scripts/build_shot_scenes_td.py` membuat `scenes/shot_S01.blend` … `shot_S32.blend` (36 file) (1080×1920, 60 fps, Eevee + raytracing untuk cermin, tekstur di-pack). Frame diambil dari `postproduction/shot_timing.json`. Selama file itu masih `"estimasi": true`, frame = perkiraan storyboard. Staging, kamera, pose kunci, ekspresi, coretan, dan lampu sudah ada; animasinya masih tingkat blocking (pose ke pose, siklus jalan sederhana).

- Shot berpotongan (S22B, S24, S25, S26, S28, S30B) memakai marker timeline yang terikat ke kamera A/B/C.
- S04 memakai bingkai HP yang menempel di kamera, S12 memakai helm yang menempel di kamera plus lapisan embun. S26C memakai otak dari `ASSET_neuro.blend`.
- Preview: `scripts/render_preview_td.py` (3 frame per shot, 270×480) → `qa/shots_mid.png`, `qa/shots_1..4.png`, dan `qa/animatic_vo.mp4` (still ditahan per shot, dengan VO asli).

Kalau VO direkam ulang: `python video/tidur-duluan/scripts/whisper_vo.py` → cek/ubah `SUB` dan `SHOTS` di `lock_timing.py` → `python video/tidur-duluan/scripts/lock_timing.py` → build ulang semua shot → preview.

```powershell
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_shot_scenes_td.py            # semua shot
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_shot_scenes_td.py -- S20 S29  # sebagian
& $B -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/render_preview_td.py               # preview + animatic
```

## Belum dibuat
- Animasi halus (lipsync, gerak sekunder, transisi whip-pan yang dipoles) setelah frame dikunci.
- Render penuh 1080×1920.

## Polish otomatis (19 Des 2026)

Dijalankan di `save()` lewat `polish(sh)` di `scripts/build_shot_scenes_td.py`:
- **Lipsync** (`DIALOG`): mulut tokoh buka-tutup per kata dari timing Whisper (`whisper_words_raw.json`), dengan pola buka 6 frame lalu tutup 5 frame. Mulut terbuka memakai `{P}_Mouth_Kaget`. Kalau tokohnya sedang berekspresi kaget, mulutnya bergantian dengan mulut neutral. Shot: S04 (Jule), S14 dan S15 (Abel), S16 (Asep berbisik), S21 (INNAMAA), S29 (Asep "Ini siapa?!"), S30 (Maneh dan Abel).
- **Gerak hidup** (`alive`): modifier Noise kecil di rotasi Head dan Spine untuk semua tokoh yang bangun. Tokoh yang tidur tetap diam, karena "nteu gerak" adalah bagian cerita.
- **Exposure** (`EXPOSURE`): shot malam yang rata-rata luma preview-nya < 40 dinaikkan 0,25–1,3 stop. S12 (POV dalam helm) dan S18 ("gelap!") sengaja tetap gelap.
