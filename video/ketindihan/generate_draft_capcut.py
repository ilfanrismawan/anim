#!/usr/bin/env python3
"""
Headless CapCut Draft Builder (v6) untuk proyek Ketindihan.
Menggunakan data alignment kata-per-kata resmi dari word_captions.json (serta fallback whisper_words_raw.json),
menyusun track lengkap di draft_content.json & draft_meta_info.json untuk CapCut Desktop:
1. Main_Video (S01.mp4 - S20.mp4) + transisi lintas-segmen (overlap)
2. Voice_Over (voice over ketindihan.mp3)
3. SFX_Transition (whoosh) & SFX_Mood (heartbeat, bass_drop)
4. BGM_Ducking (ambient drone + volume ducking otomatis saat VO aktif)
5. Word_Captions (setiap kata dari word_captions.json dengan start/end presisi)
"""

import json
import math
import os
import pathlib
import random
import struct
import uuid
import wave

PROJECT_ROOT = pathlib.Path(r"D:\Anim\video\ketindihan")
SHOT_PLAN_PATH = PROJECT_ROOT / "shot_plan.json"
RENDERS_DIR = PROJECT_ROOT / "renders" / "final"
VO_FILE = PROJECT_ROOT / "voice over ketindihan.mp3"

AUTO_AUDIO_DIR = PROJECT_ROOT / "postproduction" / "auto_audio"
SFX_DIR = AUTO_AUDIO_DIR / "sfx"
BGM_FILE = AUTO_AUDIO_DIR / "ambient_ketindihan_bgm.wav"
EXPORT_SRT_FILE = PROJECT_ROOT / "postproduction" / "capcut_handoff" / "word_captions.srt"

BGM_BASE_VOLUME = 0.25
BGM_DUCKED_VOLUME = 0.06
SFX_VOLUME = 0.70
TRANSITION_SEC = 0.30

CAPCUT_DRAFTS_DIR = pathlib.Path(
    os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft")
)
DRAFT_NAME = "Ketindihan_Auto_Draft"


def sec_to_us(seconds: float) -> int:
    return int(round(float(seconds) * 1_000_000))


def format_srt_time(us: int) -> str:
    ms = max(0, us // 1000)
    hours = ms // 3_600_000
    rem = ms % 3_600_000
    minutes = rem // 60_000
    rem %= 60_000
    seconds = rem // 1000
    millis = rem % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def write_wav(path: pathlib.Path, samples: list[float], sample_rate: int = 44100):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        raw = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            raw.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(raw))


def ensure_local_audio_assets(total_sec: float):
    sr = 44100
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    whoosh_path = SFX_DIR / "whoosh.wav"
    if not whoosh_path.is_file() or whoosh_path.stat().st_size == 0:
        dur = 0.45
        n = int(sr * dur)
        rng = random.Random(42)
        lp = 0.0
        samples = []
        for i in range(n):
            t = i / sr
            env = math.sin(math.pi * (t / dur)) ** 1.6
            noise = rng.uniform(-1.0, 1.0)
            alpha = 0.04 + 0.18 * math.sin(math.pi * (t / dur))
            lp = lp + alpha * (noise - lp)
            samples.append(lp * env * 0.75)
        write_wav(whoosh_path, samples, sr)

    hb_path = SFX_DIR / "heartbeat.wav"
    if not hb_path.is_file() or hb_path.stat().st_size == 0:
        dur = 0.85
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            p1 = math.exp(-((t - 0.12) ** 2) / (2 * 0.025 ** 2)) * math.sin(2 * math.pi * 58 * t)
            p2 = 0.75 * math.exp(-((t - 0.34) ** 2) / (2 * 0.022 ** 2)) * math.sin(2 * math.pi * 64 * t)
            samples.append((p1 + p2) * 0.85)
        write_wav(hb_path, samples, sr)

    drop_path = SFX_DIR / "bass_drop.wav"
    if not drop_path.is_file() or drop_path.stat().st_size == 0:
        dur = 1.20
        n = int(sr * dur)
        samples = []
        phase = 0.0
        for i in range(n):
            t = i / sr
            freq = 115.0 * ((32.0 / 115.0) ** (t / dur))
            phase += 2 * math.pi * freq / sr
            env = math.exp(-t * 2.4) * min(1.0, t / 0.02)
            samples.append(math.sin(phase) * env * 0.9)
        write_wav(drop_path, samples, sr)

    if not BGM_FILE.is_file() or BGM_FILE.stat().st_size == 0:
        dur = max(15.0, min(total_sec + 2.0, 120.0))
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            fade_in = min(1.0, t / 1.5)
            fade_out = min(1.0, (dur - t) / 1.5)
            lfo = 0.65 + 0.35 * math.sin(2 * math.pi * 0.15 * t)
            d1 = math.sin(2 * math.pi * 55.0 * t)
            d2 = 0.5 * math.sin(2 * math.pi * 82.41 * t + 0.4)
            d3 = 0.25 * math.sin(2 * math.pi * 110.0 * t + 1.1)
            samples.append((d1 + d2 + d3) * 0.22 * lfo * fade_in * fade_out)
        write_wav(BGM_FILE, samples, sr)

    return {
        "whoosh": (whoosh_path, 0.45),
        "heartbeat": (hb_path, 0.85),
        "bass_drop": (drop_path, 1.20),
    }


def load_word_captions() -> tuple[list[tuple[int, int, str]], float]:
    """
    Memuat caption kata-per-kata dari word_captions.json (prioritas utama) atau whisper_words_raw.json.
    Mengembalikan (daftar_kata_us, durasi_vo_detik).
    """
    json_candidates = [
        PROJECT_ROOT / "word_captions.json",
        PROJECT_ROOT / "postproduction" / "vo_alignment" / "word_captions.json",
        PROJECT_ROOT / "postproduction" / "capcut_handoff" / "word_captions.json",
    ]
    for jp in json_candidates:
        if jp.is_file() and jp.stat().st_size > 0:
            data = json.loads(jp.read_text(encoding="utf-8"))
            words = data.get("words") if isinstance(data, dict) else []
            items = []
            for w in words:
                txt = str(w.get("text") or w.get("word") or "").strip()
                if not txt:
                    continue
                s_us = sec_to_us(w.get("start", 0.0))
                e_us = sec_to_us(w.get("end", float(w.get("start", 0.0)) + 0.2))
                dur_us = max(100_000, e_us - s_us)
                items.append((s_us, dur_us, txt))
            if items:
                vo_dur = float(data.get("duration", 80.77)) if isinstance(data, dict) else 80.77
                print(f"[CAPTION] Memuat {len(items)} kata dari {jp}")
                return items, vo_dur

    raw_candidates = [
        PROJECT_ROOT / "whisper_words_raw.json",
        PROJECT_ROOT / "postproduction" / "vo_alignment" / "whisper_words_raw.json",
    ]
    for rp in raw_candidates:
        if rp.is_file() and rp.stat().st_size > 0:
            data = json.loads(rp.read_text(encoding="utf-8"))
            items = []
            for seg in data.get("segments", []):
                for w in seg.get("words", []):
                    txt = str(w.get("word") or "").strip()
                    if not txt:
                        continue
                    s_us = sec_to_us(w.get("start", 0.0))
                    e_us = sec_to_us(w.get("end", float(w.get("start", 0.0)) + 0.2))
                    dur_us = max(100_000, e_us - s_us)
                    items.append((s_us, dur_us, txt))
            if items:
                vo_dur = float(data.get("duration", 80.77))
                print(f"[CAPTION] Memuat {len(items)} kata dari {rp}")
                return items, vo_dur

    return [], 80.77


def export_word_srt(word_items: list[tuple[int, int, str]], out_srt: pathlib.Path):
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for idx, (s_us, d_us, word) in enumerate(word_items, start=1):
        lines.append(str(idx))
        lines.append(f"{format_srt_time(s_us)} --> {format_srt_time(s_us + d_us)}")
        lines.append(word)
        lines.append("")
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def main():
    if not SHOT_PLAN_PATH.is_file():
        raise FileNotFoundError(f"shot_plan.json tidak ditemukan di {SHOT_PLAN_PATH}")

    CAPCUT_DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    plan = json.loads(SHOT_PLAN_PATH.read_text(encoding="utf-8"))
    fps = int(plan.get("fps", 60))
    shots = plan.get("shots", [])

    word_captions, vo_dur_sec = load_word_captions()
    if word_captions:
        export_word_srt(word_captions, EXPORT_SRT_FILE)
        print(f"[SRT] Diekspor {len(word_captions)} kata ke {EXPORT_SRT_FILE}")

    est_total_sec = max(vo_dur_sec, 10.0)
    sfx_bank = ensure_local_audio_assets(est_total_sec)

    draft_dir = CAPCUT_DRAFTS_DIR / DRAFT_NAME
    draft_dir.mkdir(parents=True, exist_ok=True)

    videos_mat = []
    audios_mat = []
    texts_mat = []
    transitions_mat = []

    video_segments = []
    vo_segments = []
    sfx_trans_segments = []
    sfx_mood_segments = []
    bgm_segments = []
    text_segments = []

    sfx_mat_ids = {}
    for key, (wav_path, dur_s) in sfx_bank.items():
        mid = str(uuid.uuid4())
        sfx_mat_ids[key] = (mid, sec_to_us(dur_s))
        audios_mat.append({
            "id": mid,
            "path": str(wav_path),
            "type": "sound",
            "duration": sec_to_us(dur_s),
            "name": wav_path.name,
        })

    trans_us = sec_to_us(TRANSITION_SEC)
    current_start_us = 0
    added_clips = 0

    for idx, shot in enumerate(shots):
        sid = str(shot["id"])
        clip_path = RENDERS_DIR / f"{sid}.mp4"
        dur_frames = int(shot.get("end_frame", 1)) - int(shot.get("start_frame", 1)) + 1
        dur_us = sec_to_us(dur_frames / fps)

        if not clip_path.is_file() or clip_path.stat().st_size == 0:
            print(f"[SKIP] Klip belum tersedia: {clip_path}")
            current_start_us += dur_us
            continue

        mat_id = str(uuid.uuid4())
        seg_id = str(uuid.uuid4())

        overlap_us = trans_us if (added_clips > 0 and dur_us > trans_us * 3) else 0
        seg_start_us = max(0, current_start_us - overlap_us)

        videos_mat.append({
            "id": mat_id,
            "path": str(clip_path),
            "type": "video",
            "duration": dur_us,
            "width": 1080,
            "height": 1920,
            "material_name": f"{sid}.mp4",
        })

        extra_refs = []
        if overlap_us > 0:
            tr_id = str(uuid.uuid4())
            transitions_mat.append({
                "id": tr_id,
                "name": "Mix",
                "type": "transition",
                "duration": trans_us,
                "is_overlap": True,
            })
            extra_refs.append(tr_id)

        video_segments.append({
            "id": seg_id,
            "material_id": mat_id,
            "target_timerange": {"start": seg_start_us, "duration": dur_us},
            "source_timerange": {"start": 0, "duration": dur_us},
            "extra_material_refs": extra_refs,
            "volume": 1.0,
        })

        if added_clips > 0:
            w_mid, w_dur_us = sfx_mat_ids["whoosh"]
            sfx_trans_segments.append({
                "id": str(uuid.uuid4()),
                "material_id": w_mid,
                "target_timerange": {"start": seg_start_us, "duration": min(w_dur_us, dur_us)},
                "source_timerange": {"start": 0, "duration": min(w_dur_us, dur_us)},
                "volume": SFX_VOLUME,
            })

        if idx in (6, 10, 14, 17):
            m_mid, m_dur_us = sfx_mat_ids["bass_drop"]
        elif idx in (1, 3, 8, 12, 16, 18):
            m_mid, m_dur_us = sfx_mat_ids["heartbeat"]
        else:
            m_mid = None

        if m_mid:
            sfx_mood_segments.append({
                "id": str(uuid.uuid4()),
                "material_id": m_mid,
                "target_timerange": {"start": seg_start_us, "duration": min(m_dur_us, dur_us)},
                "source_timerange": {"start": 0, "duration": min(m_dur_us, dur_us)},
                "volume": SFX_VOLUME,
            })

        current_start_us = seg_start_us + dur_us
        added_clips += 1

    vo_duration_us = sec_to_us(vo_dur_sec)
    if VO_FILE.is_file() and VO_FILE.stat().st_size > 0:
        vo_mat_id = str(uuid.uuid4())
        audios_mat.append({
            "id": vo_mat_id,
            "path": str(VO_FILE),
            "type": "extract_music",
            "duration": vo_duration_us,
            "name": VO_FILE.name,
        })
        vo_segments.append({
            "id": str(uuid.uuid4()),
            "material_id": vo_mat_id,
            "target_timerange": {"start": 0, "duration": vo_duration_us},
            "source_timerange": {"start": 0, "duration": vo_duration_us},
            "volume": 1.0,
        })

    for s_us, d_us, word in word_captions:
        t_mat_id = str(uuid.uuid4())
        texts_mat.append({
            "id": t_mat_id,
            "content": json.dumps({"text": word}, ensure_ascii=False),
            "type": "text",
            "text_color": "#FFFF33",
            "font_size": 11.0,
        })
        text_segments.append({
            "id": str(uuid.uuid4()),
            "material_id": t_mat_id,
            "target_timerange": {"start": s_us, "duration": d_us},
            "source_timerange": {"start": 0, "duration": d_us},
            "clip": {
                "transform": {"x": 0.0, "y": -0.45},
                "scale": {"x": 1.0, "y": 1.0},
                "rotation": 0.0,
            },
        })

    total_duration_us = max(current_start_us, vo_duration_us, 1_000_000)
    if BGM_FILE.is_file() and BGM_FILE.stat().st_size > 0:
        bgm_mat_id = str(uuid.uuid4())
        bgm_dur_us = sec_to_us(est_total_sec)
        audios_mat.append({
            "id": bgm_mat_id,
            "path": str(BGM_FILE),
            "type": "music",
            "duration": bgm_dur_us,
            "name": BGM_FILE.name,
        })
        step_us = sec_to_us(0.5)
        cursor = 0
        src_cursor = 0
        while cursor < total_duration_us:
            if src_cursor >= bgm_dur_us:
                src_cursor = 0
            chunk = min(step_us, total_duration_us - cursor, bgm_dur_us - src_cursor)
            mid = cursor + chunk // 2
            active_speech = any(s <= mid <= (s + d) for s, d, _ in word_captions)
            vol = BGM_DUCKED_VOLUME if active_speech else BGM_BASE_VOLUME
            bgm_segments.append({
                "id": str(uuid.uuid4()),
                "material_id": bgm_mat_id,
                "target_timerange": {"start": cursor, "duration": chunk},
                "source_timerange": {"start": src_cursor, "duration": chunk},
                "volume": vol,
            })
            cursor += chunk
            src_cursor += chunk

    tracks = [
        {"id": str(uuid.uuid4()), "type": "video", "name": "Main_Video", "segments": video_segments},
        {"id": str(uuid.uuid4()), "type": "audio", "name": "Voice_Over", "segments": vo_segments},
        {"id": str(uuid.uuid4()), "type": "audio", "name": "SFX_Transition", "segments": sfx_trans_segments},
        {"id": str(uuid.uuid4()), "type": "audio", "name": "SFX_Mood", "segments": sfx_mood_segments},
        {"id": str(uuid.uuid4()), "type": "audio", "name": "BGM_Ducking", "segments": bgm_segments},
        {"id": str(uuid.uuid4()), "type": "text", "name": "Word_Captions", "segments": text_segments},
    ]

    draft_id = str(uuid.uuid4())
    draft_content = {
        "id": draft_id,
        "name": DRAFT_NAME,
        "fps": fps,
        "duration": total_duration_us,
        "canvas_config": {"width": 1080, "height": 1920, "ratio": "9:16"},
        "materials": {
            "videos": videos_mat,
            "audios": audios_mat,
            "texts": texts_mat,
            "transitions": transitions_mat,
        },
        "tracks": tracks,
    }

    draft_meta = {
        "draft_id": draft_id,
        "draft_name": DRAFT_NAME,
        "draft_fold_path": str(draft_dir),
        "draft_root_path": str(CAPCUT_DRAFTS_DIR),
        "tm_duration": total_duration_us,
        "draft_materials": [],
    }

    (draft_dir / "draft_content.json").write_text(
        json.dumps(draft_content, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (draft_dir / "draft_meta_info.json").write_text(
        json.dumps(draft_meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"[SELESAI] Draft '{DRAFT_NAME}' diperbarui di: {draft_dir}")
    print(
        f"Klip: {added_clips} | Transisi: {len(transitions_mat)} | "
        f"SFX Transisi: {len(sfx_trans_segments)} | SFX Mood: {len(sfx_mood_segments)} | "
        f"BGM slices: {len(bgm_segments)} | Kata Caption: {len(text_segments)}"
    )


if __name__ == "__main__":
    main()