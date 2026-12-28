import json, pathlib

proj = pathlib.Path(r"D:\Anim\video\anneliese-michel")
data = json.loads((proj / "subtitles" / "vo_anneliese.json").read_text(encoding="utf-8"))
segs = data["segments"]

# Pemetaan koreksi verbatim (94 segmen, persis sesuai pelafalan VO)
VERBATIM = {
    0:  "Kalau maneh pernah teu denger suara aneh di kamar?",
    1:  "Gimana kalau suara itu keluar dari mulut maneh sendiri",
    2:  "dan direkam ke pita kaset?",
    3:  "Ieu kisah nyata Anneliese Michel di Klingenberg am Main, Jerman Barat.",
    4:  "Inspirasina The Exorcism of Emily Rose.",
    5:  "Di umur 16 tahun 1968,",
    6:  "si eta kejang edan dan divonis epilepsi lobus temporal.",
    7:  "Geus rutin minum obat Dilantin sama Tegretol.",
    8:  "Tapi pas kuliah awal 1970-an,",
    9:  "kondisina malah makin brutal,",
    10: "dia mulai lihat wajah-wajah seram",
    11: "dan denger bisikan kalau dirinya terkutuk",
    12: "dan bakal ngabusuk di neraka.",
    13: "Dia teu tahan liat salib, air suci, jeung gambar Yesus,",
    14: "terus nolak masuk gereja.",
    15: "Makin parah lagi, dia robek bajunya sendiri,",
    16: "makan serangga sama batu bara.",
    17: "Jilati air ompolnya sendiri di lantai",
    18: "ampe ngagogong kayak anjing di bawah meja berhari-hari.",
    19: "Karena perawatan medis dan psikiatri",
    20: "bertahun-tahun gak mempan,",
    21: "keluargana minta ruqyah.",
    22: "September 1975,",
    23: "Uskup Würzburg Josef Stangl",
    24: "ngasih izin ke Pastor Ernst Alt",
    25: "sama Pastor Arnold Renz",
    26: "keur jalanin ritual resmi Rituale Romanum.",
    27: "Selama 10 bulan,",
    28: "digelar 67 sesi,",
    29: "masing-masing sampai 4 jam,",
    30: "dan semuanya direkam kaset.",
    31: "الطَّقْسُ جَمِيلٌ جِدًّا اليَوْمَ",
    32: "Yang bikin merinding ya di kasetnya.",
    33: "Suara Anneliese berubah jadi geraman rendah dan berat.",
    34: "Bahkan kadang keluar 2 suara berbeda",
    35: "yang saling debat dari mulutnya.",
    36: "Dia juga ngucapin frasa bahasa Latin,",
    37: "Yunani,",
    38: "jeung Aram kuno yang teu pernah dia pelajarin.",
    39: "INNAMAA SYUDUDUU!!",
    40: "Tubuhnya kurus banget,",
    41: "tapi tenaganya badak,",
    42: "sampai butuh 3 orang dewasa,",
    43: "termasuk ayahnya,",
    44: "buat nahan dia",
    45: "biar teu benturin kepala ke tembok.",
    46: "Bagian paling tragisnya baru mulai di sini.",
    47: "Si eta terus-terusan berlutut,",
    48: "lalu berdiri ratusan kali,",
    49: "sampai kedua lututna sobek jeung tulangnya retak,",
    50: "terus berhenti makan dan minum",
    51: "karena dilarang suara di kepalanya.",
    52: "Tanggal 1 Juli 1976,",
    53: "Anneliese meninggal dalam keur sare di usia 23 tahun.",
    54: "Berat badannya sisa 30 kilo,",
    55: "kena pneumonia, malnutrisi berat,",
    56: "dan dehidrasi ekstrem.",
    57: "Tapi kasusnya nggak beres di situ.",
    58: "Tahun 1978,",
    59: "orang tuanya sama kedua pastor",
    60: "diseret ke Pengadilan Negeri Aschaffenburg",
    61: "atas tuduhan kelalaian yang nyebabin kematian.",
    62: "Dokter forensik jeung psikiater",
    63: "nyimpulin dia kena kombinasi",
    64: "epilepsi lobus temporal",
    65: "plus psikosis skizofrenia berat.",
    66: "Iman religiusnya yang kuat",
    67: "ngebentuk delusi kerasukan.",
    68: "Dan obat psikiatri tertentu",
    69: "justru bisa memperparah halusinasi suara.",
    70: "Dokter negasin,",
    71: "nyawanya bisa selamat",
    72: "kalau dia dipaksa rawat inap",
    73: "pakai infus makanan seminggu sebelumna.",
    74: "Tapi pas pengacara pembela muter",
    75: "rekaman kaset ruqyah di ruang sidang,",
    76: "suasana langsung tegang.",
    77: "Mereka buktiin",
    78: "orang tua dan pastor",
    79: "beneran yakin keur ngelawan entitas jurig",
    80: "karena suara geraman dan dialog gandanya",
    81: "susah dijelasin medis biasa.",
    82: "Tetap aja,",
    83: "hakim mutusin keempatnya bersalah.",
    84: "Vonis 6 bulan penjara",
    85: "dengan masa percobaan 3 tahun.",
    86: "Sejak kasus ini,",
    87: "Gereja Katolik Jerman",
    88: "resmi ngalarang eksorsisme",
    89: "tanpa pemeriksaan dan persetujuan dokter duluan.",
    90: "Menurut maneh,",
    91: "suara ganda di kaset eta",
    92: "murni gangguan otak",
    93: "atau emang ada sesuatu yang teu bisa dijelasin sains?"
}

SINGLE_BLOCK = {31, 39}  # Tampil utuh 1 blok (kalimat Arab & beat reaksi)
FLAGGED = {
    18: "Cek audio 051.80: terucap 'ampe ngagogong' atau 'sampe ngagonggong'?",
    75: "Cek audio 175.06: 'rekaman kaset ruqyah' sudah pas?",
    93: "Cek audio 206.68: Whisper menangkap 'bisa'—cek apakah di audio terucap 'teu bisa' / 'nggak bisa' atau memang selip jadi 'bisa'."
}

def fmt_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

srt_lines = []
idx = 1
md_lines = [
    "# LISTEN_CHECK — Eksorsisme Anneliese Michel",
    f"- **Durasi Audio:** `{data['duration']} dtk` (`{round(data['duration']*60)} frame @ 60 fps`)",
    f"- **Total Segmen:** `{len(segs)}`",
    "",
    "## Poin Wajib Cek Telinga Sebelum Kunci Final",
]
for k, note in FLAGGED.items():
    md_lines.append(f"- **Segmen #{k+1} (`{segs[k]['start']:.2f}s–{segs[k]['end']:.2f}s`):** {note}")

md_lines += ["", "| # | Waktu | Whisper Mentah | Verbatim Final |", "|---:|---|---|---|"]

for i, seg in enumerate(segs):
    clean = VERBATIM.get(i, seg["text"].strip())
    md_lines.append(f"| {i+1} | `{seg['start']:.2f}–{seg['end']:.2f}` | {seg['text'].strip()} | {clean} |")

    words_raw = seg.get("words") or []
    t0 = words_raw[0]["start"] if words_raw else seg["start"]
    t1 = words_raw[-1]["end"] if words_raw else seg["end"]
    if t1 <= t0:
        t1 = t0 + 0.2

    if i in SINGLE_BLOCK:
        srt_lines.append(f"{idx}\n{fmt_srt(t0)} --> {fmt_srt(t1)}\n{clean}\n")
        idx += 1
        continue

    tokens = clean.split()
    if len(tokens) == len(words_raw) and len(tokens) > 0:
        for tok, w in zip(tokens, words_raw):
            ws, we = w["start"], max(w["end"], w["start"] + 0.06)
            srt_lines.append(f"{idx}\n{fmt_srt(ws)} --> {fmt_srt(we)}\n{tok}\n")
            idx += 1
    else:
        total_w = sum(max(len(tok), 2) for tok in tokens) or 1
        cur = t0
        span = t1 - t0
        for j, tok in enumerate(tokens):
            dur = span * (max(len(tok), 2) / total_w)
            nxt = t1 if j == len(tokens) - 1 else cur + dur
            srt_lines.append(f"{idx}\n{fmt_srt(cur)} --> {fmt_srt(max(nxt, cur + 0.06))}\n{tok}\n")
            cur = nxt
            idx += 1

(proj / "subtitles" / "LISTEN_CHECK.md").write_text("\n".join(md_lines), encoding="utf-8")
(proj / "subtitles" / "anneliese_michel_kata_per_kata.srt").write_text("\n".join(srt_lines), encoding="utf-8")
print(f"SELESAI | {idx-1} entri kata -> subtitles\\anneliese_michel_kata_per_kata.srt & LISTEN_CHECK.md")
