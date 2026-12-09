"""Phase 2 characters for kelong-wewe-folklore (sources in ketindihan/assets are only READ).
Run: blender -b -P scripts/build_characters.py
- assets/CHR_kid_kelong.blend : CHR_kid copy, outfit kaos MERAH + celana pendek (merah dibutuhkan untuk efek Purkinje S14)
- assets/CHR_villagers.blend  : 3 warga dari CHR_parent (VIL1 bapak berpeci, VIL2 ibu, VIL3 pemuda), material per orang
"""
import sys
import pathlib

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

A = C.ASSETS
KT = C.PROJECT.parent / "ketindihan" / "assets"


def append_collection(blend, name):
    with bpy.data.libraries.load(str(blend), link=False) as (df, dt):
        dt.collections = [name]
    c = dt.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def build_kid():
    C.reset()
    c = append_collection(KT / "CHR_kid.blend", "CHR_kid")
    tee = C.principled("MAT_Kid_TeeRed", (0.72, 0.04, 0.035), 0.85)
    tee["purkinje_role"] = "merah - menggelap duluan saat senja (S14)"
    shorts = C.principled("MAT_Kid_Shorts", (0.07, 0.09, 0.16), 0.85)
    skin = bpy.data.materials["MAT_Kid_Skin"]
    report = {"tee": [], "shorts": [], "skin": [], "hidden": []}
    for o in [x for x in c.all_objects if x is not None]:
        if o.type != "MESH":
            continue
        names = [s.material.name for s in o.material_slots if s.material]
        n = o.name
        if "MAT_Kid_Pyjama" in names:
            if any(k in n for k in ("Thigh", "Pelvis", "Hip", "Seat")):
                tgt, key = shorts, "shorts"
            elif any(k in n for k in ("Knee", "Shin", "Calf", "Leg")):
                tgt, key = skin, "skin"
            else:
                tgt, key = tee, "tee"
            for s in o.material_slots:
                if s.material and s.material.name == "MAT_Kid_Pyjama":
                    s.material = tgt
            report[key].append(n)
        elif "MAT_Kid_PyjamaTrim" in names:
            if "Button" in n:
                o.hide_render = True; o.hide_viewport = True; report["hidden"].append(n)
            else:
                for s in o.material_slots:
                    s.material = tee
                report["tee"].append(n)
    root = bpy.data.objects["KID_Root"]
    root["outfit"] = "kaos merah + celana pendek biru tua (kelong-wewe-folklore)"
    root["source"] = "Salinan ketindihan/assets/CHR_kid.blend; rig, kontrol wajah, dan anchor tidak diubah."
    for k, v in report.items():
        print("KID", k, len(v), v)
    C.save(A / "CHR_kid_kelong.blend")


def build_villagers():
    C.reset()
    specs = [("VIL1", "bapak berpeci", (0.42, 0.3, 0.18), (0.12, 0.12, 0.14), True, False, -1.0),
             ("VIL2", "ibu", (0.15, 0.38, 0.3), (0.3, 0.22, 0.28), False, True, 0.0),
             ("VIL3", "pemuda", (0.32, 0.36, 0.45), (0.18, 0.16, 0.14), False, False, 1.0)]
    top_c = C.collection("CHR_villagers")
    for pre, role, top_col, pant_col, peci, keep_bun, x in specs:
        c = append_collection(KT / "CHR_parent.blend", "CHR_parent")
        c.name = f"CHR_{pre}"
        bpy.context.scene.collection.children.unlink(c); top_c.children.link(c)
        top = C.principled(f"MAT_{pre}_Top", top_col, 0.85); pants = C.principled(f"MAT_{pre}_Pants", pant_col, 0.85)
        for o in [x for x in c.all_objects if x is not None]:
            o.name = o.name.replace("PAR_", f"{pre}_").split(".0")[0] if o.name.startswith("PAR_") else o.name.replace("ANCHOR_Par", f"ANCHOR_{pre}").split(".0")[0]
            if o.type == "MESH":
                for s in o.material_slots:
                    if s.material and s.material.name.startswith("MAT_Par_Top"):
                        s.material = top
                    elif s.material and s.material.name.startswith("MAT_Par_Pants"):
                        s.material = pants
            if o.name == f"{pre}_HairBun" and not keep_bun:
                o.hide_render = True; o.hide_viewport = True
        root = bpy.data.objects[f"{pre}_Root"]
        root.location.x = x
        root["role"] = role
        root["source"] = "Salinan ketindihan/assets/CHR_parent.blend dengan warna baju berbeda."
        bpy.context.view_layer.update()
        if peci:
            head = bpy.data.objects[f"{pre}_Head"]
            pts = [head.matrix_world @ Vector(b) for b in head.bound_box]
            top_z = max(p.z for p in pts); cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
            pc = C.prim("cyl", f"{pre}_Peci", c, vertices=24, radius=0.095, depth=0.085, location=(cx, cy, top_z - 0.015))
            C.assign(pc, C.principled("MAT_Peci_Black", (0.02, 0.02, 0.025), 0.6))
            C.keep_parent(pc, head)
        print("VIL", pre, role, len(c.all_objects), "objects")
    C.save(A / "CHR_villagers.blend")


if __name__ == "__main__":
    build_kid()
    build_villagers()
