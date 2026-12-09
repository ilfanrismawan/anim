"""
Gemini Multimodal Visual Quality & 9:16 Mobile Safe-Zone Inspector.
Uses Gemini 4 (gemini-4-hydrogen) to visually analyze rendered Blender frames for:
1. TikTok / Reels / Shorts 9:16 Safe Zone compliance (top 300px, bottom 450px, right 120px)
2. Educational mechanism legibility & exploded cutaway visibility
3. Lighting, depth-of-field, and composition clarity for mobile screens.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from pydantic import BaseModel, Field

from .client_helper import get_gemini_client

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class SafeZoneIssue(BaseModel):
    zone: str = Field(description="Occluded area: 'top_header', 'bottom_caption_area', 'right_action_buttons', or 'none'")
    element_affected: str = Field(description="Description of the 3D element encroaching into the UI zone")
    severity: str = Field(description="'low', 'medium', or 'high'")
    blender_fix: str = Field(description="Recommended bpy camera/transform fix (e.g. shift camera up, widen FOV)")


class VisualAuditReport(BaseModel):
    image_filename: str
    overall_score: int = Field(description="Overall visual score from 1 (poor) to 10 (perfect)")
    verdict: str = Field(description="'PASS', 'NEEDS_REVISION', or 'FAIL'")
    primary_subject: str = Field(description="Identified 3D subject or mechanism")
    mechanism_legibility: str = Field(description="Assessment of internal hardware visibility and clarity")
    lighting_and_dof: str = Field(description="Critique of lighting contrast, highlights, and depth of field")
    safe_zone_compliance: bool = Field(description="True if key focal objects are completely within the safe zone")
    safe_zone_issues: List[SafeZoneIssue] = Field(default_factory=list)
    actionable_recommendations: List[str] = Field(description="List of specific Blender improvements")


SYSTEM_INSTRUCTION = """\
You are an expert 3D Cinematography & Technical Director auditing rendered frames for high-retention 9:16 mobile explainer videos (TikTok, Reels, Shorts).
Standard resolution: 1080x1920 (9:16 vertical).

CRITICAL MOBILE SAFE ZONE RULES:
- Top 300px: Header area (Search bar, For You tabs). Never put key visual reveals here.
- Bottom 450px: Caption & Audio strip (username, subtitles, rotating music disc). Never place focal mechanisms here.
- Right 120px: Action buttons (Like, Comment, Bookmark, Share icons).
- Safe Action Center: x: 80px - 960px, y: 350px - 1450px.

EDUCATIONAL VISUAL QUALITY CRITERIA:
1. Legibility: Can a viewer immediately identify the internal mechanism (e.g. OIS spring, copper coil, silicon die, battery layer)?
2. Camera Framing: Is the shot dynamic and focused, avoiding awkward clipping or empty wasted space?
3. Depth of Field (DOF): Is the primary mechanism sharp in focus, not accidentally blurred out by shallow focus?
4. Lighting: Are metallic surfaces, reflections, and translucent materials distinct and readable on mobile OLED screens?
"""


def audit_render_frame(
    image_path: Path,
    model_name: str = "gemini-4-hydrogen",
    cli_key: Optional[str] = None,
) -> VisualAuditReport:
    """
    Visually inspect a single rendered PNG/JPG frame using Gemini Multimodal Vision.
    """
    client = get_gemini_client(cli_key)
    from google.genai import types

    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    suffix = image_path.suffix.lower()
    mime_type = "image/png" if suffix == ".png" else "image/jpeg"
    img_bytes = image_path.read_bytes()

    img_part = types.Part.from_bytes(data=img_bytes, mime_type=mime_type)

    prompt = (
        f"Perform a comprehensive 9:16 mobile explainer visual audit on this rendered frame: '{image_path.name}'.\n"
        "Check TikTok/Reels UI safe zones, mechanism legibility, lighting, and composition.\n"
        "Return structured JSON matching the requested schema."
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        response_schema=VisualAuditReport,
        temperature=0.3,
    )

    response = client.models.generate_content(
        model=model_name,
        contents=[img_part, prompt],
        config=config,
    )

    data = json.loads(response.text)
    data["image_filename"] = image_path.name
    return VisualAuditReport(**data)


def mock_audit_frame(image_path: Path) -> VisualAuditReport:
    """
    Offline dry-run audit for testing without API calls.
    """
    image_path = Path(image_path)
    return VisualAuditReport(
        image_filename=image_path.name if image_path.exists() else "preview_frame.png",
        overall_score=9,
        verdict="PASS",
        primary_subject="iPhone camera module & chassis exploded view",
        mechanism_legibility="Internal components and OIS suspension perimeter are sharp and well-defined.",
        lighting_and_dof="Highlights on metallic housing are clean; AgX neutral tone preserves detail without clipping.",
        safe_zone_compliance=True,
        safe_zone_issues=[],
        actionable_recommendations=[
            "Focal point is centered within (x: 120-940, y: 400-1400), avoiding TikTok overlay icons.",
            "Consider boosting secondary rim light slightly if rendered against dark background.",
        ],
    )
