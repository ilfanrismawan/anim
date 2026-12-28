# Polish v2 — iphone-satellite-sos

Mode: repair + asset, mengikuti `iphone-facts/prompts/polish_and_detail_prompt.md`. Tidak ada animasi shot, kamera final, naskah atau render final. File `.blend` v1 tidak ditimpa (`validate_manifest.py --check-hashes`: 0 error, 0 peringatan). Hasil disimpan sebagai `assets/<nama>_v2.blend` dengan entri manifest `phase: polish`, `supersedes: <id lama>`.

## Bukti
- `reports/polish_before_findings.md` — kekurangan yang ditulis sebelum perbaikan.
- `reports/polish_baseline.json` / `reports/polish_after_inventory.json` — inventaris v1 dan v2: objek, root, anchor, kontrol beserta rentang, driver, jumlah segitiga dan uji kontrol.
- `reports/polish_validation.json` — **7/7 PASS**:
  - semua objek, root, anchor dan kontrol v1 masih ada dengan rentang yang sama;
  - 36 kontrol diuji di 3 nilai: **20.262 nilai identik, 0 beda**.
- `reports/asset_validation_v2.json` — buka-ulang 7/7 PASS (Eevee, tanpa objek teks, timeline deterministik, 0 face berluas nol).
- `previews/polish_before/` dan `previews/polish_after/`: kamera yang sama, Eevee 540×960.
  - `sweeps/` berisi render setiap kontrol gerak di nilai 0 / 0.5 / 1, before dan after (21 + 21 gambar).
  - Lembar ringkas: `previews/polish_before_contact_sheet.jpg`, `previews/polish_contact_sheet.jpg`, `previews/_sweeps_compare.jpg`.
- Skrip: `scripts/polish_inspect.py`, `scripts/polish_v2.py`, `scripts/polish_validate.py`, `scripts/polish_sweeps.sh`.

## Temuan teknis yang diperbaiki
- **Driver soket memakai indeks.** 35 driver Principled BSDF memakai indeks soket, yang rawan bergeser antarversi Blender (kasus 5.3 → 5.2 di proyek crash detection). Di v2 semuanya memakai nama soket.
- **Normal medan menghadap ke bawah.** `ENV_Terrain` berupa grid terbuka dengan normal ke bawah, sehingga perhitungan lereng di shader dan sebaran objek salah. Di v2 face dibalik; posisi vertex tidak berubah.

## Per aset
| Aset v2 | Berubah | Sengaja tidak diubah | Sisa |
|---|---|---|---|
| env_mountain_v2 | Shader medan: rumput bervariasi, batu di lereng curam/tinggi, bump. Kabut jarak (grup `ENV_Haze`, warnanya ikut `dusk`) di medan, batu, pinus dan gunung jauh. Warna pinus acak per instance. 90 singkapan batu di lereng, 700 rumpun rumput (instance), kerikil, lapangan tanah tidak beraturan, jalur setapak menurun. Cahaya bulan ikut `dusk` sehingga malam tetap terbaca. | Geometri medan, pinus, anchor | Lereng tengah gunung masih dominan abu-abu batu (gunung memang curam). |
| char_hiker_v2 | Tangan berjari dengan ibu jari. Alis, telinga, mulut. Kerah, ritsleting, saku berpenutup, manset, ujung jaket, sabuk dan gesper. Sol, tali dan leher sepatu bot. Ransel: kantong samping dan depan, matras gulung, gesper, tali dada. Tekstur kain. | Rig, pose, `ANCHOR_PhoneGrip` | Gaya tetap low-poly bersegi (sengaja). |
| char_operator_v2 | Tangan, wajah, kerah kemeja, kancing, tali dan kartu nama (tanpa tulisan), jam tangan, sabuk, sol. | Rig, pose | Kaki kursi pratinjau melayang (kotak pratinjau, bukan aset). |
| relay_room_v2 | Plafon dengan panel lampu, karpet bermotif, list dinding, garis aksen, pintu, 2 pot tanaman, gelas, kertas, mouse, sekat meja, headset di meja. Layar dinding berupa peta titik dengan 3 pin. 2 rekan kerja (instance petugas v2). Memakai `char_operator_v2`. | Meja, monitor, balon pesan, kontrol | Rekan kerja memakai pose yang sama dengan petugas utama. |
| space_set_v2 | Daratan bervariasi warna dengan bump; Australia gersang; halo perairan dangkal di sekeliling daratan buatan tangan; es kutub. Satelit: foil berkerut, sel surya berpola, 2 radiator bersirip, 2 star tracker, 4 nosel, 3 penyangga antena, garis sambungan foil. | Garis pantai, orbit, kontrol | Satelit tetap generik. Detail baru ini tipikal satelit pada umumnya, bukan klaim tentang satelit yang dipakai Apple. |
| fx_concepts_v2 | Penampang: latar langit dan bukit jauh tanpa bayangan, rumput, tanah bertekstur, puncak bukit hijau, halo pada sinar, ikon satelit kecil di ujung sinar terbuka. Pipa: 8 cincin segmen dan 3 rel sehingga terbaca sebagai lorong. | Titik tabrak sinar, balon pesan, ikon | — |
| phone_ui_sos_v2 | Ikon Wi-Fi mati dibuat ulang (busur, titik, garis miring merah; objek lama disembunyikan dari render, tidak digeser). Bilah status (pil + baterai) di semua layar. 24 skala di cincin penunjuk arah. | Semua kontrol dan grup layar | — |

## Catatan pemakaian
- Gunakan file `*_v2.blend` untuk shot; file v1 disimpan sebagai referensi.
- Semua file disimpan oleh Blender 5.2.3. Driver sekarang aman lintas versi karena memakai nama soket.

## Koreksi 2026-11-18 — evaluasi uji kontrol
- Uji kontrol versi pertama (`*_stale_eval.json`) mengubah properti kontrol tanpa `update_tag()`. Akibatnya driver tidak dievaluasi ulang, dan angka "identik" itu kurang bermakna.
- `polish_inspect.py` sekarang memanggil `update_tag()` + `frame_set()` sebelum mengambil sampel. Baseline v1 dan inventaris v2 diulang dengan cara ini.
- **Hasil ulang:** 7/7 PASS, 20.262 nilai, 0 beda. 34 dari 36 kontrol terbukti mengubah nilai di scene.
- Dua kontrol tidak mengubah apa pun:
  - `ENV_Root.pine_count` hanya properti info.
  - `FXB_Root.block_flash` dideklarasikan tapi tidak punya driver. Ini temuan aset v1 dan dibiarkan sama di v2; ledakan merah ikut dikendalikan oleh `ray_*`.
- **Bug aset ditemukan saat SHOT_05:** `SAT_OrbitPivot` di `space_set` (v1 dan v2) memakai mode euler XYZ. Akibatnya kemiringan 52° diterapkan sebelum sudut orbit, dan orbit selalu di garis khatulistiwa. Untuk sementara diperbaiki di level shot (`rotation_mode = "ZXY"` di `stage_shot_05.py`). Perbaikan permanen di aset butuh v3 dan uji kontrol ulang.
