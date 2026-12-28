# Storyboard singkat — "Naha pas ketindihan sok aya sosok?" (9:16, 1080×1920, **60 fps**)

Status: **Fase 7 blocking**. Timing sudah dikunci ke VO rekaman (lihat Shot list).
`shot_plan.json` sudah diisi (17 shot, lihat bagian validasi di bawah tabel).

## Aset dipakai ulang (dari `video/ketindihan/assets/`, jangan diubah — append/link saja)
| Nama di brief | Objek / file sebenarnya (`ketindihan/asset_manifest.json`) |
|---|---|
| `SET_bedroom` | `assets/SET_bedroom.blend` (pojok gelap lemari di −X,−Y; LIGHT_MoonSpot) |
| `CHR_kid` | `assets/CHR_kid.blend` (Clay/Stylized) |
| `FX_shadow_figure` | `FX_ShadowFigure` di `assets/FX_dream.blend` (metaball ±1,75 m, tanpa wajah; kontrol `fx_form`, `fx_density`, `fx_rim`; helper `scripts/kt_fx.py`: `place_shadow_figure`, `place_chest_weight`, `set_stream`) |
| `ASSET_brain_stylized` | `NEURO_brain` di `assets/ASSET_neuro.blend` |
| (opsional) | `CHR_kid_xray` di `assets/ASSET_xray.blend`, `NEURO_path` |

Aset baru (**sudah dibangun 2 Des 2026**, `scripts/build_new_assets.py`, QA: `previews/assets/new_assets_sheet.png`, detail di `asset_manifest.json`):
- `PROP_cat_clay` — kucing clay oranye tidur (mata tertutup, napas + ekor pelan). Di S08 pakai **skala 0,6** karena celah kolong kasur cuma 0,10 m.
- `FX_alarm_glow` — inti merah-oranye + 3 cincin mengembang (skema hipotesis "jaga bahaya", tanpa label anatomi). Di S11 belahan kanan otak harus disembunyikan manual (driver `cutaway` di aset otak tidak bekerja saat render).
- `FX_culture_silhouettes` — `SIL_Karabasan` (jongkok, berat) & `SIL_Pandafeche` (tinggi, jubah bertudung), material asap sama dengan `FX_ShadowFigure`, tanpa wajah. Kamar ke-3 (eureup-eureup) tetap pakai `FX_ShadowFigure`.

## Shot list (DIKUNCI KE VO, 2 Des 2026)
Sumber timing: `vo_ketindihan.mp3` (106,92 dtk = **6.415 frame @60**), faster-whisper medium → `postproduction/vo_alignment/whisper_words_raw.json`. Cut ±0,1 dtk sebelum kata pertama tiap shot (`CUTS` di `scripts/build_shot_plan.py`). Teks = `postproduction/vo_alignment/shot_text.json` (verbatim, listen-check di `LISTEN_CHECK.md` belum dicentang).
S05, S06, S13 dipecah A/B dan S14 jadi A/B/C karena kalimat VO lebih panjang dari naskah (total 21 shot). Beat **INNAMAA SYUDUDUU!!** = 80,22 dtk (S12 +6,46 dtk).

| Shot | Detik VO | Frame @60 | VO terucap (verbatim) | Ukuran / sudut / gerak | Info baru |
|---|---|---|---|---|---|
| S01 | 0.00–3.74 | 1–224 | Maneh hudang tengah malam. Awak gak bisa gerak. | extreme close-up / profile macro / locked-off + rack focus | Frame 1 sudah kejadian: mata terbuka lebar, sosok buram sudah berdiri di pojok latar |
| S02 | 3.74–7.48 | 225–449 | Terus di pojok kamar, aya nu nangtung. Ningalian maneh. | medium / POV from bed / slow dolly push | Dari mata si anak: sosok tinggi tanpa wajah berdiri diam di pojok gelap |
| S03 | 7.48–13.16 | 450–790 | Hayang ngajorowok, suara gak kaluar. Dada berasa berat, kayak aya nu neken. | close-up / high angle over chest / slow tilt down | Mulut terbuka sedikit tanpa suara; bayangan gelap menekan dada, selimut tertekan |
| S04 | 13.16–20.50 | 791–1230 | Naha nya, pas ketindihan sok aya sosok? Gak kabeh ngalamin, tapi banyak pisan nu ngerasa. | wide / rear three-quarter from corner / crane up | Pembalikan sudut: dari posisi sosok, ternyata yang terlihat hanya anak sendirian di kamar |
| S05A | 20.50–26.40 | 1231–1584 | Sama ieu nu paling aneh. Kata hiji peneliti, banyak nu ngerasa itu bukan jelema. | medium / front-on symmetry / locked-off | Siluet bukan-manusia (jongkok, berat, tanpa wajah) muncul pelan di pojok |
| S05B | 26.40–31.00 | 1585–1860 | Walaupun kelihatannya manusia, biasanya manusia nu nggak dikenal. | medium / low-angle three-quarter / slow dolly push | Siluet bukan-manusia larut lalu terbentuk ulang jadi siluet orang asing generik (tetap tanpa wajah) |
| S06A | 31.00–36.94 | 1861–2216 | Ngaku weh: maneh pernah kan, belum liat nanaon, tapi udah yakin aya nu ngeliatin di pojok? | close-up / eye-level over-the-shoulder / slow dolly push | Pojok masih KOSONG; mata anak melirik ke pojok, rasa diawasi tanpa sosok |
| S06B | 36.94–41.34 | 2217–2480 | Rasa aya nu hadir datang heula, sosokna nanti. | close-up / front three-quarter high / locked-off + rack focus | Rasa dulu: wajah tegang lebih dulu, baru setelah itu kabut sosok terbentuk samar di pojok (bokeh) |
| S07A | 41.34–45.84 | 2481–2750 | Di Turki disebutnya Karabasan, di Italia Pandafeche, | wide / side-on dollhouse / lateral truck | Kamar pertama & kedua: pose ketindihan sama, siluet budaya berbeda (netral, tanpa wajah) |
| S07B | 45.84–52.20 | 2751–3132 | di urang mah eureup-eureup. Beda nagara, tapi ceritanya mirip pisan. Kenapa bisa sarua? | extreme wide / side-on dollhouse / dolly pullback | Kamar ketiga = kamar penonton (eureup-eureup); kamera mundur, tiga kamar identik polanya |
| S08 | 52.20–55.30 | 3133–3318 | Al-qiththatu naa-imatun tahtas-sariir. | medium close-up / floor-level under bed / locked-off | Jeda komedi: di kolong kasur cuma ada kucing tidur — bukan hantu |
| S09 | 55.30–58.90 | 3319–3534 | Sebab nu bikin sarua: otak maneh sendiri. | close-up / diagonal reveal / push-through | Kamera menembus kepala: sumbernya di dalam otak, bukan di kamar |
| S10 | 58.90–66.06 | 3535–3964 | Pas ketindihan, otak udah hudang setengah, tapi setengahnya lagi masih mimpi. Otot masih dikunci lemes. | medium / side-on cross-section / locked-off | Otak setengah hangat (bangun) setengah biru berpartikel (mimpi); jalur ke otot masih terkunci |
| S11 | 66.06–73.76 | 3965–4426 | Para peneliti nyangka, bagian otak yang tugasnya jaga bahaya ikut hurung. Siaga pol! Tapi awak gak bisa kabur. | close-up / eye-level three-quarter / small arc orbit | Skema 'alarm' oranye-merah lembut berdenyut; sinyal ke tubuh tetap terkunci |
| S12 | 73.76–80.78 | 4427–4847 | Otak nu keur ngimpi nyari jawaban: bahayanya di mana? Terus ngegambar sendiri diri… INNAMAA SYUDUDUU!! | medium / over-the-shoulder / reverse dolly reveal | Partikel mimpi mengalir dari kepala anak ke pojok dan MEMBENTUK sosok — sosok buatan otak sendiri |
| S13A | 80.78–86.40 | 4848–5184 | Dada berat juga sarua. Para peneliti nyangka, soalnya otot lagi dikonci, | medium close-up / side-on cross-section / locked-off | Penampang x-ray: bayangan berat menindih dada, otot tubuh terkunci lemas |
| S13B | 86.40–90.40 | 5185–5424 | napas berasa berat, padahal otot napas mah tetep jalan. | close-up / top-down three-quarter x-ray / slow dolly push | Dekat ke diafragma: tetap naik-turun normal, bayangan berat memudar jadi sekadar rasa |
| S14A | 90.40–94.66 | 5425–5680 | Kabar bagusnya: sosok eta gak bisa nyabak maneh. Gak bahaya, | close-up / low-angle hero / crane up | Jari mulai bergerak, sosok di belakang larut |
| S14B | 94.66–98.82 | 5681–5929 | biasanya ilang sorangan, beberapa detik sampe ke beberapa menit. | wide / high corner wide / slow crane down | Lampu meja menyala hangat pelan, pojok kosong: kejadian selesai sendiri |
| S14C | 98.82–102.38 | 5930–6143 | Mun sering banget sampe sieun molor, cerita ke dokter. | medium wide / eye-level three-quarter / locked-off | Anak duduk, kamar tenang dan hangat (tidak ada sosok) |
| S15 | 102.38–106.92 | 6144–6415 | Jadi, lain sosokna nu datang ka maneh. Maneh nu nyieun sosokna! | extreme close-up / profile macro / slow dolly push | Sisa partikel kembali masuk ke kepala; pojok kosong; frame akhir = komposisi S01 untuk loop |

**Validasi:** `validate_shot_diversity.py` 0 error, 5 warning (S04 7,3 / S10 7,2 / S11 7,7 / S12 7,0 dtk: hold panjang karena satu kalimat VO utuh, sengaja tidak dipotong di tengah kalimat). `validate_virtual_cinematography.py` 0/0, 6 signature reveal.

**Scene blocking:** `scripts/build_shot_scenes.py` → `scenes/shot_SXX.blend` (21 file, 60 fps native, setting final 32 sample tersimpan). QA 25%: `previews/shots/contact_*.png`. Motion test 20 fps + VO: `previews/motion/REVIEW_motion_with_vo.mp4` (`scripts/render_motion_preview.py` + `scripts/motion_preview.sh`). Render final: **ditunda, ikut batch vast.ai** — lihat `RENDER_VAST.md`.

## Catatan produksi
- **Tanpa gore & tanpa jumpscare:** sosok selalu buram/tanpa wajah, muncul pelan (fade/density), tidak pernah melompat ke kamera, tanpa SFX kejut keras. Seram lewat cahaya bulan biru, pojok gelap, gobo jendela.
- Karabasan/Pandafeche: siluet netral, **jangan** menggambar versi monster atau mengejek kepercayaan.
- S07 tidak boleh berisi bendera/teks di Blender; nama budaya ditulis di CapCut.
- Blender: Eevee, `scene.render.fps = 60`, `fps_base = 1.0`, keyframe via `f_at(sec)`, `USE_VOLUME_HAZE = False`, path absolut `D:\Anim\video\ketindihan-sosok\...`. Satu shot → PNG → FFmpeg `-framerate 60` → gate CapCut, baru shot berikutnya.
- Semua teks, subtitle verbatim, teks Arab + cara baca, SFX, dan transisi dikerjakan di CapCut.
- Variasi kamera: hindari mengulang orbit/zoom yang sama dengan video ketindihan; S04 (sudut dari posisi sosok) dan S07 (truck lintas kamar) adalah sudut baru.
