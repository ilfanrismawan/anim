"""
Gemini Expressive Text-to-Speech (TTS) Voiceover Prototyper.
Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) to rapidly synthesize
voiceover narration from scripts into 24 kHz WAV audio.
"""

from pathlib import Path
from typing import Optional
import base64
import wave
import struct

from .client_helper import get_gemini_client

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_voiceover_tts(
    script_text: str,
    output_wav_path: Path,
    voice_name: str = "Kore",
    model_name: str = "gemini-3.8-flash-tts",
    cli_key: Optional[str] = None,
) -> Path:
    """
    Synthesize speech audio from script text using Gemini TTS.
    """
    client = get_gemini_client(cli_key)
    from google.genai import types

    output_wav_path = Path(output_wav_path)
    output_wav_path.parent.mkdir(parents=True, exist_ok=True)

    vc = types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name))
    sc = types.SpeechConfig(voice_config=vc)
    config = types.GenerateContentConfig(response_modalities=["AUDIO"], speech_config=sc)

    response = client.models.generate_content(
        model=model_name,
        contents=script_text,
        config=config,
    )

    audio_bytes = None
    if response.candidates:
        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.data:
                audio_bytes = part.inline_data.data
                break

    if not audio_bytes:
        raise RuntimeError("No audio data returned from Gemini TTS model.")

    output_wav_path.write_bytes(audio_bytes)
    return output_wav_path


def create_mock_wav(output_wav_path: Path, duration_seconds: float = 3.0, sample_rate: int = 24000) -> Path:
    """
    Create a lightweight synthetic silent WAV file for testing pipeline without API key.
    """
    output_wav_path = Path(output_wav_path)
    output_wav_path.parent.mkdir(parents=True, exist_ok=True)

    total_samples = int(duration_seconds * sample_rate)
    with wave.open(str(output_wav_path), "wb") as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        # Write silence
        data = struct.pack(f"<{total_samples}h", *([0] * total_samples))
        wav_file.writeframes(data)

    return output_wav_path
