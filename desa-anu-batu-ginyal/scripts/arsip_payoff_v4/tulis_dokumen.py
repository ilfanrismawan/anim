"""Tulis ulang script_vo_v4.md dan storyboard.md dari naskah_data + timing.json (jalankan lagi setelah timing_vo.json ada)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
T = json.loads((R / "scripts/timing.json").read_text(encoding="utf8"))
L = T["lines"]; tot = L[-1]["end"]
f = lambda x: f"{x:.1f}".replace(".", ",")
one = lambda s: s.replace("\n", " ")
ARAB = "هُنَاكَ قِطَّةٌ صَغِيرَةٌ تَلْعَبُ فِي الْحَدِيقَةِ"
def tabel(src):
    o = ["| # | Dtk | Shot | VO | Subtitle (Indonesia) |", "|---|---|---|---|---|"]
    for l in L:
        if l["src"] != src: continue
        vo = one(l["vo"])
        if l["n"] == 10: vo = "Hunāka qitthatun shaghīratun tal'abu fī al-hadīqah!"
        o.append(f'| {l["n"]} | {f(l["a"])}–{f(l["b"])} | {l["shot"]} | {vo} | {one(l["sub"])} |')
    return "\n".join(o)
p0 = next(l["a"] for l in L if l["src"] == "P"); rv = next(l["a"] for l in L if l["shot"] == "S24")
naskah = f"""# Naskah VO v4: "Kepala Desa Anu" (`desa-anu-batu-ginyal`)

- **Jalur: B2 Hiburan-absurd**, suasana horor. Status: draf v4, 24 Des 2026, belum direkam.
- Baris 1–18 = naskah pemilik channel, kata-katanya dipertahankan. Baris 19–27 = penyelesaian baru.
- Estimasi **{f(tot)} dtk** (2,6 kata/dtk + jeda). Kunci ulang ke Whisper setelah rekaman.
- v1–v3 tidak diubah.

**Kunci payoff:** pantangannya "jangan nginjek kepala desa". Penonton mengira itu wilayah desanya, atau batu. Ternyata kepala di jalan itu **kepala Bu Kepala Desa yang sedang tidur di dalam tanah**, dan dialah perempuan pucat yang minta nasi koneng.

## Naskah pemilik channel

{tabel("U")}

Baris 10, kalimat Arab: {ARAB}
Cara baca: *hunāka qitthatun shaghīratun tal'abu fil-hadīqah*. Arti: "Di sana ada kucing kecil bermain di taman." Di gambar, Abel mengigaukannya sambil tidur berdiri.

## Penyelesaian (payoff A, dipakai di shot)

{tabel("P")}

| Yang ditanam | Dibayar di |
|---|---|
| Pantangan kepala desa (1–2) | Kepala yang diinjak = kepala desanya (24–25) |
| Pulang jadi batu ginyal (3) | Tiga batu ginyal di USG Deyan (26) |
| Deyan "penyakitan" (7) | Penyakitnya nambah satu (26) |
| Abel sarapan power bank (13–14) | Batu ginyal Abel bisa ngecas HP (26) |
| Punggung bolong (17) | Nasi keluar lagi, lalu disumbat gehu (20–21) |
| "Beliin dulu nasi koneng" (18) | Dibelikan, karetnya dua (19) |

## Pilihan payoff lain

**B. Pendek, ±15 dtk (dipilih kalau video mau dipadatkan).** Bisa memakai S18, S22, S23, dan S25; hanya adegan penjual yang perlu dibuat baru.
> Kapaksa, Asep Stum meuli nasi koneng. Yang jualan nanya, "Buat Bu Kades deui, nyah?" Jule nunduk. Di bawah sukunyah, aya kepala yang keur senyum. Krek. Keisukannyah, batu ginyal Deyan Bonteng jadi tilu.

**C. Horor, ±14 dtk.** Paling seram, tetapi batu ginyal tidak terbayar dan butuh set rumah.
> Nasi konengnyah dibeli. Tangannyah lepas. Maraneh lari sampai imah. Aman. Tapi indung Jule nanya, "Jule, itu di sendalmu... rambut siapa?"

**Rekomendasi: A** kalau durasi panjang tidak masalah, karena semua keanehan terbayar. **B** kalau target 55–75 dtk.

## Kalau mau dipadatkan

1. Baris 7: dari 18 penderitaan jadi 6 (susah, panuan, meninggal besok, dibenci rezim, jomblo seumur hidup, diomongin tetangga). Hemat ±10 dtk.
2. Baris 8 dan 9 digabung: "Nyaho-nyahonyah Jule, Asep Stum, dan Abel Gehu malah nekat ke Desa Anu." Hemat ±7 dtk.
3. Baris 12 dipotong sampai "lowbat". Hemat ±4 dtk.
4. Payoff B menggantikan A. Hemat ±20 dtk.

## QC Naskah

- **Jalur:** B2.
- **Topik jelas:** menceritakan tiga orang yang nekat masuk Desa Anu, dan mengungkap siapa sebenarnya "kepala desa" yang tidak boleh diinjak. ✅
- **Tes detik 0:** gambar lolos (sandal sejengkal di atas kepala yang menyembul dari tanah). ⚠️ VO 5–6 kata pertama ("Di desa ini, terdapat satu pantangan") masih latar. Usul: "Maneh ulah nginjek kepala desa ini!"
- **INNAMAA:** 1 kali ✅, ⚠️ di {L[3]["a"]/tot*100:.0f}% durasi (aturan 45–55%). Dibiarkan karena penempatan pemilik channel.
- **Pengungkapan ≥70%:** {rv/tot*100:.0f}% ✅. Penutup {f(tot-rv)} dtk termasuk pengungkapannya ✅
- **Benang merah & jembatan:** ✅ setelah payoff; lihat tabel tanam-bayar.
- **Pemicu share implisit:** baris 23 ("tiap circle pasti aya hiji…") di {L[22]["a"]/tot*100:.0f}%. ⚠️ Lebih lambat dari 60–80%.
- **Durasi:** ⚠️ {f(tot)} dtk, target B2 55–60 dtk. Trio baru muncul di {f(L[7]["a"])} dtk.
- **Kata sensitif:** ⚠️ "miskin, kelaparan, homeless, busung lapar, penyakit orang miskin, melarat" tetap ada di VO dan subtitle, tetapi tidak dibuat jadi stempel di gambar. Usul: diganti saat dipadatkan.
- **Tanpa CTA, Part 2, makian, tips:** ✅ **Tanpa gore:** ✅ "amis darah" hanya di VO.
- **Belum dites:** dibaca keras oleh pemilik channel, terutama rasa Sunda di baris 19–27.

## Caption

Pantangan di Desa Anu cuma satu. Deyan Bonteng tahu akibatnya. (Cerita fiksi) #horor #desaanu #batuginyal #animasi3d
"""
(R / "script_vo_v4.md").write_text(naskah, encoding="utf8")

S = {  # ukuran | sudut | lensa | posisi subjek (x,y dari bawah) | isi
"S01":("ECU","rendah, setinggi tanah","35","topi .40/.52","Sandal turun ke arah kepala bertopi yang menyembul dari tanah, berhenti sejengkal di atasnya. Maju pelan"),
"S02":("LS → MCU","setinggi pinggang → rendah","32→40","maneh .42/.66","Maneh jalan ke gapura untuk pulang, *plop* jadi batu ginyal bermuka"),
"S03":("CU","rendah","45","batu .50/.60","Batu ginyal Maneh melotot. Beat INNAMAA. Tengah: tatapan langsung ke penonton"),
"S04":("MLS → MS","setinggi dada, agak rendah","40→45","wajah .60/.70","Deyan KKN: HP, dompet digembok, almamater, senyum"),
"S05":("CU","tinggi (high angle)","40→42","topi .42/.55","Sandal Deyan mendarat di kepala itu"),
"S06":("MLS","setinggi mata","44","wajah .50/.64","12 stempel jatuh sesuai kata VO sampai menutup Deyan ★. Tengah: stempel butuh ruang kiri-kanan"),
"S07":("MLS","setinggi mata","36","Jule .50/.65","Kantin: Jule menunjukkan HP, Asep kaget, Abel tidur. Tengah: komposisi trio"),
"S08":("LS → MLS","rendah","30→32","trio .50/.54→.64","Trio lewat gapura DESA ANU, gapura menjulang"),
"S09":("MLS","setinggi mata","36","Abel .31/.70","Abel mengigau Arab sambil tidur berdiri, kucing di tunggul ★"),
"S10":("MLS","tinggi, dari belakang","32→35","trio .50/.58","Lampu mati satu-satu, kabut menelan jalan"),
"S11":("MLS + sisipan ECU","setinggi mata","32 / 45","Abel .50/.66","HP jadi merah; sisipan layar 1%"),
"S12":("MS","setinggi mata","42","Abel .56/.75","Kilas balik pagi: power bank di mangkuk bubur ★"),
"S13":("MLS → MS","setinggi puser","34→36","puser .50/.50","Tiga kabel ke puser Abel, HP hijau ★. Tengah: kabel simetris"),
"S14":("LS → CU","POV, setinggi mata","28→30","wajah .50/.65","Senter menyala, sosok meluncur pelan sampai satu jengkal. Bukan jumpscare"),
"S15":("ECU → CU","setinggi mata, miring 6°","60→54","mata .55/.66","Pupil hilang jadi putih polos, lalu tertawa"),
"S16":("LS → ECU","setinggi dada","32→45","sosok .50/.62","Ia berdiri di gapura, rambut tersibak, bolong hitam dan belatung manik"),
"S17":("MCU","setinggi mata, miring 5°","45","Abel .42/.60","Dua tangan pucat melingkar di leher Abel; Abel cuma melirik"),
"S18":("MLS","setinggi dada","34","Asep .27/.67","Asep menyodorkan nasi bungkus berkaret dua, sosok di kanan"),
"S19":("MLS","dari belakang, setinggi dada","40→38","lubang .42/.60","Tiap suap, nasi jatuh dari lubang punggung ★"),
"S20":("MS → CU","setinggi pinggang","36→55","lubang .70/.50→.56/.55","Abel menyumbat dengan gehu bermuka. Pas ★"),
"S21":("LS","setinggi mata → turun","38","sosok .50/.68","Ia menunduk hormat lalu turun ke tanah, tinggal topinya"),
"S22":("LS → MLS","rendah, topi di depan","32","topi .62/.47","Jule mendekat sambil main HP. Penonton melihat bahayanya lebih dulu"),
"S23":("ECU","rendah (cermin S01)","35→30","topi .42/.53","Krek. Kaki Jule mendarat; kali ini tidak berhenti"),
"S24":("LS","agak rendah","34","wajah .50/.75","Ia bangkit memegang papan KEPALA DESA ANU, tiga batu ginyal jatuh ★"),
"S25":("MLS → CU","setinggi mata","36→38","Deyan .33/.70 → batu .50/.76","Puskesmas: USG 3 batu ginyal, batu Abel mengecas HP 100% ★"),
"S26":("LS → ECU","setinggi dada → tanah","35","topi .40/.52","Deyan KKN hendak melangkah; frame akhir = frame 1 S01 (loop)")}
by = {}
for l in L: by.setdefault(l["shot"], []).append(l["n"])
rows = []
for s, (uk, sd, ln, ps, isi) in S.items():
    a, b = T["shots"][s]
    rows.append(f'| {s} | {f(a)}–{f(b)} | {round(a*60)+1}–{round(b*60)} | {", ".join(map(str, by[s]))} | {uk} | {sd} | {ln} | {ps} | {isi} |')
nl = "\n"
sb = f"""# Storyboard v4: Kepala Desa Anu (9:16, 60 fps, Eevee, clay)

- Mengikuti `script_vo_v4.md`: 26 shot, {f(tot)} dtk, {round(tot*60)} frame (estimasi, dikunci ulang setelah rekaman).
- Tanpa teks hook. Teks di layar hanya benda dalam cerita: gapura, stempel, papan nama, layar HP, USG.
- **S01, Konflik frame 1:** sandal sudah sejengkal di atas kepala orang yang menyembul dari tanah.
- **S01, Konflik VO ≤2 dtk:** belum ada; VO masih latar (lihat QC naskah). Konflik dibawa gambar.

## Aset

| Aset | File | Status |
|---|---|---|
| Set Desa Anu (gapura, 5 rumah bilik, jalan, lampu; siang/sore/malam) | `assets/SET_DesaAnu.blend` | Baru |
| 4 batu ginyal bermuka (Maneh, Jule, Asep, Abel), nasi koneng, papan kades, USG, HP, mangkuk, belatung | `assets/PROP_DesaAnu.blend` | Baru |
| Maneh, Jule, Asep, Abel, Deyan, gehu, sundel bolong | `Assets/characters/CHR_Seri.blend` | Dipakai ulang |
| Kantin | `kalo-maneh-hamil-ban-stum/assets/env_sekolah/ENV_Sekolah.blend` | Dipakai ulang |
| Kucing | `jule-ngecas-pusar/assets/chr_pendukung/CHR_Pendukung.blend` | Dipakai ulang |
| Power bank boneka | `Assets/powerbank-boneka/powerbank_boneka.blend` | Dipakai ulang |

## Shot

Posisi subjek = x/y layar, y dari bawah. Waktu: S01, S04–S06, S12, S26 siang; S02–S03, S08–S09 sore; S10–S11, S13–S24 malam.

| Shot | Dtk | Frame | Baris | Ukuran | Sudut | Lensa | Subjek | Isi |
|---|---|---|---|---|---|---|---|---|
{nl.join(rows)}

## QC Komposisi

- Kepala tokoh dan benda kunci dicek di awal, tengah, dan akhir tiap shot (`scripts/cek_komposisi.py`).
- Subjek di tengah hanya di shot yang alasannya ditulis, plus S14, S16, S21, S24 (sosok menghadap penonton, simetri membuatnya mengancam).
- S11: wajah Asep dekat kolom tombol kanan. Diterima karena fokusnya layar HP dan Abel.
- S22: kepala Jule naik ke tepi atas di akhir. Disengaja karena fokusnya topi dan kaki.

## Menjalankan

Dari Git Bash di `scripts/`:

```bash
bash run.sh S01 S02 S03        # bangun ulang shot + 3 still
bash sheet.sh NAMA S01 S02     # lembar kontak ke previews/
```

Setelah rekaman: simpan awal/akhir tiap baris dari Whisper ke `scripts/timing_vo.json` (`{{"1": [awal, akhir], ...}}`), jalankan `naskah_data.py`, `run.sh` untuk semua shot, lalu `tulis_dokumen.py`. Render penuh mengikuti `tools/vast_render/README_VAST.md`.
"""
(R / "storyboard.md").write_text(sb, encoding="utf8")
print(f(tot), rv/tot, tot-rv, L[22]["a"]/tot, set(S) == set(T["shots"]))
