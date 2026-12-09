"""Shared look + Eevee quality preset (Eevee only, APU-friendly: Ryzen 3200G/Vega 8) for kesurupan-massal-sekolah.
Palette: CLASS_DAY warm-cream sunlight through jendela nako + cool neon; CLASS_DIM (S07-S14) desaturated, fear glow amber;
UKS bright clean white-mint; XRAY dark blue. No text/overlays are created here."""
import json
import pathlib

import bpy

CONFIG = json.loads((pathlib.Path(__file__).resolve().parents[1] / "render_config.json").read_text(encoding="utf-8"))
FPS = CONFIG["fps"]
MOODS = {
    "class_day": ("AgX - Base Contrast", 0.0),
    "class_dim": ("AgX - Medium High Contrast", -0.35),
    "uks": ("AgX - Base Contrast", 0.15),
    "xray": ("AgX - Medium High Contrast", 0.0),
    "campus": ("AgX - Base Contrast", 0.0),
}


def apply_look(sc, mood="class_day", quality="preview"):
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
