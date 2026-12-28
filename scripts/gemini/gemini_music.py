"""
Gemini Lyria Music Generator for D:/Anim.
Generates instrumental BGM tracks using Lyria (lyria-4 / lyria-3.5) via the Interactions API.
"""

from __future__ import annotations

import argparse
import base64
import sys
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.gemini.client_helper import get_gemini_client


def generate_bgm(
    prompt: str,
    output_path: Path,
    model_name: str = "lyria-4",
    cli_key: Optional[str] = None,
) -> Path:
    """
    Generate background music from a text prompt using Gemini Lyria via Interactions API.
    """
    client = get_gemini_client(cli_key)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    interaction = client.interactions.create(
        model=model_name,
        input=prompt,
    )

    generated_audio = getattr(interaction, "output_audio", None)
    if not generated_audio or not getattr(generated_audio, "data", None):
        raise RuntimeError(
            f"No audio returned from model '{model_name}' (status={getattr(interaction, 'status', 'unknown')})."
        )

    raw_data = generated_audio.data
    audio_bytes = base64.b64decode(raw_data) if isinstance(raw_data, str) else raw_data
    output_path.write_bytes(audio_bytes)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate BGM with Gemini Lyria.")
    parser.add_argument("--prompt", required=True, help="Music generation prompt.")
    parser.add_argument("--out", default="audio/bgm.mp3", help="Output audio file path.")
    parser.add_argument("--model", default="lyria-4", help="Lyria model ID (default: lyria-4).")
    parser.add_argument("--api-key", default=None, help="Optional Gemini API key override.")
    args = parser.parse_args()

    out = generate_bgm(
        prompt=args.prompt,
        output_path=Path(args.out),
        model_name=args.model,
        cli_key=args.api_key,
    )
    print(f"Saved BGM to: {out}")


if __name__ == "__main__":
    main()
