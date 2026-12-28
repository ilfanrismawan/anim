# Research Notes — Episode Pocong: Asal-Usul Wedon, Tali Kafan, & Kostum Film

## 1. Pilihan Topik & Alasan Edukatif
Melanjutkan seri folklor Nusantara dari `d:\Anim\video\banaspati-folklore\research\`, topik **Pocong** (skor 4.40 / 5, status `verified`) dipilih karena sangat akrab bagi penonton Indonesia dan menyimpan tiga lapisan fakta menarik yang jarang dijelaskan bersama secara ramah anak:
1. **Lapisan Adab/Fikih Islam**: Tali pengikat kain kafan dipasang semata-mata agar kain rapi dan tidak bergeser saat jenazah diangkat ke liang kubur. Setelah diletakkan di liang lahat, melepas tali hukumnya **sunnah** sebagai adab dan bentuk harapan baik (*tafa'ul*). Jika terlewat pun penguburan tetap sah dan kuburan tidak perlu dibongkar; mitos "bangkit jadi pocong karena tali lupa dilepas" adalah khurafat.
2. **Lapisan Folklor Jawa (*Wedon*)**: Jauh sebelum sinema modern, tradisi lisan Jawa mengenal roh berkain putih bernama **wedon** (dikaji Suwardi Endraswara dan dirujuk *Historia.id*). Dalam cerita lama, *wedon* justru diceritakan **melayang** atau berdiri kaku, bukan melompat.
3. **Lapisan Sejarah Film Horor**: Gerakan **melompat-lompat** lahir karena alasan praktis produksi film — aktor yang dibalut kain kafan sempit dengan kaki terikat tidak bisa melangkah bebas sehingga harus melompat di depan kamera. Pasca-Reformasi 1998 dan gelombang horor 2000-an, citra pocong melompat ini membaku menjadi ikon budaya pop utama.

## 2. Batas Fakta, Etika Visual & Metafora 3D (Evidence Gate)
- **Etika Ramah Anak (~7 tahun) & Kesopanan**:
  - Tidak menampilkan mayat asli, wajah rusak, mata melotot berdarah, atau adegan pembongkaran kubur.
  - Peragaan pelipatan dan pengikatan kain kafan (`SHOT_06`–`SHOT_09`) menggunakan **boneka peraga/manekin kayu putih netral yang bersih dan skematis**, sehingga mudah dimengerti secara mekanis dan tetap sopan.
- **Terverifikasi (`verified`)**:
  - Fungsi praktis tali kafan dan status sunnah melepas ikatan di liang lahat (Muslim.or.id; rujukan fikih *Al-Mughni* / atsar Ibnu Mas'ud / *Nihayatul Muhtaj*).
  - Istilah *wedon* dalam tradisi lisan Jawa yang bergerak melayang (*Historia.id* / Suwardi Endraswara / Wikipedia).
  - Faktor kostum ketat pada aktor film horor sebagai asal gerak melompat serta dominasi pocong pasca-Reformasi 1998 & era 2000-an (*Historia.id*, Kumparan, Medcom).
- **Terkualifikasi (`qualified`)**:
  - Pemaknaan cerita hantu sebagai simbol ketakutan terhadap kematian dan aturan budaya (merujuk kerangka antropologi tafsir Clifford Geertz / studi folklor Jawa). Di naskah VO disampaikan dengan kalimat sederhana bahwa cerita seram lahir dari imajinasi manusia atas rasa takut dan cerita turun-temurun, bukan kenyataan fisik.
- **Metafora Visual 3D (TIDAK dijadikan teks overlay di Blender)**:
  - `SHOT_07` (`exploded_flight`): lipatan kain dan tali bergerak terpisah secara skematis di udara sebelum menutup rapi pada manekin peraga.
  - `SHOT_14` (`xray_orbit`): lapisan kain kafan aktor dibuat semi-transparan khusus shot ini agar ikatan tali di sekitar pergelangan kaki aktor terlihat jelas menghalangi langkah kaki.
  - `SHOT_16` (`perspective_morph`): transisi dari lensa kamera syuting menuju layar bioskop 3D diegetik tanpa teks palsu.

## 3. Audit Aset Workspace yang Bisa Dipertimbangkan untuk Reuse (Fase 2)
Berdasarkan `DAFTAR_ASSET.md` dan inspeksi direktori `d:\Anim`:
- `Assets/indonesia_street/05_indonesia_street.blend` — kandidat latar jalanan kampung Indonesia malam hari untuk `SHOT_01` / `SHOT_02` / `SHOT_17` (wajib dicek dengan `scripts/inspect_blend.py` di Fase 2 tanpa mengubah file asli).
- `video/ketindihan/assets/CHR_kid.blend` — kandidat karakter pengamat ramah anak untuk shot reaksi & penonton (`SHOT_02`, `SHOT_03`, `SHOT_05`, `SHOT_17`, `SHOT_19`) (wajib dicek di Fase 2).
- `video/ketindihan/assets/SET_house_exterior.blend` — kandidat eksterior rumah Indonesia malam hari (perlu dicek kompatibilitas skalanya di Fase 2).
- **Aset baru yang perlu dibuat di Fase 2–3** (setelah VO & storyboard disetujui):
  - `ASSET_mannequin_cloth_rig.blend` (manekin peraga netral + kain kafan berlapis + tali pengikat modular dengan kontrol lepas-ikat).
  - `ASSET_actor_tied_legs.blend` (karakter aktor studio + rig lutut/engsel kaki terikat untuk `xray_orbit` dan animasi melompat vs mencoba melangkah).
  - `SET_folklore_wedon_stage.blend` (latar Jawa tempo dulu hangat lampu minyak untuk `wedon` melayang).
  - `SET_film_studio_cinema.blend` (lampu sorot studio, kamera film pada dolly/tripod, papan clapper 3D tanpa teks palsu, serta ruang proyektor/layar bioskop diegetik).
