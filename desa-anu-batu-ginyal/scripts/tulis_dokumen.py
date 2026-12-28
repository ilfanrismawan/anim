"""Tulis ulang naskah_final.md dan storyboard.md dari timing.json (rekaman 24 Des 2026)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
T = json.loads((R / "scripts/timing.json").read_text(encoding="utf8"))
L = T["lines"]; tot = L[-1]["end"]
f = lambda x: f"{x:.2f}".replace(".", ",")
S = {  # ukuran | sudut | lensa | posisi subjek (x,y dari bawah) | isi
"S01":('WS → MS → ECU → CU', 'atas gapura → sejajar → setinggi tanah → dari atas dada', '32 / 34 / 50-62 / 36', 'kepala desa .50/.61', '4 potongan. "Di desa ini" = wide shot desa. "terdapat satu pantangan mutlak..." = papan tata tertib, bunyi NO. 1 PANTANGAN MUTLAK ketutup sarung jemuran, Deyan lewat main HP. "Jangan pernah nge" = hanya langkah sandal, terangkat keluar frame. 5,91 potong ke posko: sandal mendarat (6,04) di dahi kepala desa yang tidur; "kepala desa" (6,90) = ia melotot, papan nama KEPALA DESA terbaca'),
"S02":("LS → MCU","setinggi pinggang → rendah","32→40","maneh .42/.66","Maneh jalan ke gapura. \"tapi\" = berhenti, kaget. \"batu\" (14,56) = membatu dari kaki ke kepala. \"ginyal\" (15,24) = tubuh batu melebur jadi ginjal, muka terbuka. Ginjal tidak terlihat sebelum katanya"),
"S03":("CU","rendah","45","batu .50/.60","Batu ginyal Maneh melotot. Beat INNAMAA. Tengah: tatapan langsung ke penonton"),
"S04":("MLS → MS","setinggi dada, agak rendah","40→45","wajah .60/.70","Deyan KKN: HP, dompet digembok, almamater, senyum"),
"S05":('MCU → LS', 'setinggi dada → samping posko', '40 / 27', 'wajah Deyan .50/.62 → injakan .52/.47', 'Deyan jalan sambil senyum lihat HP (posko di luar frame). 24,83 potong ke samping posko: sandal mendarat (24,96) di kepala kepala desa yang tidur; Deyan menunduk kaget'),
"S06":("MLS","setinggi mata","44","wajah .50/.64","12 stempel jatuh sesuai kata VO sampai menutup Deyan ★. Tengah: stempel butuh ruang kiri-kanan"),
"S07":("MLS","setinggi mata","36","Jule .50/.65","Kantin: Jule menunjukkan HP, Asep kaget, Abel tidur. Tengah: komposisi trio"),
"S08":("LS → MLS","rendah","30→32","trio .50/.54→.64","Trio lewat gapura DESA ANU, gapura menjulang"),
"S09":("MLS","setinggi mata","36","Abel .31/.70","Abel mengigau Arab sambil tidur berdiri, kucing di tunggul ★"),
"S10":("MLS","tinggi, dari belakang","32→35","trio .50/.58","Lampu mati satu-satu, kabut menelan jalan"),
"S11":("MLS + sisipan ECU","setinggi mata","32 / 45","Abel .50/.66","HP jadi merah; sisipan layar 1%"),
"S12":("MLS → MS","setinggi mata","42","Abel .52/.74","Kilas balik pagi, mukbang: power bank di mangkuk bubur, tumpukan warna-warni di kiri kanan, satu lagi di tangan ★"),
"S13":("MLS → MS","setinggi puser","34→36","puser .50/.50","Tiga kabel ke puser Abel, HP hijau ★. Tengah: kabel simetris"),
"S14":("LS → CU","POV, setinggi mata","28→30","wajah .50/.65","Senter menyala, sosok meluncur pelan sampai satu jengkal. Bukan jumpscare"),
"S15":("ECU → CU","setinggi mata, miring 6°","60→54","mata .55/.66","Pupil hilang jadi putih polos, lalu tertawa"),
"S16":("LS → ECU","setinggi dada","32→45","sosok .50/.62","Ia berdiri di gapura, rambut tersibak, bolong hitam dan belatung manik"),
"S17":("MCU","setinggi mata, miring 5°","45","Abel .42/.60","Dua tangan pucat melingkar di leher Abel; Abel cuma melirik"),
"S18":("LS → MLS","rendah","32","trio .50/.62","Trio lari ke arah kamera, tangan ke atas; sosok ditinggal di belakang"),
"S19":("MLS → LS","setinggi mata → rendah","34→32","Abel .50/.68","Lari sambil ketawa. Di \"ternyata\" kamera turun: di bawah badan tidak ada apa-apa ★"),
"S20":("MLS → LS","rendah","32→30","kaki .50/.45","Tiga pasang kaki berdiri di jalan, mengetuk tidak sabar, sosok bingung menatapnya. Mundur sampai gapura DESA ANU terlihat ★"),
"S21":("MLS","rendah, dari belakang","32","trio .50/.68","Badan melayang balik ke gapura; kaki-kaki melonjak senang"),
"S22":("MS","dari atas ±18°","62","Abel .50/.52, Jule & Asep di belakang bahu","Pulang, sebatas pinggang, tampak utuh, tangan di kepala. Latar lantai & dinding gang, tanpa langit, supaya ruang di atas kepala tidak pernah terlihat kosong"),
"S23":("CU","agak dari atas","62","Jule .42/.57","\"Hanya saja...\": senyum Jule hilang, cemberut curiga. Tangan tetap di kepala, tanpa langit"),
"S24":("CU","agak dari atas","60","Asep .56/.57","\"terasa berat sekali\": Asep menahan, melotot dan ambles di \"berat\", keringat"),
"S25":("CU → LS","setinggi mata, zoom out","84→38","Abel .50/.64 → desa .50/.65","\"yang dibawa mereka bukanlah kaki mereka\": muka datar Abel, melirik ke bawah lalu ke penonton. Di \"melainkan\" (134,32) kamera ZOOM OUT: satu Desa Anu di atas kepala mereka, sosok melambai ★ PUNCHLINE")}

nl = "\n"
nk = [f'| {l["n"]} | {f(l["a"])}–{f(l["b"])} | {l["shot"]} | {l["vo"]} | {l["sub"]} |' for l in L]
(R / "naskah_final.md").write_text(f"""# Naskah final: Desa Anu (`desa-anu-batu-ginyal`)

- **Jalur: B2 Hiburan-absurd.** Sumber: `naskah final.txt` + `voice over.mp3` ({f(tot)} dtk). Waktu dari Whisper.
- Beda dengan teks: "Ketiga" diucapkan **"Ketilu"**.
- Kalimat Arab: هُنَاكَ قِطَّةٌ صَغِيرَةٌ تَلْعَبُ فِي الْحَدِيقَةِ ("Di sana ada kucing kecil bermain di taman").
- Usulan payoff "kepala desanya" di `script_vo_v4.md` **tidak dipakai**.

| # | Dtk | Shot | VO | Subtitle (Indonesia) |
|---|---|---|---|---|
{nl.join(nk)}
""", encoding="utf8")
by = {}
for l in L: by.setdefault(l["shot"], []).append(l["n"])
rows = []
for s, (uk, sd, ln, ps, isi) in S.items():
    a, b = T["shots"][s]
    rows.append(f'| {s} | {f(a)}–{f(b)} | {round(a*60)+1}–{round(b*60)} | {", ".join(map(str, by[s]))} | {uk} | {sd} | {ln} | {ps} | {isi} |')
(R / "storyboard.md").write_text(f"""# Storyboard final: Desa Anu (9:16, 60 fps, Eevee, clay)

- Mengikuti `naskah_final.md`: {len(S)} shot, {f(tot)} dtk, **{round(tot*60)} frame**. Aksi dikunci ke waktu kata, bukan perkiraan.
- Tanpa teks hook. Teks di layar hanya benda dalam cerita.
- **S01, Konflik frame 1:** ada kepala menyembul di tengah jalan dan Deyan berjalan lurus ke arahnya. Injakannya sendiri baru di kata "ngetincakin" (permintaan pemilik channel, 24 Des).
- **S01, Konflik VO ≤2 dtk:** belum ada; kalimat pembuka masih latar. Konflik dibawa gambar.

## Aset

| Aset | File |
|---|---|
| Set Desa Anu | `assets/SET_DesaAnu.blend` |
| Batu ginyal, HP, mangkuk, belatung | `assets/PROP_DesaAnu.blend` |
| **Kaki yang tertinggal** (Jule, Asep, Abel; potongan tertutup rapi, tanpa gore) | `assets/PROP_Kaki.blend` |
| **Desa Anu mini di bongkahan tanah** | `assets/SET_DesaMini.blend` |
| Gang kontrakan (rumah mereka) | `Assets/pocong-ketuk-panto/assets/SET_gang.blend` |
| Tokoh | `Assets/characters/CHR_Seri.blend` |
| Kantin, kucing, power bank | `kalo-maneh-hamil-ban-stum`, `jule-ngecas-pusar`, `Assets/powerbank-boneka` |

## Shot

Posisi subjek = x/y layar, y dari bawah.

| Shot | Dtk | Frame | Baris | Ukuran | Sudut | Lensa | Subjek | Isi |
|---|---|---|---|---|---|---|---|---|
{nl.join(rows)}

## QC Komposisi

- Kepala tokoh dicek di awal, tengah, dan akhir shot (`scripts/cek_komposisi.py`): tidak ada wajah di pita subtitle.
- S19, S22: Jule dan Asep dekat tepi layar karena bertiga berjajar; fokusnya Abel di tengah.
- S20: kaki mendekati pita subtitle di akhir, tetapi tetap di atasnya.
- S22–S24: desa tidak dirender sama sekali. S25: desa di luar frame sampai detik 134,32 ("melainkan").
- S23–S25 tokoh dekat tengah karena close-up reaksi satu orang.

## Subtitle

`postproduction/capcut_handoff/`: `subtitle_id_words.srt`, `subtitle_id_chunks.srt`, `subtitle_desaanu.ass`.

## Menjalankan

Dari Git Bash di `scripts/`: `bash run.sh S18 S19` (bangun + still), `python buat_sub.py`, `python tulis_dokumen.py`. Shot payoff lama ada di `scripts/arsip_payoff_v4/` dan `scenes/arsip_payoff_v4/`.
""", encoding="utf8")
assert set(S) == set(T["shots"])
