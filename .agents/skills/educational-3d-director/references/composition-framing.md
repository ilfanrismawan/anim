# Komposisi & Framing Sinematik untuk 9:16 (wajib dibaca sebelum menaruh kamera)

Dokumen ini menggantikan kebiasaan lama "arahkan kamera ke target, subjek di tengah, lensa 32–38mm".
Kebiasaan itu yang membuat frame terasa datar: subjek selalu di tengah, ruang kosong tidak bercerita,
kepala kepotong subtitle, dan semua shot terlihat diambil dari tinggi dada yang sama.

Prinsip dasar: **dalam 0,5 detik penonton harus tahu ke mana harus melihat dan kenapa.**
Setiap frame punya satu subjek utama, satu alasan komposisi, dan ruang yang sengaja dipakai.

Helper Blender: `scripts/compose_camera.py` (penempatan subjek di titik sepertiga, cek safe zone,
overlay grid ke PNG QA). Lihat bagian 11.

---

## 1. Peta frame 1080×1920 (jangan ditebak, pakai angka ini)

Koordinat ternormalisasi mengikuti `world_to_camera_view` Blender: `x` 0 = kiri, 1 = kanan;
`y` 0 = **bawah**, 1 = **atas**.

| Elemen | Piksel (dari atas) | `y` normal | Kegunaan |
|---|---|---|---|
| Zona UI atas TikTok (tab Following/For You) | 0–160 | 0,917–1 | Jangan taruh mata/objek kunci |
| Garis sepertiga atas | 640 | 0,667 | **Garis mata** untuk MCU/CU/MS |
| Tengah frame | 960 | 0,5 | Simetri, konfrontasi |
| Garis sepertiga bawah | 1280 | 0,333 | Batas bawah elemen penting |
| Pita subtitle channel (y=1385, Arial Black 84) | ±1300–1470 | 0,234–0,323 | **Wajib bersih** dari wajah, teks diegetik, layar HP |
| Zona caption/username/musik TikTok | 1500–1920 | 0–0,22 | Hanya lantai, kaki, tekstur |
| Kolom tombol kanan (like/komen/share) | x 940–1080, y 700–1500 | x 0,87–1 | Jangan taruh objek kunci di kanan bawah |

**Zona aman subjek utama:** `x 0,06–0,86`, `y 0,34–0,91`.
Titik kuat (power points) yang dipakai: **sepertiga atas kiri (0,333; 0,667)** dan **sepertiga atas kanan
(0,667; 0,667)**. Titik sepertiga bawah (y 0,333) mepet pita subtitle: pakai hanya untuk elemen sekunder
(tangan, properti kecil), bukan wajah.

Akibatnya, frame vertikal channel ini secara alami **berat di atas**: wajah, mata, layar HP, dan hantu
hidup di 2/3 atas; 1/3 bawah diisi tubuh, meja, lantai, foreground gelap, atau ruang negatif.

---

## 2. Rule of thirds dan kapan sengaja dilanggar

**Default: rule of thirds.**
- Satu tokoh: mata di garis sepertiga atas, badan di garis vertikal kiri **atau** kanan.
- Tokoh menghadap/melihat ke arah ruang kosong (lihat bagian 3).
- Dua elemen (tokoh + HP, tokoh + pintu): masing-masing di garis vertikal yang berbeda, atau satu di
  sepertiga atas dan satu di sepertiga bawah (diagonal).
- Horizon/garis lantai-dinding **tidak pernah** di tengah frame: taruh di sepertiga atas (penekanan lantai,
  kesan tertekan) atau sepertiga bawah (penekanan ruang di atas kepala, kesan sendirian).

**Komposisi tengah/simetris dipakai dengan sengaja**, bukan karena malas:
- Konfrontasi: hantu atau tokoh menatap lurus ke lensa (B1 horor, beat klimaks).
- POV di lorong/pintu yang simetris: rasa terjebak, tidak ada jalan keluar.
- Komedi deadpan: tokoh berdiri kaku di tengah, simetris, menatap kamera setelah kejadian absurd (B2).
- Macro objek tunggal (layar HP, jam) yang memang harus terbaca penuh.

Tulis alasannya di storyboard (`composition_rule: center_symmetry — konfrontasi`). Tanpa alasan, pindahkan
ke titik sepertiga.

Aturan tambahan yang dipakai sinematografer:
- **Golden ratio / phi grid** (0,382 / 0,618): versi lebih lembut dari sepertiga, cocok untuk CU wajah.
- **Diagonal / segitiga:** susun 3 elemen (mata tokoh, HP, pintu) membentuk segitiga atau garis diagonal
  agar mata penonton bergerak melintasi frame.
- **Leading lines:** garis lantai, rak, kabel charger, lorong, sorot senter harus mengarah ke subjek, bukan
  keluar frame.

---

## 3. Ruang di dalam frame: headroom, look room, lead room

- **Headroom:** CU/MCU: puncak kepala 3–8% di bawah tepi atas, atau sedikit terpotong di dahi untuk CU
  emosional. Jangan menyisakan ruang kosong besar di atas kepala, kecuali disengaja (ada sesuatu di
  atas, atau ingin terasa kecil/sendirian).
- **Look room / nose room:** tokoh menoleh ke kiri → tokoh di sepertiga **kanan**, ruang kosong di kiri.
  Ruang itu tempat yang dilihat tokoh.
- **Lead room:** objek/tokoh bergerak ke kanan → mulai di kiri, sisakan ruang di depan arah gerak.
- **Ruang negatif horor (B1):** pelanggaran yang disengaja: tokoh menghadap ke kanan tapi ruang kosong
  ada **di belakangnya** (kiri). Penonton menatap ruang kosong itu dan menunggu sesuatu muncul. Gelap +
  pintu/jendela di ruang itu.

---

## 4. Ukuran shot untuk layar vertikal

Penonton menonton di HP: subjek harus lebih besar daripada di film bioskop. Target bauran per video:
**±60% MCU/CU/ECU, ±30% MS/MLS, ±10% WS/EWS.**

| Ukuran | Batas bawah frame | Dipakai untuk |
|---|---|---|
| ECU (extreme close-up) | mata saja / layar HP penuh / jari di tombol | detail kunci, notifikasi, reaksi mata |
| CU (close-up) | dagu–leher atas | emosi, reaksi INNAMAA, dialog penting |
| MCU (medium close-up) | dada atas (di bawah ketiak) | default bicara/reaksi, bawaan TikTok |
| MS (medium) | pinggang | aksi tangan + wajah (main HP, makan) |
| MLS / cowboy | lutut atas | tokoh + properti/lingkungan |
| FS (full shot) | sedikit di bawah kaki | gestur seluruh badan, komedi fisik |
| WS / EWS | tokoh kecil di ruang | orientasi, tokoh sendirian, skala hantu |

**Jangan memotong di sendi:** tepi frame tidak boleh jatuh tepat di leher, siku, pergelangan, pinggang,
lutut, atau pergelangan kaki. Potong di antaranya (tengah lengan atas, tengah paha, tengah betis).
Karakter clay chubby lebih rawan terlihat "terpenggal" kalau dipotong di leher.

WS di 9:16 hanya bekerja kalau siluet tokoh terbaca (kontras terhadap latar, rim light) dan tokoh tidak
lebih kecil dari ±1/5 tinggi frame. Jangan pernah membuka video dengan WS statis.

---

## 5. Lensa, jarak, dan tinggi kamera

Sensor Blender default 36mm dengan `sensor_fit = AUTO` dipakai pada sisi **terpanjang (tinggi)**.
Di frame vertikal, FOV horizontal jauh lebih sempit:

| Lensa | FOV vertikal | FOV horizontal | Karakter |
|---|---|---|---|
| 18mm | 90° | 59° | distorsi, POV panik, ruangan terasa menekan |
| 24mm | 74° | 46° | establishing dalam ruangan, POV, horor dekat |
| 35mm | 54° | 32° | lingkungan + tokoh (MS/MLS) |
| 50mm | 40° | 23° | natural, MCU |
| 85mm | 24° | 14° | CU wajah flattering, latar blur, kompresi |
| 100–135mm | 20–15° | 12–9° | ECU/macro, kompresi lorong, "sesuatu di kejauhan mendekat" |

Aturan:
- **Pilih jarak dulu (perspektif), lalu lensa (ukuran).** Wajah CU dengan 24mm dari dekat = hidung besar,
  terasa aneh/mengancam (bagus untuk hantu, jelek untuk tokoh biasa). CU tokoh biasa: 65–85mm dari jauh.
- Jangan pakai satu lensa untuk semua shot. Variasikan minimal 3 keluarga lensa per video.
- Dolly-in lebih baik daripada zoom. Zoom lensa hanya untuk efek (crash zoom komedi, vertigo/dolly-zoom
  horor), dan ditulis alasannya.
- DOF: f/1.8–2.8 untuk CU (pisahkan dari latar), f/4–8 untuk shot yang informasinya harus terbaca semua.
  `focus_object` wajib dikunci ke subjek.

**Tinggi & sudut kamera bercerita:**
- **Eye level** (setinggi mata tokoh): netral, relatable. Default untuk POV orang kedua "maneh".
- **Low angle** (kamera di bawah, menengadah): kuat/mengancam → hantu, tokoh yang mendominasi.
- **High angle** (dari atas, menunduk): lemah/terancam/kecil → korban, tokoh di kasur jam 3 pagi.
- **Overhead / top-down:** pola, meja, kasur, orang tidur; bagus untuk transisi.
- **Dutch angle** (roll 8–15°): gelisah, ada yang salah. Maksimal 1–2 shot per video, jangan beruntun.
- **Dilarang:** semua shot dari tinggi dada ±1,2 m menunduk sedikit. Itu sumber utama frame "seperti
  render default".

---

## 6. Kedalaman: foreground, midground, background

Frame 3D yang hidup punya tiga lapis:
1. **Foreground** (gelap/blur, sebagian keluar frame): tepi kasur, punggung kursi, bahu tokoh lain (OTS),
   kusen pintu, kabel, tirai. Biasanya di sepertiga bawah atau tepi kiri.
2. **Midground:** subjek utama, paling tajam dan paling terang.
3. **Background:** konteks (jendela, pintu, lorong) yang lebih gelap/redup, sering tempat ancaman horor.

Teknik:
- **Frame within a frame:** kusen pintu, jendela, cermin, layar HP, celah lemari. Sangat cocok untuk
  9:16 karena pintu dan jendela sudah vertikal.
- **Over-the-shoulder (OTS):** bahu/kepala tokoh A di foreground (1/3 kiri, blur), tokoh B atau layar HP di
  titik sepertiga atas kanan.
- **Parallax:** gerak kamera lateral/dolly dengan foreground dekat agar terasa 3D.
- Hindari kamera tegak lurus menghadap dinding datar (latar jadi seperti backdrop). Putar 20–40° agar
  dinding dan lantai membentuk garis perspektif.

---

## 7. Hierarki visual: mata penonton ditarik oleh kontras

Yang paling menarik mata, berurutan: **wajah/mata → paling terang → kontras tertinggi → paling tajam
→ paling jenuh warnanya → bergerak**. Subjek utama harus menang di minimal tiga hal itu.

- Cahaya kunci (key) menyorot subjek; latar 1–2 stop lebih gelap. Rim light memisahkan siluet.
- Jangan biarkan elemen latar yang lebih terang (jendela, lampu, layar lain) bersaing dengan subjek.
- **Balance:** subjek besar di sepertiga kiri diimbangi elemen kecil terang/berwarna di kanan, atau ruang
  negatif yang disengaja.
- Warna: palet terbatas; warna aksen (merah notifikasi, cahaya HP biru) hanya pada titik perhatian.

---

## 8. Kesalahan framing yang harus dicari di contact sheet

- Subjek di tengah tanpa alasan, ruang kiri-kanan sama, dan horizon di tengah.
- **Tangent:** tepi objek tepat menyentuh tepi frame atau menyentuh tepi objek lain (kepala menyentuh
  bingkai jendela, ujung meja tepat di tepi frame). Geser sampai jelas tumpang-tindih atau jelas berjarak.
- **Merger:** benda latar "tumbuh" dari kepala (tiang lampu, pojok lemari, gagang pintu tepat di belakang
  kepala).
- Wajah, mata, layar HP, atau teks diegetik masuk pita subtitle (y 0,23–0,32) atau zona caption.
- Objek kunci di kolom tombol kanan bawah.
- Terpotong di sendi; kepala terpotong tanpa niat; headroom kosong berlebihan.
- Tokoh menghadap tepi frame terdekat tanpa look room (kecuali ruang negatif horor yang disengaja).
- Tokoh terlalu kecil di WS, siluet tidak terbaca.
- Kamera menembus/tertutup geometri, near clip memotong objek foreground.
- Dua shot berurutan dengan ukuran + sudut nyaris sama (jump cut tidak sengaja).

---

## 9. Kontinuitas antar shot (grammar editing)

- **Aturan 180°:** dalam satu adegan dua tokoh (atau tokoh + hantu/HP), kamera tetap di satu sisi garis
  imajiner di antara keduanya. Tokoh A selalu di kiri melihat ke kanan, B di kanan melihat ke kiri.
  Menyeberang garis hanya lewat shot netral (garis tengah, POV, atau gerak kamera yang terlihat).
- **Aturan 30°:** shot berikutnya pada subjek yang sama harus berubah sudut ≥30° **atau** ukuran shot
  ≥2 tingkat. Kalau tidak, terasa jump cut.
- **Eyeline match:** tokoh melihat ke kanan atas → shot berikutnya menunjukkan apa yang dilihat, dari
  arah yang konsisten.
- **Screen direction:** tokoh keluar frame kanan → masuk shot berikutnya dari kiri.
- **Match cut:** posisi subjek di frame akhir shot A ≈ posisi subjek di frame awal shot B (misalnya sama-sama
  di sepertiga atas kiri). Pakai ini untuk transisi Editor Video yang halus.
- Variasi ukuran yang enak: WS → MS → CU (masuk), atau CU → WS (reveal/punchline). Hindari MS → MS → MS.

---

## 10. Resep per jalur channel

**B1 Horor (hantu nyata):**
- Frame 1 = konflik terlihat: tokoh MCU di sepertiga atas, ancaman di ruang negatif/latar (pintu sedikit
  terbuka, sosok samar di sepertiga lain).
- Hantu: low angle, simetris/tengah saat konfrontasi, lensa lebar dekat (24–35mm) agar menekan; atau
  lensa panjang (100mm+) dari jauh untuk "berdiri diam di ujung lorong".
- Korban: high angle, ruang kosong di belakang kepala, frame within a frame (dilihat dari celah).
- Gerak: dolly-in lambat ke ruang kosong, bukan ke wajah. Dutch maksimal 1–2 shot.

**B2 Komedi/absurd:**
- Simetri deadpan, FS/MLS agar gestur badan terbaca, kamera statis (komedi lahir dari waktu, bukan
  gerak kamera).
- Reveal punchline: cut dari CU reaksi ke WS yang memperlihatkan absurditas (atau sebaliknya).
- Crash zoom / whip pan hanya di punchline.

**A Edukasi:**
- Mekanisme dibingkai rapat, informasi terbaca (f/4–8), orthographic atau 3/4 yang jelas.
- Tokoh relatable di MCU sepertiga, objek/mekanisme di titik sepertiga yang berlawanan.
- Macro: objek kunci di titik sepertiga atas, latar gelap bersih.

**POV orang kedua ("maneh"):** kamera setinggi mata (±1,1 m duduk, ±1,55 m berdiri), lensa 24–28mm,
tangan/HP di foreground sepertiga bawah (di atas pita subtitle), sedikit handheld.

---

## 11. Alur kerja kamera di Blender (wajib)

1. Untuk setiap shot, tentukan di storyboard: `shot_size`, `angle` (tinggi + sudut), `lens_mm`,
   `subject_screen_pos` (misalnya `mata (0.667, 0.667)`), `composition_rule`, `foreground`,
   `negative_space`, dan `komposisi awal → akhir` bila kamera bergerak.
2. Tempatkan kamera dengan **jarak dan tinggi** yang sesuai sudut, lalu arahkan dengan
   `compose_camera.aim_at_screen(cam, target, u, v)` alih-alih `look_at` biasa. `look_at` selalu menaruh
   target di tengah frame; itu penyebab utama komposisi "default".
   ```python
   import sys; sys.path.append(r"D:\Anim\.agents\skills\educational-3d-director\scripts")
   import compose_camera as cc
   cc.setup_guides(cam)                                   # grid thirds + safe area di viewport
   cc.aim_at_screen(cam, head_world_pos, *cc.UPPER_RIGHT)  # mata di sepertiga atas kanan
   ```
   Untuk kamera bergerak: panggil `aim_at_screen` di tiap keyframe (awal dan akhir), lalu
   `keyframe_insert` lokasi dan rotasi. Komposisi awal **dan** akhir harus sama bagusnya.
3. Cek sebelum render:
   ```powershell
   & "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b file.blend --python-exit-code 1 -P "D:\Anim\.agents\skills\educational-3d-director\scripts\compose_camera.py" -- --check --targets Head_Maneh,Phone --frames 1,120,240
   ```
   Hasilnya melaporkan posisi tiap target di frame, titik sepertiga terdekat, dan pelanggaran
   (masuk pita subtitle, kolom tombol, keluar frame, terpotong tepi).
4. Contact sheet QA dengan overlay grid:
   `... -P compose_camera.py -- --overlay qa\frame.png qa\frame_grid.png` menggambar garis sepertiga,
   pita subtitle, dan zona UI TikTok di atas render.
5. Isi baris **QC Komposisi** per shot di storyboard (lihat checklist di bawah).

### Checklist QC Komposisi (per shot)
- [ ] Subjek utama jelas, menang di cahaya/kontras/ketajaman.
- [ ] Mata/objek kunci di titik sepertiga atas, atau ada alasan tertulis untuk tengah/simetris.
- [ ] Tidak ada wajah/teks/layar di pita subtitle, zona caption, atau kolom tombol kanan.
- [ ] Headroom dan look/lead room benar (atau ruang negatif horor disengaja).
- [ ] Tidak terpotong di sendi; tidak ada tangent atau merger.
- [ ] Ada foreground atau garis perspektif; kamera tidak tegak lurus ke dinding datar.
- [ ] Lensa dan tinggi kamera sesuai makna shot (bukan default 35mm setinggi dada).
- [ ] Beda ≥30° atau ≥2 ukuran dari shot sebelumnya; aturan 180° terjaga.
- [ ] Untuk kamera bergerak: komposisi awal dan akhir sama-sama lolos.
