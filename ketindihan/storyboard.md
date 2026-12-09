# Storyboard - Ketindihan (9:16, 30fps, 81.4 s, timing mengikuti VO)

Status gate: **Fase 0 Riset** selesai (claims.json valid). **Fase 1 Story** sudah ada draf (naskah + 20 shot, validator kamera bersih) dan menunggu persetujuan. Belum ada aset atau render.

| Shot | Detik | VO | Ukuran / Sudut / Gerak | Info baru | Teknik |
|---|---|---|---|---|---|
| S01 | 2.13 | Kamu terbangun tengah malam. | wide / top-down / locked-off | Anak terbangun di kamar gelap bercahaya bulan | none |
| S02 | 1.73 | Matamu terbuka. | extreme close-up / profile macro / locked-off | Mata melirik kiri-kanan (mata tetap berfungsi) | none |
| S03 | 2.37 | Tapi badanmu tidak bisa bergerak. | close-up / high-angle over-table / slow dolly push | Jari berusaha bergerak tapi hanya bergetar sangat kecil | none |
| S04 | 4.93 | Mau teriak, suaramu tidak keluar. | medium close-up / front-on symmetry / locked-off | Mulut terbuka sedikit tapi tak ada suara | none |
| S05 | 3.27 | Rasanya ada sosok di pojok kamar. | medium / POV / slow dolly push | Siluet buram muncul di pojok kamar (halusinasi) | interior_pov |
| S06 | 3.9 | Dadamu terasa berat, seperti ditindih. | medium / low-angle hero / locked-off | Bayangan gelap menekan dada; selimut sedikit tertekan | none |
| S07 | 5.43 | Banyak orang menyebutnya ketindihan. Dulu, orang mengira itu makhluk gaib. | wide / rear 3/4 / crane/pedestal up | Bayangan seperti makhluk menindih (gambaran kepercayaan lama), lalu memudar | none |
| S08 | 3.6 | Padahal, semua ini terjadi di dalam kepalamu sendiri. | close-up / diagonal reveal / push-through | Kamera menembus kepala menuju otak (pindah skala) | micro_flythrough |
| S09 | 3.17 | Waktu tidur nyenyak, kita bermimpi. | medium / side-on cross-section / locked-off | Bagian otak menyala lembut = sedang bermimpi | none |
| S10 | 5.13 | Supaya badan tidak ikut lari saat bermimpi, otak membuat otot kita lemas sebentar. | medium wide / eye-level three-quarter / lateral truck | Anak dalam mimpi berlari (proyeksi transparan), tubuh asli tetap lemas | none |
| S11 | 2.37 | Dari batang otak, dikirim pesan penahan | medium / isometric exploded assembly / follow target | Pesan penahan berjalan dari batang otak turun lewat sumsum tulang belakang ke saraf penggerak kaki; saraf ke otot paha tetap redup | signal_follow |
| S12 | 2.77 | ke saraf penggerak otot: "diam dulu, ya." | extreme close-up / profile macro / locked-off | Pesan penahan sampai di saraf penggerak; gerbang di pangkal sarafnya menutup, jadi tak ada sinyal ke otot dan serat otot tetap lemas | none |
| S13 | 3.77 | Biasanya, saat kita bangun, penahan itu langsung lepas. | medium / top-down orthographic / crane/pedestal down | Bangun normal: pesan penahan berhenti, gerbang saraf penggerak terbuka bersamaan dengan mata membuka | perspective_morph |
| S14 | 4.33 | Tapi kadang, pikiran sudah bangun duluan, otot masih tertahan. | close-up / eye-level three-quarter / small arc orbit | Otak sudah 'bangun' (menyala hangat), tapi batang otak masih mengirim pesan penahan dan gerbang saraf penggerak di leher masih tertutup | xray_orbit |
| S15 | 3.83 | Matamu tetap bisa melirik. Otot napasmu juga tetap bekerja. | medium close-up / side-on cross-section / locked-off | Dada naik-turun, diafragma tetap bergerak | none |
| S16 | 5.53 | Otak yang masih setengah bermimpi membuat rasa berat dan bayangan yang terasa nyata. | medium / over-the-shoulder / reverse dolly reveal | Sosok bayangan ternyata terbuat dari partikel yang mengalir dari kepala anak | reverse_causality |
| S17 | 6.77 | Kabar baiknya, ini tidak berbahaya. Biasanya hilang sendiri, dalam beberapa detik sampai beberapa menit. | medium / low-angle hero / crane/pedestal up | Gerbang terbuka, jari bergerak, anak duduk; bayangan hilang, cahaya menghangat | none |
| S18 | 5.77 | Ketindihan lebih sering datang kalau kita kurang tidur, jam tidur berantakan, atau tidur telentang. | wide / top-down / locked-off | Jam larut, jadwal berantakan, tidur telentang lalu berganti miring | none |
| S19 | 4.8 | Kalau sering terjadi dan bikin takut tidur, ceritakan ke orang tua atau dokter. | medium wide / eye-level three-quarter / slow dolly push | Anak duduk di kasur bercerita kepada orang tua | none |
| S20 | 5.77 | Jadi, yang menindihmu bukan hantu. Itu otakmu yang belum selesai bangun. | wide / wide establishing / reverse dolly pullback | Kamera mundur keluar jendela; rumah tenang di bawah bulan | none |

## Aset yang dibutuhkan (semua baru, belum ada di D:\Anim)

- `ASSET_brain_stylized`
- `ASSET_diaphragm`
- `ASSET_muscle_fiber`
- `ASSET_nervous_path`
- `ASSET_neuron_gate`
- `CHR_kid`
- `CHR_kid_xray`
- `CHR_parent`
- `FX_dream_particles`
- `FX_dream_projection`
- `FX_shadow_figure`
- `PROP_clock`
- `PROP_gadget`
- `SET_bedroom`
- `SET_bedroom_morning`
- `SET_house_exterior`

## Catatan produksi
- Gaya horror hanya lewat suasana: cahaya bulan biru dingin, pojok gelap, siluet buram. Tanpa gore, jumpscare, atau wajah monster.
- Sosok bayangan = halusinasi. Dibuat dari plane alpha/asap ringan, bukan volumetrik berat, supaya hemat di Eevee (APU Vega 8).
- Semua sinyal, gerbang, dan partikel mimpi adalah skema/perumpamaan, tidak boleh tampil sebagai benda nyata.
- Teks, subtitle, SFX, dan transisi semuanya dikerjakan di CapCut. Blender hanya merender shot bersih, satu MP4 per shot.
