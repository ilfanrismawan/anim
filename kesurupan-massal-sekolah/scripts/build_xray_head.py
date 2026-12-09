"""Fase 3: ASSET_xray_head (S11 x-ray kepala teman sebangku). Blender 5.2, Eevee.
Run: blender -b -P scripts/build_xray_head.py
Sumber (HANYA DIBACA): ketindihan/assets/ASSET_neuro.blend (collection NEURO_brain) + ASSET_xray.blend (material MAT_KidXray).
Isi file baru assets/ASSET_xray_head.blend:
- collection XHEAD_brain : otak stilistik dari NEURO_brain + kontrol baru di BRAIN_Root:
    fear_glow 0..1  : cahaya jingga dari dalam otak (metafora 'rasa takut ikut ditiru', k05 conceptual; TIDAK menunjuk area otak tertentu)
    calm 0..1       : jingga -> biru tenang (S16-S17)
    pulse_speed     : kecepatan denyut gelombang yang menyebar dari tengah otak
  + XHEAD_PulseShell : cangkang tipis yang mengembang dari tengah otak berulang-ulang (denyut), ikut fear_glow/calm.
- material MAT_KidXray (fake user) untuk mengganti kulit siswa per-shot (lihat scripts/ks_xray.py).
Metafora visual saja; video tidak mengklaim area otak spesifik.
"""
import math
import sys
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_common as C  # noqa: E402

A = C.ASSETS
KT = C.PROJECT.parent / "ketindihan" / "assets"
AMBER = (1.0, 0.42, 0.06)
CALM = (0.35, 0.7, 1.0)


def glow_overlay(mat, root, strength=1.1):
    """Sisipkan Add(shader lama, Emission(mix(AMBER, CALM, calm)) * fear_glow) sebelum Material Output."""
    nt, L = mat.node_tree, mat.node_tree.links
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    src = out.inputs["Surface"].links[0].from_socket
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (out.location.x - 200, out.location.y - 250)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.location = (em.location.x - 220, em.location.y)
    mix.inputs["A"].default_value = (*AMBER, 1); mix.inputs["B"].default_value = (*CALM, 1)
    calm = nt.nodes.new("ShaderNodeValue"); calm.name = calm.label = "Calm"; calm.location = (mix.location.x - 200, mix.location.y)
    fear = nt.nodes.new("ShaderNodeValue"); fear.name = fear.label = "FearGlow"; fear.location = (mix.location.x - 200, mix.location.y - 120)
    L.new(calm.outputs[0], mix.inputs["Factor"]); L.new(mix.outputs["Result"], em.inputs["Color"]); L.new(fear.outputs[0], em.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader"); add.location = (out.location.x - 120, out.location.y)
    L.new(src, add.inputs[0]); L.new(em.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs["Surface"])
    C.drive(calm.outputs[0], "default_value", None, root, "calm")
    C.drive(fear.outputs[0], "default_value", None, root, "fear_glow", f"var*{strength}")


def main():
    C.reset()
    with bpy.data.libraries.load(str(KT / "ASSET_neuro.blend"), link=False) as (df, dt):
        dt.collections = ["NEURO_brain"]
    brain = dt.collections[0]; brain.name = "XHEAD_brain"
    bpy.context.scene.collection.children.link(brain)
    with bpy.data.libraries.load(str(KT / "ASSET_xray.blend"), link=False) as (df, dt):
        dt.materials = ["MAT_KidXray"]
    dt.materials[0].use_fake_user = True
    root = bpy.data.objects["BRAIN_Root"]
    C.prop(root, "fear_glow", 0.0, "Cahaya jingga dari dalam otak = rasa takut ikut ditiru (metafora k05)", 0.0, 1.0)
    C.prop(root, "calm", 0.0, "0 = jingga takut, 1 = biru tenang", 0.0, 1.0)
    C.prop(root, "pulse_speed", 1.2, "Denyut per detik gelombang dari tengah otak", 0.0, 4.0)
    for o in [x for x in brain.all_objects if x is not None]:          # gerbang tidur (metafora ketindihan) tidak dipakai di video ini
        if o.name.startswith("BRAIN_Gate"):
            o.hide_render = True; o.hide_viewport = True
    root["source"] = "NEURO_brain dari ketindihan/assets/ASSET_neuro.blend (sumber tidak diubah)"
    done = set()
    for o in [x for x in brain.all_objects if x is not None]:
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material and s.material.name not in done and s.material.name.startswith(("MAT_Brain", "MAT_Brainstem")):
                    s.material = s.material.copy(); s.material.name = s.material.name.split(".")[0] + "_Fear"
                    glow_overlay(s.material, root); done.add(s.material.name)
    # cangkang denyut
    sh = C.prim("ico", "XHEAD_PulseShell", brain, subdivisions=4, radius=1.0, location=(0, 0, 0.02))
    m = bpy.data.materials.new("MAT_XHead_Pulse"); m.use_nodes = True; m.surface_render_method = "BLENDED"; m.use_backface_culling = False
    nt, L = m.node_tree, m.node_tree.links; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mixs = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; col.inputs["A"].default_value = (*AMBER, 1); col.inputs["B"].default_value = (*CALM, 1)
    calm = nt.nodes.new("ShaderNodeValue"); calm.name = "Calm"; fade = nt.nodes.new("ShaderNodeValue"); fade.name = "Fade"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L.new(calm.outputs[0], col.inputs["Factor"]); L.new(col.outputs["Result"], em.inputs["Color"]); em.inputs["Strength"].default_value = 4.0
    L.new(lw.outputs["Facing"], mul.inputs[0]); L.new(fade.outputs[0], mul.inputs[1])
    L.new(mul.outputs[0], mixs.inputs["Fac"]); L.new(tr.outputs[0], mixs.inputs[1]); L.new(em.outputs[0], mixs.inputs[2])
    L.new(mixs.outputs[0], out.inputs["Surface"])
    C.drive(calm.outputs[0], "default_value", None, root, "calm")
    # phase = (frame/30*speed) % 1 ; skala 0.02 -> 0.13 m ; fade = fear * sin(pi*phase)
    for ax in range(3):
        fc = sh.driver_add("scale", ax); d = fc.driver; d.type = "SCRIPTED"
        v = d.variables.new(); v.name = "sp"; v.targets[0].id = root; v.targets[0].data_path = '["pulse_speed"]'
        d.expression = "0.02 + 0.075 * ((frame / 30 * sp) % 1)"
    fc = fade.outputs[0].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
    for nm, pp in (("sp", "pulse_speed"), ("fg", "fear_glow")):
        v = d.variables.new(); v.name = nm; v.targets[0].id = root; v.targets[0].data_path = f'["{pp}"]'
    d.expression = "fg * 0.5 * sin(3.14159 * ((frame / 30 * sp) % 1))"
    C.assign(sh, m); sh.parent = root; sh.visible_shadow = False
    C.stats(brain)
    C.save(A / "ASSET_xray_head.blend")


main()
