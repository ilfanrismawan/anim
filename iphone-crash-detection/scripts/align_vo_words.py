"""Word timing from the recorded VO (no guessing by word count).

Run:  python scripts/align_vo_words.py <project_dir> [--model medium]

1. faster-whisper transcribes audio/voice_over.mp3 with word timestamps (CPU int8; the script text is given as
   initial prompt only to help spelling, timings come from the audio).
2. The approved script words (script/voiceover_id_revisi.txt) are aligned to the recognised words with difflib.
   Matched script words take the recognised word's start/end. Unmatched script words (slang, shouted bits the model
   hears differently) get times from the recognised words that occupy the same gap, or are spread inside that gap,
   and are flagged "needs_check".
Outputs (postproduction/):
  vo_words_asr.json        raw recognised words with probabilities
  vo_word_timings.json     one entry per script word: text, start, end, source, needs_check
  word_captions_audio.srt  one word per cue (audio-derived)
  captions_audio.srt       one cue per script line (audio-derived)
"""
import difflib
import json
import re
import sys
from pathlib import Path

from faster_whisper import WhisperModel

argv = sys.argv[1:]
PROJECT = Path(argv[0]).resolve()
MODEL = argv[argv.index("--model") + 1] if "--model" in argv else "medium"
AUDIO = PROJECT / "audio" / "voice_over.mp3"
SCRIPT = PROJECT / "script" / "voiceover_id_revisi.txt"
POST = PROJECT / "postproduction"

lines = [l.strip() for l in SCRIPT.read_text(encoding="utf-8").splitlines() if l.strip()]
script_words = [(li, w) for li, l in enumerate(lines) for w in l.split()]


SAME = {"iphone": "ipon", "menelfon": "menelepon", "menelpon": "menelepon"}  # model's spelling of the same spoken word


def norm(w):
    k = re.sub(r"[^a-z0-9]", "", w.lower().replace("é", "e"))
    return SAME.get(k, k)


cache = POST / "vo_words_asr.json"
if "--reuse" in argv and cache.is_file():  # reuse the earlier transcription of the same audio file
    raw = json.loads(cache.read_text(encoding="utf-8"))
    asr, DURATION = raw["words"], float(raw["duration"])
else:
    model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(AUDIO), language="id", word_timestamps=True, vad_filter=False, beam_size=5,
                                      initial_prompt=" ".join(lines))
    asr = [{"text": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3),
            "prob": round(float(w.probability), 3)} for s in segments for w in s.words]
    DURATION = float(info.duration)
    cache.write_text(json.dumps({"model": MODEL, "language": info.language, "duration": DURATION, "words": asr},
                                indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
merged = []  # Whisper splits reduplication ("tiba" + "-tiba"); the script writes it as one word
for w in asr:
    if merged and w["text"].startswith("-"):
        merged[-1] = {**merged[-1], "text": merged[-1]["text"] + w["text"], "end": w["end"],
                      "prob": min(merged[-1]["prob"], w["prob"])}
    else:
        merged.append(dict(w))
asr = merged

A = [norm(w["text"]) for w in asr]
S = [norm(w) for _, w in script_words]
timed = [None] * len(S)
sm = difflib.SequenceMatcher(a=S, b=A, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1):
            a = asr[j1 + k]
            timed[i1 + k] = {"start": a["start"], "end": a["end"], "source": "asr_match", "needs_check": bool(a["prob"] < 0.5)}
    elif tag in ("replace", "delete"):
        n = i2 - i1
        if tag == "replace":  # use the span the model heard for these words
            t0, t1 = asr[j1]["start"], asr[j2 - 1]["end"]
        else:
            t0 = asr[j1 - 1]["end"] if j1 > 0 else 0.0
            t1 = asr[j1]["start"] if j1 < len(asr) else DURATION
            if t1 - t0 < 0.08 * n:  # no room: borrow a little from the neighbours
                t1 = t0 + 0.12 * n
        # spread by character length inside the measured span (span itself comes from audio)
        lens = [max(2, len(S[i1 + k])) for k in range(n)]
        tot, acc = sum(lens), t0
        for k in range(n):
            d = (t1 - t0) * lens[k] / tot
            timed[i1 + k] = {"start": round(acc, 3), "end": round(acc + d, 3), "source": f"span_{tag}", "needs_check": True}
            acc += d

out = []
for (li, w), t in zip(script_words, timed):
    out.append({"line": li, "text": w, **t})
for a, b in zip(out, out[1:]):  # no overlaps, no zero-length cues
    if b["start"] < a["end"]:
        a["end"] = b["start"]
    if a["end"] - a["start"] < 0.04:
        a["end"] = round(a["start"] + 0.04, 3)
(POST / "vo_word_timings.json").write_text(json.dumps({"audio": "audio/voice_over.mp3", "script": "script/voiceover_id_revisi.txt",
                                                        "model": MODEL, "words": out}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


(POST / "word_captions_audio.srt").write_text("".join(f"{i}\n{ts(w['start'])} --> {ts(w['end'])}\n{w['text']}\n\n" for i, w in enumerate(out, 1)), encoding="utf-8")
cues = []
for li, l in enumerate(lines):
    ws = [w for w in out if w["line"] == li]
    cues.append(f"{li + 1}\n{ts(ws[0]['start'])} --> {ts(ws[-1]['end'])}\n{l}\n\n")
(POST / "captions_audio.srt").write_text("".join(cues), encoding="utf-8")
m = sum(w["source"] == "asr_match" for w in out)
print(f"ASR words {len(asr)} | script words {len(out)} | matched {m} | flagged {sum(w['needs_check'] for w in out)}")
print("FLAGGED:", [(w["text"], w["start"]) for w in out if w["needs_check"]])
