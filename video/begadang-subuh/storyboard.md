# Storyboard v3 — begadang-subuh (9:16, 60 fps, Eevee, Clay/Stylized)

- Status: **timing terkunci dari rekaman VO** (130,8 dtk = 7846 frame, `postproduction/capcut_handoff/shot_timing.json`). v2/v1: `storyboard_v2.md`, `storyboard_v1.md`.
- 28 shot, semuanya ≤ 7,2 dtk (re-hook). Teks layar & subtitle ditambahkan di CapCut, bukan di Blender.

## Aset (sudah dibuat 9 Des 2026)
| Aset | File | Catatan |
|---|---|---|
| Maneh, Jule blonde | `assets/characters_begadang.blend` (`scripts/build_characters_bs.py`) | Rig & API pose/ekspresi dari foto-bertiga. fx: `headset` (on), `eyebag1/2/3` (off). Jule: rambut pirang terurai, hoodie lilac, headset |
| Kamar gamer | `assets/SET_kamar_gamer.blend` (`scripts/build_set_kamar.py`) | Kasur + simut, meja PC di pojok, kursi gaming, LED ungu, kipas (blade penanda merah), jam dinding (pivot jarum), jendela bulan. Lampu preset: night / ceiling_on / morning |
| Jaket, headset, HP | `assets/props_begadang.blend` (`scripts/build_props.py`) | Jaket: taruh di `ANCHOR_ChairBack`; pivot hood & lengan untuk "pindah posisi". HP: layar OLED, node `SCREEN` |
| UI layar HP | `assets/tex/ui_*.png` (`scripts/make_ui.py`) | Game fantasi generik, chat, alarm, notif. Teks Indonesia |
| Kelas | `video/kesurupan-massal-sekolah/assets/SET_classroom_smp.blend` | Papan tulis `SET_Board_Stroke.*` untuk efek geser |
| Otak | `video/ngaca-peuting/assets/ASSET_neuro.blend` | Alarm (amigdala) & rem (prefrontal) |
| Kamar Jule | `build_jule_room()` di `scripts/build_shot_scenes.py` (dibangun per shot) | Cukup sudut kecil: dinding + LED + kursi (dipakai S02, S14, S15, S21C) |

QA: `qa/set_contact.png`, `qa/props_contact.png`, `qa/jaket_contact.png`, `qa/character_lineup.png`.

## Shot list (timing rekaman)
| Shot | Waktu (dtk) | Frame | Baris VO | Visual & kamera |
|---|---|---|---|---|
| S01 | 0.00–4.84 | 1–290 | 1 | **Hook.** Close-up wajah Maneh diterangi HP dari bawah (headset, kantung mata lv1), jempol nge-tap. Latar gelap: kursi dengan jaket (ditanam, jangan disorot). Jam dinding 03.00. |
| S02 | 4.84–9.14 | 291–548 | 2 | Insert POV layar HP landscape `ui_game_vc.png`, teks "Satu lagi dong. Tanggung." terbaca tegak. Cut ke Jule (blonde, headset) nyengir. |
| S03A | 9.14–13.46 | 549–808 | 3 | Jempol tap GAS (`ui_game_gas.png`), lalu time-lapse jendela biru gelap → abu subuh. |
| S03B | 13.46–16.58 | 809–995 | 3 | Alarm HP bergetar di nightstand (`ui_alarm.png`), jam dinding 05.00 sama dengan alarm. Maneh menoleh pelan, wajah kosong "Lah… udah isuk?". |
| S04 | 16.58–22.00 | 996–1320 | 4 | Montage 3 potong: handuk di kepala → tas disambar (menggantung di tangan) → lari keluar pintu, tas di punggung. Whip-pan. Kantung mata lv1. |
| S05 | 22.00–27.66 | 1321–1660 | 5 | Kelas siang. POV ke papan tulis: tulisan tangan terbaca (FISIKA - BAB 3, Gaya = m x a, …), tiap baris geser dan miring pelan. |
| S06 | 27.66–31.70 | 1661–1902 | 6 | Medium close Maneh mengucek kedua mata (mata terpejam) → POV papan normal → angkat bahu. |
| S07 | 31.70–38.62 | 1903–2317 | 7 | Top-down Maneh rebahan sore → **insert POV chat** `ui_chat_mabar.png` "Mabar lagi yuk, tanggung rank." (33,35–35,84 dtk) → top-down malam, LED ungu. Teks MALAM KEDUA. Kantung mata lv2. |
| S08A | 38.62–42.64 | 2318–2558 | 8 | Maneh duduk di kasur mabar (headset), lalu melirik ke pojok. Over-shoulder. |
| S08B | 42.64–45.64 | 2559–2738 | 8 | Dolly-in lambat ke kursi: jaket (JAKET_Root di ANCHOR_ChairBack) terbaca seperti orang duduk membelakangi. Tanpa wajah/mata. |
| S09 | 45.64–49.30 | 2739–2958 | 9 | Senter HP (PHONE_Torch) menyorot: jelas cuma jaket. Snap ke wajah Maneh, buang napas lega. |
| S10 | 49.30–55.40 | 2959–3324 | 10 | Close-up kedip berat → mata terpejam, kepala terkulai (kamera ikut turun) → hitam → buka: jaket bergeser, kamera miring 3°. |
| S11 | 55.40–62.58 | 3325–3755 | 11 | ECU bergantian: jaket blur di pojok, jarum detik jam, jantung (overlay lub-dub di CapCut). Maneh tarik simut sampai hidung, mata melirik. |
| S12 | 62.58–69.26 | 3756–4156 | 12 | Dari sisi kaki kasur: Maneh kaku di balik simut sampai hidung. Saat dipanggil (65,9 dtk) satu titik di bawah simut menyala ungu dan berdenyut. **Headset tidak diperlihatkan** supaya twist S14 tidak bocor. |
| S13 | 69.26–71.14 | 4157–4268 | 13 | **INNAMAA SYUDUDUU!!** Maneh loncat, simut terlempar, headset menyala tersingkap, lalu crash zoom ke wajah kaget. |
| S14 | 71.14–78.16 | 4269–4690 | 14 | Insert headset di kasur, kamera mendarat di HP `ui_kalah.png` (KALAH + "WOI! Kamu ketiduran?! Kita kalah!"). Cut Jule marah di kamarnya. Maneh menatap datar. |
| S15 | 78.16–84.66 | 4691–5080 | 15 | Split screen: Maneh (kanan) & Jule blonde (kiri), kantung mata lv3, Jule angkat 1 jari. Teks TIAP CIRCLE PASTI PUNYA SATU JULE. Tanpa teks ajakan. |
| S16 | 84.66–90.46 | 5081–5428 | 16 | Kilas balik 2 potong (papan tulis goyang, siluet jaket) → jaket di bawah lampu kamar terang (preset ceiling_on), orbit setengah lingkaran. Teks BUKAN HANTU. Tahan ±1 dtk hening di akhir. |
| S17 | 90.46–96.32 | 5429–5779 | 17 | Masuk ke kepala Maneh (x-ray clay, ASSET_neuro). Otak bertopi tidur, setengah merem, menebak puzzle buram dari mata. |
| S18A | 96.32–102.76 | 5780–6166 | 18 | Panel 1 di kepala: "1 MALAM" papan tulis bergoyang. |
| S18B | 102.76–105.04 | 6167–6302 | 18 | Panel 2: "2 MALAM" jaket berubah jadi siluet orang. |
| S19A | 105.04–110.42 | 6303–6625 | 19 | Otak: bantal masuk lewat mata → alarm diam; siluet jaket masuk → tombol alarm merah meraung. |
| S19B | 110.42–114.62 | 6626–6877 | 19 | Tuas rem kendor (lucu, tidak patah). Siluet jaket membesar sedikit di 'layar' otak. |
| S20 | 114.62–117.32 | 6878–7039 | 20 | Selingan absurd: kursi + jaket, kamera diam; kucing oren clay tidur di kursi muncul 0,5 dtk lalu hilang. Teks Arab + cara baca (CapCut). |
| S21A | 117.32–121.96 | 7040–7318 | 21 | Maneh rebahan, tidur pulas (molor), lampu pagi hangat (preset morning). Jaket jelas cuma jaket. |
| S21B | 121.96–126.22 | 7319–7573 | 21 | POV HP dipegang dua tangan, menyala `ui_notif_pagi.png` "Jule: sekali lagi?" → layar mati. |
| S21C | 126.22–129.16 | 7574–7750 | 21 | Gag kartun split screen: Maneh menerobos garis split, kepalannya mendarat pelan di dada Jule, dentuman generik + kilat merah. **Tanpa logo/sound Netflix asli.** |
| S22 | 129.16–130.77 | 7751–7846 | 22 | **Loop.** Kamar gelap lagi, HP di meja menyala sendiri `ui_notif_satu_lagi.png` → teks BESOK AKU BAHAS APA LAGI? → potong ke S01. |

## Render final (Vast.ai)
Skrip builder dipoles 17 Des 2026. Semua `.blend` berdiri sendiri (tekstur + font ikut ter-pack), 32 sampel.
1. `blender -b --python scripts/preflight.py` harus `ALL OK`. Ulangi setiap habis build.
2. Upload `renders/upload_begadang.tar.gz` (buat ulang kalau scene berubah), ekstrak, pasang Blender 5.2.3 + `ffmpeg` + `python3`, lalu: `bash scripts/vast_render_all.sh 3 32` (VRAM 8 GB: coba 2 proses dulu).
3. Unduh `renders/final/*.mp4`, jalankan `python scripts/verify_renders.py`, **baru** destroy instance.

Urutan build kalau set berubah: `build_shot_scenes.py` → `prep_eye_tex.py` → `build_shot_scenes.py -- S17 S18A S18B S19A S19B`.

## Catatan audio (CapCut)
- Babak 2: BGM tipis, ambience kamar (kipas, jam) makin keras tiap siklus.
- S12: BGM di-duck hampir hening; panggilan nama lewat EQ "headset" supaya twist adil.
- INNAMAA (S13) kering, tanpa stinger keras.
- "sirit": dibiarkan tanpa sensor (keputusan pemilik channel 9 Des 2026).
- S21C: SFX dentuman generik buatan sendiri, bukan sound Netflix.

## Cek aturan
- Hook 0–2 dtk: wajah + HP, tanpa teks hook ✓
- Tanpa gore/jumpscare: jaket tanpa wajah/mata; suara nama = headset ✓
- Properti Gen Z di frame pertama (HP, headset, LED strip) ✓
- Semua teks layar & bubble chat bahasa Indonesia; tanpa teks ajakan ✓

## Pascaproduksi (17 Des 2026)
Render final 28 shot selesai. `python scripts/buat_audio_sub.py renders/preview_final_vo.mp4 renders/begadang_FINAL.mp4` membuat subtitle, SFX, BGM, dan video jadi (alat bersama: `tools/post/kit.py`). File terpisah untuk CapCut ada di `postproduction/capcut_handoff/`.

Audio & teks: ukuran/posisi teks di `postproduction/pengaturan_teks.json`, lalu `python scripts/buat_audio_sub.py cek` (gambar contoh) dan `teks` (pasang). SFX/BGM diubah di skrip itu, lalu `audio`. Palet suara: `tools/post/horor.py`.
