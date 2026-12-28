# Storyboard: Jangan Pernah Tidur sambil Nyemil Batu Nisan

Jalur B2 Hiburan-absurd · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 24 Des 2026.

- **Dikunci ke rekaman** `voice over.mp3` (121,23 dtk = **{TOTAL} frame**). Tiap potongan jatuh di awal kata (`audio/vo_words.json`); isi VO mengikuti `script_vo.md`.
- **Belum ada scene.** Ini rencana; aset dan kontrolnya ada di `docs/ASET_3D.md`.
- **File ini dihasilkan** oleh `scripts/buat_storyboard.py` bersama `shot_plan.json`. Ubah di skrip, bukan di sini.
- {STAT}.
- ★ = keanehan baru / baris yang diharapkan memancing like.
- Tanpa teks hook, tanpa ajakan. Subtitle Indonesia penuh, SFX, dan musik ditambahkan di CapCut. Serah terima: MP4 per shot.
- Posisi kamera ditulis sebagai (x; y) layar, y dari bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

## Premis dan rantai
**Premis dalam satu kalimat:** Jule nyemil batu nisan sebelum tidur, lalu badannya pelan-pelan jadi nisan.

Nyemil nisan → gigi rontok → salah mengenali orang → perut dingin, bau tanah → kulit marmer → kaku → kening terukir → ditolak dokter (kipas angin) → ditolak kelurahan (nasi kuning) → masuk aquarium (lumut julid) → dikira pidato → jadi dugong → **nyemil nisan lagi** (loop).

## Kondisi Jule per shot (kontinuitas)
| Shot | Gigi | Kulit | Kening | Lain |
|---|---|---|---|---|
| S01–S02 | utuh | normal | poni | |
| S03–S05 | ompong mulai 10,62 | normal | poni | S01–S05 = peringatan umum |
| S06–S11 | utuh | normal | poni | kilas balik ke awal; perut es S10, bau S11 |
| S12–S14 | utuh | marmer | poni | kaku mulai S13 |
| S15–S23 | utuh | marmer | ukiran "JULE / WILUJEUNG ENJING KAMARI" | mata sein + air terjun hanya S23 |
| S24–S31 | ompong saat senyum (S28) | marmer .6 | tertutup lumut (`ukiran` 0) | lumut penuh mulai S25 |
| S32–S33 | tertutup moncong | marmer .6 | tertutup lumut | dugong terlihat di S33 |

## Lokasi
| Set | Shot | File |
|---|---|---|
| Kamar | S01–S05, S10–S16 | `tidur-duluan/assets/SET_tidur.blend` (`SET_kamar_gamer`), satu kasur, dua lainnya disembunyikan |
| Kuburan belakang rumah | S06–S09, S24–S33 | `SET_KuburanBelakang`; mulai S24 dengan `PROP_Akuarium` di (-.5, .5, 0). Jule disimpan di tempat nisannya berasal |
| Rumah sakit | S17–S20 | `SET_RumahSakit` |
| Kelurahan | S21–S23 | `SET_Kelurahan` |

Tokoh lama: ibu & bapak (`jule-ngecas-pusar/.../CHR_Pendukung.blend`), Si Kipas (`.../CHR_Kipas.blend`), Pak Wowo (`Assets/characters/CHR_Seri.blend`).

## Status gambar uji diam (24 Des 2026)
Ke-33 shot sudah punya pose, prop, cahaya, dan kamera di `scripts/shots_diam.py`; hasilnya `qa/shots/Sxx.png` dan `qa/SHEET_shots_1.png` / `_2.png`. Gambar itu dibuat sebelum animasi; posisi akhir ikut `scenes/`.

## Status animasi (24 Des 2026)
Ke-33 shot sudah dianimasikan di `scripts/shots_anim.py` (pustaka `scripts/anim_lib.py`) dan disimpan sebagai `scenes/shot_Sxx.blend`: 60 fps, 1080x1920, 32 sampel, gambar dan font sudah dikemas. Cek ulang satu shot: `sh scripts/gerak.sh S01`. Pengecekan baru lewat gambar kecil per beberapa frame (`qa/SHEET_gerak_1..4.png`), belum lewat video bergerak. Render penuh belum dijalankan.
Beda dari rencana: Jule di S31 diperkecil jadi 70% supaya muat berenang di akuarium 1,6 m; di shot akuarium lain Jule digeser ke belakang supaya tidak menembus kaca depan. Di S30 ibu dan bapak duduk di kursi plastik; di S33 kamera maju ke wajah untuk gigitan terakhir.
- **Latar:** kamar memakai `ENV_HiasKamar` + `ENV_Plafon`; kuburan memakai `ENV_Luar` (rumah tetangga, pohon, awan) dengan cahaya malam, senja (S24-S25), pagi (S32-S33).
- **Beda dari spesifikasi shot:** S29 subjek di (.74, .66); S26 di (.56, .70) supaya senter masuk gambar; S11 di (.42, .60); S21 di (.52, .69) dengan ibu & Jule di depan loket; S22 lensa 50 mm dari atas 74°, meja dimajukan supaya lantai tidak terlihat; S27 berakhir sebagai MCU di tulisan nisan (nisan skala .72, kaca depan disembunyikan).
- **Tanpa kemasan keripik** (permintaan pemilik channel): Jule selalu menggigit nisannya langsung (S01, S02, S06, S08, S09, S27, S33).
- **Sebelum Vast.ai:** dua gambar di `SET_tidur.blend` (`hp_videocall.png`, `peta_terbalik.png`) belum tertanam; pack dulu.

## QC terhadap aturan channel
| Aturan | Hasil |
|---|---|
| Konflik di frame 1 | Lolos (lihat S01) |
| Keanehan pertama setelah hook <6 dtk | Lolos: kasur penuh nisan bekas gigitan di S02 (3,0) |
| Tanpa CTA, teks hook, Part 2 | Lolos |
| Durasi 55–60 dtk | **Tidak lolos, disengaja:** pemilik channel memilih VO utuh |
| Tanpa narasi latar panjang | **Berisiko:** "Kejadian ini dialami oleh seseorang yang berinisial" (18–22) adalah pola yang menurunkan retensi di Jule ngecas pusar. Ditolong visual: lampu menyala, Jule tertangkap basah |
| INNAMAA 1× dan kalimat Arab | **Tidak ada di rekaman.** Tidak ditambahkan |
| Ukiran vs VO | VO 57–60 dtk menyebut nama lengkap dan tanggal; ukiran hanya "JULE" atas permintaan pemilik channel |
| Orang nyata | Presiden hanya lewat mimbar, tanpa sosok atau wajah |
