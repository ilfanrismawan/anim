import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

SKILL = Path(r"C:\Users\user\.codex\plugins\cache\CapCut\CapCut\0.3.3\skills\capcut-stdraft-builder")
sys.path.insert(0, str(SKILL / "scripts"))
from stdraft_builder import STDraftModel
from apply_materials import apply_video, apply_audio, apply_text, apply_transition
from apply_captions import apply_captions

BASE = Path(r"D:\Anim\video\enfield-poltergeist")
TMP = BASE / ".capcut_upload_tmp_enfield"
VOICE_NAME = "voiceover"
VOICE_DURATION_MS = 133329
SPEED = 0.96
TRANSITION = "vimo://7317281163750412801"
MUSIC = "sid://7239784432899459073"
WHOOSH = "sid://7179665680533293057"
KNOCK = "sid://6817348356235331585"
CREAK = "sid://6817373512932526081"

SPECS = {
    "S01": (3000, "S01", 0), "S02A": (4000, "S02A", 0),
    "S02B": (6000, "S02B", 0), "S03": (6000, "S03", 0),
    "S04A": (5000, "S04A", 0), "S04B": (6000, "S04B", 0),
    "S05A": (6000, "S05A", 0), "S05B": (7000, "S05B", 0),
    "S06A": (4000, "S06A", 0), "S06B": (5000, "S06B", 0),
    "S07A": (6000, "S07A", 0), "S07B": (6000, "S07B", 0),
    "S08A": (5000, "S08A", 0), "S08B": (6000, "S08B", 0),
    "S09": (7000, "S09", 0),
}
# Return to a few existing shots to cover the longer, complete VO without slowing
# every movement excessively. Repeated source moments are short and spaced out.
SEQUENCE = [
    "S01", "S02A", "S02B", "S03", "S04A", "S04B", "R_S01",
    "S05A", "S05B", "R_S02B", "S06A", "S06B", "R_S03",
    "S07A", "S07B", "R_S04B", "S08A", "S08B", "R_S05B",
    "R_S06B", "R_S07A", "R_S08A", "S09", "R_S09",
]
REPEATS = {
    "R_S01": (3000, "S01", 0), "R_S02B": (6000, "S02B", 0),
    "R_S03": (6000, "S03", 0), "R_S04B": (6000, "S04B", 0),
    "R_S05B": (7000, "S05B", 0), "R_S06B": (5000, "S06B", 0),
    "R_S07A": (6000, "S07A", 0), "R_S08A": (5000, "S08A", 0),
    "R_S09": (2000, "S09", 0),
}


def restore(draft):
    model = STDraftModel()
    if model.restore(draft) != 0:
        raise RuntimeError("Cannot restore draft")
    return model


def apply(draft, fn, **kwargs):
    out = fn(draft, **kwargs)
    if out.get("warnings"):
        warnings.extend(out["warnings"])
    return out["draft"]


def stamp(ms):
    ms = max(0, int(ms))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def normalized_tokens(text):
    return re.findall(r"[\w']+", text.casefold(), flags=re.UNICODE)


def main():
    global warnings
    warnings = []
    upload = json.loads((TMP / "upload_result.json").read_text(encoding="utf-8"))
    if not upload.get("success") or len(upload.get("results", [])) != 16:
        raise RuntimeError("Upload batch is not fully successful")
    vids = {r["clientId"]: r["vid"] for r in upload["results"]
            if r.get("success") and r.get("setPublic", {}).get("success")}
    if len(vids) != 16:
        raise RuntimeError("One or more uploaded media are not public-ready")

    transcript = json.loads((BASE / "transcription_whisper.json").read_text(encoding="utf-8"))
    model = STDraftModel()
    if model.create_segment("draft:enfield-poltergeist", "DRAFT") != 0:
        raise RuntimeError("Cannot create draft root")
    if model.set_attribute("draft:enfield-poltergeist", {
            "width": 1080, "height": 1920, "ratio_type": "custom"}) != 0:
        raise RuntimeError("Cannot set 9:16 draft dimensions")
    draft = model.dump(compact=False)

    all_specs = dict(SPECS)
    all_specs.update(REPEATS)
    video_ids = []
    playhead = 0
    for clip_name in SEQUENCE:
        source_ms, source_key, source_start = all_specs[clip_name]
        duration_ms = round(source_ms / SPEED)
        draft = apply(draft, apply_video,
            source="vid://" + vids[source_key],
            start_ms=playhead, duration_ms=duration_ms,
            source_start_ms=source_start, volume=1.0, layer=0)
        sid = next(reversed(draft["segments"]))["id"] if False else None
        # Read the clip added by this operation and set its constant playback speed.
        current = restore(draft)
        seg = max((s for s in current.dump(compact=False)["segments"]
                   if s["type"] == "VIDEO" and s.get("parent_id") == "draft:enfield-poltergeist"),
                  key=lambda s: s["timeline"]["start.ms"])
        sid = seg["id"]
        if current.set_attribute(sid, {"speed": SPEED}) != 0:
            raise RuntimeError("Cannot pace clip " + clip_name)
        draft = current.dump(compact=False)
        video_ids.append(sid)
        playhead += draft["segments"][[s["id"] for s in draft["segments"]].index(sid)]["timeline"]["duration.ms"]

    # Attach VO and continuous, low-level underscore. A second BGM segment repeats
    # the searchable loop for the final 43.329 seconds.
    draft = apply(draft, apply_audio, meta_type="SOUND", source="vid://" + vids[VOICE_NAME],
                  start_ms=0, duration_ms=VOICE_DURATION_MS, volume=1.0, layer=None)
    voice_segment = next(s["id"] for s in reversed(draft["segments"])
                         if s["type"] == "AUDIO" and s.get("attributes", {}).get("source") == "vid://" + vids[VOICE_NAME])
    draft = apply(draft, apply_audio, meta_type="MUSIC", source=MUSIC,
                  start_ms=0, duration_ms=90000, volume=0.16, layer=None)
    draft = apply(draft, apply_audio, meta_type="MUSIC", source=MUSIC,
                  start_ms=90000, duration_ms=43329, volume=0.16, layer=None)

    # Blur-wipe at each cut; add a quiet whoosh at every boundary.
    for left, right in zip(video_ids, video_ids[1:]):
        draft = apply(draft, apply_transition, source=TRANSITION,
                      from_segment_id=left, to_segment_id=right, duration_ms=350)
    clip_starts = [s["timeline"]["start.ms"] for s in draft["segments"]
                   if s["type"] == "VIDEO" and s.get("parent_id") == "draft:enfield-poltergeist"]
    for t in clip_starts[1:]:
        draft = apply(draft, apply_audio, meta_type="SOUND", source=WHOOSH,
                      start_ms=max(0, t - 350), duration_ms=850, volume=0.08, layer=None)
    # Quiet wooden knocks/creaks underline the cabinet movement and archive beats.
    for t in (24500, 51400, 86100, 114000):
        draft = apply(draft, apply_audio, meta_type="SOUND", source=KNOCK,
                      start_ms=t, duration_ms=800, volume=0.10, layer=None)
    for t in (15700, 67500, 101000):
        draft = apply(draft, apply_audio, meta_type="SOUND", source=CREAK,
                      start_ms=t, duration_ms=1800, volume=0.08, layer=None)

    draft = apply(draft, apply_text, content="LEMARI INI BERGERAK SENDIRI?!",
                  start_ms=0, duration_ms=2500,
                  text_style={"font": "vimo://7317175475195875841", "font_size": 8,
                              "alignment": 1, "text_color": "#FFFFFFFF"},
                  layout={"position_y": 0.72, "scale_x": 1, "scale_y": 1})

    # Word-level captions derived from the full recording's Whisper timestamps.
    utterances, srt_parts, low_conf = [], [], []
    cue = 1
    for segment in transcript["segments"]:
        for w in segment.get("words", []):
            if w.get("start") is None or w.get("end") is None:
                continue
            a, b = round(w["start"] * 1000), round(w["end"] * 1000)
            if b <= a:
                b = a + 40
            word = w["word"].strip()
            if not word:
                continue
            utterances.append({
                "text": word, "start_time": a, "end_time": b,
                "words": [{"text": word, "start_time": a, "end_time": b}],
            })
            srt_parts.append(f"{cue}\n{stamp(a)} --> {stamp(b)}\n{word}\n")
            cue += 1
            if w.get("probability", 1) < 0.45:
                low_conf.append((word, w.get("probability", 0), round(w["start"], 2)))
    cap = apply_captions(draft, [{"vid": vids[VOICE_NAME], "utterances": utterances}],
        bindings={vids[VOICE_NAME]: [voice_segment]},
        text_style={"font": "vimo://7317175475195875841", "font_size": 6,
                    "alignment": 1, "text_color": "#FFFFFFFF"},
        layout={"position_y": -0.72, "scale_x": 1, "scale_y": 1})
    warnings.extend(cap.get("warnings", []))
    draft = cap["draft"]

    (BASE / "enfield_poltergeist_aligned_whisper.srt").write_text("\n".join(srt_parts), encoding="utf-8")
    old_srt = (BASE / "enfield_poltergeist_kata_per_kata-v2.srt").read_text(encoding="utf-8-sig")
    old_tokens = normalized_tokens(" ".join(re.findall(r"-->[^\n]*\n(.*?)(?=\n\s*\n|\Z)", old_srt, re.S)))
    new_tokens = normalized_tokens(" ".join(u["text"] for u in utterances))
    sm = SequenceMatcher(a=old_tokens, b=new_tokens, autojunk=False)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            diffs.append(f"- SRT lama: {' '.join(old_tokens[i1:i2]) or '(kosong)'}; Whisper: {' '.join(new_tokens[j1:j2]) or '(kosong)'}")
    notes = [
        "# Listen check — Enfield Poltergeist",
        "",
        f"- VO: {transcript['duration']:.2f} detik; Whisper: {len(utterances)} cue kata.",
        "- SRT lama dan render dirancang untuk 82 detik; VO yang diberikan berdurasi 133.33 detik. Draft memakai VO penuh, dan beberapa shot diulang dengan pacing sedikit diperlambat.",
        "- Timing Whisper dibuat otomatis. Dengarkan ulang sebelum publikasi; ini bukan verifikasi manual.",
        "- Baris yang berbeda dari SRT lama setelah normalisasi:",
    ] + (diffs[:40] or ["- Tidak ada perbedaan token setelah normalisasi."])
    notes += ["", "- Kata berkeyakinan Whisper rendah (<0.45):"]
    notes += [f"  - {word} (~{sec:.2f}s; confidence {prob:.2f})" for word, prob, sec in low_conf[:50]] or ["  - Tidak ada yang melewati ambang ini."]
    (BASE / "LISTEN_CHECK_enfield.md").write_text("\n".join(notes) + "\n", encoding="utf-8")

    result = restore(draft).check()
    output = {"draft": draft, "check_result": result, "warnings": warnings,
              "video_count": len(video_ids), "caption_count": len(utterances),
              "timeline_ms": playhead, "voice_vid": vids[VOICE_NAME]}
    (TMP / "builder_output.json").write_text(json.dumps(output, ensure_ascii=False), encoding="utf-8")
    if not result.get("valid"):
        raise RuntimeError("Structural validation failed: " + json.dumps(result, ensure_ascii=False))
    print(json.dumps({"valid": True, "segments": len(draft["segments"]),
                      "video_count": len(video_ids), "caption_count": len(utterances),
                      "timeline_ms": playhead, "warnings": warnings}, ensure_ascii=False))


if __name__ == "__main__":
    main()
