# Rencana video — Wireless Charging iPhone

Tanggal: 10 November 2026. **Dokumen perencanaan; belum ada aset, animasi atau render baru.** Audit data memakai Blender 5.2.3 LTS.

## Brief kreatif

Pertanyaan: **Bagaimana energi mencapai baterai ketika tidak ada kabel yang masuk ke iPhone?**

Format: 60 detik, 30 fps, 1080×1920 vertikal, 1800 frame. Narasi Indonesia santai; stylized realistic; tanpa CTA. Reveal utama: dua kumparan tidak terhubung kabel, tetapi berkopling melalui medan magnet berubah. Ending kembali ke benda sehari-hari.

Identitas: casing/material nyata yang disederhanakan, tembaga untuk kumparan, cyan untuk diagram medan, hijau untuk status charging, amber hanya untuk panas. Set meja hangat → ruang teknis netral → meja. Warna memiliki legenda dan tidak dianggap warna fisik medan.

## 1. Riset dan verifikasi fakta

verified berarti klaim sempit didukung sumber yang dibuka. qualified berarti kelas mekanismenya didukung, tetapi penerapan rinci ke iPhone tetap dibatasi. Confidence tidak berarti peluang numerik. Semua bentuk internal adalah ilustrasi konseptual.

- **C1 — verified; Tinggi.** Charger tetap terhubung ke sumber daya; sambungan tanpa kontak berada antara pad dan ponsel. Batas: Bukan listrik gratis atau pengisian jarak jauh. Sumber: [Apple: How to wirelessly charge your iPhone](https://support.apple.com/en-us/108377).
- **C2 — verified; Tinggi.** Arus bolak-balik pada pemancar menghasilkan medan magnet berubah; pada penerima timbul tegangan induksi. Batas: Kedua kumparan tidak saling menyentuh. Detail winding dan posisi internal Apple tidak dipastikan. Sumber: [Wireless Power Consortium: Principle of Inductive Power](https://www.wirelesspowerconsortium.com/knowledge-base/magnetic-induction/principle-of-inductive-power/); [Apple: How to wirelessly charge your iPhone](https://support.apple.com/en-us/108377).
- **C3 — qualified; Tinggi untuk prinsip, bukan identitas komponen Apple.** Sistem penerima memerlukan penyearahan dan pengondisian daya untuk pengisian baterai. Batas: Contoh TI mendukung blok fungsi umum. Tidak menyatakan iPhone memakai BQ51051B atau topologi persisnya. Sumber: [Texas Instruments: BQ51051B wireless power receiver and battery charger](https://www.ti.com/product/BQ51051B).
- **C4 — verified; Tinggi.** Baterai menyimpan energi secara kimia. Batas: Bentuk casing boleh reuse; internal kimia Apple tidak direkonstruksi. Sumber: [US Department of Energy: DOE Explains Batteries](https://www.energy.gov/science/doe-explainsbatteries).
- **C5 — verified; Tinggi.** Magnet MagSafe membantu menyelaraskan ponsel dan charger; sumber energi tetap daya listrik charger. Batas: Cincin magnet statis berbeda dari medan berubah yang dibuat kumparan. Fitur MagSafe bergantung model. Sumber: [Apple: How to use your MagSafe Charger with iPhone](https://support.apple.com/en-ca/105047); [Wireless Power Consortium: Principle of Inductive Power](https://www.wirelesspowerconsortium.com/knowledge-base/magnetic-induction/principle-of-inductive-power/).
- **C6 — qualified; Tinggi untuk gejala; tanpa angka rugi.** Sebagian energi menjadi panas; posisi dan kondisi sistem memengaruhi transfer. Batas: Tidak ada persentase efisiensi, temperatur, atau klaim selalu lebih panas daripada kabel. Sumber: [Wireless Power Consortium: Principle of Inductive Power](https://www.wirelesspowerconsortium.com/knowledge-base/magnetic-induction/principle-of-inductive-power/); [Apple: How to wirelessly charge your iPhone](https://support.apple.com/en-us/108377); [Apple: How to use your MagSafe Charger with iPhone](https://support.apple.com/en-ca/105047).
- **C7 — verified; Tinggi.** Daya dan kompatibilitas pengisian bervariasi menurut model iPhone, charger, adaptor, dan kondisi. Batas: Tidak memakai watt maksimum universal. Bentuk model 3D belum dikunci sebagai SKU tertentu. Sumber: [Apple: How to use your MagSafe Charger with iPhone](https://support.apple.com/en-ca/105047).
- **C8 — qualified; Tinggi untuk sistem contoh.** Sistem Qi dapat memakai komunikasi dan kendali untuk mengatur transfer daya. Batas: Tidak mengajarkan urutan handshake atau protokol MagSafe proprietary; di luar fokus VO. Sumber: [Texas Instruments: BQ51051B wireless power receiver and battery charger](https://www.ti.com/product/BQ51051B).

Miskonsepsi yang dicegah: magnet statis menjadi sumber listrik; elektron terbang dari pad ke baterai; RX langsung mengisi sel tanpa pengaturan; charger bekerja tanpa sumber daya; semua iPhone memiliki MagSafe; warna medan dan heat map adalah hasil simulasi terukur.

Tidak dimasukkan ke VO: watt maksimum, efisiensi persen, suhu pasti, frekuensi, hitungan lilitan, tipe chip, jumlah segmen magnet. Tidak ada kebutuhan klaim tersebut untuk menjelaskan mekanisme 60 detik. Detail Qi negotiation disederhanakan sebagai kendali pengisian, bukan urutan protokol literal.

## 2. Naskah voice-over

Jumlah kata: **133** (hitungan berdasarkan spasi). Target rata-rata 133 kata/menit pada 60 detik. Slot di bawah adalah estimasi editorial, **belum timing VO rekaman**. Sisakan napas/pause pada uji baca; bila perlu revisi kata sebelum animasi dikunci.

**00–05 detik — Hook: baterai terisi tanpa colokan ponsel**

iPhone ini nggak dicolok kabel. Tapi baterainya terisi. Energinya masuk lewat mana?

**05–11 detik — Sumber energi yang tetap berkabel**

Charger-nya tetap terhubung listrik. Sambungan tanpa kabel cuma ada antara charger dan iPhone.

**11–18 detik — Pemancar: arus bolak-balik**

Di dalam charger ada kumparan. Rangkaian elektronik mengalirkan arus bolak-balik, menghasilkan medan magnet yang terus berubah.

**18–26 detik — Reveal: kumparan penerima**

Medan ini menjangkau kumparan penerima di balik bodi iPhone, lalu menimbulkan tegangan. Kedua kumparannya bahkan nggak saling bersentuhan.

**26–33 detik — Dari AC menuju daya pengisian**

Penyearah mengubah listrik bolak-balik tadi menjadi arus searah. Lalu, rangkaian pengisian mengatur daya yang masuk ke baterai.

**33–41 detik — Baterai menyimpan energi**

Energinya kemudian disimpan secara kimia. Jadi, bukan elektron yang melompat dari charger, menyeberang celah, langsung masuk ke baterai.

**41–48 detik — Peran magnet MagSafe**

Magnet MagSafe membantu kedua kumparan tetap sejajar. Tugasnya menjaga posisi. Energi pengisiannya tetap berasal dari listrik charger.

**48–55 detik — Kenapa terasa hangat**

Sebagian energi berubah menjadi panas. Posisi yang kurang pas juga bisa mengganggu transfer.

**55–60 detik — Resolusi kembali ke keseharian**

Kabel berhenti di charger. Medan magnet meneruskan transfer energinya.

## 3. Storyboard per scene

Semua rentang frame inklusif, waktu detik akhir eksklusif. SC01 1–150 berarti [0,5) detik. Internal memiliki label “Ilustrasi konsep — skala disederhanakan”; perubahan gap dijelaskan sebagai exploded view.

### SC01 · 0–5 dtk · frame 1–150

- **Visual/gerak:** Medium 3/4: tangan menaruh ponsel telentang di pad. Kabel pad terlihat, port ponsel kosong. Ikon charging muncul setelah ponsel terpasang.
- **Kamera, lighting, transisi:** Slow push-in; sudut hero dari rig lama, latar meja hangat. Match cut mengikuti kabel pad.
- **Teks layar:** Tanpa kabel ke ponsel?
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PHONE, HAND, ENV, PAD, UI. Bukti: C1.
- **QA:** Kabel pad terlihat; jangan menampilkan pengisian sebelum kontak posisi.

### SC02 · 5–11 dtk · frame 151–330

- **Visual/gerak:** Telusuri kabel menuju pad, lalu perlihatkan batas pad–bodi ponsel. Tidak ada konektor menembus bodi.
- **Kamera, lighting, transisi:** Tracking kabel ke side cutaway; ruang kerja teknis netral menggantikan meja melalui match framing.
- **Teks layar:** Sumber daya → charger
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PHONE, ENV, PAD. Bukti: C1.
- **QA:** Alur masuk ke pad jelas; fokus bukan rangkaian listrik PLN.

### SC03 · 11–18 dtk · frame 331–540

- **Visual/gerak:** Housing pad dibuat transparan secara ilustratif. Tunjukkan TX dan panah arus yang berganti arah; loop medan berubah mengikuti fase.
- **Kamera, lighting, transisi:** Macro top 3/4 ke TX; key light lembut, rim tembaga. Pertahankan orientasi ponsel di bagian atas frame.
- **Teks layar:** Kumparan pemancar · arus bolak-balik
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PAD, TX, FX. Bukti: C2.
- **QA:** Panah berubah arah; tidak menampilkan arus DC konstan menghasilkan induksi berkelanjutan.

### SC04 · 18–26 dtk · frame 541–780

- **Visual/gerak:** Penampang samping dua kumparan berdekatan. TX tetap dalam pad; RX di sisi belakang ponsel. Loop medan mencakup RX; gelombang AC konseptual muncul.
- **Kamera, lighting, transisi:** Orthographic side hold untuk mengajar, lalu dolly pendek ke RX. Gap exploded hanya saat label konsep tampil.
- **Teks layar:** Medan magnet berubah → tegangan induksi
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PHONE, TX, RX, FX. Bukti: C2.
- **QA:** Tidak ada kilat, elektron melompat udara, atau berkas laser. Gap/skala diperbesar diberi label.

### SC05 · 26–33 dtk · frame 781–990

- **Visual/gerak:** RX → blok penyearah dan filter → blok pengatur daya → casing baterai. Mini plot AC, lalu DC tersaring; rangkaian tetap diagram, bukan PCB Apple.
- **Kamera, lighting, transisi:** Macro follow di sepanjang diagram fungsi; tahan tiap blok cukup lama. Warna jalur diberi legenda.
- **Teks layar:** AC → penyearah → DC → pengatur daya
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** RX, POWER, BATTERY, FX. Bukti: C3, C8.
- **QA:** Jalur receiver tidak langsung masuk baterai. Blok fungsi tidak dianggap susunan chip fisik terukur.

### SC06 · 33–41 dtk · frame 991–1230

- **Visual/gerak:** Baterai existing sebagai casing. Ikon energi kimia dan label, tanpa zoom molekul. Inset kecil membedakan dua rangkaian yang tidak terhubung kabel.
- **Kamera, lighting, transisi:** Macro baterai lalu pullback ke kedua kumparan; DOF tipis tidak menutupi label.
- **Teks layar:** Energi tersimpan secara kimia
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** BATTERY, PHONE, TX, RX, FX. Bukti: C4, C2.
- **QA:** Tidak menggambar isi sel sebagai tangki cairan listrik. Ikon baterai tidak melonjak penuh dalam hitungan detik.

### SC07 · 41–48 dtk · frame 1231–1440

- **Visual/gerak:** Inset cincin magnet dengan label terpisah dari kumparan tembaga. Pad bergeser ke posisi sejajar; indikator alur stabil secara kualitatif.
- **Kamera, lighting, transisi:** Top view untuk alignment, kembali side cutaway. Rim magnet netral, medan aktif tetap warna yang berbeda.
- **Teks layar:** Magnet: posisi · kumparan: transfer
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PHONE, PAD, TX, RX, MAGNET, FX. Bukti: C5, C7.
- **QA:** Jangan mengganti kumparan dengan magnet atau menjanjikan setiap iPhone mempunyai MagSafe.

### SC08 · 48–55 dtk · frame 1441–1650

- **Visual/gerak:** Perbandingan posisi bergeser dan sejajar. Overlay hangat lembut pada pad/ponsel, tanpa angka temperatur. Bukan api atau kegagalan baterai.
- **Kamera, lighting, transisi:** Split comparison dalam portrait, lalu gabungkan posisi sejajar. Satu anotasi pada satu waktu.
- **Teks layar:** Posisi berpengaruh · ada rugi energi
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PHONE, PAD, TX, RX, FX. Bukti: C6.
- **QA:** Tidak memakai panjang/padat garis sebagai data efisiensi. Heat overlay ditandai ilustrasi.

### SC09 · 55–60 dtk · frame 1651–1800

- **Visual/gerak:** Match cut kembali ke shot hero awal: pad tetap mendapat daya, ponsel charging. Diagram tiga langkah sederhana menghilang menuju end hold.
- **Kamera, lighting, transisi:** Slow pullback; warm desk lighting. Tahan komposisi akhir tanpa CTA.
- **Teks layar:** Charger → medan magnet → baterai
- **VO:** lihat slot waktu identik di naskah.
- **Dependensi:** PHONE, PAD, ENV, UI. Bukti: C1, C2, C4.
- **QA:** Tidak ada tombol follow/like atau lonjakan persentase penuh; end hold termasuk dalam 60 detik.

## 4. Audit aset dan daftar kebutuhan

Dua belas file dibuka melalui proses Blender headless terpisah, dengan auto-execution script nonaktif. Hash SHA-256 sebelum/sesudah sama untuk semua file. Audit mencatat mesh, parent, skala, koleksi, material, image dependencies, dan library. Belum ada pemeriksaan visual, render, simulasi, evaluasi deformasi, atau validasi lisensi.

- **PHONE** — [01_existing_iphone_prepared.blend](D:/Anim/Assets/01_existing_iphone_prepared.blend). Reuse iPhone 14 Max collection; PHONE_AnimationRoot. 24 objek/5 mesh. Pakai ponsel dari file minimal agar tidak menduplikasi scene touchscreen. Skala sumber belum ukuran fisik; nama asset bukan bukti SKU.
- **BATTERY** — [iphone14-battery.blend](D:/Anim/Assets/iphone14-battery/iphone14-battery.blend). Reuse mesh casing, flex, konektor, material yang perlu saja. 55 objek/40 mesh termasuk studio, label dan Cube ekstra; pilih assembly baterai. Belum divalidasi cocok dimensi/sku ponsel.
- **HAND** — [02_human_hand.blend](D:/Anim/Assets/02_human_hand.blend). Reuse HAND_Asset / HAND_Rig. 15 objek/6 mesh; 19 tulang. Posisi pegangan baru perlu dibuat nanti; audit ini tidak menguji deformasi.
- **ENV** — [08_cinematic_environment.blend](D:/Anim/Assets/08_cinematic_environment.blend). Link koleksi ENV_EverydayDesk, ENV_ProductStudio atau ENV_TechnicalStudio; kamera dan lampu sesuai kebutuhan. 897 objek total karena mengandung banyak modul lama. Jangan append seluruh scene; framing dan pencahayaan wireless perlu QA baru.
- **UI** — [07_touch_response_ui.blend](D:/Anim/Assets/07_touch_response_ui.blend). Reuse gaya material dan surface UI; rencanakan ikon charging baru. 848 objek total termasuk modul lama. Hanya bagian UI terkait; jangan membawa animasi touchscreen.
- **SCREEN_OPTIONAL** — [03_touchscreen_layers.blend](D:/Anim/Assets/03_touchscreen_layers.blend). Opsional untuk referensi tepi/stack visual. 59 objek/17 mesh; tidak diperlukan untuk reveal kumparan belakang. Jangan mengklaim layer ini CAD Apple.

**Temuan pembatas:** file Woman_01 memiliki empat tekstur eksternal hilang dan tidak ada armature dalam data yang dibuka. Karakter tidak diperlukan untuk episode ini. Sebelas file lain tidak memiliki image eksternal hilang menurut audit; bukan jaminan semua shader tampil benar. Tidak ada library link eksternal pada file yang dibuka.

Ponsel sumber berisi lima mesh; body dan display menyatu menurut manifest proyek existing. Reuse ponsel sebagai konteks, lalu tempatkan assembly edukasi terpisah untuk penampang. Jangan mengedit source agar seolah-olah memiliki interior Apple asli. Battery asset mempunyai ukuran unit berbeda dari ponsel: normalisasi melalui instance/root pada tahap integrasi, bukan apply transform ke source.

File 04 elektroda, 05 medan listrik, dan 06 controller sentuh memang tersedia, tetapi mekanismenya bukan wireless power. Jangan memasukkan grid elektroda layar sebagai RX charging. Pencarian nama/koleksi dan data belum menemukan modul charging khusus yang dapat disahkan; komponen tanpa nama jelas tetap memerlukan pemeriksaan visual jika akan diklaim bisa dipakai.

### Modul yang direncanakan, belum dibuat

|ID|Modul|Sulit /5|Scene|Batas desain|
|---|---|---|---|---|
|PAD|Charger pad + kabel dan indikator sumber daya|2|SC01–SC09|Bentuk produk generik; jangan mengarang sertifikasi atau label model MagSafe resmi.|
|TX|Kumparan pemancar + representasi driver|3|SC03–SC09|Winding, dimensi dan frekuensi konseptual.|
|RX|Kumparan penerima belakang ponsel + backing konseptual|3|SC04–SC09|Posisi relatif pedagogis; bukan layout teardown terukur.|
|POWER|Diagram penyearah/filter dan pengatur pengisian|2|SC05|Blok fungsi, tidak perlu model motherboard penuh.|
|MAGNET|Cincin penyelaras MagSafe konseptual|2|SC07|Terpisah jelas dari TX/RX; geometri belum dari CAD Apple.|
|FX|Medan magnet berubah, panah AC/DC, legenda, overlay panas|3|SC03–SC08|Efek edukasi, bukan solver elektromagnetik/termal. Shader lama boleh referensi; geometri medan listrik sentuh tidak dipakai langsung.|
|UI_CHARGE|Ikon charging dan label diagram|1|SC01, SC05–SC09|2D CapCut untuk teks; ikon 3D hanya bila perlu melekat layar. Tidak membuat SRT sebelum VO bertiming.|

Prioritas reuse: PHONE + BATTERY + ENV; HAND opsional untuk pembuka, UI hanya bagian yang perlu. Tidak perlu model motherboard, atom lithium, manusia full body, atau simulasi elektromagnetik numerik untuk menjawab pertanyaan ini.

## 5. Produksi bertahap

Nomor tahap mengikuti brief seri pengguna (riset → VO → storyboard → audit → rencana aset → produksi), bukan memaksakan nomor generik skill.

### Tahap 1 — Riset dan verifikasi

- **Output:** Register klaim dan sumber; batas konsep versus perangkat spesifik.
- **Dependency:** Brief.
- **Gate / STOP:** Tidak mengandung watt/frekuensi universal atau detail proprietary tanpa bukti.
- **Status:** Selesai untuk klaim naskah; batas model tetap dicatat.

### Tahap 2 — Naskah VO

- **Output:** Naskah Indonesia, tanpa CTA; target 60 detik.
- **Dependency:** Tahap 1.
- **Gate / STOP:** Rekam dry read; semua kalimat dapat dipahami audiens umum. Durasi belum tervalidasi rekaman.
- **Status:** Draf selesai; uji baca berikutnya.

### Tahap 3 — Storyboard

- **Output:** 9 scene; frame 1–1800; mapping klaim dan kebutuhan aset.
- **Dependency:** Tahap 2.
- **Gate / STOP:** Tidak ada celah/overlap frame; satu poin utama per scene.
- **Status:** Rencana tertulis selesai; timing provisional.

### Tahap 4 — Audit aset existing

- **Output:** Audit data 12 blend, dependensi, hash; shortlist reuse.
- **Dependency:** Workspace.
- **Gate / STOP:** Tidak mengubah sumber; jelaskan scope audit tanpa render.
- **Status:** Audit data selesai; QA visual/deformasi nanti.

### Tahap 5 — Rencana aset

- **Output:** Daftar modul minimal dan dependency.
- **Dependency:** Tahap 3–4.
- **Gate / STOP:** Reuse ponsel/baterai/tangan/set; tidak membangun ulang sumber.
- **Status:** Dokumen selesai; STOP pada tahap ini.

### Tahap 6 — Produksi aset satu per satu

- **Output:** PAD → TX → RX → POWER → MAGNET → FX/UI; file fase terpisah.
- **Dependency:** Otorisasi produksi setelah rencana.
- **Gate / STOP:** Satu modul lolos skala, anchor, material, dan silhouette sebelum modul berikutnya.
- **Status:** Belum dimulai.

### Tahap 7 — Rig dan kendali

- **Output:** Root per modul, anchor alignment, visibility, cutaway; tabel kontrol.
- **Dependency:** Aset lolos QA.
- **Gate / STOP:** Pose deterministik; scrub balik/acak tidak mengubah hasil.
- **Status:** Belum dimulai.

### Tahap 8 — Visualisasi mekanisme

- **Output:** Driver AC, fase medan, RX, alur penyearahan dan panas konseptual.
- **Dependency:** Kendali siap.
- **Gate / STOP:** Sebab-akibat benar; tidak ada elektron menyeberang celah.
- **Status:** Belum dimulai.

### Tahap 9 — Set, lighting, kamera

- **Output:** Adaptasi ENV dan kamera 9:16; blocking still per scene.
- **Dependency:** Aset mekanisme.
- **Gate / STOP:** Label terbaca di layar ponsel; diagram tidak tertutup DOF/overlay platform.
- **Status:** Belum dimulai.

### Tahap 10 — Assembly animasi

- **Output:** Scene baru dengan durasi tetap 1800 frame.
- **Dependency:** VO final dan scene blocking.
- **Gate / STOP:** Shot kontinu, VO dan peristiwa mengikuti satu timeline; sumber tidak diubah.
- **Status:** Belum dimulai.

### Tahap 11 — Preview dan QA

- **Output:** Stills → tes gerak bagian risiko → preview 540×960.
- **Dependency:** Assembly.
- **Gate / STOP:** Cek alignment, clipping, flicker, kontinuitas, akurasi sains, timing audio; reopen blend.
- **Status:** Belum dimulai.

### Tahap 12 — Render dan handoff CapCut

- **Output:** PNG per shot → FFmpeg → klip 30 fps + EDL + VO + panduan SFX.
- **Dependency:** Preview lolos.
- **Gate / STOP:** 1080×1920, total 1800 frame/60 detik; periksa metadata dan playback. SRT hanya timing VO terverifikasi.
- **Status:** Belum dimulai.

### Kontrak teknis untuk implementasi nanti

Rencanakan collection `WC_Pad`, `WC_TX`, `WC_RX`, `WC_PowerDiagram`, `WC_Magnet`, `WC_FX`, dan satu `WC_Master`. Link sumber yang sesuai dengan override hanya untuk kontrol yang perlu. Anchor yang direncanakan: `ANCHOR_PadSurface`, `ANCHOR_TXCenter`, `ANCHOR_RXCenter`, `ANCHOR_BatteryInput`, `CAM_Target`. Ukur orientasi normal punggung model; jangan menganggap world Z selalu normal layar.

|Root|Kontrol usulan|Jenis/rentang|Fungsi|
|---|---|---|---|
|WC_Master|tx_enabled|bool|Mematikan transfer saat sumber daya pad off.|
|WC_Master|alignment_offset|vector|Offset ilustratif, bukan nilai efisiensi terukur.|
|WC_Master|ac_phase|float|Fase visual yang sama untuk panah TX dan loop medan; bukan frekuensi nyata.|
|WC_Master|receiver_active|derived bool|Diturunkan dari skenario transfer; tidak keyframe independen.|
|WC_Master|cutaway_amount|0–1|Exploded view; gap ilustratif diberi label.|
|WC_Master|heat_overlay|0–1|Representasi kualitatif tanpa angka temperatur.|

Kontrol adalah spesifikasi, belum objek/property di Blender. Aksi pad off harus mematikan visual transfer; phase visual menggerakkan panah AC/medan secara deterministik. Jangan memakai kepadatan garis sebagai efisiensi yang seolah diukur.

## Handoff CapCut Pro yang direncanakan

Urutan nanti: Blender → PNG per scene → FFmpeg encode tiap shot → import 9 klip dan VO ke CapCut Pro. Simpan frame asli agar render bisa dilanjutkan. Target klip 30 fps konstan dan total 1800 frame; final H.264 1080×1920 dengan audio AAC. Tidak ada native project CapCut dibuat sekarang.

Teks 2D dan subtitle dikerjakan di CapCut; label yang harus terikat objek tetap di Blender. Area aman awal: x=100–900, y=220–1560 pada 1080×1920, lalu cek overlay aplikasi saat QA, bukan aturan platform permanen. Maksimum dua baris subtitle; hindari menutup kumparan. Tidak membuat SRT bertiming dari perkiraan.

SFX: bunyi lembut saat ponsel ditaruh, tick halus untuk pergantian diagram, ambience tipis. Medan magnet tidak perlu suara listrik/kilat; jika ada pulse audio, itu aksen editorial. Musik instrumental minim tanpa vokal dan berlisensi, cukup rendah agar VO jelas pada speaker ponsel. Tidak memilih atau membeli musik sekarang.

## Sumber yang benar-benar diperiksa

- **S1:** [Wireless Power Consortium: Principle of Inductive Power](https://www.wirelesspowerconsortium.com/knowledge-base/magnetic-induction/principle-of-inductive-power/). Diakses 2026-11-10; publikasi tidak dipastikan. Halaman penuh diperiksa; bagian prinsip induksi dan coupling.
- **S2:** [Apple: How to wirelessly charge your iPhone](https://support.apple.com/en-us/108377). Diakses 2026-11-10; publikasi 2024-04-24. Halaman penuh diperiksa; setup, induction, alignment, panas.
- **S3:** [Texas Instruments: BQ51051B wireless power receiver and battery charger](https://www.ti.com/product/BQ51051B). Diakses 2026-11-10; publikasi tidak dipastikan. Halaman penuh diperiksa; AC-DC, charge control, dan komunikasi. Contoh IC umum, bukan identifikasi chip iPhone.
- **S4:** [Apple: How to use your MagSafe Charger with iPhone](https://support.apple.com/en-ca/105047). Diakses 2026-11-10; publikasi 2026-09-18. Halaman penuh diperiksa; penyelarasan magnet, kompatibilitas, daya bergantung kondisi.
- **S5:** [US Department of Energy: DOE Explains Batteries](https://www.energy.gov/science/doe-explainsbatteries). Diakses 2026-11-10; publikasi tidak dipastikan. Halaman penuh diperiksa; penyimpanan energi kimia dan jalur ion/elektron.

Status selesai: riset klaim narasi, draf VO, storyboard 9 scene, audit data existing, daftar aset dan rencana bertahap. Timing tepat VO, kecocokan SKU, visual/deformasi aset, serta produksi dan render belum diuji. STOP sebelum tahap 6.
