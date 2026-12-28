# Laporan Fase 4: FX & perilaku (28 Nov 2026)

Status: **SELESAI, berhenti di gate Fase 4.** Belum ada kamera shot final atau render.

- **Teknis.** Blender 5.2.3 LTS, Eevee. Semua FX ada di file terpisah dan dibangun oleh skrip. Master set dan karakter **tidak diubah**: FX dipasang di scene shot.
- **Validasi.** `validate_manifest.py --check-hashes` menghasilkan **0 error**. Ada 15 warning, semuanya karena aset baru memang tidak punya hash sumber.
- **Tidak ada pending.** Semua FX yang direncanakan sudah dibuat.
- **Preview.** Ringkasan ada di `previews/assets/phase4_overview.png`, sedangkan gambar per efek ada di `fx_*.png`, dirender oleh `scripts/preview_fx.py`. Preview hanya menggabungkan FX dengan set di memori; tidak ada .blend yang disimpan.
- **Fase 5–6 tidak dipakai.** Fase 5 (data/logika) dan Fase 6 (respons) tidak berlaku untuk video ini. Mekanismenya sudah tercakup oleh kontrol Fase 3–4. Fase berikutnya adalah **Fase 7 (sinematografi)**.

## FX
| FX | File | Shot | Kontrol | Isi |
|---|---|---|---|---|
| FX_purkinje_vision | assets/FX_purkinje_vision.blend + `scripts/fx_purkinje.py` | S14, S15, S19 | `scene["purkinje_vision"]` 1 → 0 | Grade compositor yang mensimulasikan **persepsi mata**: merah menggelap duluan (c07), lalu warna hilang menjadi abu-abu kebiruan (c06), lalu bentuk menjadi samar atau blur (c08). Lihat tabel pasangan nilai di bawah. |
| FX_kelong_shadow | assets/FX_kelong_shadow.blend | S03, S05 | `CTRL_KelongShadow`: presence, caster_only, cast_light, sway | Siluet tinggi yang samar: rambut dan lengan panjang, **tanpa wajah**, tepinya larut seperti asap. Detail per shot di bawah. |
| FX_light_particles | assets/FX_light_particles.blend | S12 (S13 opsional) | `CTRL_Photons`: density, speed, brightness | Garis cahaya jatuh ke ladang sel retina. Dibuat dengan Geometry Nodes + Scene Time, jadi deterministik tanpa cache. Saat senja, `density` diturunkan. |
| FX_flashlight_trails | assets/FX_flashlight_trails.blend | S18 | `CTRL_Trails`: progress, glow, beam | 3 jejak senter warga menempel di tanah kebun dan tumbuh bertahap. Ujung tiap jejak membawa lampu senter. Detail jarak di bawah. |

### FX_purkinje_vision: pasangan nilai yang dipakai di preview
| `dusk` | `purkinje_vision` | Tahap |
|---|---|---|
| 0,35 | 1,0 | Normal |
| 0,6 | 0,62 | Merah menggelap duluan |
| 0,8 | 0,38 | Mesopik |
| 1,0 | 0,1 | Penglihatan sel batang |

### FX_kelong_shadow: pemakaian per shot
- **S03.** Siluet ditempatkan di samping semak di `ANCHOR_BushEnd`. Ini konsisten dengan S19, yang mengungkap bahwa bentuk itu hanya semak.
- **S05.** Siluetnya tidak terlihat kamera; yang tampak hanya bayangan panjangnya, melintas di gang ke arah anak-anak. Bayangan ini butuh `cast_light` karena matahari senja di set gang terlalu rendah sehingga tidak membentuk bayangan yang terbaca.

### FX_flashlight_trails: jarak ke tempat anak sembunyi
Jarak terdekat jejak ke `ANCHOR_KidHide`:

| Jejak | Jarak |
|---|---|
| VIL1 | 1,1 m |
| VIL2 | 1,76 m |
| VIL3 | 0,84 m |

Ketiganya lewat persis di samping tempat anak bersembunyi tanpa berhenti (c15).

## Etika & kejujuran sains
- **Unsur seram hanya lewat suasana.** Siluet tidak punya wajah, mata, atau gerakan mengejutkan. Kemunculannya dipudarkan dengan `presence` dan tidak pernah muncul tiba-tiba.
- **Purkinje adalah simulasi persepsi.** Grade ini adalah koreksi warna dan blur pada gambar, bukan overlay teks atau grafis. Cahaya di scene sendiri tidak berubah.
- **"Cahaya = garis jatuh" adalah metafora.** Foton aslinya tidak terlihat sebagai benda.
- Tidak ada klaim baru yang dinarasikan. Shot terkait tetap memakai c06, c07, c08, c14, dan c15 yang berstatus *qualified*.

## Catatan untuk Fase 7 (sinematografi)
- **Cahaya gang.** Matahari `SUN_Sareupna` di set gang memancar hampir mendatar (elevasi ~6°), sehingga bayangan rumah dan pagar hampir tidak terlihat. Ini sama dengan catatan Fase 2 bahwa cahaya gang masih datar. Perbaiki lewat cahaya per shot di file shot, bukan di master.
- **Aerial S18.** Kanopi pohon banyak menutupi pandangan. Pilih sudut crane yang membuat ketiga jejak dan anak (kaos merah) terlihat bersamaan.
- **Siluet S03.** Siluet masih agak terlihat seperti potongan kertas. Tambahkan kabut atau kedalaman fokus di shot supaya lebih menyatu.
- **Mode malam retina.** Sel batang sedikit terlalu putih. Kalau perlu, turunkan `glow` di frame malam.
