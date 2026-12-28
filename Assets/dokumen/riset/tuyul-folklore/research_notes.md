# Research Notes — Topik Tuyul & Krisis Ekonomi 1929

## 1. Inti Temuan Riset (Phase 0)
Topik **Tuyul** diangkat dari daftar kandidat folklor Nusantara (`video/banaspati-folklore/research/topic_candidates.json`) dan ditingkatkan status risetnya dari `qualified` menjadi terverifikasi untuk klaim sejarah inti, dengan kualifikasi jujur pada bagian interpretasi sosial-budaya.

### Fakta Terverifikasi (`verified`)
- **Folklor tuyul**: Sosok roh kecil gundul pencuri uang dalam kepercayaan Jawa/Nusantara, terdokumentasi dalam studi klasik **Clifford Geertz** (*The Religion of Java*, kerja lapangan Mojokuto/Pare 1952–1954).
- **Tonggak tahun 1929**: Meskipun cerita roh gundul pencuri harta (*setan gundul*) sudah ada pada akhir abad ke-19, sejarawan **Peter Boomgaard** (*Illicit Riches*) mencatat bahwa istilah spesifik **tuyul** mulai muncul menonjol dalam catatan tertulis sekitar **1929**, salah satunya dalam tulisan **G.W.J. Drewes** (*"Verboden rijkdom"*, jurnal *Djåwå*, 1929). Pada tahun yang sama, naskah Sunda-Pegon *Al-Adawiyatu al-Syafiyatu* karya K.H. Ahmad Sanusi juga mencatat keresahan sosial akibat maraknya pencurian di tengah himpitan ekonomi.
- **Krisis 1929 (*Great Depression* / Zaman Malaise) di Jawa**: Harga grosir gula Jawa merosot tajam (dari sekitar 14,25 gulden per kuintal pada 1929 menjadi sekitar 3,46 gulden pada 1934), nilai ekspor Hindia Belanda anjlok, pabrik gula memangkas pekerja/tutup, dan jumlah uang beredar menyusut drastis (dari ~542 juta gulden pada 1925–1929 menjadi ~284 juta gulden satu dekade kemudian).

### Fakta Terkualifikasi (`qualified`)
- **Makna sosial & psikologis (Ong Hok Ham, Geertz, Boomgaard)**:
  - Warga desa agraris terbiasa melihat kekayaan berasal dari kerja fisik di sawah/kebun yang kasatmata.
  - Saat uang tunai menyusut dan sebagian pedagang tetap tampak kaya dengan cepat lewat mekanisme pasar modern yang tak terlihat, cerita tuyul menjadi cara budaya untuk memahami ketimpangan mendadak, menghindari tuduhan langsung antartetangga (menjaga harmoni sosial), dan mengingatkan nilai moral agar tidak serakah.
  - Tetap dicatat sebagai **interpretasi sejarah sosial dan antropologi**, bukan klaim peristiwa asal-usul tunggal.

## 2. Batas Fakta & Metafora Visual 3D (WAJIB Non-Overlay)
- **Rekonstruksi ramah anak**: Tuyul divisualisasikan hanya sebagai **siluet kecil berkepala bulat/asap bayangan ramah-kartun**, tanpa wajah menyeramkan, darah, atau adegan kekerasan.
- **Metafora skematis 3D** (dijelaskan lewat bentuk & gerak, **TANPA teks/label 2D di Blender**):
  - `SHOT_05`: Koin rupiah modern match-cut menjadi koin perak kolonial 1929 di atas peta Jawa.
  - `SHOT_08`: Roda gigi pabrik gula berhenti + tumpukan karung gula membeku (`bullet_time_orbit`) sebagai metafora jatuhnya ekspor gula 1929.
  - `SHOT_09`: Aliran koin bercahaya tersedot keluar dari pasar desa (`signal_follow`) sebagai metafora menyusutnya peredaran uang.
  - `SHOT_11`–`SHOT_13`: Peti uang X-ray, atap gudang terangkat berlapis (`exploded_flight`), dan jalur uang skematis ortografik (`perspective_morph`) sebagai metafora cara kerja perdagangan jarak jauh yang tak terlihat warga desa.
  - `SHOT_14`: Garis aliran uang bermetamorfosis menjadi figur bayangan tuyul (`non_euclidean_reveal`) — jelas sebagai visualisasi imajinasi kolektif, bukan makhluk nyata.

## 3. Audit Aset Workspace yang Siap Dipakai Ulang (Phase 2 nanti)
Berdasarkan `d:\Anim\arsip\DAFTAR_ASSET.md` dan pemeriksaan hash SHA-256:
1. `Assets/indonesian_money_100k_rupiah_stacked/scene.gltf` — tumpukan uang rupiah 100k untuk adegan pembuka & penutup (`SHOT_01`, `SHOT_02`, `SHOT_18`).
2. `Assets/low_poly_living_room/scene.gltf` — ruang keluarga/meja untuk interior malam dan pagi (`SHOT_01`, `SHOT_02`, `SHOT_03`, `SHOT_04`, `SHOT_17`, `SHOT_18`), perlu inspeksi skala & material di Phase 2.
3. `Assets/indonesia_street/05_indonesia_street.blend` — nuansa lingkungan Indonesia, referensi arsitektur lokal jika perlu diadaptasi.
4. `video/ketindihan/assets/CHR_kid.blend` — karakter proporsi anak yang dapat dijadikan referensi rigging/proporsi non-destruktif untuk ekspresi pengamat (`SHOT_03`, `SHOT_06`) dan siluet warga.
5. `video/ketindihan/assets/SET_house_exterior.blend` — eksterior rumah untuk referensi adegan dua rumah tetangga (`SHOT_15`, `SHOT_16`).
- **Aset baru yang perlu dibuat di Phase 2–3 (non-destruktif di `video/tuyul-folklore/assets/`)**:
  - `CHR_tuyul_silhouette.blend` (siluet mungil berkepala bulat ramah anak / asap bayangan)
  - `SET_java_1929_diorama.blend` (miniatur sawah, kebun tebu, pabrik gula dengan roda gigi animatable, pasar desa, dan peta Jawa)
  - `ASSET_coins_and_cashbox.blend` (koin perak 1929, kotak tabungan kayu, peti uang cutaway X-ray, dan gudang dagang exploded-layers)
