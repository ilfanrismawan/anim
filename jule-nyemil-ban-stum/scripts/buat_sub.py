"""Subtitle Indonesia per kata (timing dari Whisper) -> postproduction/capcut_handoff/
  subtitle_banstum.ass (gaya channel: Arial Black 84, kata aktif kuning, y=1290), subtitle_id_words.srt, subtitle_id_chunks.srt
python scripts/buat_sub.py
Subtitle ditulis bahasa Indonesia penuh; kalimat Arab dan INNAMAA ditulis apa adanya. Kata subtitle dipetakan ke kata VO
secara proporsional di dalam baris yang sama (jumlah kata VO dan subtitle tidak harus sama)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = json.loads((ROOT / "scripts" / "timing.json").read_text(encoding="utf8"))
OUT = ROOT / "postproduction" / "capcut_handoff"
OUT.mkdir(parents=True, exist_ok=True)

SUB = {
    1: "Jangan pernah kamu scroll TikTok sambil ngemil ban stum.",
    2: "ARAB",
    3: "Soalnya, di kondisi tertentu, tubuh manusia bisa mengalami perubahan fungsi menjadi perangkat canggih Iron Man.",
    4: "Seperti yang dialami oleh seorang lelaki bernama Jule.",
    5: "Malam itu, Jule tertidur dengan jarinya menempel pada ban stum.",
    6: "Awalnya, tidak terjadi sesuatu yang aneh.",
    7: "Namun, tepat tengah malam, pusar Jule mulai mengeluarkan cahaya berwarna pink kecokelatan.",
    8: "Beberapa saat kemudian, terdengar suara Pak Wowo dari dalam perutnya:",
    9: "\"Tolong, belikan saya speaker masjid.\"",
    10: "Anehnya, tubuh Jule terus menyerap energi kosmik hingga menyebabkan otak manusia berubah menjadi Godzilla jilid 2 di tujuh benua.",
    11: "Keesokan harinya, Jule ditemukan terkapar dengan kondisi menyala merah seperti semangka, dengan kedua matanya berfungsi sebagai lampu sein motor.",
    12: "INNAMAA SYUDUDUU!!",
    13: "Dikabarkan dari pihak Avatar The Legend of Aang serta pemerintah setempat mengalami kesulitan memutus hubungan dengan Markondah.",
    14: "Aliran bawah tanah pada tubuh Jule mengalami ajeb-ajeb.",
    15: "Sebab, setelah diperiksa, Jule ternyata sudah memiliki sertifikat resmi Orowodol dari Pak Wowo.",
    16: "Sementara pihak keluarga menolak membawa Jule ke rumah duka, karena biaya perbaikan engselnya tidak ditanggung BPJS, melainkan oleh IndiHome.",
    17: "Maka dari itu, segeralah beli tiang listrik sebelum hujan.",
}
ARAB = "وَجْهُكَ بَشِعٌ جِدًّا!!"
ARAB_LATIN = "(wajhuka basyi'un jiddan: wajahmu jelek sekali)"


def ts(t, srt=False):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",") if srt else f"{h}:{m:02d}:{s:05.2f}"


def vo_words(n):
    a, b = TM["lines"][str(n)]
    return [w for w in TM["words"] if w[1] >= a - 1e-3 and w[2] <= b + 1e-3]


words = []          # (teks, mulai, selesai, baris)
for n in range(1, 18):
    vw = vo_words(n)
    if n in (2, 12):
        words.append((ARAB if n == 2 else SUB[n], vw[0][1], vw[-1][2], n))
        continue
    sw = SUB[n].split()
    for i, w in enumerate(sw):
        a = vw[int(i * len(vw) / len(sw))][1]
        nxt = int((i + 1) * len(vw) / len(sw))
        b = vw[nxt][1] if nxt < len(vw) and (i + 1) < len(sw) else vw[-1][2]
        words.append((w, a, max(b, a + .08), n))

# potongan tampilan: maks 3 kata / 18 huruf, pecah di tanda baca
chunks, cur = [], []
for w in words:
    if cur and (cur[-1][3] != w[3] or len(cur) >= 3 or len(" ".join(x[0] for x in cur + [w])) > 18 or cur[-1][0][-1] in ",.:!?\""):
        chunks.append(cur)
        cur = []
    cur.append(w)
chunks.append(cur)

ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Kata,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,0,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1",
       "Style: Arab,Arial,96,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1",
       "Style: Latin,Arial,44,&H00E0E0E0,&H00FFFFFF,&H00141414,&H80000000,-1,1,0,0,100,100,0,0,1,5,2,5,60,60,0,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
srt_c, srt_w = [], []
POS = "{\\pos(500,1290)}"
for ci, ch in enumerate(chunks):
    end = chunks[ci + 1][0][1] if ci + 1 < len(chunks) and chunks[ci + 1][0][1] - ch[-1][2] < .35 else ch[-1][2] + .15
    if ch[0][3] == 2:
        ass.append(f"Dialogue: 0,{ts(ch[0][1])},{ts(end)},Arab,,0,0,0,,{POS}{ch[0][0]}")
        ass.append(f"Dialogue: 0,{ts(ch[0][1])},{ts(end)},Latin,,0,0,0,,{{\\pos(500,1390)}}{ARAB_LATIN}")
    else:
        for k, w in enumerate(ch):
            e = ch[k + 1][1] if k + 1 < len(ch) else end
            txt = " ".join(("{\\c&H33D6FF&}" + x[0].upper() + "{\\c&HFFFFFF&}") if j == k else x[0].upper() for j, x in enumerate(ch))
            pop = "{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}" if k == 0 else ""
            ass.append(f"Dialogue: 0,{ts(w[1])},{ts(e)},Kata,,0,0,0,,{POS}{pop}{txt}")
    srt_c.append(f"{len(srt_c) + 1}\n{ts(ch[0][1], 1)} --> {ts(end, 1)}\n{' '.join(x[0] for x in ch)}\n")
for i, w in enumerate(words):
    srt_w.append(f"{i + 1}\n{ts(w[1], 1)} --> {ts(w[2], 1)}\n{w[0]}\n")
(OUT / "subtitle_banstum.ass").write_text("\ufeff" + "\n".join(ass) + "\n", encoding="utf8")
(OUT / "subtitle_id_chunks.srt").write_text("\n".join(srt_c), encoding="utf8")
(OUT / "subtitle_id_words.srt").write_text("\n".join(srt_w), encoding="utf8")
print("kata", len(words), "potongan", len(chunks))
