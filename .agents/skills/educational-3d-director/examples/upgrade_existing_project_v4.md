> Arsip. Langkah CapCut di bawah tidak berlaku lagi; perakitan memakai `references/editor-video.md`.

# Repair existing v3 project: editor-first, dynamic shot revision

Use in Codex or Claude Code after installing v4:

```text
$educational-3d-director

Audit my existing 3D explainer project, current Blender source, shot plan,
voice-over and already rendered Eevee PNGs / MP4 clips.

MANDATORY V4 EDITORIAL FIX:
1. Treat CapCut Pro as the ONLY final editorial timeline. Do not stitch shots
   in Blender, its Video Sequence Editor, its compositor, or FFmpeg.
2. Preserve completed Blender model, shaders, rigs, camera systems, render frames
   and voice recordings. Do not rebuild completed assets.
3. Redesign storyboard to avoid monotonous shots: for ~60s, propose ~12–20
   distinct meaningful shots where the narration supports them. Avoid filler.
4. Write a new shot table with frame ranges, VO beat, new visual information,
   angle family, shot scale, camera movement, focal target, lens/ortho settings,
   asset reuse, transition intention, and edit notes.
5. Vary wide/medium/macro; use side-on, top-down, 3/4, POV, cross-section,
   isometric, over-the-shoulder where appropriate. Mix locked shots, truck,
   dolly, crane, pan/tilt, controlled orbit, and match moves. No repetitive orbit.
6. Keep Blender Eevee at 1080x1920, 30 fps. Render per shot only, no overlays
   baked in. Do not re-render shots that already pass visual/temporal QA.
7. Once one new shot passes QA, encode that shot only to MP4 and prepare the
   CapCut handoff. STOP so I can import and edit it in the SAME CapCut project.
8. I will synchronize real recorded voice-over, add word-by-word captions,
   motivated transitions, scene SFX, transition SFX and BGM in CapCut.
9. No fabricated audio/word timings. If you cannot control CapCut GUI, do not
   claim it was edited. Wait for my confirmation before the next shot.
10. Start with audit and revised storyboard + camera diversity report ONLY.
    Do not render any frames yet.
```

If a CapCut computer-use tool becomes available independently, actual GUI operations still require user-authorized connection and visual verification.
