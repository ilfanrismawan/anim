"""Align VO foto-bertiga (60 fps): chunk timing -> SRT Indonesia + shot_timing.json.

Sumber teks: tabel di `subtitle_id.md` (kolom "Ucapan VO" untuk alignment ke audio,
kolom "Subtitle" untuk teks tayang). Hasil Whisper: postproduction/vo_alignment/whisper_words_raw.json.
"""
import difflib
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
ALIGN_DIR = ROOT / "postproduction" / "vo_alignment"
CAPCUT_DIR = ROOT / "postproduction" / "capcut_handoff"
CAPCUT_DIR.mkdir(parents=True, exist_ok=True)
FPS = 60

# Kalimat Arab diucapkan, Whisper menulisnya secara fonetik.
ARAB_CHUNK = 62
ARAB_PHONETIC = "alma uzu asfaru wala vivun"

# Shot -> rentang nomor potongan subtitle (inklusif). Cut tiap 3-8 dtk untuk re-hook.
SHOTS = [
    ("S01", 1, 4, "Foto bertiga, maneh di tengah, flash cekrek"),
    ("S02", 5, 8, "Jule berbisik soal mitos"),
    ("S03", 9, 10, "Maneh melotot parno, keringat"),
    ("S04", 11, 12, "Maneh kabur ke pinggir, jempol 'Aman'"),
    ("S05", 13, 14, "Jule sekarang di tengah, ikut kabur ke pinggir"),
    ("S06", 15, 16, "Top-down: bertiga dorong-dorongan rebutan pinggir"),
    ("S07", 17, 18, "Diagram 3 kotak, kotak tengah merah"),
    ("S08", 19, 21, "Kucing masuk frame, jadi berempat"),
    ("S09", 22, 24, "Flash, kucing kabur, balik bertiga"),
    ("S10", 25, 28, "Guling dipakaikan kacamata, 'Kang Guling'"),
    ("S11", 29, 29, "Cekrek, semua santai"),
    ("S12", 30, 32, "Zoom layar HP ke jendela, wajah mengintip pelan"),
    ("S13", 33, 33, "INNAMAA SYUDUDUU!! reaksi"),
    ("S14", 34, 37, "Ibu di jendela/pintu, ngomel"),
    ("S15", 38, 41, "Ibu ketawa, 'mamah juga dulu dimarahin'"),
    ("S16", 42, 43, "Maneh mikir: mitos tua, asalnya dari mana?"),
    ("S17", 44, 47, "Peta: Vietnam vs Jepang berkedip, tanda tanya"),
    ("S18", 48, 51, "Foto sepia zaman kamera awal, kakek di kursi tengah"),
    ("S19", 52, 53, "Close-up kakek tua, 'bau tanah'"),
    ("S20", 54, 57, "Pertanyaan 'siapa?', kamera dorong ke kakek"),
    ("S21", 58, 61, "Foto sepia memudar, tinggal teks mitos"),
    ("S22", 62, 62, "Kalimat Arab: Kang Guling pegang pisang"),
    ("S23", 63, 64, "Bukan fotonya yang bahaya, tapi umur"),
    ("S24", 65, 68, "Loop: foto bertiga lagi, Jule didorong ke tengah"),
    ("S25", 69, 70, "Penutup seri, flash"),
]


def norm(w: str) -> str:
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c)).lower()
    w = re.sub(r"[^a-z0-9]", "", w)
    return re.sub(r"(.)\1+", r"\1", w)


def fmt_srt(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    return f"{ms // 3_600_000:02d}:{ms % 3_600_000 // 60_000:02d}:{ms % 60_000 // 1000:02d},{ms % 1000:03d}"


def load_chunks():
    md = (ROOT / "subtitle_id.md").read_text(encoding="utf-8")
    chunks = []
    for line in md.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$", line)
        if not m:
            continue
        sub = m.group(3).replace("**", "")
        sub = re.sub(r"<br>\*(.+?)\*", r"\n\1", sub)
        chunks.append({"n": int(m.group(1)), "vo": m.group(2), "sub": sub})
    assert [c["n"] for c in chunks] == list(range(1, len(chunks) + 1)), "nomor potongan tidak urut"
    return chunks


def main():
    raw = json.loads((ALIGN_DIR / "whisper_words_raw.json").read_text(encoding="utf-8"))
    duration = float(raw["duration"])
    rec = [w for w in raw["words"] if norm(w["word"])]
    chunks = load_chunks()

    script_words = []  # (chunk_index, normalized word)
    for ci, c in enumerate(chunks):
        text = ARAB_PHONETIC if c["n"] == ARAB_CHUNK else c["vo"]
        for w in text.split():
            if norm(w):
                script_words.append((ci, norm(w)))

    a = [w for _, w in script_words]
    b = [norm(w["word"]) for w in rec]
    times = [None] * len(a)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (rec[j1 + k]["start"], rec[j1 + k]["end"])
        elif tag == "replace":
            r0, r1, n = rec[j1]["start"], rec[j2 - 1]["end"], i2 - i1
            step = (r1 - r0) / n
            for k in range(n):
                times[i1 + k] = (r0 + k * step, r0 + (k + 1) * step)
    # Isi celah (kata naskah tanpa padanan) secara interpolasi.
    i = 0
    while i < len(times):
        if times[i] is None:
            j = i
            while j < len(times) and times[j] is None:
                j += 1
            t0 = times[i - 1][1] if i else 0.0
            t1 = times[j][0] if j < len(times) else duration
            step = (t1 - t0) / (j - i)
            for k in range(i, j):
                times[k] = (t0 + (k - i) * step, t0 + (k - i + 1) * step)
            i = j
        else:
            i += 1

    for ci, c in enumerate(chunks):
        ts = [t for (cj, _), t in zip(script_words, times) if cj == ci]
        c["start"], c["end"] = round(ts[0][0], 3), round(ts[-1][1], 3)
    # Jaga urutan monoton.
    for p, q in zip(chunks, chunks[1:]):
        if q["start"] < p["end"]:
            q["start"] = p["end"]
        q["end"] = max(q["end"], q["start"] + 0.2)

    # SRT per potongan (2-5 kata) — tampil sampai potongan berikutnya mulai (maks +0.6 dtk jeda).
    lines = []
    for idx, c in enumerate(chunks):
        nxt = chunks[idx + 1]["start"] if idx + 1 < len(chunks) else duration
        end = min(nxt, c["end"] + 0.6)
        lines.append(f"{idx + 1}\n{fmt_srt(c['start'])} --> {fmt_srt(end)}\n{c['sub']}\n")
    (CAPCUT_DIR / "subtitle_id_chunks.srt").write_text("\n".join(lines), encoding="utf-8")

    # SRT kata-per-kata (Indonesia), durasi tiap kata proporsional panjang kata di dalam potongannya.
    wl, wi = [], 1
    for c in chunks:
        if c["n"] in (33, ARAB_CHUNK):  # tampil utuh, tidak dipecah
            wl.append(f"{wi}\n{fmt_srt(c['start'])} --> {fmt_srt(c['end'])}\n{c['sub']}\n")
            wi += 1
            continue
        words = c["sub"].split()
        weights = [max(2, len(re.sub(r"[^\w]", "", w))) for w in words]
        span, t = c["end"] - c["start"], c["start"]
        for w, wt in zip(words, weights):
            nt = t + span * wt / sum(weights)
            wl.append(f"{wi}\n{fmt_srt(t)} --> {fmt_srt(nt)}\n{w}\n")
            t, wi = nt, wi + 1
    (CAPCUT_DIR / "subtitle_id_words.srt").write_text("\n".join(wl), encoding="utf-8")

    # Shot timing: cut di tengah jeda antar potongan, dibulatkan ke frame 60 fps.
    total_frames = round(duration * FPS)
    by_n = {c["n"]: c for c in chunks}
    shots, prev_cut = [], 0.0
    for k, (sid, a0, a1, visual) in enumerate(SHOTS):
        if k + 1 < len(SHOTS):
            nxt_start = by_n[SHOTS[k + 1][1]]["start"]
            cut = (by_n[a1]["end"] + nxt_start) / 2
        else:
            cut = duration
        sf, ef = round(prev_cut * FPS) + 1, (round(cut * FPS) if k + 1 < len(SHOTS) else total_frames)
        shots.append({
            "shot": sid,
            "chunks": [a0, a1],
            "visual": visual,
            "vo_text": " ".join(by_n[n]["vo"] for n in range(a0, a1 + 1)),
            "subtitle": " ".join(by_n[n]["sub"].replace("\n", " ") for n in range(a0, a1 + 1)),
            "speech_start": by_n[a0]["start"],
            "speech_end": by_n[a1]["end"],
            "cut_start_s": round(prev_cut, 3),
            "cut_end_s": round(cut, 3),
            "start_frame": sf,
            "end_frame": ef,
            "duration_frames": ef - sf + 1,
            "duration_s": round((ef - sf + 1) / FPS, 3),
        })
        prev_cut = cut
    out = {"fps": FPS, "duration_s": duration, "total_frames": total_frames,
           "source": raw["source"], "shots": shots,
           "chunks": [{k: c[k] for k in ("n", "start", "end", "vo", "sub")} for c in chunks]}
    (ALIGN_DIR / "shot_timing.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    for s in shots:
        print(f"{s['shot']}  {s['cut_start_s']:7.2f}-{s['cut_end_s']:7.2f}  {s['duration_s']:5.2f}s  f{s['start_frame']}-{s['end_frame']}  {s['visual']}")
    print(f"total {duration}s = {total_frames} frames; {len(chunks)} potongan subtitle")


if __name__ == "__main__":
    main()
