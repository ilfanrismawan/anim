"""
Gemini Studio package for 3D Educational Explainer Animation Pipeline.
"""

from .client_helper import get_gemini_client, check_auth, get_api_key
from .gemini_director import create_director_plan, export_storyboard_timing_json, create_mock_plan
from .gemini_audio_aligner import transcribe_and_align_audio, export_capcut_caption_resources, export_word_srt, mock_align_script
from .gemini_visual_qa import audit_render_frame, mock_audit_frame
from .gemini_tts import generate_voiceover_tts, create_mock_wav

__all__ = [
    "get_gemini_client",
    "check_auth",
    "get_api_key",
    "create_director_plan",
    "export_storyboard_timing_json",
    "create_mock_plan",
    "transcribe_and_align_audio",
    "export_capcut_caption_resources",
    "export_word_srt",
    "mock_align_script",
    "audit_render_frame",
    "mock_audit_frame",
    "generate_voiceover_tts",
    "create_mock_wav",
]
