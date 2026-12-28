# Research Notes — Topik Hantu Lokal / Horror Folklore

## 1. Mengapa memilih topik **Banaspati** sebagai Episode 1?
Dari 6 kandidat folklor hantu Nusantara yang diriset dan diberi skor:
1. **Banaspati** (4.74 / 5) — Cerita hantu bola api di rawa/kuburan + terobosan riset kimia *PNAS* (2025) soal *microlightning* antar-gelembung gas rawa + ilusi optik *autokinesis*.
2. **Genderuwo Penunggu Beringin** (4.59 / 5) — Didukung jurnal Kemdikbudristek (*Jurnal Jantra*, 2022) soal mistifikasi pohon beringin untuk konservasi mata air (*sendang*).
3. **Pocong & Wedon** (4.46 / 5) — Sinkretisme tradisi tali kafan Islam (yang sunnah dilepas sebagai adab, bukan pemicu hantu) dan roh *wedon* Jawa sebelum dipopulerkan film horor pasca-1998 (*Historia.id*).
4. **Wewe Gombel** (4.25 / 5) — Mitos penjaga anak agar pulang sebelum magrib & kritik atas pengabaian anak.
5. **Tuyul** (4.24 / 5) — Folklor yang menguat saat krisis ekonomi 1929 sebagai cara memahami ketimpangan kekayaan.
6. **Kuyang & Leak** (3.99 / 5) — Kurang ramah anak 7 tahun secara visual (organ dalam) sehingga kurang pas untuk target bahasa 7 tahun.

**Banaspati** paling kuat untuk animasi 3D edukasi v5 karena menggabungkan:
- Rasa seram khas hantu lokal Indonesia (bola api di rawa & kuburan desa berkabut),
- Mekanisme tersembunyi multi-skala yang menakjubkan untuk kamera virtual (`micro_flythrough` ke lumpur, `xray_orbit`, `bullet_time_orbit` percikan *microlightning*, `multiscale_pullback` ke mata manusia),
- Fakta sains terbaru (2025) yang memecahkan misteri lama (*kenapa gas rawa bisa menyala tanpa korek api?*),
- Aman untuk anak usia ~7 tahun (tanpa gore atau adegan menyakiti).

## 2. Batas Fakta & Metafora Visual (Evidence Gate)
- **Terverifikasi (`verified`)**:
  - Folklor Banaspati sebagai hantu api di Jawa/Nusantara dan asal kata *vanaspati*.
  - Pembusukan organik di rawa/tanah lembap menghasilkan gas metana melalui bakteri anaerob.
  - Studi Xia dkk. / Richard Zare (*PNAS*, 2025) membuktikan gelembung mikro metana di air dapat membentuk muatan listrik berbeda di antarmuka gas-cair dan menghasilkan percikan *microlightning* yang menyulut oksidasi dingin metana dengan pendaran biru-ungu.
  - Efek *autokinesis* membuat titik cahaya di gelap gulita tampak bergerak atau mengejar karena tidak ada patokan ruang.
- **Terkualifikasi (`qualified`)**:
  - Di alam terbuka, penampakan "cahaya hantu" bisa punya penyebab lain selain gas rawa (mis. kunang-kunang, jamur bercahaya, atau pantulan lampu). Naskah VO harus jujur menyebut "salah satu penyebab alaminya" dan tidak mengklaim 100% semua penampakan adalah gas metana.
- **Yang merupakan metafora 3D (wajib dicatat di produksi, TIDAK dijadikan teks overlay di Blender)**:
  - Bakteri anaerob, gelembung mikro, dan kilatan *microlightning* diperbesar ribuan kali agar terlihat jelas di layar HP 9:16.
  - Garis/partikel pendaran biru saat gas menyala adalah representasi visual pembakaran dingin agar terbaca di Eevee.

## 3. Aset Workspace yang Bisa Dipertimbangkan untuk Reuse (Fase 2 nanti)
Berdasarkan `DAFTAR_ASSET.md`:
- `Assets/indonesia_street/` (nuansa lingkungan lokal Indonesia)
- `video/ketindihan/assets/CHR_kid.blend` (karakter anak jika butuh sosok pengamat dari kejauhan, perlu dicek dulu di Fase 2)
- Belum ada aset rawa, kuburan desa, lumpur cutaway, dan mikro-gelembung — akan dibuat bersih & non-destruktif di Fase 2–3 setelah storyboard & VO disetujui.
