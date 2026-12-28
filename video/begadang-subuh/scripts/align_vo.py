"""Align the recorded VO (begadang-subuh, 60 fps) to its 22 lines -> SRT Indonesia + shot_timing.json.

Input : postproduction/vo_alignment/whisper_words_raw.json  (scripts/transcribe_vo.py)
Output: postproduction/vo_alignment/line_timing.json
        postproduction/capcut_handoff/subtitle_id_DRAFT.srt   (per line; CapCut splits word-by-word)
        postproduction/capcut_handoff/shot_timing.json        (shot -> start/end frame @60 fps)
LINES = what was actually said (owner's recording, 9 Des 2026) + the Indonesian subtitle (rule 8).
Words Whisper spells phonetically (Arabic, INNAMAA) still align because matching is fuzzy and sequential.
"""
import difflib
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
AL = ROOT / "postproduction" / "vo_alignment"
CC = ROOT / "postproduction" / "capcut_handoff"
CC.mkdir(parents=True, exist_ok=True)
FPS = 60
CENSOR = "sirit"  # owner decision 9 Des 2026: keep "sirit" uncensored in VO and subtitle (exception to rule 17)

LINES = [  # (VO as recorded, subtitle Indonesia)
    ("Jam tilu malem. Maneh masih push rank, padahal besoknyah sakola",
     "Jam tiga malam. Kamu masih push rank, padahal besoknya sekolah."),
    ("Si Jule di voice chat: Hiji deui, atuh sirit. Tangung.",
     f"Jule di voice chat: \"Satu lagi dong, {CENSOR}. Tanggung.\""),
    ("Kata maneh teh: Gas. Eh, nyaho-nyahonyah udah azan subuh. Alarm sekolah bunyi. Lah udah isuk?",
     "Kata kamu: \"Gas.\" Eh, tahu-tahu sudah azan subuh. Alarm sekolah bunyi. \"Lho… sudah pagi?\""),
    ("Gara-gara enggak sempet sare, maneh langsung mandi weh, cabut nyakola. Mata beurat banget",
     "Gara-gara nggak sempat tidur, kamu langsung mandi aja, cabut ke sekolah. Mata berat banget."),
    ("Tapi pas pelajaran, maneh ngeliat papan tulis tulisannyah kek siga geser saeutik pelan",
     "Tapi pas pelajaran, kamu lihat papan tulis… tulisannya kayak geser pelan-pelan."),
    ("Maneh ngucek mata. Normal lagih. Ah, salah liat meureun.",
     "Kamu kucek mata. Normal lagi. \"Ah, salah lihat kali.\""),
    ("Tapi balik nyakolah, Jule nge-chat: Mabar lagi deui yu, tangung rank. Jadi malem itu teh maneh bagadang again.",
     "Tapi pulang sekolah, Jule nge-chat: \"Mabar lagi yuk, tanggung rank.\" Jadi malam itu kamu begadang lagi."),
    ("Jam dua peuting, lagih khusyu mabar, maneh ngelirik ke pojok kamar jaket di kursi teh kayak ada orang keur duduk",
     "Jam dua malam, lagi khusyuk mabar, kamu melirik ke pojok kamar… jaket di kursi kayak ada orang lagi duduk."),
    ("Jadi maneh teh nyalain senter HP. Cuma jaket. Lega.",
     "Jadi kamu nyalain senter HP. \"Cuma jaket. Lega.\""),
    ("Tapi abis itu maneh merem bentar, gak karasa. Pas beunta jaketnyah siga kek pindah posisi",
     "Tapi habis itu kamu merem sebentar, nggak kerasa. Pas melek… jaketnya kayak pindah posisi."),
    ("Jantung dag-dig-dug. Maneh gak wani ngelirik lagi ke jaket itu. Makin dipikirin, makin ngasieunin",
     "Jantung dag-dig-dug. Kamu nggak berani lihat lagi ke jaket itu. Makin dipikirin, makin serem."),
    ("Terus, di wayah middle-middle tiiseun ginih jol aya yang manggil nama maneh. Pelan. Dari bawah simut.",
     "Terus, di tengah sepi begini… tiba-tiba ada yang manggil nama kamu. Pelan. Dari bawah selimut."),
    ("INNAMAA SYUDUDUU",
     "INNAMAA SYUDUDUU!!"),
    ("Ternyatah headset nyelip di bawah simut. Si Jule dari tadi teriak: WOI! Maneh kesaréan?! Kita éléh sirit!",
     f"Ternyata… headset nyelip di bawah selimut. Jule dari tadi teriak: \"WOI! Kamu ketiduran?! Kita kalah, {CENSOR}!\""),
    ("Tiap circle pasti punya satu yang siga si Jule. Bilangnyah sakali again taunyah nepi ka subuh",
     "Tiap circle pasti punya satu yang kayak Jule. Bilangnya \"sekali lagi\"… ternyata sampai subuh."),
    ("Terus, teujung-ujug papan tulis gerak, jaket jol siga orang. Ayi sirit itu jurig lin?",
     f"Terus, tiba-tiba papan tulis gerak, jaket tiba-tiba kayak orang… \"Itu hantu bukan, {CENSOR}?\""),
    ("Sabenarnyah itu otak maneh yang kurang disarein. Otak yang capek mulai salah nebak apa yang diliat panon.",
     "Sebenarnya itu otak kamu yang kurang tidur. Otak yang capek mulai salah nebak apa yang dilihat mata."),
    ("Makanyah urutannyah pas sama cerita tadi: abis semalem nggak sare, benda-benda modar teh jol kayak yang gerak. Di isukannyah, jaket disangka orang",
     "Makanya urutannya pas sama cerita tadi: habis semalam nggak tidur, benda mati jadi kayak gerak. Besoknya, jaket disangka orang."),
    ("Terus pas geus takut, alarm takut di otak maneh jadi lebih sansitif, tapi remnyah kendor. Jadi yang udah saeutik serem, jadi kerasa jauh lebih kasieunin",
     "Terus pas sudah takut, alarm takut di otak kamu jadi lebih sensitif, tapi remnya kendor. Jadi yang sudah agak serem, kerasa jauh lebih serem."),
    ("Al-qiththatu tanaamu alal kursiyyi",
     "اَلْقِطَّةُ تَنَامُ عَلَى الْكُرْسِيِّ (Al-qiththatu tanaamu 'alal kursiyyi)"),
    ("Obatnyah cuma hiji: molor, tot. Abis molor, otak balik normal. Jadi pas Jule nge-chat lagi sakali again?, maneh matiin HPnyah, atau maneh tonyok weh dadana nepika disada netflix.",
     "Obatnya cuma satu: molor, tot. Habis molor, otak balik normal. Jadi pas Jule nge-chat lagi \"sekali lagi?\", kamu matiin HP-nya, atau kamu tonjok aja dadanya sampai bunyi Netflix."),
    ("Besok aing bahas naon lagih?",
     "Besok aku bahas apa lagi?"),
]

# shots: (id, start) where start = line number (int, starts at that line) or seconds (float, mid-line split at a
# Whisper segment boundary). Every shot <= ~7 s (re-hook rule); long lines are split into A/B(/C) sub-shots.
SHOTS = [
    ("S01", 1), ("S02", 2), ("S03A", 3), ("S03B", 13.46), ("S04", 4), ("S05", 5), ("S06", 6), ("S07", 7),
    ("S08A", 8), ("S08B", 42.64), ("S09", 9), ("S10", 10), ("S11", 11), ("S12", 12), ("S13", 13), ("S14", 14),
    ("S15", 15), ("S16", 16), ("S17", 17), ("S18A", 18), ("S18B", 102.76), ("S19A", 19), ("S19B", 110.42),
    ("S20", 20), ("S21A", 21), ("S21B", 121.96), ("S21C", 126.22), ("S22", 22),
]


def norm(w):
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c)).lower()
    w = re.sub(r"[^a-z0-9]", "", w)
    return re.sub(r"(.)\1+", r"\1", w).rstrip("h")


def fmt(sec):
    ms = max(0, int(round(sec * 1000)))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    raw = json.loads((AL / "whisper_words_raw.json").read_text(encoding="utf-8"))
    ww = raw["words"]
    wn = [norm(w["word"]) for w in ww]
    toks, owner = [], []
    for li, (vo, _) in enumerate(LINES):
        for t in vo.split():
            n = norm(t)
            if n:
                toks.append(n)
                owner.append(li)
    # fuzzy sequential alignment: token -> whisper word index
    sm = difflib.SequenceMatcher(a=toks, b=wn, autojunk=False)
    t2w = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            t2w[a + k] = b + k
    # fill gaps by interpolation between matched anchors
    idx = sorted(t2w)
    for i in range(len(toks)):
        if i in t2w:
            continue
        prev = max([j for j in idx if j < i], default=None)
        nxt = min([j for j in idx if j > i], default=None)
        if prev is None:
            t2w[i] = 0
        elif nxt is None:
            t2w[i] = len(ww) - 1
        else:
            frac = (i - prev) / (nxt - prev)
            t2w[i] = int(round(t2w[prev] + frac * (t2w[nxt] - t2w[prev])))
    lines = []
    for li in range(len(LINES)):
        ti = [i for i, o in enumerate(owner) if o == li]
        w0, w1 = t2w[ti[0]], t2w[ti[-1]]
        lines.append({"line": li + 1, "start": ww[w0]["start"], "end": ww[max(w0, w1)]["end"],
                      "vo": LINES[li][0], "subtitle": LINES[li][1]})
    # make lines contiguous & monotonic: start = max(start, prev end)
    for a, b in zip(lines, lines[1:]):
        if b["start"] < a["end"]:
            b["start"] = a["end"]
    (AL / "line_timing.json").write_text(json.dumps(lines, ensure_ascii=False, indent=2), encoding="utf-8")
    srt = []
    for i, l in enumerate(lines, 1):
        srt.append(f"{i}\n{fmt(l['start'])} --> {fmt(l['end'])}\n{l['subtitle']}\n")
    (CC / "subtitle_id_DRAFT.srt").write_text("\n".join(srt), encoding="utf-8")
    dur = raw["duration"]
    def t(v):
        return float(v) if isinstance(v, float) else (0.0 if v == 1 else lines[v - 1]["start"])

    shots = []
    for k, (sid, v) in enumerate(SHOTS):
        st = t(v)
        en = t(SHOTS[k + 1][1]) if k + 1 < len(SHOTS) else dur
        ls = [l["line"] for l in lines if l["end"] > st + 0.05 and l["start"] < en - 0.05]
        shots.append({"shot": sid, "lines": ls, "start_s": round(st, 3), "end_s": round(en, 3),
                      "start_frame": int(round(st * FPS)) + 1, "end_frame": int(round(en * FPS)),
                      "dur_s": round(en - st, 2)})
    (CC / "shot_timing.json").write_text(json.dumps({"fps": FPS, "duration_s": dur, "shots": shots}, indent=2), encoding="utf-8")
    for sh in shots:
        print(sh["shot"], sh["start_s"], sh["end_s"], sh["dur_s"], sh["start_frame"], sh["end_frame"], sh["lines"])
    for l in lines:
        print(f"L{l['line']:02d} {l['start']:7.2f}-{l['end']:7.2f} ({100 * l['start'] / dur:4.1f}%)  {l['vo'][:60]}")
    print("duration", dur)


if __name__ == "__main__":
    main()
