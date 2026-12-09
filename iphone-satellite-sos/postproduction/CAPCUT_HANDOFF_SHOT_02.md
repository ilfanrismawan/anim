# CapCut handoff — SHOT_02

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_02.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_02.blend`, skrip `scripts/stage_shot_02.py` (Native 60 fps) |
| Narasi | "Kamu mau minta tolong, tapi tidak ada sinyal sama sekali." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-01 (fitur dipakai saat tidak ada jangkauan seluler maupun Wi-Fi) |

## Isi visual
- Dari atas bahu kanan pendaki: kamera maju pelan (ease in/out) dari bahu ke layar HP.
- Layar menampilkan UI ikon rekaan: bilah sinyal kosong dengan silang merah, dan Wi-Fi mati (sebagian tertutup ibu jari). Tidak ada teks; tidak meniru UI Apple.
- Fokus di layar, latar lereng berumput buram.
- Pendaki berdiri di tepi lapangan menghadap lembah, lokasi yang sama dengan SHOT_01.
- Tidak ada overlay atau subtitle yang dibakar.

## Saran edit di CapCut
- **Masuk:** hard cut dari SHOT_01. Perpindahan dari wide ke dekat bahu adalah lompatan skala yang jelas.
- **Ketukan:** ucapan "tidak ada sinyal" jatuh di paruh akhir klip, saat ikon silang paling besar.
- **Keluar:** hard cut ke SHOT_03 (profil makro iPhone).
- **Scene SFX:** nada error lembut atau "bloop" kecil saat kata "sinyal", ditambah angin pelan dari SHOT_01.
- **Transition SFX:** tidak perlu.
- **Retime:** kalau VO lebih pendek, potong awal klip (mulai dari frame 20–30). Jangan memotong akhir, karena di situlah layar paling besar.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe)
- [x] QA visual frame oleh Claude
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: pengguna meminta lanjut ke SHOT_02 sebelum SHOT_01 diimpor ("shot 1 belum diimpor ke capcut, lanjut shot 2"). SHOT_01 tetap berstatus WAITING_FOR_CAPCUT_IMPORT.
