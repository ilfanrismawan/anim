# Gemini 3D Explainer Studio (`scripts/gemini/`)

An integrated Gemini API toolkit built specifically for the **3D Educational Animation Pipeline** (`d:\Anim`), integrating **Blender 3D (`bpy`)** and **CapCut Pro** with Google's frontier Gemini models.

---

## 🌟 Key Features

### 1. 🎬 AI 3D Director & Virtual Cinematographer (`gemini_director.py`)
- **Model**: `gemini-4-hydrogen` (Interactions API / Structured Output)
- **Input**: Topic title (e.g., *"Kenapa Holder Motor Bisa Merusak Kamera iPhone"*, *"Cara Kerja MagSafe Wireless Charging"*) or draft script.
- **Output**:
  - Fact-checked hardware mechanism analysis & everyday physical analogies.
  - Plain Indonesian voiceover script (engaging ~7-year-old friendly style: *"kalau kamu bikin X sendiri"*, with signature hooks like `INNAMMAA SYUDUDUU!!` and `KEPROK ATUHH!!`).
  - 12–20 Virtual Cinematography shots (microscopic fly-through, exploded views, bullet-time orbits, signal-follow, inside-object POV).
  - Contiguous 30 fps frame assignments directly formatted for Blender scene assembly (`09_assemble_scene.py`).

### 2. 🎙 Multimodal Audio Aligner & CapCut Subtitle Generator (`gemini_audio_aligner.py`)
- **Model**: `gemini-4-hydrogen` / `gemini-3.5-transcribe`
- **Replaces**: Fragile and slow local CPU Whisper forced alignment (`wireless_story_transcribe.py`).
- Accurately recognizes Indonesian spoken narration, mixed colloquialisms (Sunda/Indo), and technical terms (`OIS`, `kopling kapasitif`, `gyroscope`, `voice coil motor`).
- Emits:
  - Exact word timestamps (`start_ms`, `end_ms`).
  - CapCut stdraft caption resources (`word_caption_resources.json` compatible with `11_prepare_capcut.py`).
  - Standard word-by-word SubRip `.srt` file.

### 3. 👁 9:16 Mobile Safe Zone & Visual Quality Inspector (`gemini_visual_qa.py`)
- **Model**: `gemini-4-hydrogen` (Multimodal Vision)
- **Input**: Rendered PNG/JPEG preview frames from Blender (`previews/` or `renders/`).
- **Audit Criteria**:
  - **TikTok/Reels Safe Zone**: Detects if critical 3D mechanisms are occluded by mobile UI overlays (top 300px header, bottom 450px caption/sound marquee, right 120px action buttons).
  - **Mechanism Legibility**: Assesses depth of field, metallic shader reflections, and cutaway clarity.
  - Returns a 1–10 quality score, pass/fail verdict, and actionable Blender camera/lighting corrections.

### 4. 🔊 Rapid Voiceover Prototyper (`gemini_tts.py`)
- **Model**: `gemini-3.8-flash-tts`
- Quickly synthesizes clean 24 kHz WAV narration from any `naskah.txt` file using expressive prebuilt voices (`Kore`, `Puck`, `Charon`, `Fenrir`, `Aoede`), letting you test 30 fps timing before human voiceover recording.

---

## 🚀 Quick Start CLI (`gemini_studio.py`)

Run diagnostics to check your environment:
```powershell
python scripts/gemini_studio.py doctor
```

### 1. Generate 3D Script & Shot Plan
```powershell
# Online with Gemini 4:
python scripts/gemini_studio.py plan --topic "Kenapa Holder Motor Bisa Merusak Kamera iPhone" --duration 60 --fps 30

# Offline dry-run:
python scripts/gemini_studio.py plan --topic "Kenapa Holder Motor Bisa Merusak Kamera iPhone" --mock
```

### 2. Align Voiceover to Word-by-Word Subtitles & CapCut
```powershell
python scripts/gemini_studio.py align `
  --audio "Voice Over Holder Motor Bisa Merusak Kamera iPhone.mp3" `
  --script "naskah Kenapa Holder Motor Bisa Merusak Kamera iPhone.txt" `
  --out-srt "exports/word_subtitles.srt" `
  --out-capcut "reports/capcut_captions.json"
```

### 3. Audit Rendered Blender Frame
```powershell
python scripts/gemini_studio.py audit --image "previews/01_angle.png"
```

### 4. Prototype Voiceover Audio
```powershell
python scripts/gemini_studio.py tts `
  --script "naskah Kenapa Holder Motor Bisa Merusak Kamera iPhone.txt" `
  --voice Kore `
  --out "audio/preview_vo.wav"
```

---

## 🔑 Setup API Key

1. Get an API key from Google AI Studio: [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Choose one of the following methods:
   - **Environment variable (PowerShell)**:
     ```powershell
     $env:GEMINI_API_KEY = "AIzaSy..."
     ```
   - **Create a `.env` file** in `d:\Anim\.env`:
     ```env
     GEMINI_API_KEY=AIzaSy...
     ```
   - **Pass via CLI**:
     ```powershell
     python scripts/gemini_studio.py doctor --api-key "AIzaSy..."
     ```
