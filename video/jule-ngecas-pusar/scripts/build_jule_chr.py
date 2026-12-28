"""Jule versi "ngecas di pusar" -> assets/chr_jule/CHR_Jule_Pusar.blend
blender -b --factory-startup --python-exit-code 1 -P scripts/build_jule_chr.py

Dasar: Jule blonde dari begadang-subuh (builder foto-bertiga, API sama: BC.apply_pose / set_expression / set_fx,
prefiks JULE_). Bedanya untuk video ini:
- tanpa headset dan tanpa kantung mata (tidak dibangun);
- jepit rambut pink (JULE_HairClip diwarnai ulang);
- kontrol di JULE_Root:
    glow      0..1  badan berpendar pink kecoklatan (kulit, hoodie, rok, rambut)
    sein_L    0..1  mata kiri menyala oranye (lampu sein); animasikan 0/1 tiap ±0,35 dtk
    sein_R    0..1  mata kanan
- empty JULE_Pusar di permukaan depan perut (anak JULE_Pelvis): tempel PROP_KabelPusar / KabelPusar_Pivot di sini.
- pose tambahan di POSES_JULE (lihat jule_api.py): duduk_bersila, colok_pusar, panik, live, terkapar.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "chr_jule"
sys.path.insert(0, r"D:\Anim\video\begadang-subuh\scripts")
sys.path.insert(1, r"D:\Anim\video\foto-bertiga\scripts")
import build_characters_bs as BCB  # noqa: E402
import build_characters as BC  # noqa: E402
import fb_clay as C  # noqa: E402
import copy  # noqa: E402


def emit(m, color, prop, gain, root):
    """Tambah emisi ber-driver pada material (tanpa python driver)."""
    if not m or not m.use_nodes:
        return
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    b.inputs["Emission Color"].default_value = (*color, 1)
    fc = b.inputs["Emission Strength"].driver_add("default_value")
    d = fc.driver
    d.type = "AVERAGE"
    v = d.variables.new()
    v.targets[0].id = root
    v.targets[0].data_path = f'["{prop}"]'
    for mm in list(fc.modifiers):
        fc.modifiers.remove(mm)
    fc.modifiers.new("GENERATOR").coefficients = (0, gain)


def prop(root, k, d, desc, lo=0., hi=1.):
    root[k] = float(d)
    root.id_properties_ui(k).update(min=lo, max=hi, default=float(d), description=desc)


def main():
    C.clear_scene()
    spec = copy.deepcopy(BC.SPECS["JULE"])
    spec["hair_style"] = "long_blonde"
    spec["hair"] = BCB.BLONDE
    spec.pop("hijab", None)
    spec.pop("cape_drop", None)
    spec["shirt"] = (0.55, 0.42, 0.85)
    root = BC.build_character("JULE", spec)
    blonde_col = bpy.data.collections["CHR_jule"]
    BCB.blonde_hair("JULE", blonde_col, bpy.data.objects["JULE_Head"])
    root.location = (0, 0, 0)
    bpy.context.view_layer.update()

    prop(root, "glow", 0., "badan berpendar pink kecoklatan")
    prop(root, "sein_L", 0., "mata kiri = lampu sein (oranye)")
    prop(root, "sein_R", 0., "mata kanan = lampu sein (oranye)")
    root["video"] = "jule-ngecas-pusar"

    # pendar badan: material diduplikasi supaya tidak mengubah file lain
    PINK = (1.0, 0.42, 0.5)
    for o in blonde_col.all_objects:
        for s in getattr(o, "material_slots", []):
            m = s.material
            if not m:
                continue
            if any(k in m.name for k in ("Skin_JULE", "Shirt_JULE", "Shirt2_JULE", "Pants_JULE", "Hair_JULE", "HairShade_JULE", "TrimWhite")):
                if not m.name.startswith("JP_"):
                    nm = bpy.data.materials.get("JP_" + m.name) or m.copy()
                    if nm.name != "JP_" + m.name:
                        nm.name = "JP_" + m.name
                        emit(nm, PINK, "glow", .45, root)
                    s.material = nm
    # mata sein: bead dipisah kiri/kanan
    for side in ("L", "R"):
        for o in blonde_col.all_objects:
            if o.type != "MESH" or not o.name.endswith("_" + side):
                continue
            if not any(k in o.name for k in ("_Eye_", "_Pupil_")):
                continue
            for s in o.material_slots:
                if s.material and "EyeBead" in s.material.name:
                    nm_name = f"JP_Eye_{side}_{s.material.name}"
                    nm = bpy.data.materials.get(nm_name)
                    if nm is None:
                        nm = s.material.copy()
                        nm.name = nm_name
                        emit(nm, (1.0, 0.16, 0.0), f"sein_{side}", 1.1, root)
                    s.material = nm
    # jepit rambut pink
    clip = bpy.data.objects.get("JULE_HairClip")
    if clip:
        m = bpy.data.materials.new("JP_Clip_Pink")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.25, 0.55, 1)
        b.inputs["Roughness"].default_value = .35
        b.inputs["Coat Weight"].default_value = .6
        for s in clip.material_slots:
            s.material = m

    # empty pusar: raycast dari depan ke perut
    torso = bpy.data.objects["JULE_Torso"]
    dg = bpy.context.evaluated_depsgraph_get()
    z = 0.86
    hit, loc, nrm, *_ = bpy.context.scene.ray_cast(dg, V((0, -2, z)), V((0, 1, 0)))
    if not hit:
        loc = V((0, -0.14, z))
    pel = bpy.data.objects["JULE_Pelvis"]
    e = bpy.data.objects.new("JULE_Pusar", None)
    e.empty_display_size = .04
    blonde_col.objects.link(e)
    e.parent = pel
    e.matrix_parent_inverse = pel.matrix_world.inverted()
    e.location = loc
    e["chr"] = "JULE"
    print("PUSAR", tuple(round(x, 3) for x in loc), "hit", hit, "obj", hit and _[1].name if hit else None)

    OUT.mkdir(parents=True, exist_ok=True)
    for i in bpy.data.images:
        if i.source == "FILE":
            i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "CHR_Jule_Pusar.blend"), compress=True)
    print("BUILT", len(blonde_col.all_objects))


main()
