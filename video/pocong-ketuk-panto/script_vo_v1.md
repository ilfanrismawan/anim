# Naskah VO (v1, draf): "Teror Pocong Ketuk Pintu di Bandung Barat"

- Status: **draf, belum direkam.** Seperti `video/ngaca-peuting/`, naskah ditulis dalam **bahasa Indonesia sebagai acuan isi**. Rekaman VO tetap gaya "bahasa dihijiin" (Sunda-Indo), dan beberapa frasa Sunda di bawah hanya usulan. Kalimat Arab dan beat "INNAMAA SYUDUDUU!!" tidak diterjemahkan.
- Format: **kisah nyata, less-education** (±0% sains). Fakta = kronologi kejadian dari berita.
- Durasi perkiraan: ±64–68 dtk (durasi bebas, cerita tuntas, **tanpa Part 2**). Timing final dikunci dari Whisper, frame = detik × 60.
- Klaim: `research/claims.json` (validasi 0 error, 1 warning untuk pk-c07 opsional).
- **Sebelum rekam:** pk-c04..c06 (AI, prank ke orang tua, pembinaan) baru dari **satu outlet** (iNews; RCTI+ hanya salinan). Cari 1 sumber independen lagi.

| # | Perkiraan waktu | Kalimat VO (isi, bahasa Indonesia) | Teks layar | Klaim | Fungsi |
|---|---|---|---|---|---|
| 1 | 0,0–2,5 | Kamu pasti pernah dikirimi video ini sama ibumu. | **TEROR POCONG KETUK PINTU!** | pk-c01 | Hook: frame 1 layar HP, notif grup "KELUARGA BESAR 🙏", thumbnail video sosok putih di depan pintu |
| 2 | 2,5–8,0 | Mei 2026, Padalarang sama Ngamprah, Bandung Barat. Katanya tiap malam ada pocong yang ngetok pintu sama jendela rumah warga. | PADALARANG · NGAMPRAH · MEI 2026 | pk-c01 | Kisah nyata: tempat & waktu jelas |
| 3 | 8,0–14,0 | *Tok… tok… tok…* Gantian, dari satu rumah ke rumah lain. Sampai warga Cimahi ikut panik. | – | pk-c01 | Re-hook 1: SFX ketukan, kamera dari dalam rumah ke kaca jendela |
| 4 | 14,0–19,0 | Malah katanya pocongnya bawa golok segala. | *"katanya"* | pk-c03 | Re-hook 2: eskalasi (visual TANPA golok, cukup reaksi kaget orang) |
| 5 | 19,0–26,0 | Polisi turun, patroli malam diperketat. Tapi anehnya… laporan resmi dari warga **nggak ada satu pun.** | LAPORAN RESMI: **0** | pk-c02 | Re-hook 3: kejanggalan pertama |
| 7 | 26,0–33,0 | Terus polisi menelusuri videonya. Diperbesar… diperbesar… | – | pk-c04 | Re-hook 4: push-in ke video di HP, pocong mulai "glitch" |
| 8 | 33,0–38,0 | …dan ternyata pocongnya bikinan AI. **INNAMAA SYUDUDUU!!** | **BIKINAN AI** | pk-c04 | **Klimaks, satu-satunya beat reaksi** |
| 9 | 38,0–44,0 | Yang bikin? Lima remaja dari Ngamprah. Awalnya cuma buat nge-prank orang tua salah satu dari mereka. | 5 REMAJA · NGAMPRAH | pk-c04, pk-c05 | Re-hook 5: twist pelaku (siluet clay, tanpa wajah) |
| 10 | 44,0–50,0 | Tapi orang tuanya panik… terus dikirim ke grup keluarga. Dan dari situ… satu Bandung Barat ikut ketakutan. | – | pk-c05 | **Momen pemicu share**: rantai forward pesan menyebar ke banyak HP |
| 10b | 50,0–54,0 | *(kalimat Arab random)* **هَلْ رَأَيْتَ حِذَائِي؟** | هَلْ رَأَيْتَ حِذَائِي؟ · "Hal ra-aita hidzaa-ii?" | – | Jokes dihijiin, ±12 dtk setelah beat INNAMAA. Visual: bapak ronda bingung mencari sandal jepit sebelah di pos ronda yang kini sepi |
| 11 | 54,0–59,0 | Akhirnya kelima remaja itu dipanggil ke Polres Cimahi bareng orang tuanya, dan dibina. | – | pk-c06 | Payoff: cerita tuntas, nada ringan |
| 12 | 59,0–64,0 | Jadi pocong paling serem tahun ini bukan dari kuburan… tapi dari grup WA keluarga. | Grup keluargamu pernah kirim hoaks apa? 👇 | pk-c05 | Ending + loop: HP ibu bunyi lagi, "video pocong baru!" → kembali ke frame 1 |

## Arti kalimat Arab random (tidak diterjemahkan di VO)
"Kamu lihat sepatuku?" (حِذَاء = alas kaki/sepatu; di visual jadi sandal jepit sebelah). Cara baca: **hal ra-ai-ta hi-dzaa-ii?** Berbeda dari kalimat Arab video sebelumnya (kopi pagi, cuaca, kunci di `video/ngaca-peuting/`, kucing di bawah kasur di `video/ketindihan-sosok/`).

## Cek aturan channel (anim-repo-director)
- [x] Detik 0–2 langsung kejadian (layar HP + video pocong) + teks hook
- [x] Kalimat pertama POV orang kedua, relatable (semua pernah dikirimi video hoaks oleh ortu)
- [x] Re-hook ±5–7 dtk sekali (baris 3, 4, 5, 7, 9, 10)
- [x] Tepat 1× "INNAMAA SYUDUDUU!!" di klimaks (baris 8)
- [x] 1 kalimat Arab random berharakat + cara baca, diberi jarak ±12 dtk dari beat (baris 10b)
- [x] Momen pemicu share: grup WA keluarga + pemantik komentar (baris 10, 12)
- [x] Ending tuntas, loop ke awal, **tanpa Part 2**
- [x] Kabar yang belum terbukti diberi label "katanya" (baris 2–4)
- [x] Tanpa gore/jumpscare: pocong clay lucu-seram, tanpa senjata tajam di layar
- [ ] Sumber independen kedua untuk pk-c04..c06
- [ ] VO direkam → Whisper + `LISTEN_CHECK.md` → subtitle verbatim → kunci timing shot

## Catatan etika & hukum
- Kelima remaja **tanpa nama, wajah, atau sekolah**: siluet clay generik. Mereka hanya dibina, bukan dihukum, jadi nada tidak menghakimi.
- Jangan sebut nama/pangkat pejabat polisi di VO; cukup "polisi" / "Polres Cimahi".
- Sumber menyebut "grup pesan singkat keluarga" tanpa merek. Di VO, "grup WA keluarga" sudah jadi istilah umum, tapi **visual pakai UI chat generik**, tanpa logo WhatsApp.
- Jangan menampilkan ulang video hoaks aslinya; buat ulang versi clay.

## Draf caption
**teror pocong ketuk pintu di padalarang & ngamprah bandung barat, ternyata video AI 😭 grup wa keluarga kalian pernah kirim hoaks apa? #pocong #bandungbarat #padalarang #hoaks #horor #gufron**
(Deskriptif + nama tempat untuk pencarian lokal, sesuai aturan caption di `docs/learnings/2026-12-channel-analytics-oct-nov.md`.)

## Draf storyboard singkat (60 fps, pakai ulang aset)
| Shot | Baris | Visual | Aset |
|---|---|---|---|
| S01 | 1 | Close-up HP di tangan `CHR_kid` di kasur, notif grup keluarga, thumbnail sosok putih | `SET_bedroom`, `CHR_kid`, layar HP (`video/chat-arwah/`) |
| S02 | 2 | Gang kampung malam, lampu jalan kuning, label lokasi muncul | set gang baru (sederhana) |
| S03 | 3 | Dari dalam ruang tamu: siluet putih lewat di balik kaca buram, ketukan | rumah + kaca frosted |
| S04 | 4 | Warga ngintip dari gorden, mata membesar (alis clay miring) | `CHR_kid`, karakter ibu/bapak |
| S05 | 5 | Pos ronda, senter menyapu jalan kosong; papan "laporan resmi: 0" | pos ronda baru |
| S06 | 10b | Bapak ronda mencari sandal jepit sebelah, kamera diam, teks Arab | pos ronda |
| S07 | 7 | Push-in ke HP polisi, video diperbesar, piksel pecah | layar HP |
| S08 | 8 | Pocong "glitch" jadi grid piksel/wireframe → reaksi kaget | pocong clay (`video/pocong-folklore/`) + FX glitch |
| S09 | 9 | 5 siluet remaja di kamar, tertawa sambil memegang HP | `CHR_kid` ×5 (siluet) |
| S10 | 10 | Pesan forward berlompatan dari HP ke HP, peta Bandung Barat menyala | layar HP instanced |
| S11 | 11 | Ruang Polres: 5 remaja duduk bareng ortu, suasana tenang | set kantor sederhana |
| S12 | 12 | Kembali ke kamar: HP ibu bunyi lagi "video pocong baru!" → loop ke S01 | `SET_bedroom` |
