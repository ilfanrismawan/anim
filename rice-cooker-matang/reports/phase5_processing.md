# Phase 5 — Processing / switching logic (sirkuit + tracer listrik)

Status: **selesai, menunggu persetujuan.** Belum ada UI/respons akhir khusus (Phase 6), kamera shot (Phase 7), render final, VO, atau CapCut.

## Logika yang dimodelkan
`cook_t` → (Phase 4) `attached` → kontak jembatan tertutup/terbuka → arus ke elemen pemanas ada/tidak → `HEAT.glow`, tuas, lampu, **dan tracer arus** ikut. Semuanya lewat `rc_behavior.wire()`, tanpa keyframe terpisah, jadi tidak bisa saling bertentangan.

## Perubahan sensor (`build_mechanism.py`)
- **Kontak jembatan**: dua pad tetap (A = dari kabel listrik, B = ke pemanas) dijembatani kontak bergerak di lengan. Versi lama hanya punya satu pad tetap dan kedua kabel menempel di pad yang sama, sehingga secara listrik sakelarnya tidak memutus apa-apa. Pad dan jembatan kini perak supaya terbaca.
- Kabel jadi tiga: masuk (hitam), ke pemanas (merah), kembali (hitam). Jalurnya diambil dari `scripts/rc_layout.py`.
- Uji keadaan ulang (`reports/phase3_state_test.json`): celah kontak 0 mm (masak) → 7,6 mm (lepas); celah magnet 0 → 9 mm.

## Aset baru: `assets/circuit_tracer.blend` (`TRACE_Root`)
- Selubung bercahaya kuning dengan strip yang bergerak (gaya komet) di atas kabel → jembatan → terminal → **cincin elemen pemanas** → kembali. Panjang 0,89 m, 74 strip, jarak strip sama rata (resample per 1,5 mm).
- Ini **overlay skematis di dalam scene 3D** (bukan elektron, bukan teks/panah editorial). Dicatat di `science_note`.
- Kontrol: `flow` (di-drive `attached`), `speed`, `cutaway` (hanya bagian elemen, mengikuti potongan pemanas).
- Jalur tracer dan kabel 3D memakai sampel yang sama dari `rc_layout.py`, jadi selalu berimpit.

## Uji
- `test_behavior.py` (diperluas): 12 sampel t, `TRACE.flow` = `attached` = tuas = glow → **0 error**; urutan sebab tetap (air habis t=0,75 sebelum lepas t=0,855); gelembung/uap deterministik.
- Reopen headless: `thermo_sensor` 33 objek, `circuit_tracer` 7 objek; scrub-deterministik True, 0 mesh tanpa material.
- `validate_manifest.py --check-hashes`: 0 error.
- Preview (`previews/phase5/contact_phase5.png`): diagonal ke kontak jembatan saat tertutup (frame 20 vs 26, strip bergerak) dan terbuka (tracer padam); penampang penuh hidup/mati; cincin elemen menyala dilihat dari bawah.

## Masih terbuka
- Strip tracer bisa terbaca seperti "tali belang" di close-up. Kalau terasa ramai di SHOT_16, kecilkan jumlah strip atau perlambat `speed` per shot.
- Tiang kontak coklat lebih menonjol daripada pad perak di framing diagonal; framing SHOT_16 di Phase 7 harus fokus ke celah jembatan.
- Batang dorong menembus dinding badan dekat panel (catatan Phase 3) masih perlu dicek di framing SHOT_16.
- Rangkaian mode hangat tidak dimodelkan (klaim C7 ditahan).
