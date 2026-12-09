"""
Gemini Client Helper for 3D Educational Animation Pipeline.
Handles API key resolution from environment, CLI flags, or .env file.
"""
from pathlib import Path
import os
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_dotenv(env_path: Path = None):
    """Simple .env loader without external dependencies."""
    if env_path is None:
        env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    try:
        content = env_path.read_text(encoding="utf-8")
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip("'\"")
            if key and key not in os.environ:
                os.environ[key] = val
    except Exception as e:
        print(f"[Gemini Helper] Warning reading .env: {e}", file=sys.stderr)


def get_api_key(cli_key: str = None) -> str:
    """Resolve Gemini API key in order of priority: CLI flag -> Environment -> .env file."""
    if cli_key and cli_key.strip():
        return cli_key.strip()

    load_dotenv()

    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if key and key.strip():
        return key.strip()

    return ""


def get_gemini_client(cli_key: str = None):
    """
    Returns an initialized google.genai Client.
    Raises RuntimeError with helpful setup instructions if no API key is found.
    """
    try:
        from google import genai
    except ImportError:
        raise RuntimeError(
            "The `google-genai` SDK is not installed.\n"
            "Install it using:\n"
            "    pip install google-genai"
        )

    api_key = get_api_key(cli_key)
    if not api_key:
        raise RuntimeError(
            "\n"
            "====================================================================\n"
            " [Gemini API] API Key Not Found!\n"
            "====================================================================\n"
            " To use the Gemini API features in this project, provide your key via:\n\n"
            " 1. Environment variable (PowerShell):\n"
            "    $env:GEMINI_API_KEY = \"AIzaSy...\"\n\n"
            " 2. A `.env` file in the project root (D:\\Anim\\.env):\n"
            "    GEMINI_API_KEY=AIzaSy...\n\n"
            " 3. Pass via CLI flag:\n"
            "    python scripts/gemini_studio.py ... --api-key AIzaSy...\n\n"
            " You can get a free Gemini API key at: https://aistudio.google.com/app/apikey\n"
            "===================================================================="
        )

    return genai.Client(api_key=api_key)


def check_auth(cli_key: str = None) -> dict:
    """Diagnose API key status and return masked summary."""
    load_dotenv()
    api_key = get_api_key(cli_key)
    if not api_key:
        return {"configured": False, "source": None, "masked": None}

    masked = api_key[:6] + "..." + api_key[-4:] if len(api_key) > 10 else "***"
    source = "cli" if cli_key else ("environment" if "GEMINI_API_KEY" in os.environ else ".env")
    return {"configured": True, "source": source, "masked": masked}
