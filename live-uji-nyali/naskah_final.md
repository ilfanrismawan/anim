# Naskah final (sesuai rekaman): Live Uji Nyali

- Sumber: `voice over.mp3` (203,5 dtk), direkam pemilik channel 21 Des 2026. Waktu dari Whisper (`postproduction/vo_alignment/whisper_words_raw.json`).
- **Naskah ini menggantikan `naskah_dialog.md` v2.** Cerita berubah: pantangannya jadi "jangan joget dance Brazil", sosoknya meminjam akun TikTok, ending komedi (Asep kabur ke rumah Abel, sosok joget pargoy, salat zuhur online).
- Subtitle: `postproduction/capcut_handoff/` (`subtitle_liveujinyali.ass`, `subtitle_id_words.srt`, `subtitle_id_chunks.srt`). Bangun ulang: `python scripts/buat_sub.py`.

## VO (urut, dengan waktu mulai)

```text
0.0 NARATOR: Maneh liat itu, aya yang bernangtung di tibelakang maneh, Asep!
3.9 NARATOR: Asep Stum lagi live uji nyali di rumah terbengkalai ujung gang. Semua penonton liat, kecuali si Asep Stum.
11.3 NARATOR: Padahal sorenyah, Pak Wowo udah ngasih nyaho.
14.4 PAK WOWO: Sep, di rumah eta mah ulah joget dance Brazil. Angker!
19.3 NARATOR: Gara-gara si Jule. Si Jule malah nantang:
22.5 JULE: Wani gak live di imah kosong? Supaya agar biar macuk FYP.
26.7 NARATOR: Baru buka live, Asep langsung:
28.6 ASEP: Halo guys, aing Asep Stum!
31.7 NARATOR: Jol weh si Asep Stum joget dance Brazil.
34.8 NARATOR: Geus kitu, sosok di ujung lorong eta mulai jalan, terus ngabangun jalan tol.
39.7 NARATOR: Jadi tugas maneh cuma satu: keluarin si Asep Stum dari rumah eta, sebelum sosoknyah ngaleugleug si Asep Stum.
47.1 NARATOR: Maneh ngetik: "kaluar, Sep!" Tapi komentarnyah katimbun ku gift karedok dari akun Toko Material Haji Kawe.
54.7 NARATOR: Nyaho nyaho nyah sosoknyah udah di tengah lorong.
57.7 NARATOR: Di sebelah maneh, Abel Gehu yang molor jol ngablu, ngigau:
62.9 ABEL: Al-jaaru yabii'ul-baththiikh.
65.6 NARATOR: Jadi maneh teh nelpon si Asep Stum. Tapi Asep Stum nolak, soalnyah HP-nyah lagi ambeukan, pengen dibeliin risoles matcha isi Vario 160 cc.
76.4 NARATOR: Asep Stum ngomong ke HP-nyah:
78.6 ASEP: Iyah atuh, inih gawe dulu, live dulu. Nanti kalo udah aya yang ngasih gift, aku beyiin kamu ricoles matcha ici valio 160 cece.
90.3 NARATOR: Pas Asep Stum nunduk, sosoknyah jol weh pak dalang mawa wayang, Jekjeknong. Udah di tibelakang punukna.
96.9 NARATOR: Asep akhirnyah noleh saeutik, pelan...
99.4 NARATOR: INNAMAA SYUDUDUU!!
101.4 NARATOR: Ternyata Pak Wowo.
103.3 PAK WOWO: Sep, iuran sampah. Tilu bulan. Rek dibayar apa rek dibungakeun?
109.0 NARATOR: Semua lega. Tapi di komentar, muncul akun Pak RT asli.
113.9 PAK RT: Sep, aing teh di imah.
116.2 NARATOR: Terus yang tadi... siapaha?
118.8 NARATOR: Jadi maneh teh kirim gift paling mahal. Asep Stum maca satarikna, satarik burok:
124.9 ASEP: Hatur nuhun, maneh @666!
128.2 ASEP: Jurig mana jurig? Aing mah engga sieun!
131.4 NARATOR: Asep Stum ganti ka kamera hareup. Tapi tangan yang megang HP... lain tangan Asep Stum.
137.5 NARATOR: Pak Wowo ngirim voice note:
139.0 PAK WOWO: Yang di rumah eta nggak boga TikTok. Si dia minjem akun TikTok, terus kadengean si Asep lagi joget dance Brazil.
147.1 NARATOR: Asep Stum enggak ngadangu, batu banget, engga ngagugu.
150.5 NARATOR: Asep Stum telat. Jurignyah keburu ngabangun masjid. Nyingsieunan si Asep Stum, biar dia kepanasan.
157.1 NARATOR: INNAMAA SYUDUDUU!!
158.6 ASEP: Aing jadi disingsieunan ginih. Panas.. panas.. badan ini.. pusing.. pusing.. kepala ini..
168.0 NARATOR: Jol weh si Asep Stum lalarian, kababayan, celana baggy melorot siga si Tenxi.
174.0 NARATOR: Asep Stum nyanghareupan ka rumah si Abel Gehu, gedar-gedor ka pintunyah. Tok, tok, tok.
179.1 ABEL: Siapaha yang ngetok jam saginih?
181.1 NARATOR: Jule ngakhawatirin babatemennyah.
183.9 NARATOR: Terus TikTok Asep Stum tiba-tiba live. Tiba-tiba sosok itu sedang joget pargoy.
190.1 NARATOR: Jule yang sedang lagi mantau Asep Stum di HP, kemudian berteriak:
194.0 JULE: [makian dibisukan] MEUNI NGANGSIEUNAN BANGET!!!
196.0 NARATOR: Abis eta, Asep Stum & Abel Gehu langsung shalat zuhur online bareng babatemennyah Jule lewat video call.
```

Catatan urutan: di rekaman, baris "Jule ngakhawatirin babatemennyah" diucapkan **sebelum** "TikTok Asep Stum tiba-tiba live", tidak seperti teks yang ditempel. Subtitle mengikuti rekaman.

## VO final (21 Des 2026): tambalan narator ElevenLabs

File yang dipakai sekarang: `postproduction/capcut_handoff/voice_over_final.wav` (203,89 dtk). Urutan pembuatannya:
1. `scripts/rapikan_vo.py`: suara karakter disamakan dengan narator (volume, EQ, desis) → `voice_over_rapi.wav`.
2. `scripts/rapikan_elevenlabs.py`: 4 klip ElevenLabs (clone suara narator) disamakan dengan narator → `vo_patch/*.wav`.
3. `scripts/sambung_vo.py`: tambalan disambung → `voice_over_final.wav`, peta waktu `postproduction/vo_alignment/timemap.json`, envelope lip-sync.

| Waktu lama | Diganti dengan | Durasi lama → baru |
|---|---|---|
| 111,30–113,80 | "muncul akun **Pak Wowo** asli" (sebelumnya "Pak RT asli") | 2,50 → 2,22 dtk |
| 181,06–183,44 | "Jule ngekhawatirin babatemennya" (tanpa "Awalnya") | 2,38 → 2,27 dtk |
| 190,08–193,74 | "Jule yang sedang lagi mantau Asep Stum di HP, kemudian berteriak" | 3,66 → 4,09 dtk |
| 198,78–203,28 | "langsung salat zuhur online … lewat video call" | 4,50 → 4,87 dtk |

Waktu di naskah ini, storyboard, `build_shots.py`, dan `buat_sub.py` tetap ditulis di timeline **lama**; `scripts/timemap.py` memetakannya ke VO final (sudah dicek dengan korelasi silang audio: selisih 0 ms). Frame final per shot ada di `postproduction/capcut_handoff/shot_timing.json`.

Catatan benang merah: baris sesudahnya (113,9 dtk, "Sep, aing teh di imah") masih suara/teks **Pak RT**, dan gambar UI `kom_pakrt_asli.png` masih bertuliskan Pak RT. Kalau komentar itu dari akun Pak Wowo asli, dua bagian itu perlu disesuaikan.

## QC terhadap aturan channel

**Keputusan pemilik channel (21 Des 2026): makian dan INNAMAA kedua dibiarkan di audio.** Subtitle makian tetap "!!!".

| Aturan | Hasil |
|---|---|
| 17. Tanpa makian di VO & subtitle | ❌ **"Anjing!" di 193,98–194,6 dtk.** Subtitle sudah diganti "!!!". Audionya perlu dibisukan/di-bleep di CapCut, atau ganti kata (mis. "AMPUN!!") dan rekam ulang potongan itu saja |
| 6. INNAMAA maksimal 1× | ❌ **Ada 2×** (99,4 dtk = 49% ✓ dan 157,1 dtk = 77%). Opsi: buang yang kedua (157,06–158,2 dtk; "Aing jadi disingsieunan…" tetap nyambung) |
| Durasi | ⚠️ **203,5 dtk.** Tidur duluan (199 dtk) rata-rata ditonton cuma 16%. Target channel ±90–125 dtk |
| 1. Konflik detik 0 | ✓ "…aya yang bernangtung di tibelakang maneh, Asep!" |
| 7. Arab random 1×, berjarak | ✓ 62,9 dtk (31%), 37 dtk sebelum INNAMAA |
| 20. Tanpa CTA | ✓ |
| Pemicu share implisit | ⚠️ Baris "Tiap circle pasti punya satu yang berani apa aja demi FYP" tidak direkam. Kandidat penggantinya: Jule yang nantang lalu panik sendiri |
| Benang merah | ⚠️ "Pak Wowo" memberi pantangan dan mengirim voice note, tapi yang muncul di komentar "akun Pak RT asli". Kalau Pak Wowo memang Pak RT, aman; kalau bukan, baris 109–116 dtk jadi membingungkan |
| B1 horor | ⚠️ Ending sekarang komedi (joget pargoy, salat zuhur online), jadi video lebih dekat ke jalur **B2 absurd**. Tidak melanggar, tapi label "CERITA FIKSI" + caption horor perlu disesuaikan |

## Subtitle: pilihan terjemahan yang perlu dicek
- "ngaleugleug" → "menelan bulat-bulat"; "jol ngablu" → "tiba-tiba ngelantur"; "ambeukan" → "ngambek"; "satarik burok" → "sekeras burok"; "kababayan" → "kelabakan"; "ngagugu" → "nurut".
- Logat cadel Asep ("beyiin kamu ricoles matcha ici valio") sengaja dibiarkan apa adanya di subtitle karena itu bagian leluconnya.
- Nama akun maneh ditulis "kamu @666" (subtitle dilarang memuat kata "maneh").
