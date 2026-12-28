---
name: video-bongkar-3d
description: Bikin video edukasi iPhone 3D vertikal (TikTok/Reels/Shorts) gaya "kalau kamu bikin X sendiri" — manekin, exploded view & penampang komponen, caption kata-demi-kata — dari folder proyek berisi References/, Assets/, voice over, dan naskah, memakai Blender (MCP atau CLI) lalu dirakit di CapCut. Pakai saat diminta membuat, menyusun shot list, merender, atau merakit video explainer iPhone seperti ini.
---

# Video Bongkar 3D — Edukasi iPhone (Blender + CapCut)

Skill ini memandu agent (Codex / Claude Code) mengubah **naskah + voice over milik user** menjadi
video explainer 3D 9:16 berdurasi 60–110 detik tentang **cara kerja iPhone dan komponennya**.
Gayanya: penonton jadi "kamu" yang mencoba merakit atau memakai sesuatu, gagal, memperbaiki, lalu
paham kenapa iPhone dibuat seperti itu.

Contoh topik: kenapa baterai bisa kembung, kenapa True Tone hilang setelah ganti layar, cara kerja
Face ID, kenapa iPhone kena air bisa mati belakangan (korosi), cara kerja wireless charging/MagSafe,
lapisan layar OLED & garis hijau, kenapa port charger jadi longgar, kenapa iPhone lemot di suhu dingin.

---

## 0. Isi Folder Skill

```
video-bongkar-3d/
  SKILL.md
  scripts/scan_project.py      # inventaris folder proyek + ekstrak naskah + contact sheet referensi
  scripts/transcribe_words.py  # VO -> words.json (timestamp per kata, naskah sebagai prompt)
  scripts/make_captions.py     # words.json -> captions.srt (CapCut) + captions.ass (ffmpeg)
  scripts/bpy_scene_kit.py     # helper Blender: render vertikal, kamera+DOF, lampu studio, meja servis,
                               #   iPhone generik, tumpukan lapisan layar + animasi bongkar, baterai,
                               #   papan logika, panah 3D, garis ukur, kalender, manekin, penampang
  scripts/assemble.sh          # PNG per shot -> klip MP4 + timeline.json (untuk CapCut) / final via ffmpeg
```
`SKILL_DIR` = folder tempat SKILL.md ini berada. Teruji di Blender 5.2, kompatibel 4.2+.
Warna di helper ditulis dalam sRGB (seperti hex), konversi ke linear dilakukan otomatis.

---

## 1. Input: Folder Proyek User

User menyiapkan satu folder per video, misalnya:
```
<PROYEK>/
  References/     video/gambar referensi gaya (boleh juga referensi foto komponen iPhone asli)
  Assets/         model 3D (.blend .glb .fbx .usdz), tekstur, HDRI, logo brand, musik, SFX, font
  <voice over>    mis. "VO.wav" / "voice over.m4a" (di root atau folder VO/Audio)
  Scripts/ atau Naskah/   naskah (.txt .md .docx .srt)
```
Nama folder tidak harus persis sama. `scan_project.py` mencocokkannya tanpa peduli huruf besar/kecil.

Aturan:
- **Naskah dan VO dari user adalah sumber kebenaran.** Jangan menulis ulang naskah dan jangan memotong
  VO. Kalau ada fakta yang keliru atau meragukan, catat di `_build/research.md` lalu **tanyakan ke user**.
  Jangan mengubahnya diam-diam.
- **Jangan mengubah, memindah, atau menghapus file asli** di References/, Assets/, VO, atau naskah. Semua hasil
  kerja ditulis ke `<PROYEK>/_build/`.
- Folder References/ lebih diutamakan daripada gaya default di §3 kalau keduanya berbeda.
- Pakai aset dari Assets/ dulu. Aset dari luar hanya boleh yang lisensinya jelas (Poly Haven, ambientCG:
  CC0), dan sumbernya dicatat di `_build/credits.md`.

---

## 2. Spesifikasi Output

| Aspek | Nilai |
|---|---|
| Resolusi / FPS | 1080 × 1920 (9:16), 30 fps |
| Durasi | mengikuti VO (biasanya 60–110 dtk) |
| Shot | 25–35 shot, rata-rata 2,5–3,5 dtk, tidak ada shot > 6 dtk |
| Export CapCut | 1080p, 30 fps, H.264, bitrate "Disarankan/Tinggi" |
| Loudness | VO ≈ −14 LUFS; BGM jauh di bawah VO (≈ −20 dB relatif) |
| Safe zone | x 80–1000 px, y 300–1450 px (hindari tombol TikTok di kanan dan bawah) |

---

## 3. Identitas Visual (edisi iPhone)

### 3.1 Karakter "kamu"
Manekin semi-low-poly dengan anggota tubuh tersegmen, kulit sawo matang flat, dan wajah minimal.
Kostumnya tetap di semua video: kaos warna brand user dengan logo kecil di dada, celana khaki, sandal.
Untuk adegan di meja servis tambahkan apron/sarung tangan antistatis. Karakter ini memegang iPhone,
mengecas, menjatuhkannya, membongkar dengan obeng, atau berdiri bingung. NPC (pelanggan, teman)
bentuknya sama tapi warna kaosnya beda.
Kit menyediakan `mannequin()` sebagai placeholder. Untuk gerakan tangan yang luwes, pakai karakter
ber-rig (Rigify/Mixamo) dengan proporsi dan warna yang sama.

### 3.2 iPhone & komponen
- **Generik dan tanpa logo.** Jangan menampilkan logo Apple, wordmark, atau UI iOS yang ditiru persis.
  Kata "iPhone" boleh diucapkan dan muncul di caption. Kalau Assets/ punya model iPhone, hapus atau sembunyikan logonya.
- Skala nyata dalam meter (± 71,5 × 147,6 × 7,8 mm). Kamera close-up butuh `clip_start=0.001`.
- Bentuk komponen harus **masuk akal secara teknis** (urutan lapisan layar, letak baterai, papan logika,
  Taptic Engine, modul kamera, port), tapi boleh disederhanakan. Ketebalan lapisan boleh dibesarkan supaya
  terbaca; sebut di caption atau VO kalau perbandingan ukurannya penting.
- Kode warna yang konsisten: arus listrik = kuning/oranye, ion lithium = biru muda, panas = merah-oranye,
  air/cairan = biru muda transparan, korosi = hijau kebiruan.

### 3.3 Set / lokasi
- **Meja servis** (set utama): alas antistatis biru atau hijau, meja kayu, obeng pentalobe/Y, spudger,
  suction cup, pinset, mikroskop, solder station, hot air, lampu ring. Gunakan `workbench()` + `studio_light()`.
- **Kehidupan sehari-hari** untuk adegan sebab-akibat: kamar dengan colokan dan HP dicas semalaman,
  motor di jalan saat hujan, kantong celana, dashboard mobil yang panas, kamar mandi.
- Kalau naskah menyebut toko atau brand servis user, tampilkan brand itu di dinding, kalender, atau alas meja.

### 3.4 Bahasa visual (pakai minimal 6 jenis per video)
1. **Wide establishing**: karakter dan iPhone di lokasi.
2. **Exploded view**: iPhone atau layar dibongkar per lapisan dengan `display_stack()` + `explode_stack()`,
   lapisan berhenti berjajar lalu diberi label 3D.
3. **Penampang / cutaway**: baterai dibelah (anoda, separator, katoda, elektrolit), port dibelah,
   kamera dibelah, memakai `section_cut()`.
4. **Macro DOF**: chip, konektor flex, pin port, butir korosi, f/2–4, fokus tajam.
5. **Mikro / abstrak**: ion lithium berpindah, elektron mengalir, molekul air, titik-titik inframerah
   Face ID, ditaruh di latar polos.
6. **Overlay diagram 3D**: panah merah untuk arah gerak/gaya, garis ukur dengan label ("0,3 mm"),
   label lapisan. Semuanya objek di ruang 3D, bukan tempelan 2D.
7. **Time-skip**: kalender sobek, jam, atau persentase baterai/indikator kesehatan baterai yang turun.
8. **Gag kegagalan**: layar ghost touch, baterai menggembung sampai layar terangkat, iPhone mati
   setelah kehujanan, kabel charger copot sendiri.
9. **Gerak kamera**: dolly-in, orbit kecil, kamera menembus casing masuk ke dalam iPhone, whip transition.
10. **Outro**: iPhone utuh kembali dirakit, kamera mundur.

---

## 4. Pola Naskah (acuan)

Naskah dari user tetap dipakai apa adanya. Pola ini dipakai untuk (a) memetakan kalimat ke shot,
(b) memberi saran kalau user minta, dan (c) mengenali bagian penting yang butuh shot kuat.
```
HOOK         "Kalau kamu [tumpuk kaca sama panel yang bisa nyala], kamu udah punya [layar]."
LOOP x3–6    "Tapi [masalah]." → "Jadi kamu [solusi]." → "Soalnya [sains singkat + analogi]." → "Namanya [istilah]."
MITOS        "Orang bilang [anggapan]. Padahal [fakta]."
PANTES       "Pantes [hal yang sering dialami pengguna iPhone]."
TIPS         "Nah, makanya kalau [situasi], jangan [kesalahan umum]."
PENUTUP      "Selamat, kamu udah bikin [X]. Habis ini mau kita bongkar apa?"  (atau penutup versi user)
```
- **Hook, "pantes", dan penutup** harus mendapat shot paling kuat (gerak kamera, gag, atau reveal).
- **Fakta iPhone** dicek ke Apple Support (support.apple.com), panduan iFixit, datasheet/paper
  baterai Li-ion, dan sumber teknik tepercaya. Hindari klaim spesifik model kalau naskah tidak menyebut modelnya.
- **Keselamatan**: jangan menggambarkan langkah DIY yang berbahaya sebagai tutorial (menusuk/memanaskan
  baterai, membuka iPhone yang menggembung). Tunjukkan risikonya secara visual. Kalau naskah menyebutnya,
  biarkan rekomendasi "bawa ke teknisi" terdengar natural.

---

## 5. Caption

- Huruf kecil semua (kecuali singkatan seperti "IC", "OLED", "USB-C"), tanpa titik akhir; tanda tanya tetap ditulis.
- Font sans geometris tebal: Plus Jakarta Sans Bold, fallback Poppins SemiBold/Bold. Di CapCut, impor
  font dari Assets/ kalau ada; kalau tidak ada, pilih font bold geometris yang paling mirip.
- Putih #FFFFFF tanpa kotak, dengan bayangan lembut (opacity ±45%, blur kecil) dan outline sangat tipis atau tanpa outline.
- Ukuran: lebar teks ±40 px per karakter di frame 1080 (frasa 20 karakter ≈ 790 px).
  ASS: `Fontsize` 112 (default `make_captions.py`). CapCut: atur skala sampai lebarnya setara.
- Posisi: tengah horizontal, baseline ±1285 px dari atas (±66% tinggi frame).
- **Build-up kata demi kata**: dalam satu frasa (1–4 kata), kata bertambah satu per satu tepat saat diucapkan.
  Di frasa baru, layar dikosongkan lalu mulai lagi. Maksimal 1 baris dan ±22 karakter.
- `make_captions.py` membuat **SRT** (impor ke CapCut, setiap baris SRT = satu langkah build-up) dan **ASS** (ffmpeg).
  Jangan memakai auto-caption CapCut karena tidak menghasilkan efek build-up dan ejaannya sering salah.

---

## 6. Audio
- **VO**: file dari user, jangan dipotong atau diubah tempo. Boleh dinormalisasi ke −14 LUFS dan diberi
  noise reduction ringan kalau perlu (di CapCut: "Kurangi kebisingan" / "Normalisasi kenyaringan").
- **BGM**: dari Assets/ (atau musik bebas royalti dari library CapCut), playful dan ringan, volumenya turun saat VO bicara.
- **SFX**: klik obeng, suction cup, "pop" konektor flex, desis panas, tetes air, notifikasi charging, whoosh transisi.
  Pakai Assets/ dulu, lalu library CapCut. Satu SFX untuk tiap aksi penting, dan jangan lebih dari 2 SFX bersamaan.

---

## 7. Workflow Agent

Semua output ada di `<PROYEK>/_build/`:
```
_build/inventory.json  naskah.txt  refs/*.jpg  style_notes.md  research.md  credits.md
_build/words.json  shots.json  captions.srt  captions.ass
_build/blender/project.blend  _build/renders/<id>/####.png
_build/out/clips/<id>.mp4  _build/out/timeline.json
```

### Langkah 0: Kenali proyek & tools
1. `python SKILL_DIR/scripts/scan_project.py <PROYEK>`. Baca `inventory.json` dan `naskah.txt`.
2. Buka setiap `refs/*_sheet.jpg`. Tulis `style_notes.md` (pacing, sudut kamera, palet, gaya caption, hal
   yang berbeda dari §3). Jangan menyalin nama, logo, atau karakter channel referensi.
3. Cek tools yang tersedia di sesi ini:
   - **Blender MCP** (nama tool bervariasi, misalnya `execute_blender_code`, `get_scene_info`,
     `get_viewport_screenshot`, `import_*`) → mode LIVE. Kalau tidak ada, pakai mode CLI (`blender -b`).
   - **CapCut MCP/tool** (misalnya pembuat draft, `add_video`, `add_audio`, `add_subtitle`/`add_text`,
     `save_draft`/`export`) → rakit di CapCut. Kalau tidak ada, fallback ke `assemble.sh` (ffmpeg).
   Baca deskripsi tiap tool. Jangan menebak nama atau parameternya.
4. Kalau info brand (nama, warna, logo) tidak ada di Assets/ atau naskah, tanyakan sekali ke user.

### Langkah 1: Cek fakta
Baca naskah kalimat per kalimat. Untuk setiap klaim teknis, catat sumber atau status ✅/⚠️ di `research.md`.
Kalau ada ⚠️, laporkan ke user bersama usulan perbaikan sebelum render final. Render preview tetap boleh jalan.

### Langkah 2: Timing dari VO
1. `python SKILL_DIR/scripts/transcribe_words.py "<file VO>" _build/words.json --prompt _build/naskah.txt --model medium`
2. Samakan ejaan setiap kata di `words.json` dengan naskah (istilah: OLED, IC, flex, True Tone, Face ID, dll.).
   Timestamp jangan diubah, kecuali ada kata yang hilang.
3. `python SKILL_DIR/scripts/make_captions.py _build/words.json _build/captions.ass --srt _build/captions.srt`

### Langkah 3: Shot list (`_build/shots.json`)
Satu kalimat/frasa = satu shot. Kalimat > 4 dtk dipecah jadi 2 shot. `dur` diambil dari words.json:
mulai di kata pertama kalimat, berakhir di kata pertama kalimat berikutnya.
```json
{"id": "S07", "line": "jadi kamu selipin lapisan sentuh", "t0": 18.42, "dur": 2.9,
 "type": "exploded", "location": "meja_servis",
 "camera": {"lens_mm": 60, "move": "dolly_in", "fstop": 2.8},
 "assets": ["Assets/Models/iphone.glb"], "action": "lapisan sentuh turun dan masuk di antara kaca dan panel",
 "overlays": [{"kind": "label", "text": "lapisan sentuh"}, {"kind": "arrow_red", "dir": "down"}],
 "sfx": ["click_soft"]}
```
`type` ∈ wide | exploded | cutaway | macro | micro | diagram | timeskip | gag | outro. Jangan pakai tipe dan sudut
yang sama lebih dari 2 shot berturut-turut. Tunjukkan ringkasan shot list ke user sebelum render final.

### Langkah 4: Blender
Muat kit di awal setiap eksekusi kode:
```python
import sys; sys.path.insert(0, r"SKILL_DIR/scripts")
import importlib, bpy_scene_kit as K; importlib.reload(K)
```
**Mode LIVE (Blender MCP):**
- **Jangan** memanggil `read_factory_settings` dan jangan menghapus objek user. `K.reset_scene("S07")`
  otomatis hanya **membuat Scene baru**. Satu shot = satu Scene bernama sesuai `id`.
- Bangun shot sedikit demi sedikit (set → objek → kamera → animasi). Setelah tiap tahap, ambil viewport
  screenshot atau render still 50% lalu periksa: skala, objek tembus, framing 9:16, logo tidak muncul.
- Simpan berkala ke `_build/blender/project.blend` (`K.save_blend(...)`, otomatis sebagai copy di sesi live).
- Render animasi **jangan** dijalankan di sesi live karena MCP bisa timeout dan UI freeze. Gunakan
  `K.render_in_background(blend, "_build/renders/s07", scene="S07")`, lalu pantau `render.log` dan jumlah PNG.

**Mode CLI:** satu script per shot, `blender -b -P _build/blender/build_s07.py`. Script tersebut memanggil
`K.reset_scene()`, membangun shot, `K.render_frames(...)`.

**Umum:**
- Impor aset: `.glb/.gltf` → `bpy.ops.import_scene.gltf`, `.fbx` → `import_scene.fbx`, `.blend` → append
  (`bpy.data.libraries.load`). Normalisasi skala ke ukuran nyata dan apply transform.
- `K.setup_render(frames=(1, n), preview=True)` untuk preview (50%), `preview=False` untuk final.
  EEVEE untuk semua shot. Cycles hanya untuk shot macro/kaca yang butuh refraksi akurat.
- Jumlah frame per shot = `ceil(dur × 30) + 6` (sisa 6 frame untuk trim dan transisi di CapCut).
- Render ke PNG sequence: `_build/renders/<id lowercase>/####.png`.
- Cek kit: `blender -b -P SKILL_DIR/scripts/bpy_scene_kit.py -- --demo-iphone --out /tmp/demo --preview`.

### Langkah 5: Klip
`bash SKILL_DIR/scripts/assemble.sh _build --clips-only` → `out/clips/<id>.mp4` + `out/timeline.json`
(posisi mulai, durasi, kalimat, SFX tiap shot).

### Langkah 6: Rakit di CapCut
Kalau tool CapCut tersedia:
1. Buat draft/proyek baru: nama = nama folder proyek, kanvas 9:16 1080×1920, 30 fps.
2. Track video utama: masukkan klip dari `timeline.json` sesuai urutan dan `start`. Pakai cut biasa. Transisi
   (blur/whoosh) maksimal 3–4 di seluruh video, hanya di pergantian bagian.
3. Audio: VO di 0:00 (volume 100%), BGM di track kedua (±15–25%, fade out 1 dtk di akhir), SFX sesuai `sfx` di timeline.
4. Caption: impor `_build/captions.srt` sebagai track teks, lalu terapkan style §5 ke **semua** teks (font, ukuran,
   posisi, bayangan, tanpa background, tanpa animasi masuk/keluar).
5. Jangan menambahkan filter, stiker, template, efek otomatis, atau watermark/end card bawaan CapCut.
6. Simpan draft. Kalau tool bisa export, export dengan spesifikasi §2 ke `_build/out/final.mp4`. Kalau tidak bisa,
   beri tahu user bahwa draft sudah siap (biasanya CapCut perlu dibuka ulang supaya draft muncul) beserta setting export-nya.

Kalau tool CapCut tidak ada atau gagal: `bash SKILL_DIR/scripts/assemble.sh _build --vo "<VO>" --bgm "<musik>"`
→ `out/final_ffmpeg.mp4` (caption ASS di-burn). Sampaikan ke user bahwa ini hasil fallback.

### Langkah 7: QC (wajib sebelum diserahkan)
- [ ] 1080×1920, 30 fps, durasi = durasi VO (± 0,2 dtk), tidak ada frame hitam/flash di antara klip.
- [ ] Ambil 1 frame per shot dari video final dan **lihat sendiri**: tidak ada logo Apple/merek lain, skala
      iPhone wajar, tidak ada objek tembus, caption tidak menutupi bagian yang sedang dijelaskan.
- [ ] Caption sinkron (selisih ≤ 3 frame) dan ejaannya sama dengan naskah.
- [ ] VO jelas di atas BGM/SFX; loudness ±−14 LUFS (`ffmpeg -af ebur128`).
- [ ] Semua ⚠️ di `research.md` sudah dijawab user; `credits.md` lengkap.

---

## 8. Hindari
- Mengubah naskah atau VO tanpa persetujuan user, atau mengubah file di folder sumber.
- Logo Apple, UI iOS yang ditiru persis, nama/logo/karakter channel referensi.
- Visual yang secara teknis salah (urutan lapisan, letak komponen, arah arus) hanya demi estetika.
- Overlay 2D datar; caption berkotak, 2 baris, atau beranimasi pop.
- Kamera statis lebih dari 2 shot berturut-turut; shot lebih dari 6 dtk.
- Reset Blender ke pengaturan pabrik atau render animasi panjang di sesi Blender live.
- Render final sebelum user menyetujui ringkasan shot list dan preview.
