"""
Gemini AI 3D Director & Virtual Cinematography Storyboard Planner.
Uses Gemini 4 (gemini-4-hydrogen) with Pydantic structured output to turn
educational mechanism topics into:
1. Fact-checked physical mechanisms & everyday analogies
2. Plain Indonesian voiceover scripts (style: 'kalau kamu bikin X sendiri', ~7-year-old friendly)
3. 12-20 Virtual Cinematography shots (microscopic fly-through, exploded views, bullet-time, etc.)
4. Downstream JSON exports compatible with Blender 09_assemble_scene.py and CapCut Pro.
"""

from pathlib import Path
from typing import List, Optional
import json
import math
from pydantic import BaseModel, Field

from .client_helper import get_gemini_client

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class ShotPlanItem(BaseModel):
    index: int = Field(description="Sequential shot index starting from 1")
    name: str = Field(description="Shot identifier, e.g. SHOT_01_Hook, SHOT_02_ExplodedCutaway")
    start_frame: int = Field(description="Inclusive starting frame at 30 fps")
    end_frame: int = Field(description="Inclusive ending frame at 30 fps")
    duration_seconds: float = Field(description="Shot duration in seconds")
    shot_type: str = Field(
        description="Virtual cinematography technique: microscopic fly-through, exploded-view flight, "
        "inside-object POV, signal-follow camera, X-ray reveal, bullet-time orbit, multi-scale pullback, or macro hold"
    )
    focal_target: str = Field(description="The primary physical 3D component or mechanism in focus")
    camera_motion: str = Field(description="Specific camera trajectory, easing, and angle")
    visual_reveal: str = Field(description="What internal mechanism or physical behavior is uncovered in this shot")
    narration_segment: str = Field(description="Spoken Indonesian sentence for this shot")
    scientific_scope: str = Field(
        default="Conceptual educational visualization",
        description="Scientific scope note distinguishing conceptual visualization from proprietary manufacturing",
    )


class ExplainerProductionPlan(BaseModel):
    topic: str = Field(description="The educational topic title")
    physical_mechanism: str = Field(description="Accurate scientific and engineering mechanism explanation")
    grounded_facts: List[str] = Field(description="Key verified facts from hardware architecture or physics")
    simple_analogy: str = Field(description="Relatable real-world analogy suitable for a 7-year-old")
    full_script_indonesian: str = Field(
        description="Complete voiceover narration in plain Indonesian, engaging, conversational, and energetic"
    )
    fps: int = Field(default=30, description="Frames per second (30 fps)")
    total_frames: int = Field(default=1800, description="Total animation frames (1800 for 60 seconds)")
    duration_seconds: float = Field(default=60.0, description="Total duration in seconds")
    shots: List[ShotPlanItem] = Field(description="List of 12-20 cinematography shots")


SYSTEM_INSTRUCTION = """\
You are an expert Educational 3D Explainer Director specializing in mechanism-first 3D animations for TikTok/Reels/Shorts (9:16 vertical video).
You create content in the style of "video bongkar 3D" (teardown explainer):
- Audience: Natural Indonesian understandable by a ~7-year-old, conversational, engaging, minimal jargon.
- Tone: Starts with an intriguing hook question or everyday mystery, uses lively exclamation hooks (like 'INNAMMAA SYUDUDUU!!', 'KEPROK ATUHH!!'), uses a simple everyday physical analogy, and clearly shows cause and effect.
- Virtual Cinematography (v5): Do NOT use repetitive crane/orbit moves. Choose distinct virtual cinematography techniques across shots:
  * microscopic fly-through
  * exploded-view flight
  * inside-object POV
  * signal-follow camera
  * X-ray reveal
  * bullet-time / time-frozen orbit
  * multi-scale pullback
  * macro match cut
- Structure: 12 to 20 distinct shots for a 60-second video (1800 frames at 30 fps). Each shot must have a specific visual reveal, focal target, and precise camera trajectory.
- Output: Strict JSON matching the requested schema. Ensure frames are contiguous with no gaps (e.g. shot 1: 1-120, shot 2: 121-250, ..., final shot ends at 1800).
"""


def create_director_plan(
    topic: str,
    draft_script: Optional[str] = None,
    duration_seconds: int = 60,
    fps: int = 30,
    model_name: str = "gemini-4-hydrogen",
    cli_key: Optional[str] = None,
) -> ExplainerProductionPlan:
    """
    Generate an end-to-end 3D production plan using Gemini API.
    """
    client = get_gemini_client(cli_key)
    from google.genai import types

    total_frames = duration_seconds * fps

    prompt = f"""
Create a full 3D explainer production plan for the following topic:
Topic: "{topic}"
Target Duration: {duration_seconds} seconds ({total_frames} frames at {fps} fps).
Number of shots: 12 to 18 shots.
"""
    if draft_script:
        prompt += f"\nExisting user draft script to adapt and align:\n\"\"\"\n{draft_script}\n\"\"\"\n"

    prompt += (
        "\nRemember: All narration must be in natural Indonesian plain language, "
        "and every shot must define a clear virtual cinematography move and internal mechanism reveal."
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        response_schema=ExplainerProductionPlan,
        temperature=0.7,
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=config,
    )

    raw_text = response.text
    data = json.loads(raw_text)
    plan = ExplainerProductionPlan(**data)

    # Validate and normalize frame continuity
    current_frame = 1
    for i, shot in enumerate(plan.shots):
        shot.index = i + 1
        duration_frames = max(30, shot.end_frame - shot.start_frame + 1) if shot.end_frame > shot.start_frame else 90
        shot.start_frame = current_frame
        shot.end_frame = current_frame + duration_frames - 1
        shot.duration_seconds = round((shot.end_frame - shot.start_frame + 1) / fps, 3)
        current_frame = shot.end_frame + 1

    # Adjust final shot to hit exact total frames
    if plan.shots:
        plan.shots[-1].end_frame = total_frames
        plan.shots[-1].duration_seconds = round((plan.shots[-1].end_frame - plan.shots[-1].start_frame + 1) / fps, 3)
        plan.total_frames = total_frames
        plan.duration_seconds = duration_seconds
        plan.fps = fps

    return plan


def export_storyboard_timing_json(plan: ExplainerProductionPlan, output_path: Path):
    """
    Export plan in the exact schema expected by reports/09_storyboard_timing.json
    and Blender scripts (09_assemble_scene.py).
    """
    shots_data = []
    for s in plan.shots:
        shots_data.append(
            {
                "index": s.index,
                "name": s.name,
                "start": s.start_frame,
                "end": s.end_frame,
                "duration_seconds": s.duration_seconds,
                "narration_provisional_text": s.narration_segment,
                "camera_motion": f"{s.shot_type}: {s.camera_motion}",
                "focal_target": s.focal_target,
                "visual_reveal": s.visual_reveal,
                "scientific_scope": s.scientific_scope,
            }
        )

    out = {
        "topic": plan.topic,
        "fps": plan.fps,
        "frames": plan.total_frames,
        "duration_seconds": plan.duration_seconds,
        "timing_mode": "GEMINI_DIRECTOR_V5",
        "shots_count": len(plan.shots),
        "physical_mechanism": plan.physical_mechanism,
        "simple_analogy": plan.simple_analogy,
        "shots": shots_data,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path


def create_mock_plan(topic: str, duration_seconds: int = 60, fps: int = 30) -> ExplainerProductionPlan:
    """
    Offline fallback / dry-run plan generator that works without an API key
    for quick verification of the pipeline.
    """
    total_frames = duration_seconds * fps
    mock_shots = [
        ("SHOT_01_Hook", "everyday macro push", "Phone on motorcycle handlebar", "Handlebar mount clamping phone", "Kamera iPhone bisa rusak gara-gara dipasang di holder motor? INNAMMAA SYUDUDUU!!"),
        ("SHOT_02_HandlebarVibration", "inside-object POV", "Engine chassis & handlebar", "Vibration waves propagating up the fork", "Waktu motor jalan, getaran mesin merambat naik lewat rangka sampai ke stang."),
        ("SHOT_03_CutawayEntry", "exploded-view flight", "iPhone rear glass & chassis", "Rear glass separates revealing camera module", "Di dalam kamera iPhone, ternyata ada komponen super halus yang melayang."),
        ("SHOT_04_OISModuleOverview", "microscopic fly-through", "OIS voice coil motor & suspension springs", "Micro-springs and electromagnetic coils visible", "Namanya sistem OIS atau penstabil gambar optik."),
        ("SHOT_05_TrayAnalogy", "bullet-time orbit", "Stylized floating tray with water glass", "Tray sliding smoothly to counteract hand tremor", "Bayangkan kamu megang nampan berisi gelas, tanganmu goyang tapi nampan digeser biar air gak tumpah."),
        ("SHOT_06_GyroDetection", "signal-follow camera", "MEMS gyroscope sensor", "Electrical pulses emitted as gyro senses movement", "Sensor gyro mendeteksi goyangan tangan, lalu mengirim sinyal listrik ke magnet kecil."),
        ("SHOT_07_NormalStabilization", "macro match cut", "Floating lens shifting smoothly", "Smooth dampening of low-frequency hand wobble", "Lensa bergeser cepat ke arah berlawanan supaya fotomu tetap tajam dan jernih."),
        ("SHOT_08_EngineHarmonics", "X-ray reveal", "Motorcycle single-cylinder engine", "High-frequency vibration waves (100-500 Hz)", "Tapi getaran mesin motor bertenaga tinggi itu beda! Frekuensinya kencang dan berulang ribuan kali per menit."),
        ("SHOT_09_ResonanceImpact", "bullet-time orbit", "OIS suspension spring under stress", "Microscopic metal fatigue and wire flexing", "Getaran frekuensi tinggi ini bikin pegas penstabil beresonansi di luar batas kemampuannya."),
        ("SHOT_10_ComponentDamage", "microscopic fly-through", "Damaged suspension wire & cracked sensor guide", "Micro-crack appears on suspension bracket", "Lama-kelamaan, pegas halus ini bengkok atau kendor permanen."),
        ("SHOT_11_SymptomDemonstration", "front screen POV", "iPhone screen camera viewfinder", "Camera image shaking violently and unable to focus", "Akibatnya, kamera gak bisa fokus lagi, gambarnya bergelombang atau bergetar terus."),
        ("SHOT_12_DampingSolution", "exploded-view flight", "Anti-vibration dampener mount accessory", "Silicone rubber dampener absorbing high frequencies", "Makanya, kalau pasang holder di motor, wajib pakai mounting yang punya peredam getaran getar khusus."),
        ("SHOT_13_EverydayConclusion", "multi-scale pullback", "iPhone safely mounted on motorcycle", "Complete phone and happy rider ready to navigate", "Jadi bukan berarti gak boleh bawa iPhone, tapi lindungi kamera dari getaran ekstrem mesin! KEPROK ATUHH!!"),
    ]

    shot_items = []
    frames_per_shot = math.floor(total_frames / len(mock_shots))
    curr = 1
    for i, (name, motion, target, reveal, narr) in enumerate(mock_shots):
        end = curr + frames_per_shot - 1 if i < len(mock_shots) - 1 else total_frames
        shot_items.append(
            ShotPlanItem(
                index=i + 1,
                name=name,
                start_frame=curr,
                end_frame=end,
                duration_seconds=round((end - curr + 1) / fps, 3),
                shot_type=motion.split()[0],
                focal_target=target,
                camera_motion=motion,
                visual_reveal=reveal,
                narration_segment=narr,
            )
        )
        curr = end + 1

    return ExplainerProductionPlan(
        topic=topic,
        physical_mechanism="High-frequency resonant vibrations from motorcycle chassis fatigue delicate OIS suspension springs and voice coil actuators.",
        grounded_facts=[
            "OIS uses sub-millimeter springs and electromagnetic coils to suspend the lens barrel.",
            "Motorcycle single/twin engines generate high-amplitude vibrations between 100-500 Hz.",
            "Apple HT212803 explicitly cautions against exposure to high-power or high-volume motorcycle engines without vibration dampers.",
        ],
        simple_analogy="Nampan penyeimbang gelas air yang diguncang mesin bor hingga pegasnya patah.",
        full_script_indonesian="\n\n".join(s.narration_segment for s in shot_items),
        fps=fps,
        total_frames=total_frames,
        duration_seconds=duration_seconds,
        shots=shot_items,
    )
