"""Look + kualitas Eevee untuk semua scene shot / preview bulu-kuduk (Eevee saja, ramah APU Ryzen 3200G/Vega 8).

Palet:
  NIGHT   cahaya bulan biru dingin dari jendela (+X), kamar biru-abu, bayangan dalam tapi tidak hitam pekat
  HALL    lorong di balik pintu: kuning hangat (sumber siluet kucing)
  KID     piyama mustard-navy (CHR_kid), kulit hangat
  CAT     oranye -> kontras hangat di kamar biru
  ALARM   merah-oranye (1.0, 0.22, 0.08) untuk sinyal & alarm
  STUDIO  latar biru-hitam untuk shot mekanisme (kulit, otak, saraf)
Glow (bloom) lewat node Glare di compositor = efek render, BUKAN overlay teks/label.
"""
import json
import pathlib

import bpy

CONFIG = json.loads((pathlib.Path(__file__).resolve().parents[1] / "render_config.json").read_text(encoding="utf-8"))
FPS = CONFIG["fps"]
ALARM = (1.0, 0.22, 0.08)
MOODS = {
    "night": ("AgX - Medium High Contrast", 0.15),
    "studio": ("AgX - Base Contrast", -0.1),
    "macro": ("AgX - Medium High Contrast", 0.0),
}


def apply_look(sc, mood="night", quality="preview", bloom=None):
    sc.render.engine = "BLENDER_EEVEE"
    vs = sc.view_settings
    vs.view_transform = "AgX"
    look, exposure = MOODS[mood]
    try:
        vs.look = look
    except TypeError:
        vs.look = "None"
    vs.exposure = exposure + float(sc.get("exposure_offset", 0.0))
    e = sc.eevee
    e.use_shadows = True
    e.shadow_ray_count = 1
    e.shadow_step_count = 6
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True
    e.fast_gi_method = "GLOBAL_ILLUMINATION"
    e.fast_gi_distance = 0.6
    if quality == "preview":
        e.taa_render_samples = CONFIG["samples_preview"]
        e.fast_gi_resolution = "4"
        e.shadow_resolution_scale = 0.5
    else:
        e.taa_render_samples = CONFIG["samples_final"]
        e.fast_gi_resolution = "2"
        e.shadow_resolution_scale = 1.0
    sc.render.film_transparent = False
    sc.render.fps = FPS
    sc["mood"] = mood
    if bloom is None:
        bloom = bool(sc.get("bloom", 0))
    if bloom:
        add_bloom(sc, float(sc.get("bloom_strength", 0.6)))
    return sc


def add_bloom(sc, strength=0.6, threshold=1.0):
    """RenderLayers -> Glare(Bloom) -> output. Idempoten (dipanggil ulang aman)."""
    sc["bloom"] = 1
    sc["bloom_strength"] = strength
    name = f"COMP_Bloom_{sc.name}"
    tree = bpy.data.node_groups.get(name)
    if tree is None:
        tree = bpy.data.node_groups.new(name, "CompositorNodeTree")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc
        gl = tree.nodes.new("CompositorNodeGlare")
        gl.name = "Bloom"
        out = tree.nodes.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], out.inputs["Image"])
    gl = tree.nodes["Bloom"]
    _set_glare(gl, strength, threshold)
    sc.compositing_node_group = tree
    sc.render.use_compositing = True
    return tree


def _set_glare(gl, strength, threshold):
    # Blender 5.x: opsi Glare berupa socket input; versi lama: properti node
    ins = {s.name: s for s in gl.inputs}
    if "Type" in ins:
        try:
            ins["Type"].default_value = "Bloom"
        except Exception:
            pass
    elif hasattr(gl, "glare_type"):
        gl.glare_type = "BLOOM"
    for key, val in (("Threshold", threshold), ("Strength", strength), ("Size", 0.6)):
        if key in ins:
            try:
                ins[key].default_value = val
            except Exception:
                pass
        elif hasattr(gl, key.lower()):
            try:
                setattr(gl, key.lower(), val)
            except Exception:
                pass
