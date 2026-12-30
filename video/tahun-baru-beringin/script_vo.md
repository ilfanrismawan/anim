Status: naskah pemilik, VO sudah direkam, aset 3D siap (28 Des 2026). Jalur: B Hiburan (horor-komedi tahun baru 2027).

# Beringin malam tahun baru

VO final: `video/tahun-baru-beringin/voice over.mp3` (126,8 dtk), tersambung ke `Assets/tahun-baru-beringin/vo/`. **Pakai file ini.**
Suara Jule, Asep, dan Abel di file itu sudah disamakan dengan narasi (`scripts/suara_tokoh.py`, 28 Des 2026). Versi sebelumnya: `Assets/tahun-baru-beringin/vo/voice_over_sebelum_eq.mp3`.
Baris 23 sudah diganti dengan rekaman "popolongoan" yang benar (di rekaman pertama terucap "popolongan"); semua baris sesudahnya mundur 0,26 dtk dari rekaman pertama.
Rekaman mentah (arsip): `vo_tahun_baru_asli.mp3` dan `vo_baris23_popolongoan.mp3` di `Assets/tahun-baru-beringin/vo/`.

**Waktu di tabel adalah perkiraan dari pemilik.** Waktu ucapan asli di rekaman berbeda sampai ±3 dtk; kunci ulang dari Whisper sebelum membuat shot.

| # | Waktu perkiraan | Karakter | VO | Aset |
|---|---|---|---|---|
| 1 | 0.0–6.4 | Narasi | Di kampung ini, dilarang menyalakan api dekat pohon beringin tua pada saat malam tahun baru. | SET_Beringin (papan larangan, obor) |
| 2 | 6.8–9.7 | Abel | Jangan dihurungkin! Aing belum mau mati! | Abel `Panik`, takut=1 |
| 3 | 10.1–16.0 | Narasi | Jule selalu paling sompral. Tapi malam itu, kesompralannya membawa petaka kepada dua babatemennyah. | Jule `nantang`, PROP_KotakKembangApi |
| 4 | 16.4–17.6 | Jule | Halah, mitos. | Jule `nantang` |
| 5 | 17.9–19.6 | Jule | Sep, wani gak? | Jule `nantang`, Asep idle |
| 6 | 19.9–20.3 | Narasi | cekés | PROP_KorekKayu, Asep `nyekes` |
| 7 | 20.7–21.4 | Asep | Udah. | PROP_KorekKayu / KembangApiTetes |
| 8 | 21.8–27.4 | Jule | Tuh, nggak aya naon-naon, Bél. Kamu mah orangnyah téh pondok bo'ol banget. | PROP_KembangApiTetes, Terompet, TopiKerucut |
| 9 | 27.8–34.2 | Abel | Eh kedéngé gak... aya suara léngkah kaki, tapi itu bukan dari suara kembang api. | Abel `Panik`, PROP_AkarMerayap |
| 10 | 34.6–40.7 | Narasi | Mereka pun lari. tapi Abel Gehu tiba-tiba berenti. cenahnyah, aya yang megang punuknyah. | pose lari ketiganya |
| 11 | 41.1–46.6 | Asep | Aing enggak nenjo sih, tapi aing denger.. si dia sebut-sebut nama aing. | Asep shock |
| 12 | 47.0–51.4 | Narasi | Mereka lari segancang mungkin, tapi suara langkah kaki semakin mendekat. | pose lari, PROP_AkarMerayap |
| 13 | 51.8–55.0 | Narasi | Abel pingsan, sedang kokodnya berada di babangusnyah. | Abel `Pingsan` |
| 14 | 55.4–57.0 | Abel | Adz-dzuratu laa turiiduz-zawaaj… (jagung tidak mau menikah) | PROP_JagungPengantin |
| 15 | 57.4–58.5 | Asep | Apa ceunah? | Asep |
| 16 | 58.9–59.9 | Jule | Nggak nyaho. | Jule |
| 17 | 60.3–62.6 | Abel | Aya yang megang punuk aing! | Abel `Panik` |
| 18 | 63.0–64.0 | Narasi | INNAMAA SYUDUDUU!! | reaksi |
| 19 | 64.4–65.5 | Asep | Itu aing! | Asep |
| 20 | 65.9–69.4 | Abel | …Terus tadi yang megang kaki aing siapaha? | PROP_AkarCengkeram |
| 21 | 69.8–74.8 | Narasi | Semua api mengecil. Akar beringin bangkit, membentuk sosok tinggi bermata kosong. | `api` 1→0, CHR_JurigBeringin `bangkit` 0→1 |
| 22 | 75.3–77.0 | Asep | Modarin apinya! Modarin! | PROP_ApiUnggun / Obor |
| 23 | 77.4–80.0 | Narasi | Sosok itu popolongoan ke Abel Gehu. | Jurig `Popolongoan`, melongo=1 (rekaman baru sudah dipasang) |
| 24 | 80.4–85.2 | Narasi | Kokod Abel Gehu pun engga bica belgelak, ujungnya menyala abangku semongko. | Abel `Kaku`, nyala=1, semongko=1, PROP_Semongko |
| 25 | 85.6–87.9 | Abel | Jule, lari! Jule! Jul— | Abel `Kaku`, mouth_open |
| 26 | 88.3–91.9 | Narasi | Babangusnyah Abel Gehu tetep ngajerit, tapi soranyah hilang. | Abel mouth_open=1 |
| 27 | 92.3–94.9 | Narasi | Jurignyah mencoba ngemukbang babatemen si Jule. | Jurig `Menerkam`, mukbang=1, kobar=1 |
| 28 | 95.3–96.8 | Jule | Balikin temen aing! | Jule `nantang`, ekspresi marah |
| 29 | 97.2–100.1 | Narasi | Tepat pukul 00:00, Kembang api meledak. | FX_KembangApi, PROP_HPTahunBaru tepat=1 |
| 30 | 100.5–102.7 | Narasi | dan Asep Stum pun bergorowok: | Asep `gorowok` |
| 31 | 103.1–108.2 | Asep | Sok anying! Sama aing diaduin sama bapak aing! bapak aing tentara! | Asep `gorowok` |
| 32 | 108.6–110.1 | Jule | Tapikan maneh yatim. | Jule datar |
| 33 | 110.5–115.2 | Narasi | untungnyah si jurig mantep ituh ngga ngedangu, dia pergi sambil bilang: | Jurig `Pergi` |
| 34 | 115.6–116.6 | Hantu | Aduan Goubloug! | Jurig `Pergi`, melongo, alis=1 |
| 35 | 117.0–125.7 | Narasi | Malam tahun baru selesai, dan malam itu pun kembali normal. Trio bantangor pun menikmati sisa malamnya dengan ngemukbang batu nisan. | PROP_NisanTrio digigit langsung oleh ketiganya (BUKAN keripik nisan), PROP_BatangDuduk, ApiUnggun |

## Keputusan pemilik
- 28 Des 2026: adegan penutup memakai batu nisan sungguhan yang digigit Jule, Asep, dan Abel. `PROP_KeripikNisan` tidak dipakai.

- 28 Des 2026: jurig diberi kobaran api di badan (`kobar`).

## Beda rekaman dengan naskah
- Baris 2 terdengar "Aing masih belum mau mati!".
