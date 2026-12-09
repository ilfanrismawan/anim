"""
Gemini Multimodal Audio Transcriber & CapCut Word Aligner.
Uses Gemini's native multimodal audio understanding to:
1. Accurately transcribe Indonesian voiceover containing Sundanese slang & technical jargon
2. Align word-by-word timestamps (start_ms, end_ms) against the user's approved script
3. Export directly to CapCut draft format (word_caption_resources.json) and standard SRT.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
import json
import re

from .client_helper import get_gemini_client

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def format_srt_time(ms: int) -> str:
    """Format milliseconds into SRT timestamp format: HH:MM:SS,mmm"""
    hours = ms // 3600000
    minutes = (ms % 3600000) // 60000
    seconds = (ms % 60000) // 1000
    millis = ms % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def transcribe_and_align_audio(
    audio_path: Path,
    script_path: Optional[Path] = None,
    model_name: str = "gemini-4-hydrogen",
    cli_key: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Transcribes audio and extracts word timestamps using Gemini API.
    """
    client = get_gemini_client(cli_key)
    from google.genai import types

    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Determine mime type
    suffix = audio_path.suffix.lower()
    mime_type = "audio/mp3" if suffix in [".mp3"] else "audio/wav"

    audio_bytes = audio_path.read_bytes()
    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)

    script_text = ""
    if script_path and Path(script_path).exists():
        script_text = Path(script_path).read_text(encoding="utf-8").strip()

    prompt = (
        "Transcribe the attached audio recording with precise word-level start and end timestamps in milliseconds.\n"
        "Language: Indonesian with possible Sundanese colloquial phrases (e.g. 'poé', 'téh', 'éta', 'ieu', 'saria', 'innammaa syududu', 'keprok atuh').\n"
    )
    if script_text:
        prompt += f"\nHere is the authoritative user script for reference to ensure exact spelling:\n\"\"\"\n{script_text}\n\"\"\"\n"

    prompt += (
        "\nReturn strict JSON with this exact schema:\n"
        "{\n"
        '  "language": "id",\n'
        '  "total_duration_ms": int,\n'
        '  "words": [\n'
        '    {"word": str, "start_ms": int, "end_ms": int, "confidence": float}\n'
        "  ]\n"
        "}\n"
        "Ensure every word has end_ms > start_ms, and words are sorted chronologically."
    )

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        temperature=0.2,
    )

    response = client.models.generate_content(
        model=model_name,
        contents=[audio_part, prompt],
        config=config,
    )

    raw_json = json.loads(response.text)
    return raw_json


def export_capcut_caption_resources(alignment_data: Dict[str, Any], output_path: Path, vid_placeholder: str = "vo_track_01"):
    """
    Export words into the CapCut stdraft format expected by 11_prepare_capcut.py
    """
    words = alignment_data.get("words", [])
    utterances = []
    for w in words:
        start = int(w.get("start_ms", 0))
        end = int(w.get("end_ms", start + 300))
        text = str(w.get("word", "")).strip()
        if not text:
            continue
        utterances.append({
            "start_time": start,
            "end_time": end,
            "text": text,
            "words": [{"start_time": start, "end_time": end, "text": text}],
        })

    caption_resource = [
        {
            "vid": vid_placeholder,
            "utterances": utterances,
        }
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(caption_resource, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path


def export_word_srt(alignment_data: Dict[str, Any], output_path: Path):
    """
    Export word-by-word subtitles as standard SubRip .srt file.
    """
    words = alignment_data.get("words", [])
    lines = []
    idx = 1
    for w in words:
        start = int(w.get("start_ms", 0))
        end = int(w.get("end_ms", start + 300))
        text = str(w.get("word", "")).strip()
        if not text:
            continue
        lines.append(f"{idx}\n{format_srt_time(start)} --> {format_srt_time(end)}\n{text}\n")
        idx += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def mock_align_script(script_text: str, total_duration_seconds: float = 54.0) -> Dict[str, Any]:
    """
    Simulated alignment for offline testing or dry-runs without API keys.
    """
    tokens = [w for w in re.split(r"\s+", script_text.strip()) if w]
    if not tokens:
        tokens = ["Kamera", "iPhone", "bisa", "rusak", "karena", "getaran", "motor."]

    total_ms = int(total_duration_seconds * 1000)
    ms_per_word = max(180, total_ms // (len(tokens) + 1))

    words = []
    curr = 120
    for w in tokens:
        word_clean = re.sub(r"[^\w\'-]+", "", w)
        if not word_clean:
            word_clean = w
        duration = int(ms_per_word * (0.8 + 0.4 * min(len(word_clean) / 6.0, 1.5)))
        end = curr + duration
        words.append({
            "word": word_clean,
            "start_ms": curr,
            "end_ms": end,
            "confidence": 0.98,
        })
        curr = end + 40  # 40ms inter-word gap

    return {
        "language": "id",
        "total_duration_ms": words[-1]["end_ms"] + 500,
        "words": words,
    }
