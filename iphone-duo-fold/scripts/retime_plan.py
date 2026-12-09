"""Re-time shot_plan.json from the recorded VO (postproduction/vo_word_timings.json) and the user's own script lines.
Run after: python scripts/build_plan.py  (which writes the 20-shot design plan) -- ALWAYS rerun it first, this script reads that design plan
Run:       python scripts/retime_plan.py
Shot -> line mapping and the shot list must match SHOTS in scripts/build_shots.py (21 shots)."""
import copy
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1]
FPS, LEAD = 60, 0.12
# new shot id -> (script line indices of script/voiceover_id_revisi.txt, design-plan shot number or None)
MAP = [([0], 1), ([1], 2), ([2], 3), ([3, 4], 4), ([5], None), ([6], 5), ([7], 6), ([8], 7), ([9], 8), ([10], 9), ([11], 10),
       ([12], 11), ([13], 12), ([14], 13), ([15], 14), ([16], 15), ([17], 16), ([18], 17), ([19], 18), ([20], 19), ([21, 22], 20)]

lines = [l.strip() for l in (P / "script/voiceover_id_revisi.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
W = json.loads((P / "postproduction/vo_word_timings.json").read_text(encoding="utf-8"))["words"]
DUR = float(json.loads((P / "postproduction/vo_words_asr.json").read_text(encoding="utf-8"))["duration"])
design = {int(s["id"][-2:]): s for s in json.loads((P / "shot_plan.json").read_text(encoding="utf-8"))["shots"]}
first = {}
for w in W:
    first[w["line"]] = min(first.get(w["line"], 1e9), w["start"])

NEW05 = {"beat": "map", "purpose": "Dua tempat yang akan dijelajahi ditunjuk satu per satu: engsel, lalu layar",
         "new_information": "Urutan cerita: pertama engsel, kedua lapisan layar",
         "subject": "Ponsel setengah terlipat; kamera menoleh dari engsel ke layar", "assets": ["duo_exterior_v2"],
         "controls": {"fold": [0.5, 0.5]}, "shot_size": "close-up", "angle_family": "eye-level three-quarter", "camera_move": "pan-tilt",
         "movement_family": "pan-tilt", "camera_angle_reason": "Tiga perempat dekat: engsel dan permukaan layar ada dalam satu bingkai",
         "camera_movement_reason": "Menoleh dari engsel ke layar mengikuti hitungan 1 dan 2 di narasi", "focal_target": "ANCHOR_Hinge",
         "movement_start": "Engsel di tengah bingkai", "movement_end": "Layar kanan di tengah bingkai", "camera_rig": "CAM_SHOT_05",
         "lens_mm_or_ortho": "55", "reveal_technique": "none", "reveal_reason": "", "geometry_visibility_strategy": "",
         "scale_transition_strategy": "", "orientation_anchor": "Engsel di bawah bingkai", "transition_intent": "Potong ke model engsel besar dari atas",
         "claim_ids": [], "visualization_type": "illustrative", "scientific_disclaimer": "", "fact_status": "no factual claim",
         "render_engine": "BLENDER_EEVEE", "overlays_in_blender": "none", "qa": "Subjek terbaca di 9:16; tanpa teks/label/panah di Blender"}

DESK = {"SHOT_01", "SHOT_02", "SHOT_03", "SHOT_04", "SHOT_05", "SHOT_10", "SHOT_11", "SHOT_20", "SHOT_21"}
shots, prev = [], 1
starts = [0.0 if i == 0 else max(0.0, first[m[0][0]] - LEAD) for i, m in enumerate(MAP)]
for i, (lis, old) in enumerate(MAP):
    s = copy.deepcopy(design[old]) if old else copy.deepcopy(NEW05)
    t0, t1 = starts[i], (starts[i + 1] if i + 1 < len(MAP) else DUR)
    n = max(1, round(t1 * FPS) - round(t0 * FPS))
    s.update(id=f"SHOT_{i + 1:02d}", camera_rig=f"CAM_SHOT_{i + 1:02d}", start_frame=prev, end_frame=prev + n - 1,
             duration_seconds=round(n / FPS, 3), vo_start_s=round(t0, 3), vo_end_s=round(t1, 3),
             narration=" ".join(lines[li] for li in lis), script_lines=[li + 1 for li in lis],
             scene_file=f"scenes/shots/SHOT_{i + 1:02d}.blend", render_file=f"postproduction/capcut_handoff/SHOT_{i + 1:02d}.mp4")
    if s["id"] in DESK:
        s["assets"] = list(s["assets"]) + ["Assets/08_cinematic_environment.blend: ENV_EverydayDesk + LIGHT_Everyday + WORLD08_Everyday (appended, scale 0.07)"]
        s["environment"] = "oak desk set from the user's 08_cinematic_environment"
    else:
        s["environment"] = "dark neutral studio (assets/preview_lighting.blend)"
    shots.append(s)
    prev += n
plan = {"fps": FPS, "total_frames": prev - 1, "resolution": [1080, 1920], "voiceover": "audio/voice_over.mp3",
        "timing_status": "shot cuts from audio-derived word timings (faster-whisper medium + script alignment); cut 0.12 s before each shot's first word",
        "shots": shots}
(P / "shot_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
claims = json.loads((P / "research/claims.json").read_text(encoding="utf-8"))
for c in claims["claims"]:
    c["shot_ids"] = [s["id"] for s in shots if c["id"] in s["claim_ids"]]
(P / "research/claims.json").write_text(json.dumps(claims, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
for s in shots:
    print(s["id"], s["start_frame"], s["end_frame"], f'{s["vo_start_s"]:.2f}-{s["vo_end_s"]:.2f}', s["narration"][:60])
print("TOTAL", prev - 1, "frames", round((prev - 1) / FPS, 2), "s; audio", DUR)
