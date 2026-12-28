"""Bikin SRT kata-per-kata untuk merinding.

Teks = vo_merinding_verbatim.srt (sudah dikoreksi). Timing = vo_transcript.json (Whisper word timestamps).
Kata yang tidak ada di Whisper (cue Arab) dibagi proporsional dalam durasi cue-nya.
Jalankan: python -I merinding/make_srt_per_kata.py
"""
import difflib
import json
import re
import unicodedata
from pathlib import Path

DIR = Path(__file__).resolve().parent
SRC_SRT = DIR / "vo_merinding_verbatim.srt"
SRC_JSON = DIR / "vo_transcript.json"
OUT = DIR / "vo_merinding_per_kata.srt"

# Keputusan 2 Des 2026: kata kasar disensor hanya di subtitle (sama dengan align_vo.py proyek lain).
CENSOR = {"anjing": "anj*ng", "goblok": "g*blok", "bangsat": "b*ngsat", "kontol": "k*ntol"}
CENSOR_RE = re.compile(r"\b(" + "|".join(CENSOR) + r")\b", re.IGNORECASE)

# Cue Arab: tiap kata Arab dipasangkan dengan cara bacanya.
ARABIC = [("أَشْرَبُ", "Asyrabul"), ("القَهْوَةَ", "qahwata"), ("كُلَّ", "kulla"), ("صَبَاحٍ", "shabahin")]


def censor(t):
    def sub(m):
        c = CENSOR[m.group(1).lower()]
        return c[0].upper() + c[1:] if m.group(1)[0].isupper() else c
    return CENSOR_RE.sub(sub, t)


def norm(w):
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]", "", w)


def parse_ts(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def read_cues():
    blocks = SRC_SRT.read_text(encoding="utf-8").strip().split("\n\n")
    cues = []
    for b in blocks:
        lines = b.strip().splitlines()
        a, z = lines[1].split(" --> ")
        cues.append({"start": parse_ts(a), "end": parse_ts(z), "text": "\n".join(lines[2:])})
    return cues


def whisper_words():
    data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    out = []
    for s in data["segments"]:
        for w in s["words"]:
            if w["word"].startswith("-") and out:  # "tiba" + "-tiba" -> satu kata
                out[-1]["word"] += w["word"]
                out[-1]["end"] = w["end"]
            else:
                out.append(dict(w))
    return out


def split_span(tokens, start, end):
    weights = [max(len(norm(t)), 1) for t in tokens]
    total, t, res = sum(weights), start, []
    for tok, wgt in zip(tokens, weights):
        d = (end - start) * wgt / total
        res.append({"text": tok, "start": t, "end": t + d})
        t += d
    return res


def align_cue(cue, ww):
    tokens = cue["text"].split()
    cand = [w for w in ww if cue["start"] - 0.15 <= (w["start"] + w["end"]) / 2 <= cue["end"] + 0.15]
    if not cand:
        return split_span(tokens, cue["start"], cue["end"]), 0
    a = [norm(t) for t in tokens]
    b = [norm(w["word"]) for w in cand]
    res, exact = [], 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        resplit = "".join(a[i1:i2]) == "".join(b[j1:j2])  # "nangkep sinyal" vs Whisper "nangkepsi nyal"
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1 and not resplit):
            for k in range(i2 - i1):
                w = cand[j1 + k]
                res.append({"text": tokens[i1 + k], "start": w["start"], "end": w["end"]})
            exact += (i2 - i1) if op == "equal" else 0
        elif op == "replace":  # jumlah kata beda (mis. "pillow erection" -> "piloerection")
            res += split_span(tokens[i1:i2], cand[j1]["start"], cand[j2 - 1]["end"])
        elif op == "insert":  # kata verbatim tanpa padanan Whisper: isi belakangan
            res += [{"text": t, "start": None, "end": None} for t in tokens[i1:i2]]
        # op == "delete": kata Whisper tanpa padanan verbatim, diabaikan
    # isi kata tanpa waktu dengan membagi celah antar tetangga
    i = 0
    while i < len(res):
        if res[i]["start"] is None:
            j = i
            while j < len(res) and res[j]["start"] is None:
                j += 1
            lo = res[i - 1]["end"] if i > 0 else cue["start"]
            hi = res[j]["start"] if j < len(res) else cue["end"]
            if hi - lo < 0.1 * (j - i) and i > 0:  # tidak ada celah: bagi dua dengan kata sebelumnya
                lo = (res[i - 1]["start"] + res[i - 1]["end"]) / 2
                res[i - 1]["end"] = lo
            res[i:j] = split_span([r["text"] for r in res[i:j]], lo, max(hi, lo + 0.1 * (j - i)))
            i = j
        else:
            i += 1
    return res, exact


def main():
    cues, ww = read_cues(), whisper_words()
    words, exact, total = [], 0, 0
    for cue in cues:
        if any("؀" <= c <= "ۿ" for c in cue["text"]):
            words += split_span([f"{ar}\n({lat})" for ar, lat in ARABIC], cue["start"], cue["end"])
            continue
        res, ex = align_cue(cue, ww)
        exact += ex
        total += len(res)
        for r in res:
            r["cue_end"] = cue["end"]
        words += res

    srt = []
    for n, w in enumerate(words, 1):
        nxt = words[n]["start"] if n < len(words) else w.get("cue_end", w["end"])
        # tampil sampai kata berikutnya muncul, kecuali ada jeda > 0,4 dtk (biar tidak nyangkut di jeda)
        end = nxt if nxt - w["end"] <= 0.4 else w["end"] + 0.2
        end = max(end, w["start"] + 0.08)
        srt.append(f"{n}\n{ts(w['start'])} --> {ts(end)}\n{censor(w['text'])}\n")
    OUT.write_text("\n".join(srt), encoding="utf-8")
    print(f"{len(words)} kata -> {OUT}  (cocok persis dgn Whisper: {exact}/{total})")


if __name__ == "__main__":
    main()
