> **ARSIP (17 Des 2026):** rencana 13 shot ini diganti True One-Shot di `docs/ONE_SHOT_BIBLE.md`.

# Storyboard — Mimpi absurd: kebangun jadi mie ayam

Status: **blocking plan v1, 12 shot, 61.2 detik estimasi @ 60 fps.** Naskah disalin apa adanya dari `source_vo.md`; belum ada audio, jadi frame range final harus disesuaikan ke rekaman. Tidak ada klaim edukasi yang ditambahkan. Semua hook/subtitle dibuat di CapCut, bukan dibakar ke render Blender.

| Shot | Waktu | VO sumber | Visual reveal | Kamera / gerak | Aset |
|---|---:|---|---|---|---|
| S01 | 0.0–6.8s | Kalau maneh kehudangin pas lagi sare terus jadi mie ayam, tenang... Jangan galau, jangan risau. | Frame pertama langsung menunjukkan perubahan tubuh yang absurd; dunia masih kamar malam | medium close-up; low three-quarter close-up; fast dolly-push then settle | CHR_MieAyam_Transformed, SET_bedroom (re-use candidate: video/ketindihan/assets/SET_bedroom.blend) |
| S02 | 6.8–11.4s | Minta ajah tanda tangan ke tihang listrik. | Tiang listrik mendadak menjadi loket tanda tangan dalam dunia mimpi | medium; worm's-eye side profile; short crane-down to paper | PROP_Tiang_TTD_BuburLemu |
| S03 | 11.4–15.9s | Di situ aya sundel bawa helm bogo, INNAMAA SYUDUDUU!! | Sosok yang menunggu ternyata Sundel berhelm biru; reaksi muncul satu kali | medium close-up; over-the-shoulder three-quarter; lateral truck from helmet to face | CHR_Sundel_Bogo_Helmet, PROP_Tiang_TTD_BuburLemu |
| S04 | 15.9–20.9s | tapi risoles isi vario 160cc itu ternyata bubur lemu milik Pak Wowo. | Objek yang dikira risoles isi skuter ternyata terhubung dengan bubur milik Pak Wowo | close-up; low lateral profile; tracking truck alongside wheels | PROP_Risoles_Vario_160_Hybrid, PROP_Tiang_TTD_BuburLemu |
| S05 | 20.9–26.8s | Tah, Pak Wowo marah, terus berubah jadi speaker masjid. Padahal hari ieu Hari pahlawan nasional. | Pak Wowo menjadi speaker; latar bergeser ke pelataran dengan arsitektur sederhana | medium; front three-quarter; tilt-up with a gentle push | CHR_PakWowo_to_SpeakerMasjid |
| S06 | 26.8–31.0s | Al-'ilmu quwwatun! | Kalimat Arab terdengar dari speaker; lingkar suara menjadi jembatan ke uap ramen | extreme close-up; front-on macro; short push-in then hold | CHR_PakWowo_to_SpeakerMasjid |
| S07 | 31.0–35.0s | Makanya tong sekali-kali nyimpen KTP | Satu sisi kartu terangkat dari bawah mi; kartu tidak menampilkan data pribadi | extreme close-up; top-down diagonal macro; slow rack-focus push | PROP_Ramen_Matcha_KTP |
| S08 | 35.0–39.0s | di dalam Ramen Matcha yang lagi haneut. | Reveal penuh memperlihatkan kartu berada di mangkuk yang mengepul | close-up; high three-quarter; short crane-up to reveal | PROP_Ramen_Matcha_KTP, video/rice-cooker-matang/assets/kitchen_set.blend (reuse candidate; inspect before integration) |
| S09 | 39.0–44.5s | Nanti Kipas Anginnyah scroll Tiktok, terus daftar pns jadi streamer jomok. | Kipas dan ponsel menjadi penghubung ke karakter streamer ber-ID card generik | medium; over-shoulder to front three-quarter; whip-pan controlled then short dolly-in | PROP_Kipas_Scroll_Phone, CHR_PNS_StreamCreator |
| S10 | 44.5–49.1s | Padahal alumni grup WA keluarga udah nyaho inih dariti baheula. | Alumni grup keluarga terasa mengetahui lelucon sebelum tokoh utama | phone close-up to medium; phone POV then over-shoulder; dolly-out reveal | PROP_Kipas_Scroll_Phone (reuse phone body/screen); no family character asset yet |
| S11 | 49.1–53.7s | Makanya mereka bersihin WC pake guling ngambek. | Guling marah justru melakukan pekerjaan bersih-bersih dengan gerak hati-hati | medium close-up; floor-level side view; short tracking move | PROP_Bolster_Ngambek_WC |
| S12 | 53.7–59.4s | Jadi kesimpulannya, kalau maneh lagi ada badai cicilan, maneh harus pake kipas masuk angin. | Badai cicilan divisualkan sebagai koin yang berputar; tokoh membawa kipas ke perut | wide to medium; high three-quarter; short orbit with a controlled push | PROP_Cicilan_Storm_Fan, CHR_MieAyam_Transformed |
| S13 | 59.4–63.7s | Sampai ketemu tahun depan kamari! | Kalimat penutup menutup putaran mimpi dan menyambung ke frame mie ayam pembuka | profile close-up; same low three-quarter as S01; ease-out then locked match frame | CHR_MieAyam_Transformed, SET_bedroom (re-use candidate: video/ketindihan/assets/SET_bedroom.blend) |

## Ritme dan kontinuitas

- Re-hook visual muncul pada perubahan tiap 4–7 detik: transformasi mie, kertas di tiang, Sundel berhelm, risoles-skuter, speaker, riak suara, ramen, fan/streamer, chat keluarga, guling-WC, pusaran koin, lalu loop.
- Pembuka menampilkan kejadian sejak frame pertama. Tanpa teks hook.
- Match-cut visual: riak suara speaker → uap ramen; ring dudukan WC → ring kipas; pose terakhir → komposisi awal S01.
- `INNAMAA SYUDUDUU!!` dipakai sekali saja di S03. Tidak ada ajakan/CTA tambahan.
- UI ponsel dan kartu identitas tetap generik tanpa logo, nama, atau data pribadi. UI dibuat diegetik di Blender; caption dan subtitle tetap editorial CapCut.
- Suasana mimpi komedi, bukan horor grafis; tanpa gore dan tanpa jumpscare.

## Asset audit singkat

- Pakai file polished di `assets/polished/` untuk 10 aset lokal. Master sumber di `assets/` dipertahankan.
- `video/ketindihan/assets/SET_bedroom.blend` dan `video/rice-cooker-matang/assets/kitchen_set.blend` tersedia sebagai kandidat reuse, tetapi isi/orientasi/attachment point harus diperiksa sebelum scene build.
- Belum ada aset tokoh keluarga; S09 memakai UI chat generik dan refleksi siluet, tidak membuat karakter keluarga baru.

## Gate storyboard

Tahap berikutnya: blocking scene 9:16 per shot memakai aset polished. Timing di atas bersifat provisional sampai rekaman VO/alignment tersedia. Sebelum render final, kunci shot timing ke audio dan lakukan QA contact frames per shot.
