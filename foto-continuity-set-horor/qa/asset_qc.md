# QC Aset — Foto Continuity

**Status:** lolos QC blocking master asset, dengan batasan rig/animasi masih tahap berikutnya.  
**Blender:** 5.2.3 LTS  
**Render project file:** Eevee, 1080×1920, 60 fps, 100% resolution setting.

## Hasil pemeriksaan

| Area | Hasil | Catatan |
|---|---|---|
| Identitas karakter | Lolos | Kedua karakter clay generik; tidak menggunakan rupa orang yang diceritakan. |
| Lineup karakter | Lolos visual | Torso dibuat organik, lebar di dada dan mengecil di pinggang. Lengan/kaki memakai mesh meruncing yang menyambung tanpa bola sendi terpisah; warna atasan dan celana berbeda. |
| Attach point | Lolos | Root anonim dan kru wardrobe tersedia; titik attachment tangan L/R bernama ada di library. |
| Set lokasi | Lolos visual | Set menunjukkan area pemakaman studio lewat batu nisan foam dan pagar, serta konteks syuting lewat clapperboard, softbox, dan kamera tripod. |
| Prop grounding | Lolos setelah revisi | Clapperboard kini berdiri di post/base; kamera berada pada tripod; ponsel diposisikan di tangan kru, bukan menggantung terpisah. |
| Arah prop kamera | Lolos | Lensa kamera prop menghadap ke arah subjek; badan kamera berada di atas tripod. |
| Safe framing portrait | Lolos preview | Aktor, kru, clapperboard, softbox, ponsel, dan kamera terbaca dalam preview 9:16 tanpa item utama terpotong. |
| Material & pencahayaan | Lolos preview | Clay matte dengan bump halus, key hangat dan rim dingin; detail tetap terbaca tanpa volume haze. |
| Integritas file | Lolos | Kedua `.blend` dibuka ulang dan dicek: Blender 5.2.3, Eevee, 60 fps, 1080×1920, percentage 100. |

## Perubahan hasil QC

1. Memindahkan clapperboard agar tidak menutup kepala karakter, lalu menambah stand dan base agar tidak terlihat melayang.
2. Menambahkan kru wardrobe anonim ke set portrait.
3. Memindahkan ponsel ke area tangan kru dan mem-parent prop ke root kru.
4. Mengarahkan lensa kamera prop ke subjek serta menggeser tripod ke belakang.
5. Merender ulang preview portrait dan lineup setelah perubahan.
6. Mengganti bahu/siku/lutut berbentuk bola dengan lengan dan celana bersiluet meruncing yang menyambung; memberi warna celana terpisah dari atasan.
7. Mengganti torso balok dengan mesh berprofil oval yang melebar di dada, mengecil di pinggang, dan menyempit ke bahu/leher.

## Preview

- `../previews/character_lineup.png`
- `../previews/film_set_cemetery_continuity.png`
- `../previews/phone_photo_reveal.png`

## QC prop ponsel/foto continuity

- Layar diegetik terbaca sebagai galeri foto sederhana, tanpa merek aplikasi.
- Tokoh di layar adalah karakter clay generik tanpa rupa atau identitas orang nyata.
- Bentuk abu-abu adalah geometri rekonstruksi 3D samar yang sebagian tertutup karakter; tulisan `REKONSTRUKSI` ada di dalam UI layar untuk menandainya sebagai ilustrasi.
- Tidak memakai foto asli, teks nama, tanggal, atau klaim bukti.
- Preview portrait menunjukkan seluruh handset dan UI tidak terpotong.
- File tersimpan di Eevee, 60 fps, 1080×1920; preview dirender portrait 720×1280.
- Bodi graphite memakai micrograin/bump halus; latar foto memakai variasi noise emisi berkontras rendah agar tidak tampak bidang warna polos.
- Tombol samping, port USB-C, lubang speaker, kamera depan, bezel, dan tepi kaca terpisah sebagai geometri bernama.
- Root `PHONE_PHOTO_ROOT` ada di collection utama `ASSET_Phone_Photo_Reveal`, dengan child collection hardware, gallery UI, dan rekonstruksi foto; kamera/lampu/lantai preview terpisah.
- File `.blend` dibuka ulang dan daftar material/collection/objek diverifikasi setelah render.

## Batas cakupan tahap ini

Ini QC master asset dan blocking still. Belum ada armature/pose rig, animasi shot, 5-frame-per-shot contact sheet, motion test, atau render final per shot. Mesh baju, lengan, kaki, dan kepala masih objek bernama terpisah; anggota lengan/kaki sendiri kini berbentuk mesh kontinu. Library siap untuk tahap rigging/integrasi shot, bukan rig kontrol pose final.


## QC variasi pose dan set pagi (2026-12-05)

| Area | Hasil | Catatan |
|---|---|---|
| Pose continuity | Lolos preview | Dua karakter tetap utuh dan proporsi/warna pakaian konsisten. |
| Gestur kru ke aktris | Lolos preview | Pose terpisah untuk memberi isyarat saat perpindahan; prop clipboard tidak tertimpa tangan gestur. |
| Pose bisik | Lolos preview | Tangan kru berada dekat wajah dan tubuh sedikit condong; ekspresi dibaca lewat staging, tanpa jumpscare. |
| Set pagi | Lolos preview | Cahaya lebih terang dan hangat dari set malam, fill wajah terbaca; identitas set produksi pemakaman tetap tampak. |
| Sumber master | Lolos | Variasi disimpan dalam file baru; `characters_library.blend` dan `film_set_cemetery_continuity.blend` tidak ditimpa. |
| Batasan | Dicatat | Pose adalah varian mesh statis, belum armature rig/keyframe; preview blocking bukan render shot final. |

Preview baru: `../previews/pose_01_continuity.png`, `pose_02_geser.png`, `pose_03_bisik_reaksi.png`, dan `film_set_morning_whisper.png`.

## QC integrasi phone-photo insert

| Area | Hasil | Catatan |
|---|---|---|
| Integrasi collection | Lolos | Collection `ASSET_Phone_Photo_Reveal` ditautkan sebagai instance pada attachment tangan kru; prop blok kecil disembunyikan hanya pada turunan insert. |
| Framing insert | Lolos visual | Ponsel berada di tengah frame portrait; galeri dan bentuk rekonstruksi tampak jelas. |
| Identitas/representasi | Lolos | Wajah dan siluet pada layar adalah geometri clay generik; label `REKONSTRUKSI` tetap terlihat; tanpa nama/foto asli. |
| Master tidak diubah | Lolos | Set pagi, set cemetery, dan phone-photo master tetap menjadi file terpisah. |
| Batasan | Dicatat | Ini still insert setup, belum bagian dari animasi final; karakter latar masih sengaja terbaca sebagai kru/aktris di lokasi. |

Preview: `../previews/film_set_phone_reveal_insert.png`.
