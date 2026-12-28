"""Lock shot timing to the recorded VO (Whisper) and write the Indonesian subtitle files.

In:  postproduction/vo_alignment/whisper_words_raw.json (scripts/whisper_vo.py)
Out: postproduction/shot_timing.json ("estimasi": false, frames = seconds x 60, cuts inside multi-camera shots)
     postproduction/capcut_handoff/subtitle_id_chunks.srt (one cue per Whisper segment, Indonesian text)
     postproduction/vo_alignment/naskah_rekaman_rows.md (table rows for script_vo.md)
Subtitles: full Indonesian (rule 8). Arabic line and INNAMAA written as-is. Per the channel owner (19 Des) nothing is
cut from the VO; the subtitle masks the swear word (anj*ng) and the vulgar word (e*nceut) so the on-screen text
stays safe for TikTok text detection.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
W = json.loads((ROOT / "postproduction" / "vo_alignment" / "whisper_words_raw.json").read_text(encoding="utf-8"))
FPS = 60
AUDIO_END = 198.92
TAIL = 1.0          # hold the last image 1 s after the VO ends (loop back to S01)
LEAD = 0.15         # cut slightly before the first word of a shot

# Indonesian subtitle per Whisper segment (82), same order as the recording
SUB = [
    "Kamu jangan tidur! Yang tidur duluan, mukanya dicoret.",
    "Malam ini kamu nginep bertiga di rumah Asep Stum.",
    "Jam sembilan lebih sepuluh jam, Abel Gehu sudah tidur. Asep Stum langsung ambil spidol.",
    "Tapi Jule di video call bilang, \"Eh, nggak boleh! Nanti arwahnya nggak bisa balik.",
    "Nggak ngenalin mukanya sendiri.\" Keburu telat, Abel Gehu sudah kumisan.",
    "Dan dia… nggak gerak. Kamu langsung parno.",
    "Pokoknya malam ini, kamu nggak boleh tidur duluan!",
    "Jadi kamu minum kopi dua galon langsung.",
    "Tapi malah tiba-tiba mules, pengen pup angkot.",
    "Kamu lari ke WC.",
    "Asep Stum nungguin di depan pintu bawa spidol,",
    "udah kayak satpam mall nungguin maling.",
    "Jadi kamu ambil helm. Dipakai, kacanya ditutup.",
    "\"Silakan, coret tuh kacanya!\"",
    "Tapi di dalam helm itu hangat kayak e*nceut. Gelap!",
    "Lah… malah tambah ngantuk.",
    "Jadi kamu buka kacanya sedikit, biar ada anginnya.",
    "Tapi pas itu, Abel Gehu tiba-tiba duduk.",
    "Matanya kosong, sepi, kayak isi hati.",
    "Dia nanya pelan,",
    "\"Ini… di mana?\"",
    "Terus dia ngomong,",
    "\"اَلسَّمَكُ لَا يَلْبَسُ الْخُوذَةَ\" (As-samaku laa yalbasul khuudzah)",
    "Langsung tidur lagi.",
    "Asep Stum berbisik,",
    "\"Tuh kan… arwahnya salah alamat.\"",
    "Jadi kamu sama Asep Stum janjian:",
    "nggak ada yang tidur.",
    "Tapi lima menit kemudian… gelap!",
    "Kamu kebangun.",
    "Kepala berat, seberat semut gajah.",
    "Kamu jalan ke WC,",
    "nyalain lampu… di cermin, ada orang yang nggak kamu kenal.",
    "INNAMAA SYUDUDUU!!",
    "Ternyata muka kamu sendiri.",
    "Kumis lele, kacamata bulat, alis nyambung.",
    "Muka suram, bibir pecah-pecah.",
    "Anj*ng, miskin, sulit, susah, repot,",
    "busung lapar, homeless, gondore, sipilis,",
    "HIV, AIDS, rumah kardus.",
    "Kamu ketawa.",
    "Tapi terus sadar kalau kamu masih miskin.",
    "Dan barusan, kamu beneran nggak kenal muka sendiri.",
    "Di kamar, Abel Gehu masih tidur, susah, repot,",
    "busung lapar, homeless, miskin struktural.",
    "Tapi kamu nggak bisa ngetawain dia.",
    "Abel Gehu lupa ini di mana,",
    "kamu lupa muka sendiri.",
    "Masa arwah kamu salah alamat juga?",
    "Urusan arwah, wallahualam.",
    "Tapi yang bikin linglung tadi itu,",
    "otak kamu belum bangun semua.",
    "Mata sudah melek,",
    "kaki sudah bisa jalan ke Garut.",
    "Tapi bagian otak yang tukang mikir",
    "masih narik selimut:",
    "\"Lima menit lagi…\"",
    "Itu dia yang sering disebut nyawa",
    "belum kumpul kebo.",
    "Didudukkan dulu sebentar,",
    "biasanya kumpul sendiri.",
    "Tapi… siapa yang nyoret kamu?",
    "Kamu menoleh.",
    "Asep Stum sudah tidur.",
    "Pakai helm kamu.",
    "Kacanya… kebuka sedikit.",
    "Jadinya kamu ambil spidol,",
    "terus giliran muka Asep Stum yang dicoret.",
    "Pas Asep Stum kebangun terus ngaca,",
    "dia teriak,",
    "\"Ini siapa?!\"",
    "Siapa juga yang pengen tahu.",
    "Kamu dan Abel Gehu jawab bareng,",
    "\"Arwahnya salah alamat!\"",
    "Si dia pakai alamat palsu.",
    "Ayu Ting Ting, kalau ada makanan di meja,",
    "mejanya aku makan.",
    "Teroret, teroret.",
    "Sekarang",
    "bertiga",
    "sudah dicoret semua.",
    "Jadi kamu bisa tidur tenang.",
]

# shot -> (segment no. 1-based, word index in that segment) of its first word; cuts = extra camera changes
SHOTS = [
    ("S01", (1, 0)), ("S02", (2, 0)), ("S03", (3, 0)), ("S04", (4, 0)), ("S05", (5, 0)), ("S06", (5, 3)),
    ("S07", (6, 4)), ("S08", (8, 0)), ("S09", (9, 0)), ("S10", (11, 0)), ("S11", (13, 0)), ("S12", (15, 0)),
    ("S13", (17, 0)), ("S14", (18, 0)), ("S15", (22, 0)), ("S16", (25, 0)), ("S17", (27, 0)), ("S18", (29, 0)),
    ("S19", (30, 0)), ("S20", (32, 0)), ("S21", (34, 0)), ("S22", (35, 0)), ("S22B", (38, 0), [(39, 0)]),
    ("S23", (41, 0)), ("S23B", (42, 3)), ("S23C", (43, 0)), ("S24", (44, 0), [(44, 6)]),
    ("S25", (46, 0), [(48, 0), (49, 0)]), ("S26", (50, 0), [(53, 0), (55, 0)]), ("S27", (58, 0)),
    ("S28", (62, 0), [(66, 0), (67, 0)]), ("S29", (69, 0)), ("S30", (73, 0)), ("S30B", (75, 0), [(76, 0), (78, 0)]),
    ("S31", (79, 0)), ("S32", (82, 0)),
]
# which script line each shot belongs to (script_vo.md v6 numbering = segment groups below)
LINES = [(1, 2), (3, 3), (4, 5), (6, 7), (8, 8), (9, 12), (13, 14), (15, 16), (17, 17), (18, 21), (22, 24), (25, 26),
         (27, 29), (30, 33), (34, 34), (35, 40), (41, 43), (44, 45), (46, 49), (50, 52), (53, 57), (58, 61), (62, 65),
         (66, 68), (69, 72), (73, 78), (79, 82)]


def word_t(seg, wi):
    return W[seg - 1]["words"][wi]["s"]


def srt_t(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    assert len(SUB) == len(W), (len(SUB), len(W))
    starts = [0.0 if i == 0 else max(0.0, word_t(*s[1]) - LEAD) for i, s in enumerate(SHOTS)]
    end_all = AUDIO_END + TAIL
    shots = []
    for i, s in enumerate(SHOTS):
        a, b = starts[i], starts[i + 1] if i + 1 < len(SHOTS) else end_all
        cuts = [round((word_t(*c) - LEAD) * FPS) + 1 for c in (s[2] if len(s) > 2 else [])]
        shots.append({"shot": s[0], "start_s": round(a, 3), "end_s": round(b, 3), "start_frame": round(a * FPS) + 1,
                      "end_frame": round(b * FPS), "cuts": cuts,
                      "vo": " ".join(w["w"] for seg in W for w in seg["words"] if a <= w["s"] < b)})
    out = {"fps": FPS, "estimasi": False, "sumber": "voice over.mp3 + Whisper small (19 Des 2026)",
           "audio_end_s": AUDIO_END, "total_frames": shots[-1]["end_frame"], "shots": shots}
    (ROOT / "postproduction" / "shot_timing.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    hd = ROOT / "postproduction" / "capcut_handoff"
    hd.mkdir(parents=True, exist_ok=True)
    cues = []
    for i, (seg, txt) in enumerate(zip(W, SUB), 1):
        cues.append(f"{i}\n{srt_t(seg['start'])} --> {srt_t(seg['end'])}\n{txt}\n")
    (hd / "subtitle_id_chunks.srt").write_text("\n".join(cues), encoding="utf-8")

    rows = []
    for n, (a, b) in enumerate(LINES, 1):
        vo = " ".join(W[k]["text"] for k in range(a - 1, b))
        sub = " ".join(SUB[k] for k in range(a - 1, b))
        ta, tb = (f"{W[a - 1]['start']:.1f}".replace(".", ","), f"{W[b - 1]['end']:.1f}".replace(".", ","))
        rows.append(f"| {n} | {ta}–{tb} | {vo} | {sub} |")
    (ROOT / "postproduction" / "vo_alignment" / "naskah_rekaman_rows.md").write_text("\n".join(rows), encoding="utf-8")
    for s in shots:
        print(f"{s['shot']:5s} {s['start_s']:7.2f}-{s['end_s']:7.2f} ({s['end_s'] - s['start_s']:5.2f}s) cuts={s['cuts']}  {s['vo'][:70]}")
    print("total frames", out["total_frames"])


if __name__ == "__main__":
    main()
