#!/usr/bin/env python3
"""
Gemini 3D Director & Explainer Studio CLI
Integrated AI Director, Audio Aligner, and Visual QA for the 3D Explainer Pipeline.
"""

import argparse
from pathlib import Path
import json
import sys

# Ensure d:\Anim is on sys.path
WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from scripts.gemini import (
    check_auth,
    create_director_plan,
    create_mock_plan,
    export_storyboard_timing_json,
    transcribe_and_align_audio,
    export_capcut_caption_resources,
    export_word_srt,
    mock_align_script,
    audit_render_frame,
    mock_audit_frame,
    generate_voiceover_tts,
    create_mock_wav,
)


def cmd_doctor(args):
    """Diagnose Gemini setup, environment variables, and SDK availability."""
    print("=" * 65)
    print(" [Gemini Studio] Environment & Auth Diagnostics")
    print("=" * 65)
    auth = check_auth(args.api_key)
    if auth["configured"]:
        print(f" [OK] API Key configured: YES")
        print(f"      Source: {auth['source']}")
        print(f"      Key Masked: {auth['masked']}")
    else:
        print(f" [!!] API Key configured: NO")
        print("      To activate Gemini API features:")
        print("      * Set in PowerShell: $env:GEMINI_API_KEY = \"AIzaSy...\"")
        print("      * Or create D:\\Anim\\.env with: GEMINI_API_KEY=AIzaSy...")
        print("      * Or pass --api-key <key> with commands.")
        print("      Tip: You can use --mock on any command to run an offline dry-run!")

    try:
        import google.genai
        print(f" [OK] google-genai SDK: installed ({google.genai.__version__})")
    except ImportError:
        print(f" [!!] google-genai SDK: NOT installed (run 'pip install google-genai')")

    print(f" [OK] Recommended Models for this Pipeline:")
    print("      - Storyboard & Script: gemini-4-hydrogen (Reasoning & Structured Output)")
    print("      - Audio Alignment:    gemini-4-hydrogen / gemini-3.5-transcribe")
    print("      - Visual 9:16 Audit:  gemini-4-hydrogen (Multimodal Vision)")
    print("      - TTS Narration:      gemini-3.8-flash-tts (Expressive Voice)")
    print("=" * 65)


def cmd_plan(args):
    """Generate 3D explainer script and Virtual Cinematography storyboard."""
    print(f"🎬 Generating 3D Explainer Plan for: '{args.topic}'")

    draft_script = None
    if args.script and Path(args.script).exists():
        draft_script = Path(args.script).read_text(encoding="utf-8")
        print(f"   Loaded draft script from: {args.script}")

    if args.mock:
        print("   [Mode: Dry-run / Mock (No API call)]")
        plan = create_mock_plan(args.topic, duration_seconds=args.duration, fps=args.fps)
    else:
        try:
            plan = create_director_plan(
                topic=args.topic,
                draft_script=draft_script,
                duration_seconds=args.duration,
                fps=args.fps,
                model_name=args.model,
                cli_key=args.api_key,
            )
        except RuntimeError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    out_path = Path(args.out)
    export_storyboard_timing_json(plan, out_path)

    # Also save the generated Indonesian script
    script_out = out_path.with_name(out_path.stem + "_script.txt")
    script_out.write_text(plan.full_script_indonesian, encoding="utf-8")

    print("\n" + "=" * 65)
    print(f" Topic: {plan.topic}")
    print(f" Total Shots: {len(plan.shots)} | Duration: {plan.duration_seconds}s ({plan.total_frames} frames @ {plan.fps} fps)")
    print(f" Physical Mechanism: {plan.physical_mechanism}")
    print(f" Everyday Analogy: {plan.simple_analogy}")
    print("=" * 65)
    print(f"{'Shot':<22} {'Type':<24} {'Frames':<12} {'Focal Target'}")
    print("-" * 65)
    for s in plan.shots:
        print(f"{s.name:<22} {s.shot_type:<24} {f'{s.start_frame}-{s.end_frame}':<12} {s.focal_target[:20]}")
    print("=" * 65)
    print(f" Saved Storyboard JSON: {out_path}")
    print(f" Saved Narration Script: {script_out}")


def cmd_align(args):
    """Transcribe voiceover and extract word-level timestamps for CapCut and SRT."""
    print(f"🎙 Aligning Voiceover Audio: '{args.audio}'")

    audio_path = Path(args.audio)
    script_path = Path(args.script) if args.script else None

    if args.mock:
        print("   [Mode: Dry-run / Mock (Simulated alignment)]")
        sample_script = script_path.read_text(encoding="utf-8") if script_path and script_path.exists() else "Kamera iPhone rusak getaran motor OIS"
        data = mock_align_script(sample_script)
    else:
        try:
            data = transcribe_and_align_audio(
                audio_path=audio_path,
                script_path=script_path,
                model_name=args.model,
                cli_key=args.api_key,
            )
        except RuntimeError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    words = data.get("words", [])
    print(f"   Aligned words count: {len(words)}")

    # Export SRT
    srt_out = Path(args.out_srt)
    export_word_srt(data, srt_out)
    print(f" [OK] Word-by-word SubRip SRT exported to: {srt_out}")

    # Export CapCut captions JSON
    capcut_out = Path(args.out_capcut)
    export_capcut_caption_resources(data, capcut_out)
    print(f" [OK] CapCut Caption Resources exported to: {capcut_out}")


def cmd_audit(args):
    """Inspect rendered 3D preview frame for TikTok/Reels 9:16 safe zone and clarity."""
    print(f"👁 Auditing Rendered Frame: '{args.image}'")

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Error: Image file does not exist: {image_path}", file=sys.stderr)
        sys.exit(1)

    if args.mock:
        print("   [Mode: Dry-run / Mock (Simulated visual audit)]")
        report = mock_audit_frame(image_path)
    else:
        try:
            report = audit_render_frame(
                image_path=image_path,
                model_name=args.model,
                cli_key=args.api_key,
            )
        except RuntimeError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    print("\n" + "=" * 65)
    print(f" Visual Audit: {report.image_filename}")
    print(f" Verdict: {report.verdict} | Quality Score: {report.overall_score}/10")
    print(f" Safe Zone Compliance: {'PASS' if report.safe_zone_compliance else 'OCCLUSION DETECTED'}")
    print(f" Primary Subject: {report.primary_subject}")
    print(f" Mechanism Legibility: {report.mechanism_legibility}")
    print(f" Lighting & DOF: {report.lighting_and_dof}")
    if report.safe_zone_issues:
        print("\n Safe Zone Warnings:")
        for issue in report.safe_zone_issues:
            print(f"  - [{issue.severity.upper()}] Zone: {issue.zone} | Element: {issue.element_affected}")
            print(f"    Suggested Fix: {issue.blender_fix}")
    print("\n Actionable Recommendations:")
    for rec in report.actionable_recommendations:
        print(f"  * {rec}")
    print("=" * 65)

    if args.out_report:
        report_path = Path(args.out_report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        print(f" Saved Audit JSON: {report_path}")


def cmd_tts(args):
    """Generate rapid prototype voiceover audio from script using Gemini TTS."""
    print(f"🔊 Synthesizing Voiceover from: '{args.script}'")

    script_path = Path(args.script)
    if not script_path.exists():
        print(f"Error: Script file does not exist: {script_path}", file=sys.stderr)
        sys.exit(1)

    script_text = script_path.read_text(encoding="utf-8").strip()
    out_wav = Path(args.out)

    if args.mock:
        print("   [Mode: Dry-run / Mock (Synthetic test WAV)]")
        create_mock_wav(out_wav)
    else:
        try:
            generate_voiceover_tts(
                script_text=script_text,
                output_wav_path=out_wav,
                voice_name=args.voice,
                model_name=args.model,
                cli_key=args.api_key,
            )
        except RuntimeError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    print(f" [OK] Voiceover WAV generated at: {out_wav}")


def main():
    parser = argparse.ArgumentParser(
        description="Gemini 3D Director & Explainer Studio CLI for Blender + CapCut Production Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--api-key", help="Gemini API Key (optional, defaults to $GEMINI_API_KEY or .env)")
    subparsers = parser.add_subparsers(dest="command", required=True, help="Subcommand to execute")

    # doctor
    subparsers.add_parser("doctor", help="Check Gemini API credentials and environment")

    # plan
    plan_parser = subparsers.add_parser("plan", help="Generate 3D explainer script and storyboard shot plan")
    plan_parser.add_argument("--topic", required=True, help="Educational topic title")
    plan_parser.add_argument("--script", help="Path to draft naskah/script file (optional)")
    plan_parser.add_argument("--duration", type=int, default=60, help="Duration in seconds (default: 60)")
    plan_parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    plan_parser.add_argument("--model", default="gemini-4-hydrogen", help="Model name (default: gemini-4-hydrogen)")
    plan_parser.add_argument("--out", default="reports/gemini_storyboard_plan.json", help="Output JSON path")
    plan_parser.add_argument("--mock", action="store_true", help="Run offline dry-run without API key")

    # align
    align_parser = subparsers.add_parser("align", help="Transcribe audio & align words for CapCut / SRT")
    align_parser.add_argument("--audio", required=True, help="Path to narration audio (.mp3 or .wav)")
    align_parser.add_argument("--script", help="Path to approved script .txt for exact spelling match")
    align_parser.add_argument("--model", default="gemini-4-hydrogen", help="Model name (default: gemini-4-hydrogen)")
    align_parser.add_argument("--out-srt", default="exports/gemini_subtitles.srt", help="Output SRT path")
    align_parser.add_argument("--out-capcut", default="reports/gemini_capcut_captions.json", help="Output CapCut JSON path")
    align_parser.add_argument("--mock", action="store_true", help="Run offline dry-run without API key")

    # audit
    audit_parser = subparsers.add_parser("audit", help="Audit rendered frame for 9:16 safe zone & mechanism clarity")
    audit_parser.add_argument("--image", required=True, help="Path to rendered PNG or JPG preview frame")
    audit_parser.add_argument("--model", default="gemini-4-hydrogen", help="Model name (default: gemini-4-hydrogen)")
    audit_parser.add_argument("--out-report", default="reports/gemini_visual_audit.json", help="Output report JSON path")
    audit_parser.add_argument("--mock", action="store_true", help="Run offline dry-run without API key")

    # tts
    tts_parser = subparsers.add_parser("tts", help="Synthesize rapid prototype voiceover audio")
    tts_parser.add_argument("--script", required=True, help="Path to script .txt file")
    tts_parser.add_argument("--voice", default="Kore", help="Prebuilt voice name: Kore, Puck, Charon, Fenrir, Aoede")
    tts_parser.add_argument("--model", default="gemini-3.8-flash-tts", help="TTS Model (default: gemini-3.8-flash-tts)")
    tts_parser.add_argument("--out", default="audio/gemini_vo_preview.wav", help="Output WAV path")
    tts_parser.add_argument("--mock", action="store_true", help="Run offline dry-run without API key")

    args = parser.parse_args()

    dispatch = {
        "doctor": cmd_doctor,
        "plan": cmd_plan,
        "align": cmd_align,
        "audit": cmd_audit,
        "tts": cmd_tts,
    }

    dispatch[args.command](args)


if __name__ == "__main__":
    main()
