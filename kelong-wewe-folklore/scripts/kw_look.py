"""Shared colour/look + Eevee quality preset for every shot scene / preview (Eevee only, APU-friendly: Ryzen 3200G/Vega 8).
Palette 'Kélong wewe': DUSK warm orange -> deep blue; KID red tee (Purkinje key colour); NIGHT kebun = flashlight warm-white
against blue-black; MORNING fog grey-gold; EYE warm fundus; RETINA dark maroon with coloured cones / grey rods.
No text/overlays are created here."""
import json
import pathlib

import bpy

CONFIG = json.loads((pathlib.Path(__file__).resolve().parents[1] / "render_config.json").read_text(encoding="utf-8"))
FPS = CONFIG["fps"]
MOODS = {
    "dusk": ("AgX - Medium High Contrast", 0.0),
    "night": ("AgX - Medium High Contrast", 0.35),
    "morning": ("AgX - Base Contrast", -0.2),
    "eye": ("AgX - Medium High Contrast", 0.0),
    "retina": ("AgX - Medium High Contrast", 0.0),
}


def apply_look(sc, mood="dusk", quality="preview"):
    sc.render.engine = "BLENDER_EEVEE"
    vs = sc.view_settings; vs.view_transform = "AgX"
    look, exposure = MOODS[mood]
    try:
        vs.look = look
    except TypeError:
        vs.look = "None"
    vs.exposure = exposure + float(sc.get("exposure_offset", 0.0))   # per-shot lift stored on the scene
    e = sc.eevee
    e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 6
    e.use_raytracing = True; e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True; e.fast_gi_method = "GLOBAL_ILLUMINATION"; e.fast_gi_distance = 0.6
    if quality == "preview":
        e.taa_render_samples = CONFIG["samples_preview"]; e.fast_gi_resolution = "4"; e.shadow_resolution_scale = 0.5
    else:
        e.taa_render_samples = CONFIG["samples_final"]; e.fast_gi_resolution = "2"; e.shadow_resolution_scale = 1.0
    sc.render.film_transparent = False
    sc.render.fps = FPS
    sc["mood"] = mood
    return sc
