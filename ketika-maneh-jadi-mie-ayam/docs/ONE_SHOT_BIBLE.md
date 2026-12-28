# One-Shot Bible: "Ketika Maneh Jadi Mie Ayam"

Keputusan pemilik channel (17 Des 2026): video ini **True One-Shot**. Satu kamera, satu scene, satu render range tanpa cut. Ini pengecualian khusus project ini dari aturan "12-20 shot terpisah, dirakit di CapCut". CapCut tetap dipakai untuk VO, SFX, dan subtitle. `storyboard.md` dan `scenes/blocking/` versi 13 shot menjadi arsip; asetnya tetap bisa dipakai.

## Ilmu one-shot yang dipakai

| Prinsip | Asal | Penerapan di sini |
|---|---|---|
| Panjang set ditentukan oleh panjang dialog | Set *1917* dibangun setelah latihan berbulan-bulan, ukurannya mengikuti dialog dan gerak aktor [1] | Jarak antar-stasiun dihitung dari timestamp VO, bukan dikira-kira |
| Ritme dibuat dari perubahan kecepatan, skala, dan sudut | Pengganti fungsi cut [2] | Pola tiap beat: melaju -> mengunci -> diam sebentar -> melaju |
| Gerak kamera harus punya alasan | Long take tanpa motivasi terasa pamer [3] | Kamera selalu ditarik sesuatu: kuah, kertas, tatapan Sundel, asap, angin kipas |
| Tiap perubahan framing dicatat sendiri | Walau hasil akhirnya satu take [3] | Beat map di bawah adalah shot list-nya |
| Ganti gelap/terang dan dingin/hangat sebagai penanda babak | [2] | Tiap stasiun punya warna lampu sendiri |
| Sambungan disembunyikan di objek lewat atau momen gelap | Cara *1917* [1] | **Tidak dipakai untuk menipu cut.** Objek lewat dipakai hanya sebagai transisi ruang; kameranya tetap satu |

Kesalahan yang dihindari: gimmick tanpa alasan, momentum mati karena kepadatan kejadian rata, dan gerak cepat beruntun tanpa momen diam.

[1] https://studiobinder.com/blog/1917-one-shot-cinematography
[2] https://gamedeveloper.com/design/pacing-and-rhythm-during-long-takes (soal game; prinsipnya diadaptasi)
[3] https://www.studiobinder.com/blog/long-take-sequence-shot-camera-movement-angle/

## Aturan teknis "true"
- Satu objek kamera `CAM_OneShot`, satu action, tanpa camera marker.
- Posisi kamera kontinu di setiap frame, termasuk saat menembus lubang. Tidak ada teleport.
- VO 54,75 dtk x 60 fps = **3.285 frame**.
- Render boleh dipecah per rentang frame di Vast.ai (scene dan kamera sama); itu bukan cut.
- Perubahan set hanya boleh terjadi di luar frame atau di belakang objek, seperti panggung teater.

## Beat map (timestamp dari VO asli, `audio/vo_words.json`)

| Dtk | VO | Stasiun | Gerak kamera dan jembatan |
|---|---|---|---|
| 0,0-7,2 | bangun jadi mie ayam... jangan risau | Kamar | Mulai sangat dekat di mi, mundur: ternyata itu rambut tokohnya. Diam di "tenang" |
| 7,3-9,7 | tanda tangan ke tihang listrik | Jendela -> gang | Keluar lewat jendela, mengikuti kertas terbang sampai menempel di tiang |
| 9,8-12,1 | sundel bawa helm bogo | Bawah lampu jalan | Kamera memutari tiang; **helm masuk frame dulu**, lalu naik ke wajah |
| 12,2-13,7 | INNAMAA SYUDUDUU!! | Wajah Sundel | Berhenti total. Mata softlens menjadi hitam, senyum melebar |
| 13,7-19,8 | risoles isi vario... bubur lemu | Punggung Sundel | Memutar ke belakang, rambut tersibak, **kamera masuk ke lubang punggung** sampai gelap; risoles **utuh** muncul, bergetar, lalu jebol di kata "vario" dan skuternya menerobos keluar, terakhir lumer jadi bubur (`docs/RISOLES_DESIGN.md`) |
| 20,2-27,4 | Pak Wowo marah jadi masjid bertoa | Pelataran | Mundur dari mangkuk bubur, menengadah mengikuti perubahan Pak Wowo |
| 27,6-29,0 | Al-'ilmu quwwatun | Corong toa atap masjid | Masuk ke corong, berhenti sebentar dalam gelap |
| 29,1-34,2 | KTP di dalam ramen matcha | Mangkuk ramen | Keluar dari uap, turun dari atas mangkuk yang tampak biasa; sumpit mengangkat KTP hidup di kata "KTP", lalu uapnya tersedot ke arah kipas (`docs/RAMEN_DESIGN.md`) |
| 34,3-39,2 | kipas scroll, PNS streamer | Meja streamer | Uap tersedot kipas; layar HP kipas menampilkan lowongan PNS; kamera lewat sela baling-baling ke ring light (`docs/KIPAS_DESIGN.md`) |
| 39,4-43,5 | alumni grup WA keluarga | Layar HP | Menempel di layar HP, lalu geser ke samping |
| 43,7-47,0 | bersihin WC pake guling | Kamar mandi | Balon chat keluarga menyikat WC; "sikat" menoleh di kata "guling", ngambek, lalu kamera menyelam ke pusaran air (`docs/GULING_DESIGN.md`) |
| 47,2-52,9 | badai cicilan, kipas masuk angin | Badai struk | Awan imut "CICILAN 0%*" mengamuk di kata "badai"; kipas meniupnya pergi, lalu kamera mendekat ke kipas yang masuk angin (`docs/BADAI_DESIGN.md`) |
| 53,0-54,7 | sampai ketemu tahun depan | Kamar lagi | Jatuh kembali ke mi: posisi akhir sama dengan frame 1 (loop) |

## Status scene (17 Des 2026)

Scene utuh: `scenes/ONESHOT.blend`, dibangun oleh `scripts/build_oneshot.py`. Jangan diedit manual kalau masih mau membangun ulang; ubah skripnya.

1. `blender -b --factory-startup -P scripts/build_set_oneshot.py` (kamar, gang, formulir, HP grup, umbul-umbul; tekstur dari `paint_set_textures.py`)
   Environment: `python scripts/PIL_tanda.py` (papan nama), lalu `blender -b --factory-startup -P scripts/build_env_oneshot.py` -> `assets/env_oneshot/ENV_OneShot.blend`
2. `blender -b --factory-startup -P scripts/build_oneshot.py`
3. `blender -b scenes/ONESHOT.blend -P scripts/check_oneshot.py` (tiap objek yang muncul atau hilang diuji; harus tanpa tulisan PERIKSA)
4. `blender -b scenes/ONESHOT.blend -P scripts/render_oneshot.py -- 1 3285 1 40 8`

Gerak tokoh diambil dari fungsi uji gerak di `render_char_motion_test.py`, jadi mengubah uji gerak ikut mengubah scene setelah dibangun ulang. Titik kamera ditulis dengan `K(detik, lokasi, sasaran, lensa, stasiun)`.

**Sambungan antar ruang**

| Dtk | Cara |
|---|---|
| 7,3 | Nyata: kamera melewati jendela kamar ke gang |
| 14,0 | Kamera masuk lubang punggung Sundel sampai gelap, lalu risoles menyala |
| 19,1 | Nyata: Pak Wowo melangkah masuk dari kiri, di belakang mangkok |
| 28,9 | Kamera masuk corong toa sampai gelap, lalu ramen menyala dari uap |
| 34,1 | Nyata: kamera mengikuti uap ke kipas |
| 37,6 | Nyata: kamera lewat sela baling-baling ke meja PNS |
| 43,62 | Balon "Yang bersih atuh!" di HP memenuhi frame; balon yang sama persis ada di kamar mandi |
| 47,3 | Kamera masuk lubang WC sampai gelap, lalu awan cicilan menyala |
| 54,75 | Frame terakhir membingkai mi seperti frame 1 (loop) |

Posisi kamera kontinu di semua frame. Isi ruang ditukar hanya saat gelap, di luar frame, atau saat balon chat memenuhi frame.

**Environment (permintaan pengguna 17 Des: latar tidak boleh flat/kosong)**

| Babak | Tempat |
|---|---|
| Kamar, tiang, Sundel | Kamar kos, lalu gang malam: Warung Begadang, tembok bata, motor, jemuran, untaian lampu |
| Risoles, Pak Wowo, masjid | Pelataran kampung saat senja: gerobak Bubur Lemu, rumah, kelapa, pagar bambu |
| Ramen, kipas | Ruko ramen: rak, menu, noren, lampion |
| PNS, HP grup | Kantor Dinas Konten (menyambung dengan ruko) |
| Guling | Kamar mandi keluarga, lengkap dengan dinding samping dan plafon |
| Badai, loop | Rooftop kos malam: jemuran, toren, siluet kota |

Tiap tempat satu collection `ENV_*`; langit dan lampunya ikut meredup di sambungan gelap.
